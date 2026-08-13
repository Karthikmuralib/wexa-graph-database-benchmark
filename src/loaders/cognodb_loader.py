import csv
import os
import time
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

from databases.cognodb_adapter import CognoDBAdapter


load_dotenv()


COGNODB_URI = os.getenv(
    "COGNODB_URI"
)

COGNODB_USERNAME = os.getenv(
    "COGNODB_USERNAME"
)

COGNODB_PASSWORD = os.getenv(
    "COGNODB_PASSWORD"
)


CSV_FILE = "data/processed/relationships.csv"

RESULTS_FILE = Path(
    "data/results/load_results.csv"
)

BATCH_SIZE = 5000


def save_load_result(
    database,
    nodes,
    relationships,
    elapsed
):
    """Save loading benchmark result to CSV."""

    RESULTS_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    nodes_per_second = (
        nodes / elapsed
        if elapsed > 0
        else 0
    )

    relationships_per_second = (
        relationships / elapsed
        if elapsed > 0
        else 0
    )

    fieldnames = [
        "database",
        "nodes",
        "relationships",
        "load_time_seconds",
        "nodes_per_second",
        "relationships_per_second",
    ]

    file_exists = RESULTS_FILE.exists()

    with open(
        RESULTS_FILE,
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        if not file_exists:
            writer.writeheader()

        writer.writerow({
            "database": database,
            "nodes": nodes,
            "relationships": relationships,
            "load_time_seconds": round(
                elapsed,
                3
            ),
            "nodes_per_second": round(
                nodes_per_second,
                2
            ),
            "relationships_per_second": round(
                relationships_per_second,
                2
            ),
        })


def load_cognodb():

    print("=" * 60)
    print("CognoDB Dataset Loading Benchmark")
    print("=" * 60)

    if not COGNODB_URI:

        raise ValueError(
            "COGNODB_URI is not set in .env"
        )

    if not COGNODB_USERNAME:

        raise ValueError(
            "COGNODB_USERNAME is not set in .env"
        )

    if not COGNODB_PASSWORD:

        raise ValueError(
            "COGNODB_PASSWORD is not set in .env"
        )

    print("Reading dataset...")

    df = pd.read_csv(
        CSV_FILE
    )

    relationship_count = len(df)

    print(
        f"Relationships in dataset: "
        f"{relationship_count:,}"
    )

    nodes = (
        set(df["source"])
        |
        set(df["target"])
    )

    node_count = len(nodes)

    print(
        f"Unique nodes: "
        f"{node_count:,}"
    )

    print(
        f"Batch size: "
        f"{BATCH_SIZE:,}"
    )

    adapter = CognoDBAdapter(
        COGNODB_URI,
        COGNODB_USERNAME,
        COGNODB_PASSWORD
    )

    start_time = time.perf_counter()

    try:

        adapter.verify_connection()

        with adapter.driver.session() as session:

            print(
                "Creating uniqueness constraint..."
            )

            session.run(
                """
                CREATE CONSTRAINT
                person_id_unique IF NOT EXISTS
                FOR (n:Person)
                REQUIRE n.id IS UNIQUE
                """
            ).consume()

            print(
                "Loading nodes..."
            )

            node_list = [
                {
                    "id": str(node)
                }
                for node in nodes
            ]

            for i in range(
                0,
                len(node_list),
                BATCH_SIZE
            ):

                batch = node_list[
                    i:i + BATCH_SIZE
                ]

                session.run(
                    """
                    UNWIND $nodes AS node

                    MERGE (
                        n:Person {
                            id: node.id
                        }
                    )
                    """,
                    nodes=batch
                ).consume()

                loaded = min(
                    i + BATCH_SIZE,
                    node_count
                )

                print(
                    f"Nodes loaded: "
                    f"{loaded:,}/{node_count:,}",
                    end="\r"
                )

            print()

            print(
                "Loading relationships..."
            )

            relationships = [
                {
                    "source": str(row.source),
                    "target": str(row.target)
                }
                for row in df.itertuples(
                    index=False
                )
            ]

            for i in range(
                0,
                len(relationships),
                BATCH_SIZE
            ):

                batch = relationships[
                    i:i + BATCH_SIZE
                ]

                session.run(
                    """
                    UNWIND $relationships AS rel

                    MATCH (
                        source:Person {
                            id: rel.source
                        }
                    )

                    MATCH (
                        target:Person {
                            id: rel.target
                        }
                    )

                    MERGE (
                        source
                    )-[:KNOWS]->(
                        target
                    )
                    """,
                    relationships=batch
                ).consume()

                loaded = min(
                    i + BATCH_SIZE,
                    relationship_count
                )

                print(
                    "Relationships loaded: "
                    f"{loaded:,}/"
                    f"{relationship_count:,}",
                    end="\r"
                )

            print()

    finally:

        adapter.close()

    elapsed = (
        time.perf_counter()
        -
        start_time
    )

    nodes_per_second = (
        node_count / elapsed
    )

    relationships_per_second = (
        relationship_count / elapsed
    )

    print()
    print("=" * 60)
    print("CognoDB loading completed.")
    print("=" * 60)

    print(
        f"Nodes: "
        f"{node_count:,}"
    )

    print(
        f"Relationships: "
        f"{relationship_count:,}"
    )

    print(
        f"Loading time: "
        f"{elapsed:.3f} seconds"
    )

    print(
        f"Loading time: "
        f"{elapsed / 60:.2f} minutes"
    )

    print(
        f"Nodes/sec: "
        f"{nodes_per_second:.2f}"
    )

    print(
        f"Relationships/sec: "
        f"{relationships_per_second:.2f}"
    )

    save_load_result(
        database="CognoDB",
        nodes=node_count,
        relationships=relationship_count,
        elapsed=elapsed
    )

    print()
    print(
        f"Results saved to: "
        f"{RESULTS_FILE}"
    )


if __name__ == "__main__":
    load_cognodb()