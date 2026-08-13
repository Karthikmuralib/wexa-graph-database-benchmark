# Graph Database Cloud Benchmark

## WEXA AI — Graph Database Cloud Benchmarking Assignment

A reproducible benchmark comparing **Neo4j, CognoDB, and Memgraph** using the same graph dataset, read workloads, and mixed read/write concurrency workloads.

> **Important:** All performance numbers in this README are from actual benchmark runs performed for this project. No benchmark results have been fabricated.

---

## 1. Objective

The objective of this project is to benchmark three cloud graph databases under a common workload and compare:

- Point lookups
- Indexed/filtered lookups
- 1-hop graph traversals
- 2-hop graph traversals
- 3-hop graph traversals
- Group-by aggregation
- Mixed read/write workloads
- Concurrent client workloads
- Latency percentiles
- Throughput
- Errors

The benchmark focuses on **observed performance under the configured test environment**, rather than making universal claims about database performance.

---

## 2. Databases Evaluated

| Database | Type |
|---|---|
| Neo4j | Graph database |
| CognoDB | Cloud graph database |
| Memgraph | Graph database |

---

## 3. Dataset

The benchmark dataset contains:

- **111,754 unique nodes**
- **250,000 relationships**
- `Person` nodes
- `KNOWS` relationships

The benchmark uses a reproducible start-node sample of **100 nodes** for the read workloads.

The benchmark start-node sample is stored in:

```text
data/processed/start_nodes.csv
```

---

## 4. Benchmark Methodology

### Read benchmark

Each database was tested using the same six workloads:

1. `point_lookup`
2. `one_hop_traversal`
3. `two_hop_traversal`
4. `three_hop_traversal`
5. `indexed_filtered_lookup`
6. `group_by_aggregation`

Configuration:

```text
Start nodes: 100
Random seed: 42
Iterations per node: 1
Measurements per workload: 100
Warmup iterations: 1
```

Latency was measured in milliseconds.

The following statistics were collected:

- Minimum
- Mean
- P50
- P95
- P99
- Maximum

---

## 5. Mixed Read/Write Benchmark

The mixed workload uses:

```text
80% reads
20% writes
```

Each test runs for approximately:

```text
10 seconds
```

Concurrency levels:

```text
1 client
10 clients
40 clients
```

The benchmark records:

- Total operations
- Reads
- Writes
- Errors
- Throughput in operations/second

The write operation creates a temporary `BENCHMARK_WRITE` relationship and deletes it within the same operation, avoiding permanent benchmark data growth.

---

# 6. Read Benchmark Results

## Overall latency summary

| Database | Mean Latency (ms) | P50 (ms) | P95 (ms) | P99 (ms) | Max (ms) |
|---|---:|---:|---:|---:|---:|
| **Neo4j** | **4.99** | **4.76** | **6.10** | **8.39** | **22.22** |
| CognoDB | 345.61 | 325.08 | 432.96 | 639.25 | 907.87 |
| Memgraph | 752.47 | 687.08 | 1034.98 | 1611.55 | 2659.50 |

### Interpretation

Under the benchmark configuration used in this study, **Neo4j produced the lowest observed read latency** across the evaluated databases.

CognoDB showed lower latency than Memgraph in the overall read summary, while Memgraph had the highest observed latency in this test.

---

## Read workload comparison

| Workload | Fastest database | Mean latency |
|---|---|---:|
| Point lookup | **Neo4j** | 1.122 ms |
| 1-hop traversal | **Neo4j** | 1.066 ms |
| 2-hop traversal | **Neo4j** | 1.066 ms |
| 3-hop traversal | **Neo4j** | 1.238 ms |
| Indexed/filtered lookup | **Neo4j** | 1.175 ms |
| Group-by aggregation | **Neo4j** | 24.260 ms |

Neo4j was the fastest measured database for all six read workloads in this benchmark.

---

# 7. Mixed Read/Write Results

## Average throughput

| Database | Average Throughput (ops/sec) | Total Operations | Total Errors |
|---|---:|---:|---:|
| **Neo4j** | **1,229.63** | 37,096 | 0 |
| CognoDB | 57.33 | 1,757 | 0 |
| Memgraph | 1.02 | 146 | 0 |

All three databases completed the mixed workload with **zero reported errors**.

---

## Neo4j

