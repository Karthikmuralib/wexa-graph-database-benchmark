import csv
import random
from pathlib import Path


INPUT_FILE = Path("data/processed/relationships.csv")
OUTPUT_FILE = Path("data/processed/start_nodes.csv")

SAMPLE_SIZE = 100
RANDOM_SEED = 42


def main():
    nodes = set()

    print("Reading benchmark dataset...")

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            nodes.add(row["source"])
            nodes.add(row["target"])

    print(f"Available unique nodes: {len(nodes):,}")

    random.seed(RANDOM_SEED)

    start_nodes = random.sample(
        sorted(nodes),
        SAMPLE_SIZE
    )

    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow(["node_id"])

        for node_id in start_nodes:
            writer.writerow([node_id])

    print()
    print("Start-node sample created.")
    print(f"Sample size: {len(start_nodes)}")
    print(f"Random seed: {RANDOM_SEED}")
    print(f"Output: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()