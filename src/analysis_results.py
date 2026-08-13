import csv
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


RESULTS_DIR = Path("data/results")
ANALYSIS_DIR = Path("data/analysis")

ANALYSIS_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# --------------------------------------------------
# READ BENCHMARK
# --------------------------------------------------

READ_FILES = {
    "Neo4j": RESULTS_DIR / "neo4j_read_results.csv",
    "CognoDB": RESULTS_DIR / "cognodb_read_results.csv",
    "Memgraph": RESULTS_DIR / "memgraph_read_results.csv",
}


def load_read_results():

    frames = []

    for database, file_path in READ_FILES.items():

        if not file_path.exists():
            raise FileNotFoundError(
                f"Missing file: {file_path}"
            )

        df = pd.read_csv(file_path)

        df["database"] = database

        frames.append(df)

    return pd.concat(
        frames,
        ignore_index=True
    )


# --------------------------------------------------
# MIXED WORKLOAD
# --------------------------------------------------

MIXED_FILES = {
    "Neo4j": RESULTS_DIR / "neo4j_mixed_workload_results.csv",
    "CognoDB": RESULTS_DIR / "cognodb_mixed_workload_results.csv",
    "Memgraph": RESULTS_DIR / "memgraph_mixed_workload_results.csv",
}


def load_mixed_results():

    frames = []

    for database, file_path in MIXED_FILES.items():

        if not file_path.exists():
            raise FileNotFoundError(
                f"Missing file: {file_path}"
            )

        df = pd.read_csv(file_path)

        df["database"] = database

        frames.append(df)

    return pd.concat(
        frames,
        ignore_index=True
    )


# --------------------------------------------------
# READ SUMMARY
# --------------------------------------------------

def create_read_summary(read_df):

    summary = (
        read_df
        .groupby("database")
        .agg(
            mean_latency_ms=("mean_ms", "mean"),
            p50_latency_ms=("p50_ms", "mean"),
            p95_latency_ms=("p95_ms", "mean"),
            p99_latency_ms=("p99_ms", "mean"),
            max_latency_ms=("max_ms", "mean"),
        )
        .reset_index()
    )

    return summary


# --------------------------------------------------
# MIXED WORKLOAD SUMMARY
# --------------------------------------------------

def create_mixed_summary(mixed_df):

    summary = (
        mixed_df
        .groupby("database")
        .agg(
            average_throughput_ops_sec=(
                "throughput_ops_sec",
                "mean"
            ),
            total_operations=(
                "total_operations",
                "sum"
            ),
            total_errors=(
                "errors",
                "sum"
            ),
        )
        .reset_index()
    )

    return summary


# --------------------------------------------------
# BEST DATABASE PER READ WORKLOAD
# --------------------------------------------------

def create_workload_comparison(read_df):

    rows = []

    workloads = read_df["workload"].unique()

    for workload in workloads:

        workload_df = read_df[
            read_df["workload"] == workload
        ]

        fastest_index = workload_df[
            "mean_ms"
        ].idxmin()

        fastest_database = workload_df.loc[
            fastest_index,
            "database"
        ]

        fastest_latency = workload_df.loc[
            fastest_index,
            "mean_ms"
        ]

        rows.append({
            "workload": workload,
            "fastest_database": fastest_database,
            "fastest_mean_ms": fastest_latency
        })

    return pd.DataFrame(rows)


# --------------------------------------------------
# PERFORMANCE RATIO
# --------------------------------------------------

def create_latency_ratio(read_df):

    rows = []

    for workload in read_df["workload"].unique():

        workload_df = read_df[
            read_df["workload"] == workload
        ]

        neo4j = workload_df[
            workload_df["database"] == "Neo4j"
        ]["mean_ms"].iloc[0]

        cognodb = workload_df[
            workload_df["database"] == "CognoDB"
        ]["mean_ms"].iloc[0]

        memgraph = workload_df[
            workload_df["database"] == "Memgraph"
        ]["mean_ms"].iloc[0]

        rows.append({
            "workload": workload,
            "Neo4j_mean_ms": neo4j,
            "CognoDB_mean_ms": cognodb,
            "Memgraph_mean_ms": memgraph,
            "CognoDB_vs_Neo4j": cognodb / neo4j,
            "Memgraph_vs_Neo4j": memgraph / neo4j,
        })

    return pd.DataFrame(rows)


# --------------------------------------------------
# CHART 1
# READ MEAN LATENCY
# --------------------------------------------------

def create_mean_latency_chart(read_df):

    pivot = read_df.pivot(
        index="workload",
        columns="database",
        values="mean_ms"
    )

    ax = pivot.plot(
        kind="bar",
        figsize=(12, 6)
    )

    ax.set_title(
        "Average Read Latency by Workload"
    )

    ax.set_xlabel("Workload")

    ax.set_ylabel(
        "Mean Latency (ms)"
    )

    plt.xticks(
        rotation=30,
        ha="right"
    )

    plt.tight_layout()

    plt.savefig(
        ANALYSIS_DIR / "read_mean_latency.png",
        dpi=200
    )

    plt.close()


# --------------------------------------------------
# CHART 2
# P95 LATENCY
# --------------------------------------------------