| Concurrency | Operations | Reads | Writes | Errors | Throughput |
|---:|---:|---:|---:|---:|---:|
| 1 | 8,540 | 6,774 | 1,766 | 0 | 853.87 |
| 10 | 13,795 | 10,998 | 2,797 | 0 | 1,378.28 |
| 40 | 14,761 | 11,822 | 2,939 | 0 | 1,456.75 |

---

## CognoDB

| Concurrency | Operations | Reads | Writes | Errors | Throughput |
|---:|---:|---:|---:|---:|---:|
| 1 | 34 | 26 | 8 | 0 | 3.33 |
| 10 | 346 | 277 | 69 | 0 | 33.80 |
| 40 | 1,377 | 1,116 | 261 | 0 | 134.86 |

---

## Memgraph

| Concurrency | Operations | Reads | Writes | Errors | Throughput |
|---:|---:|---:|---:|---:|---:|
| 1 | 11 | 8 | 3 | 0 | 1.10 |
| 10 | 37 | 30 | 7 | 0 | 1.05 |
| 40 | 98 | 77 | 21 | 0 | 0.90 |

---

# 8. Charts

The generated charts are stored under:

```text
data/analysis/
```

### Average read latency

![Average Read Latency](data/analysis/read_mean_latency.png)

### P95 read latency

![P95 Read Latency](data/analysis/read_p95_latency.png)

### P99 read latency

![P99 Read Latency](data/analysis/read_p99_latency.png)

### Mixed workload throughput

![Mixed Workload Throughput](data/analysis/mixed_throughput.png)

### Mixed workload errors

![Mixed Workload Errors](data/analysis/mixed_errors.png)

---

# 9. Results Files

## Original benchmark results

```text
data/results/
├── neo4j_read_results.csv
├── cognodb_read_results.csv
├── memgraph_read_results.csv
├── neo4j_mixed_workload_results.csv
├── cognodb_mixed_workload_results.csv
└── memgraph_mixed_workload_results.csv
```

## Analysis results

```text
data/analysis/
├── all_read_results.csv
├── all_mixed_results.csv
├── read_summary.csv
├── mixed_summary.csv
├── workload_comparison.csv
├── latency_ratio.csv
├── read_mean_latency.png
├── read_p95_latency.png
├── read_p99_latency.png
├── mixed_throughput.png
└── mixed_errors.png
```

---

# 10. Project Structure

```text
wexa-graph-database-benchmark/
│
├── data/
│   ├── processed/
│   │   └── start_nodes.csv
│   │
│   ├── results/
│   │   ├── neo4j_read_results.csv
│   │   ├── cognodb_read_results.csv
│   │   ├── memgraph_read_results.csv
│   │   ├── neo4j_mixed_workload_results.csv
│   │   ├── cognodb_mixed_workload_results.csv
│   │   └── memgraph_mixed_workload_results.csv
│   │
│   └── analysis/
│       ├── all_read_results.csv
│       ├── all_mixed_results.csv
│       ├── read_summary.csv
│       ├── mixed_summary.csv
│       ├── workload_comparison.csv
│       ├── latency_ratio.csv
│       └── charts
│
├── src/
│   ├── benchmark/
│   │   ├── runner.py
│   │   ├── neo4j_workloads.py
│   │   ├── memgraph_workloads.py
│   │   ├── run_neo4j_benchmark.py
│   │   ├── run_cognodb_benchmark.py
│   │   ├── run_memgraph_benchmark.py
│   │   └── mixed_workload.py
│   │
│   ├── databases/
│   │   ├── neo4j_adapter.py
│   │   └── cognodb_adapter.py
│   │
│   ├── loaders/
│   │   └── memgraph_loader.py
│   │
│   └── analysis_results.py
│
├── .env
├── .gitignore
└── README.md
```

---

# 11. Reproducing the Benchmark

## Create virtual environment

```bash
python -m venv .venv
```

Activate on Windows:

```bat
.venv\Scripts\activate
```

## Install dependencies

```bash
pip install -r requirements.txt
```

## Configure credentials

Create a `.env` file in the project root.

Example:

```env
NEO4J_URI=<your-neo4j-uri>
NEO4J_USERNAME=<your-neo4j-username>
NEO4J_PASSWORD=<your-neo4j-password>

COGNODB_URI=<your-cognodb-uri>
COGNODB_USERNAME=<your-cognodb-username>
COGNODB_PASSWORD=<your-cognodb-password>

MEMGRAPH_HOST=<your-memgraph-host>
MEMGRAPH_PORT=<your-memgraph-port>
MEMGRAPH_USERNAME=<your-memgraph-username>
MEMGRAPH_PASSWORD=<your-memgraph-password>
```

