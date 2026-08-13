import csv
import os
from pathlib import Path

from dotenv import load_dotenv

from databases.neo4j_adapter import Neo4jAdapter

from benchmark.neo4j_workloads import (
    point_lookup,
    indexed_filtered_lookup,
    one_hop_traversal,
    two_hop_traversal,
    three_hop_traversal,
    group_by_aggregation,
)

from benchmark.runner import run_benchmark_across_nodes


load_dotenv()


START_NODES_FILE = Path(
    "data/processed/start_nodes.csv"
)

RESULTS_FILE = Path(
    "results/neo4j_read_results.csv"
)


def load_start_nodes():
    """Load the reproducible benchmark start-node sample."""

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


def print_result(result):
    """Print benchmark statistics."""

    print(
        f"Measurements: "
        f"{result['total_measurements']:,}"
    )

    print(
        f"Min:  {result['min_ms']:.3f} ms"
    )

    print(
        f"Mean: {result['mean_ms']:.3f} ms"
    )

    print(
        f"P50:  {result['p50_ms']:.3f} ms"
    )

    print(
        f"P95:  {result['p95_ms']:.3f} ms"
    )

    print(
        f"P99:  {result['p99_ms']:.3f} ms"
    )

    print(
        f"Max:  {result['max_ms']:.3f} ms"
    )


def save_results(results):
    """Save benchmark results to CSV."""

    RESULTS_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    fieldnames = [
        "database",
        "workload",
        "nodes_tested",
        "iterations_per_node",
        "total_measurements",
        "min_ms",
        "mean_ms",
        "p50_ms",
        "p95_ms",
        "p99_ms",
        "max_ms",
    ]

    with open(
        RESULTS_FILE,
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

    print()
    print("=" * 60)
    print(
        f"Results saved to: {RESULTS_FILE}"
    )
    print("=" * 60)


def add_result(
    all_results,
    workload_name,
    result
):
    """Add one workload result to the final result list."""

    all_results.append({
        "database": "Neo4j",
        "workload": workload_name,
        "nodes_tested": result[
            "nodes_tested"
        ],
        "iterations_per_node": result[
            "iterations_per_node"
        ],
        "total_measurements": result[
            "total_measurements"
        ],
        "min_ms": result[
            "min_ms"
        ],
        "mean_ms": result[
            "mean_ms"
        ],
        "p50_ms": result[
            "p50_ms"
        ],
        "p95_ms": result[
            "p95_ms"
        ],
        "p99_ms": result[
            "p99_ms"
        ],
        "max_ms": result[
            "max_ms"
        ],
    })


def main():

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

    node_ids = load_start_nodes()

    print("=" * 60)
    print("Neo4j Read Benchmark")
    print("=" * 60)

    print(
        f"Start nodes: {len(node_ids)}"
    )

    print("Random seed: 42")

    # Pilot configuration.
    # Final benchmark can use more iterations.
    iterations = 1
    warmup_iterations = 1

    print(
        f"Iterations per node: {iterations}"
    )

    print(
        f"Warm-up iterations per node: "
        f"{warmup_iterations}"
    )

    print(
        f"Total measurements per workload: "
        f"{len(node_ids) * iterations:,}"
    )

    adapter = Neo4jAdapter(
        uri,
        username,
        password
    )

    all_results = []

    try:

        adapter.verify_connection()

        with adapter.driver.session() as session:

            # -----------------------------------------
            # Node-based workloads
            # -----------------------------------------

            workloads = {
                "point_lookup": point_lookup,
                "one_hop_traversal": one_hop_traversal,
                "two_hop_traversal": two_hop_traversal,
                "three_hop_traversal": three_hop_traversal,
            }

            for name, workload in workloads.items():

                print()
                print(
                    f"Running: {name}"
                )

                result = run_benchmark_across_nodes(
                    session=session,
                    workload=workload,
                    node_ids=node_ids,
                    iterations=iterations,
                    warmup_iterations=warmup_iterations,
                )

                print_result(result)

                add_result(
                    all_results,
                    name,
                    result
                )

            # -----------------------------------------
            # Indexed filtered lookup
            # -----------------------------------------

            indexed_node_ids = [
                int(node_id) % 100
                for node_id in node_ids
            ]

            print()
            print(
                "Running: "
                "indexed_filtered_lookup"
            )

            result = run_benchmark_across_nodes(
                session=session,
                workload=indexed_filtered_lookup,
                node_ids=indexed_node_ids,
                iterations=iterations,
                warmup_iterations=warmup_iterations,
            )

            print_result(result)

            add_result(
                all_results,
                "indexed_filtered_lookup",
                result
            )

            # -----------------------------------------
            # Group-by aggregation
            # -----------------------------------------
            #
            # Aggregation does not require a node ID.
            # Use the same 100 start-node entries so
            # the workload produces 100 measurements
            # with one iteration per entry.
            # -----------------------------------------

            def aggregation_workload(
                session,
                _
            ):
                return group_by_aggregation(
                    session
                )

            aggregation_nodes = node_ids

            print()
            print(
                "Running: "
                "group_by_aggregation"
            )

            result = run_benchmark_across_nodes(
                session=session,
                workload=aggregation_workload,
                node_ids=aggregation_nodes,
                iterations=iterations,
                warmup_iterations=warmup_iterations,
            )

            print_result(result)

            add_result(
                all_results,
                "group_by_aggregation",
                result
            )

    finally:

        adapter.close()

    # -----------------------------------------
    # Save all results
    # -----------------------------------------

    save_results(
        all_results
    )


if __name__ == "__main__":
    main()