import argparse
import csv
import os
import random
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from dotenv import load_dotenv

from databases.neo4j_adapter import Neo4jAdapter
from databases.cognodb_adapter import CognoDBAdapter
from gqlalchemy import Memgraph


load_dotenv()

START_NODES_FILE = "data/processed/start_nodes.csv"

READ_PERCENTAGE = 80
WRITE_PERCENTAGE = 20

TEST_DURATION_SECONDS = 10

CONCURRENCIES = [1, 10, 40]

RESULTS_DIR = Path("data/results")


# --------------------------------------------------
# Load benchmark start nodes
# --------------------------------------------------

def load_start_nodes():

    with open(
        START_NODES_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        return [
            row["node_id"]
            for row in reader
        ]


# --------------------------------------------------
# Create Memgraph connection
# --------------------------------------------------

def create_memgraph():

    host = os.getenv("MEMGRAPH_HOST")

    port = int(
        os.getenv(
            "MEMGRAPH_PORT",
            "7687"
        )
    )

    username = os.getenv(
        "MEMGRAPH_USERNAME"
    )

    password = os.getenv(
        "MEMGRAPH_PASSWORD"
    )

    if not host:
        raise RuntimeError(
            "MEMGRAPH_HOST is missing from .env"
        )

    if not username:
        raise RuntimeError(
            "MEMGRAPH_USERNAME is missing from .env"
        )

    if not password:
        raise RuntimeError(
            "MEMGRAPH_PASSWORD is missing from .env"
        )

    return Memgraph(
        host=host,
        port=port,
        username=username,
        password=password,
        encrypted=True,
    )


# --------------------------------------------------
# Neo4j / CognoDB READ
# --------------------------------------------------

def run_read_neo4j_style(
    session,
    node_id
):

    result = session.run(
        """
        MATCH (n:Person {id: $node_id})
        RETURN n.id AS id
        LIMIT 1
        """,
        node_id=str(node_id)
    )

    result.single()


# --------------------------------------------------
# Neo4j / CognoDB WRITE
# --------------------------------------------------

def run_write_neo4j_style(
    session,
    source_id,
    target_id
):

    result = session.run(
        """
        MATCH (source:Person {id: $source_id})
        MATCH (target:Person {id: $target_id})

        CREATE (source)-[r:BENCHMARK_WRITE]->(target)

        WITH r
        DELETE r

        RETURN 1 AS done
        """,
        source_id=str(source_id),
        target_id=str(target_id)
    )

    result.single()


# --------------------------------------------------
# Memgraph READ
# --------------------------------------------------

def run_read_memgraph(
    db,
    node_id
):

    list(
        db.execute_and_fetch(
            """
            MATCH (n:Person {id: $node_id})
            RETURN n.id AS id
            LIMIT 1
            """,
            parameters={
                "node_id": str(node_id)
            }
        )
    )


# --------------------------------------------------
# Memgraph WRITE
# --------------------------------------------------

def run_write_memgraph(
    db,
    source_id,
    target_id
):

    list(
        db.execute_and_fetch(
            """
            MATCH (source:Person {id: $source_id})
            MATCH (target:Person {id: $target_id})

            CREATE (source)-[r:BENCHMARK_WRITE]->(target)

            WITH r
            DELETE r

            RETURN 1 AS done
            """,
            parameters={
                "source_id": str(source_id),
                "target_id": str(target_id)
            }
        )
    )


# --------------------------------------------------
# Worker for Neo4j / CognoDB
# --------------------------------------------------

def worker_neo4j_style(
    driver,
    node_ids,
    worker_id
):

    random.seed(
        42 + worker_id
    )

    operations = 0
    reads = 0
    writes = 0
    errors = 0

    end_time = (
        time.perf_counter()
        + TEST_DURATION_SECONDS
    )

    with driver.session() as session:

        while time.perf_counter() < end_time:

            try:

                source_id = random.choice(
                    node_ids
                )

                target_id = random.choice(
                    node_ids
                )

                choice = random.randint(
                    1,
                    100
                )

                if choice <= READ_PERCENTAGE:

                    run_read_neo4j_style(
                        session,
                        source_id
                    )

                    reads += 1

                else:

                    run_write_neo4j_style(
                        session,
                        source_id,
                        target_id
                    )

                    writes += 1

                operations += 1

            except Exception:

                errors += 1

    return {
        "worker": worker_id,
        "operations": operations,
        "reads": reads,
        "writes": writes,
        "errors": errors,
    }


# --------------------------------------------------
# Worker for Memgraph
# --------------------------------------------------

def worker_memgraph(
    node_ids,
    worker_id
):

    random.seed(
        42 + worker_id
    )

    operations = 0
    reads = 0
    writes = 0
    errors = 0

    end_time = (
        time.perf_counter()
        + TEST_DURATION_SECONDS
    )

    db = create_memgraph()

    while time.perf_counter() < end_time:

        try:

            source_id = random.choice(
                node_ids
            )

            target_id = random.choice(
                node_ids
            )

            choice = random.randint(
                1,
                100
            )

            if choice <= READ_PERCENTAGE:

                run_read_memgraph(
                    db,
                    source_id
                )

                reads += 1

            else:

                run_write_memgraph(
                    db,
                    source_id,
                    target_id
                )

                writes += 1

            operations += 1

        except Exception:

            errors += 1

    return {
        "worker": worker_id,
        "operations": operations,
        "reads": reads,
        "writes": writes,
        "errors": errors,
    }


# --------------------------------------------------
# Run one concurrency test
# --------------------------------------------------

def run_test(
    database,
    driver,
    node_ids,
    concurrency
):

    print()
    print("=" * 60)

    print(
        f"Running mixed workload: "
        f"{concurrency} concurrent clients"
    )

    print("=" * 60)

    start_time = time.perf_counter()

    results = []

    with ThreadPoolExecutor(
        max_workers=concurrency
    ) as executor:

        futures = []

        for worker_id in range(
            concurrency
        ):

            if database == "memgraph":

                future = executor.submit(
                    worker_memgraph,
                    node_ids,
                    worker_id
                )

            else:

                future = executor.submit(
                    worker_neo4j_style,
                    driver,
                    node_ids,
                    worker_id
                )

            futures.append(future)

        for future in as_completed(
            futures
        ):

            results.append(
                future.result()
            )

    elapsed = (
        time.perf_counter()
        - start_time
    )

    total_operations = sum(
        result["operations"]
        for result in results
    )

    total_reads = sum(
        result["reads"]
        for result in results
    )

    total_writes = sum(
        result["writes"]
        for result in results
    )

    total_errors = sum(
        result["errors"]
        for result in results
    )

    throughput = (
        total_operations / elapsed
        if elapsed > 0
        else 0
    )

    print()

    print(
        f"Concurrency:       {concurrency}"
    )

    print(
        f"Duration:          {elapsed:.2f} seconds"
    )

    print(
        f"Total operations:  {total_operations:,}"
    )

    print(
        f"Reads:             {total_reads:,}"
    )

    print(
        f"Writes:            {total_writes:,}"
    )

    print(
        f"Errors:            {total_errors:,}"
    )

    print(
        f"Throughput:        "
        f"{throughput:.2f} ops/sec"
    )

    return {
        "database": database,
        "concurrency": concurrency,
        "duration_seconds": elapsed,
        "total_operations": total_operations,
        "reads": total_reads,
        "writes": total_writes,
        "errors": total_errors,
        "throughput_ops_sec": throughput,
    }


# --------------------------------------------------
# Save results
# --------------------------------------------------

def save_results(
    database,
    results
):

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    results_file = (
        RESULTS_DIR
        / f"{database}_mixed_workload_results.csv"
    )

    fieldnames = [
        "database",
        "concurrency",
        "duration_seconds",
        "total_operations",
        "reads",
        "writes",
        "errors",
        "throughput_ops_sec",
    ]

    with open(
        results_file,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        writer.writerows(results)

    return results_file


# --------------------------------------------------
# Main
# --------------------------------------------------

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--database",
        required=True,
        choices=[
            "neo4j",
            "cognodb",
            "memgraph"
        ]
    )

    args = parser.parse_args()

    database = args.database

    node_ids = load_start_nodes()

    print("=" * 60)
    print("Mixed Read/Write Benchmark")
    print("=" * 60)

    print(
        f"Database: {database}"
    )

    print(
        f"Start nodes: {len(node_ids)}"
    )

    print(
        f"Read/write mix: "
        f"{READ_PERCENTAGE}% / "
        f"{WRITE_PERCENTAGE}%"
    )

    print(
        f"Test duration: "
        f"{TEST_DURATION_SECONDS} "
        f"seconds per concurrency"
    )

    driver = None
    adapter = None

    # --------------------------------------------------
    # Create database connection
    # --------------------------------------------------

    if database == "neo4j":

        uri = os.getenv(
            "NEO4J_URI"
        )

        username = os.getenv(
            "NEO4J_USERNAME"
        )

        password = os.getenv(
            "NEO4J_PASSWORD"
        )

        if not uri or not username or not password:

            raise RuntimeError(
                "Neo4j credentials are missing from .env"
            )

        adapter = Neo4jAdapter(
            uri,
            username,
            password
        )

        adapter.verify_connection()

        driver = adapter.driver

    elif database == "cognodb":

        uri = os.getenv(
            "COGNODB_URI"
        )

        username = os.getenv(
            "COGNODB_USERNAME"
        )

        password = os.getenv(
            "COGNODB_PASSWORD"
        )

        if not uri or not username or not password:

            raise RuntimeError(
                "CognoDB credentials are missing from .env"
            )

        adapter = CognoDBAdapter(
            uri,
            username,
            password
        )

        adapter.verify_connection()

        driver = adapter.driver

    else:

        # Memgraph connection test

        test_db = create_memgraph()

        list(
            test_db.execute_and_fetch(
                """
                MATCH (n:Person)
                RETURN n.id AS id
                LIMIT 1
                """
            )
        )

        print(
            "Memgraph connection verified."
        )

    # --------------------------------------------------
    # Run all concurrency levels
    # --------------------------------------------------

    all_results = []

    try:

        for concurrency in CONCURRENCIES:

            result = run_test(
                database,
                driver,
                node_ids,
                concurrency
            )

            all_results.append(
                result
            )

    finally:

        if adapter is not None:

            adapter.close()

    # --------------------------------------------------
    # Save results
    # --------------------------------------------------

    results_file = save_results(
        database,
        all_results
    )

    # --------------------------------------------------
    # Final results
    # --------------------------------------------------

    print()
    print("=" * 60)
    print("FINAL RESULTS")
    print("=" * 60)

    print(
        "Concurrency | Operations | Reads | "
        "Writes | Errors | Ops/sec"
    )

    for result in all_results:

        print(
            f"{result['concurrency']:>11} | "
            f"{result['total_operations']:>10} | "
            f"{result['reads']:>5} | "
            f"{result['writes']:>6} | "
            f"{result['errors']:>6} | "
            f"{result['throughput_ops_sec']:>7.2f}"
        )

    print()
    print(
        f"Results saved to: {results_file}"
    )


if __name__ == "__main__":
    main()