def create_p95_chart(read_df):

    pivot = read_df.pivot(
        index="workload",
        columns="database",
        values="p95_ms"
    )

    ax = pivot.plot(
        kind="bar",
        figsize=(12, 6)
    )

    ax.set_title(
        "P95 Read Latency by Workload"
    )

    ax.set_xlabel("Workload")

    ax.set_ylabel(
        "P95 Latency (ms)"
    )

    plt.xticks(
        rotation=30,
        ha="right"
    )

    plt.tight_layout()

    plt.savefig(
        ANALYSIS_DIR / "read_p95_latency.png",
        dpi=200
    )

    plt.close()


# --------------------------------------------------
# CHART 3
# P99 LATENCY
# --------------------------------------------------

def create_p99_chart(read_df):

    pivot = read_df.pivot(
        index="workload",
        columns="database",
        values="p99_ms"
    )

    ax = pivot.plot(
        kind="bar",
        figsize=(12, 6)
    )

    ax.set_title(
        "P99 Read Latency by Workload"
    )

    ax.set_xlabel("Workload")

    ax.set_ylabel(
        "P99 Latency (ms)"
    )

    plt.xticks(
        rotation=30,
        ha="right"
    )

    plt.tight_layout()

    plt.savefig(
        ANALYSIS_DIR / "read_p99_latency.png",
        dpi=200
    )

    plt.close()


# --------------------------------------------------
# CHART 4
# MIXED WORKLOAD THROUGHPUT
# --------------------------------------------------

def create_throughput_chart(mixed_df):

    pivot = mixed_df.pivot(
        index="concurrency",
        columns="database",
        values="throughput_ops_sec"
    )

    ax = pivot.plot(
        marker="o",
        figsize=(10, 6)
    )

    ax.set_title(
        "Mixed Read/Write Throughput"
    )

    ax.set_xlabel(
        "Concurrent Clients"
    )

    ax.set_ylabel(
        "Throughput (operations/sec)"
    )

    ax.grid(True)

    plt.tight_layout()

    plt.savefig(
        ANALYSIS_DIR / "mixed_throughput.png",
        dpi=200
    )

    plt.close()


# --------------------------------------------------
# CHART 5
# ERRORS
# --------------------------------------------------

def create_error_chart(mixed_df):

    pivot = mixed_df.pivot(
        index="concurrency",
        columns="database",
        values="errors"
    )

    ax = pivot.plot(
        kind="bar",
        figsize=(10, 6)
    )

    ax.set_title(
        "Errors by Database and Concurrency"
    )

    ax.set_xlabel(
        "Concurrent Clients"
    )

    ax.set_ylabel(
        "Errors"
    )

    plt.xticks(
        rotation=0
    )

    plt.tight_layout()

    plt.savefig(
        ANALYSIS_DIR / "mixed_errors.png",
        dpi=200
    )

    plt.close()


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    print("=" * 60)
    print("GRAPH DATABASE BENCHMARK ANALYSIS")
    print("=" * 60)

    print()
    print("Loading read benchmark results...")

    read_df = load_read_results()

    print(
        f"Read measurements loaded: "
        f"{len(read_df)}"
    )

    print()
    print("Loading mixed workload results...")

    mixed_df = load_mixed_results()

    print(
        f"Mixed workload rows loaded: "
        f"{len(mixed_df)}"
    )

    # --------------------------------------------------
    # Save combined datasets
    # --------------------------------------------------

    read_df.to_csv(
        ANALYSIS_DIR / "all_read_results.csv",
        index=False
    )

    mixed_df.to_csv(
        ANALYSIS_DIR / "all_mixed_results.csv",
        index=False
    )

    # --------------------------------------------------
    # Create summaries
    # --------------------------------------------------

    read_summary = create_read_summary(
        read_df
    )

    mixed_summary = create_mixed_summary(
        mixed_df
    )

    workload_comparison = (
        create_workload_comparison(
            read_df
        )
    )

    latency_ratio = create_latency_ratio(
        read_df
    )

    read_summary.to_csv(
        ANALYSIS_DIR / "read_summary.csv",
        index=False
    )

    mixed_summary.to_csv(
        ANALYSIS_DIR / "mixed_summary.csv",
        index=False
    )

    workload_comparison.to_csv(
        ANALYSIS_DIR / "workload_comparison.csv",
        index=False
    )

    latency_ratio.to_csv(
        ANALYSIS_DIR / "latency_ratio.csv",
        index=False
    )

    # --------------------------------------------------
    # Charts
    # --------------------------------------------------

    print()
    print("Creating charts...")

    create_mean_latency_chart(
        read_df
    )

    create_p95_chart(
        read_df
    )

    create_p99_chart(
        read_df
    )

    create_throughput_chart(
        mixed_df
    )

    create_error_chart(
        mixed_df
    )

    # --------------------------------------------------
    # Print summary
    # --------------------------------------------------

    print()
    print("=" * 60)
    print("READ BENCHMARK SUMMARY")
    print("=" * 60)

    print(
        read_summary.to_string(
            index=False
        )
    )

    print()
    print("=" * 60)
    print("MIXED WORKLOAD SUMMARY")
    print("=" * 60)

    print(
        mixed_summary.to_string(
            index=False
        )
    )

    print()
    print("=" * 60)
    print("FASTEST DATABASE PER WORKLOAD")
    print("=" * 60)

    print(
        workload_comparison.to_string(
            index=False
        )
    )

    print()
    print("=" * 60)
    print("ANALYSIS COMPLETED")
    print("=" * 60)

    print(
        f"Analysis files saved to: "
        f"{ANALYSIS_DIR}"
    )


if __name__ == "__main__":
    main()