Do **not** commit `.env` to GitHub.

---

# 12. Running Read Benchmarks

Set the source directory:

```bat
set PYTHONPATH=src
```

Neo4j:

```bat
python src\benchmark\run_neo4j_benchmark.py
```

CognoDB:

```bat
python src\benchmark\run_cognodb_benchmark.py
```

Memgraph:

```bat
python src\benchmark\run_memgraph_benchmark.py
```

---

# 13. Running Mixed Workloads

Neo4j:

```bat
python src\benchmark\mixed_workload.py --database neo4j
```

CognoDB:

```bat
python src\benchmark\mixed_workload.py --database cognodb
```

Memgraph:

```bat
python src\benchmark\mixed_workload.py --database memgraph
```

---

# 14. Running Analysis

Install the analysis dependencies:

```bash
pip install pandas matplotlib
```

Then:

```bat
set PYTHONPATH=src
python src\analysis_results.py
```

This combines the benchmark results and generates the comparison CSV files and charts.

---

# 15. Key Findings

### Read performance

Neo4j had the lowest measured latency for every read workload tested.

The largest difference was observed in the cloud benchmark environment used for this study, where the measured average read latency was approximately:

- Neo4j: **4.99 ms**
- CognoDB: **345.61 ms**
- Memgraph: **752.47 ms**

### Mixed workload

Neo4j also produced the highest measured mixed read/write throughput:

- Neo4j: **1,229.63 ops/sec average**
- CognoDB: **57.33 ops/sec average**
- Memgraph: **1.02 ops/sec average**

### Reliability during the test

All mixed workload runs reported:

```text
Errors = 0
```

for all tested concurrency levels.

---

# 16. Important Interpretation

These results should be interpreted as **benchmark observations**, not as universal rankings of the database products.

Performance can vary significantly depending on:

- Cloud region
- Network latency
- Instance size
- CPU and memory allocation
- Dataset size
- Graph topology
- Index configuration
- Query design
- Connection management
- Client driver
- Concurrency
- Database version
- Cloud provider infrastructure

Therefore, the conclusion of this benchmark is specifically:

> **Under the configuration, dataset, workload, and environment used in this study, Neo4j demonstrated the lowest observed read latency and highest observed mixed read/write throughput among Neo4j, CognoDB, and Memgraph.**

---

# 17. Limitations

This benchmark has several limitations:

1. The read benchmark uses 100 sampled start nodes.
2. Read iterations per node were set to 1.
3. The mixed workload runs for approximately 10 seconds per concurrency level.
4. Only concurrency levels 1, 10, and 40 were tested.
5. The benchmark uses a single dataset.
6. Cloud network latency can influence observed results.
7. The tested database configurations may not be identical internally.
8. Results represent one benchmark environment and execution period.
9. The benchmark does not constitute a complete production workload simulation.

These limitations should be considered when interpreting the results.

---

# 18. Conclusion

This project provides a reproducible comparison of three graph database systems using common graph workloads.

The benchmark evaluated both latency-oriented graph queries and concurrent mixed read/write workloads.

Based on the actual measurements collected:

**Neo4j performed best overall in this benchmark**, showing the lowest observed read latency across all six read workloads and the highest observed mixed read/write throughput at the tested concurrency levels.

CognoDB ranked ahead of Memgraph in the measured read latency and mixed-workload throughput results.

Memgraph completed all benchmark workloads successfully, but its measured latency and throughput were lower under the specific test configuration.

The results provide a useful baseline for further benchmarking with larger datasets, more iterations, additional concurrency levels, and controlled cloud environments.

---

## 19. Benchmark Status

| Component | Status |
|---|---|
| Dataset preparation | ✅ Complete |
| Neo4j loading | ✅ Complete |
| CognoDB loading | ✅ Complete |
| Memgraph loading | ✅ Complete |
| Neo4j read benchmark | ✅ Complete |
| CognoDB read benchmark | ✅ Complete |
| Memgraph read benchmark | ✅ Complete |
| Neo4j mixed workload | ✅ Complete |
| CognoDB mixed workload | ✅ Complete |
| Memgraph mixed workload | ✅ Complete |
| Result aggregation | ✅ Complete |
| Charts | ✅ Complete |
| README | ✅ Complete |

---

## Author

**WEXA AI Take-Home Assignment**

Graph Database Cloud Benchmarking
