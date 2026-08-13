import os
import time

import pandas as pd
from dotenv import load_dotenv
from gqlalchemy import Memgraph

load_dotenv()

MEMGRAPH_HOST = os.getenv("MEMGRAPH_HOST")
MEMGRAPH_PORT = int(os.getenv("MEMGRAPH_PORT", "7687"))
MEMGRAPH_USERNAME = os.getenv("MEMGRAPH_USERNAME")
MEMGRAPH_PASSWORD = os.getenv("MEMGRAPH_PASSWORD")

CSV_FILE = "data/processed/relationships.csv"

# Smaller batches are safer for the cloud connection.
BATCH_SIZE = 500


def load_memgraph():

    print("=" * 60)
    print("Memgraph Dataset Loading Benchmark")
    print("=" * 60)

    if not MEMGRAPH_HOST:
        raise ValueError("MEMGRAPH_HOST is not set in .env")

    if not MEMGRAPH_USERNAME:
        raise ValueError(
            "MEMGRAPH_USERNAME is not set in .env"
        )

    if not MEMGRAPH_PASSWORD:
        raise ValueError(
            "MEMGRAPH_PASSWORD is not set in .env"
        )

    print("Reading dataset...")

    df = pd.read_csv(CSV_FILE)

    print(
        f"Relationships in dataset: "
        f"{len(df):,}"
    )

    nodes = set(df["source"]) | set(df["target"])

    print(
        f"Unique nodes: "
        f"{len(nodes):,}"
    )

    print(
        f"Batch size: "
        f"{BATCH_SIZE:,}"
    )

    memgraph = Memgraph(
        host=MEMGRAPH_HOST,
        port=MEMGRAPH_PORT,
        username=MEMGRAPH_USERNAME,
        password=MEMGRAPH_PASSWORD,
        encrypted=True,
    )

    start_time = time.perf_counter()

    # --------------------------------------------------
    # Clear previous partial run
    # --------------------------------------------------

    print()
    print("Clearing existing database...")

    memgraph.execute(
        """
        MATCH (n)
        DETACH DELETE n
        """
    )

    print("Database cleared.")

    # --------------------------------------------------
    # Create index
    # --------------------------------------------------

    print()
    print("Creating Person.id index...")

    try:
        memgraph.execute(
            """
            CREATE INDEX ON :Person(id)
            """
        )
        print("Index created.")
    except Exception as exc:
        print(
            f"Index creation skipped/already exists: "
            f"{exc}"
        )

    # --------------------------------------------------
    # Load nodes
    # --------------------------------------------------

    print()
    print("Loading nodes...")

    node_list = [
        {"id": str(node)}
        for node in nodes
    ]

    total_nodes = len(node_list)

    for i in range(
        0,
        total_nodes,
        BATCH_SIZE
    ):

        batch = node_list[
            i:i + BATCH_SIZE
        ]

        memgraph.execute(
            """
            UNWIND $nodes AS node
            CREATE (n:Person {id: node.id})
            """,
            parameters={
                "nodes": batch
            }
        )

        loaded = min(
            i + BATCH_SIZE,
            total_nodes
        )

        print(
            f"Nodes loaded: "
            f"{loaded:,}/{total_nodes:,}",
            end="\r"
        )

    print()

    # --------------------------------------------------
    # Load relationships
    # --------------------------------------------------

    print()
    print("Loading relationships...")

    relationships = [
        {
            "source": str(row.source),
            "target": str(row.target)
        }
        for row in df.itertuples(index=False)
    ]

    total_relationships = len(
        relationships
    )

    for i in range(
        0,
        total_relationships,
        BATCH_SIZE
    ):

        batch = relationships[
            i:i + BATCH_SIZE
        ]

        memgraph.execute(
            """
            UNWIND $relationships AS rel

            MATCH (source:Person {
                id: rel.source
            })

            MATCH (target:Person {
                id: rel.target
            })

            CREATE (source)-[:KNOWS]->(target)
            """,
            parameters={
                "relationships": batch
            }
        )

        loaded = min(
            i + BATCH_SIZE,
            total_relationships
        )

        print(
            f"Relationships loaded: "
            f"{loaded:,}/{total_relationships:,}",
            end="\r"
        )

    print()

    # --------------------------------------------------
    # Timing
    # --------------------------------------------------

    elapsed = (
        time.perf_counter()
        - start_time
    )

    print()
    print("=" * 60)
    print("Memgraph loading completed.")
    print("=" * 60)

    print(
        f"Nodes: "
        f"{len(nodes):,}"
    )

    print(
        f"Relationships: "
        f"{len(df):,}"
    )

    print(
        f"Loading time: "
        f"{elapsed:.2f} seconds"
    )

    print(
        f"Loading time: "
        f"{elapsed / 60:.2f} minutes"
    )

    print(
        f"Nodes/sec: "
        f"{len(nodes) / elapsed:.2f}"
    )

    print(
        f"Relationships/sec: "
        f"{len(df) / elapsed:.2f}"
    )

    print("=" * 60)


if __name__ == "__main__":
    load_memgraph()