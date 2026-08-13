from pathlib import Path
from urllib.request import urlretrieve


DATA_DIR = Path("data/raw")
DATA_DIR.mkdir(parents=True, exist_ok=True)

URL = "https://snap.stanford.edu/data/soc-pokec-relationships.txt.gz"
OUTPUT = DATA_DIR / "soc-pokec-relationships.txt.gz"


def main():
    if OUTPUT.exists():
        print(f"Dataset already exists: {OUTPUT}")
        return

    print("Downloading soc-Pokec dataset...")
    urlretrieve(URL, OUTPUT)

    print(f"Downloaded dataset to: {OUTPUT}")


if __name__ == "__main__":
    main()