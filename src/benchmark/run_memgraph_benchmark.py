import csv
import os
from pathlib import Path

from dotenv import load_dotenv
from gqlalchemy import Memgraph

from benchmark.memgraph_workloads import (
    point_lookup,
    indexed_filtered_lookup,
    one_hop_traversal,
    two_hop_traversal,
    three_hop_traversal,
    group_by_aggregation,
)

from benchmark.runner import run_benchmark_across_nodes


# ============================================================
# Load environment variables
# ============================================================

load_dotenv()


# ============================================================
# File paths
# ============================================================

START_NODES_FILE = Path(
    "data/processed/start_nodes.csv"
)

RESULTS_FILE = Path(
    "data/results/memgraph_read_results.csv"
)


# ============================================================
# Load benchmark start nodes
# ============================================================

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


# ============================================================
# Create Memgraph connection
# ============================================================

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


# ============================================================
# Print benchmark result
# ============================================================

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


# ============================================================
# Add result to results list
# ============================================================

def add_result(
    results,
    workload,
    result
):

    results.append(
        {
            "database": "Memgraph",

            "workload": workload,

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
        }
    )


# ============================================================
# Save results to CSV
# ============================================================

def save_results(results):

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

        writer.writerows(
            results
        )


# ============================================================
# Run one workload
# ============================================================

def run_workload(
    workload_name,
    workload,
    node_ids,
    results
):

    print()
    print("=" * 60)

    print(
        f"Running: {workload_name}"
    )

    print("=" * 60)

    # Create a fresh connection for every workload.
    # This helps avoid the Memgraph
    # "failed to receive chunk size" issue.
    db = create_memgraph()

    result = run_benchmark_across_nodes(
        session=db,
        workload=workload,
        node_ids=node_ids,
        iterations=1,
        warmup_iterations=1,
    )

    print_result(result)

    add_result(
        results,
        workload_name,
        result
    )

    # GQLAlchemy's Memgraph object in the
    # installed version does not expose close().
    # Therefore, do not call db.close().
    del db


# ============================================================
# Main benchmark
# ============================================================

def main():

    # --------------------------------------------------------
    # Load start nodes
    # --------------------------------------------------------

    node_ids = load_start_nodes()

    print("=" * 60)
    print("Memgraph Read Benchmark")
    print("=" * 60)

    print(
        f"Start nodes: {len(node_ids)}"
    )

    print(
        "Random seed: 42"
    )

    print(
        "Iterations per node: 1"
    )

    print(
        f"Total measurements per workload: "
        f"{len(node_ids):,}"
    )


    # --------------------------------------------------------
    # Results container
    # --------------------------------------------------------

    results = []


    # --------------------------------------------------------
    # Point lookup
    # --------------------------------------------------------

    run_workload(
        "point_lookup",
        point_lookup,
        node_ids,
        results
    )


    # --------------------------------------------------------
    # 1-hop traversal
    # --------------------------------------------------------

    run_workload(
        "one_hop_traversal",
        one_hop_traversal,
        node_ids,
        results
    )


    # --------------------------------------------------------
    # 2-hop traversal
    # --------------------------------------------------------

    run_workload(
        "two_hop_traversal",
        two_hop_traversal,
        node_ids,
        results
    )


    # --------------------------------------------------------
    # 3-hop traversal
    # --------------------------------------------------------

    run_workload(
        "three_hop_traversal",
        three_hop_traversal,
        node_ids,
        results
    )


    # --------------------------------------------------------
    # Indexed / filtered lookup
    # --------------------------------------------------------

    run_workload(
        "indexed_filtered_lookup",
        indexed_filtered_lookup,
        node_ids,
        results
    )


    # --------------------------------------------------------
    # Group-by aggregation
    # --------------------------------------------------------

    def aggregation_workload(
        session,
        _
    ):

        return group_by_aggregation(
            session
        )


    run_workload(
        "group_by_aggregation",
        aggregation_workload,
        node_ids,
        results
    )


    # --------------------------------------------------------
    # Save final results
    # --------------------------------------------------------

    save_results(results)

    print()
    print("=" * 60)
    print("Memgraph benchmark completed.")
    print("=" * 60)

    print(
        f"Workloads completed: "
        f"{len(results)}"
    )

    print(
        f"Results saved to: "
        f"{RESULTS_FILE}"
    )

    print("=" * 60)


# ============================================================
# Program entry point
# ============================================================

if __name__ == "__main__":
    main()