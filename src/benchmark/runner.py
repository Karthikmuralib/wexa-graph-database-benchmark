import time
import statistics


def percentile(values, percentile_value):
    """Calculate percentile using linear interpolation."""

    if not values:
        return 0

    index = (len(values) - 1) * percentile_value / 100

    lower = int(index)
    upper = min(lower + 1, len(values) - 1)

    weight = index - lower

    return values[lower] + (values[upper] - values[lower]) * weight


def run_benchmark(
    session,
    workload,
    node_id,
    iterations=100,
    warmup_iterations=1,
):
    """Execute a workload repeatedly and measure latency."""

    latencies = []

    # Warm-up
    for _ in range(warmup_iterations):
        workload(session, node_id)

    # Actual benchmark
    for _ in range(iterations):

        start = time.perf_counter()

        workload(session, node_id)

        end = time.perf_counter()

        latency_ms = (end - start) * 1000

        latencies.append(latency_ms)

    latencies.sort()

    return {
        "iterations": iterations,
        "min_ms": min(latencies),
        "max_ms": max(latencies),
        "mean_ms": statistics.mean(latencies),
        "median_ms": statistics.median(latencies),
        "p50_ms": percentile(latencies, 50),
        "p95_ms": percentile(latencies, 95),
        "p99_ms": percentile(latencies, 99),
    }


def run_benchmark_across_nodes(
    session,
    workload,
    node_ids,
    iterations=100,
    warmup_iterations=1,
):
    """
    Run a workload across the same reproducible set of nodes.

    Each node receives the specified number of measured iterations.
    A small number of warm-up executions are performed before measurement.
    """

    latencies = []

    # Warm-up
    for node_id in node_ids:

        for _ in range(warmup_iterations):

            workload(session, node_id)

    # Measurement
    for node_id in node_ids:

        for _ in range(iterations):

            start = time.perf_counter()

            workload(session, node_id)

            end = time.perf_counter()

            latency_ms = (end - start) * 1000

            latencies.append(latency_ms)

    latencies.sort()

    return {
        "nodes_tested": len(node_ids),
        "iterations_per_node": iterations,
        "total_measurements": len(latencies),
        "min_ms": min(latencies),
        "max_ms": max(latencies),
        "mean_ms": statistics.mean(latencies),
        "median_ms": statistics.median(latencies),
        "p50_ms": percentile(latencies, 50),
        "p95_ms": percentile(latencies, 95),
        "p99_ms": percentile(latencies, 99),
    }