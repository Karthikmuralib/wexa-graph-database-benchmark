from databases.neo4j_adapter import Neo4jAdapter


URI = "bolt://localhost:7687"
USERNAME = "neo4j"
PASSWORD = "benchmarkpassword"


def main():
    db = Neo4jAdapter(
        URI,
        USERNAME,
        PASSWORD
    )

    try:
        db.verify_connection()
        print("Adapter connectivity: SUCCESS")

        result = db.execute_query(
            "RETURN 'Neo4j adapter is working.' AS message"
        )

        print(result[0]["message"])

    finally:
        db.close()


if __name__ == "__main__":
    main()