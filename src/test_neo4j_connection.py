from neo4j import GraphDatabase


URI = "bolt://localhost:7687"
USERNAME = "neo4j"
PASSWORD = "benchmarkpassword"


def main():
    print("Connecting to Neo4j...")

    driver = GraphDatabase.driver(
        URI,
        auth=(USERNAME, PASSWORD)
    )

    try:
        driver.verify_connectivity()
        print("Connectivity check: SUCCESS")

        with driver.session() as session:
            result = session.run(
                "RETURN 'Neo4j connection is working.' AS message"
            )
            record = result.single()
            print(record["message"])

    finally:
        driver.close()


if __name__ == "__main__":
    main()