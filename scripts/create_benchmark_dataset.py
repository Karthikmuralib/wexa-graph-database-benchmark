import gzip
import csv
from pathlib import Path


INPUT_FILE = Path("data/raw/soc-pokec-relationships.txt.gz")
OUTPUT_DIR = Path("data/processed")

OUTPUT_FILE = OUTPUT_DIR / "relationships.csv"

TARGET_RELATIONSHIPS = 250_000


def main():
    if not INPUT_FILE.exists():
        print(f"Input dataset not found: {INPUT_FILE}")
        return

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    nodes = set()
    relationships = 0

    print("Creating benchmark dataset...")
    print(f"Target relationships: {TARGET_RELATIONSHIPS:,}")

    with gzip.open(INPUT_FILE, "rt", encoding="utf-8") as source:
        with open(
            OUTPUT_FILE,
            "w",
            newline="",
            encoding="utf-8"
        ) as output:

            writer = csv.writer(output)
            writer.writerow(["source", "target"])

            for line in source:
                line = line.strip()

                if not line or line.startswith("#"):
                    continue

                parts = line.split()

                if len(parts) < 2:
                    continue

                source_node = int(parts[0])
                target_node = int(parts[1])

                writer.writerow([
                    source_node,
                    target_node
                ])

                nodes.add(source_node)
                nodes.add(target_node)

                relationships += 1

                if relationships >= TARGET_RELATIONSHIPS:
                    break

    print()
    print("Benchmark dataset created.")
    print(f"Nodes: {len(nodes):,}")
    print(f"Relationships: {relationships:,}")
    print(f"Output: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()