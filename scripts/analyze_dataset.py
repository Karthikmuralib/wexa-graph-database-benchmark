import gzip
from pathlib import Path


DATASET = Path("data/raw/soc-pokec-relationships.txt.gz")


def main():
    if not DATASET.exists():
        print(f"Dataset not found: {DATASET}")
        return

    nodes = set()
    relationships = 0

    print("Analyzing soc-Pokec dataset...")
    print("This may take a few minutes.")

    with gzip.open(DATASET, "rt", encoding="utf-8") as file:
        for line in file:
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            parts = line.split()

            if len(parts) < 2:
                continue

            source = int(parts[0])
            target = int(parts[1])

            nodes.add(source)
            nodes.add(target)
            relationships += 1

    print()
    print("Dataset analysis complete.")
    print(f"Nodes: {len(nodes):,}")
    print(f"Relationships: {relationships:,}")


if __name__ == "__main__":
    main()