import csv
import os
from pathlib import Path

from dotenv import load_dotenv

from databases.cognodb_adapter import CognoDBAdapter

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
"data/results/cognodb_read_results.csv"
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


def save_result(results, workload, result):

    results.append({
        "database": "CognoDB",
        "workload": workload,
        "nodes_tested": result["nodes_tested"],
        "iterations_per_node": result["iterations_per_node"],
        "total_measurements": result["total_measurements"],
        "min_ms": result["min_ms"],
        "mean_ms": result["mean_ms"],
        "p50_ms": result["p50_ms"],
        "p95_ms": result["p95_ms"],
        "p99_ms": result["p99_ms"],
        "max_ms": result["max_ms"],
    })


def write_results(results):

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


def main():

    uri = os.getenv("COGNODB_URI")
    username = os.getenv("COGNODB_USERNAME")
    password = os.getenv("COGNODB_PASSWORD")

    if not uri or not username or not password:

        raise RuntimeError(
            "CognoDB credentials are missing from .env"
        )

    node_ids = load_start_nodes()

    print("=" * 60)
    print("CognoDB Read Benchmark")
    print("=" * 60)

    print(
        f"Start nodes: {len(node_ids)}"
    )

    print("Random seed: 42")

    print("Iterations per node: 1")

    print(
        f"Total measurements per workload: "
        f"{len(node_ids) * 1:,}"
    )

    adapter = CognoDBAdapter(
        uri,
        username,
        password
    )

    results = []

    try:

        with adapter.driver.session() as session:

            workloads = {
                "point_lookup": point_lookup,
                "one_hop_traversal": one_hop_traversal,
                "two_hop_traversal": two_hop_traversal,
                "three_hop_traversal": three_hop_traversal,
            }

            for name, workload in workloads.items():

                print()
                print(f"Running: {name}")

                result = run_benchmark_across_nodes(
                    session=session,
                    workload=workload,
                    node_ids=node_ids,
                    iterations=1,
                    warmup_iterations=1,
                )

                print_result(result)

                save_result(
                    results,
                    name,
                    result
                )

            # Indexed lookup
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
                iterations=1,
                warmup_iterations=1,
            )

            print_result(result)

            save_result(
                results,
                "indexed_filtered_lookup",
                result
            )

            # Aggregation
            def aggregation_workload(
                session,
                _
            ):
                return group_by_aggregation(
                    session
                )

            # Use all start nodes so aggregation
            # produces 100 measurements.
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
                iterations=1,
                warmup_iterations=1,
            )

            print_result(result)

            save_result(
                results,
                "group_by_aggregation",
                result
            )

    finally:

        adapter.close()

    write_results(results)

    print()
    print(
        f"Results saved to: {RESULTS_FILE}"
    )


if __name__ == "__main__":
    main()