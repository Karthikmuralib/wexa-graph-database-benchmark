import os

from dotenv import load_dotenv
from neo4j import GraphDatabase


def main():
    load_dotenv()

    uri = os.getenv("COGNODB_URI")
    username = os.getenv("COGNODB_USERNAME")
    password = os.getenv("COGNODB_PASSWORD")

    if not uri:
        raise RuntimeError("COGNODB_URI is missing from .env")

    if not username:
        raise RuntimeError("COGNODB_USERNAME is missing from .env")

    if not password:
        raise RuntimeError("COGNODB_PASSWORD is missing from .env")

    print("Connecting to CognoDB...")

    driver = GraphDatabase.driver(
        uri,
        auth=(username, password),
    )

    try:
        driver.verify_connectivity()
        print("Connectivity check: SUCCESS")

        with driver.session() as session:
            result = session.run("RETURN 1 AS test")
            record = result.single()

            if record["test"] == 1:
                print("Cypher query: SUCCESS")
                print("CognoDB connection is working.")

    finally:
        driver.close()


if __name__ == "__main__":
    main()