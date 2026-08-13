import os

from dotenv import load_dotenv

from databases.cognodb_adapter import CognoDBAdapter


load_dotenv()

URI = os.getenv("COGNODB_URI")
USERNAME = os.getenv("COGNODB_USERNAME")
PASSWORD = os.getenv("COGNODB_PASSWORD")


def main():
    db = CognoDBAdapter(
        URI,
        USERNAME,
        PASSWORD
    )

    try:
        db.verify_connection()
        print("CognoDB adapter connectivity: SUCCESS")

        result = db.execute_query(
            "RETURN 'CognoDB adapter is working.' AS message"
        )

        print(result[0]["message"])

    finally:
        db.close()


if __name__ == "__main__":
    main()