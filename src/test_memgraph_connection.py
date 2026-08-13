import os

from dotenv import load_dotenv
from gqlalchemy import Memgraph

load_dotenv()

host = os.getenv("MEMGRAPH_HOST")
port = int(os.getenv("MEMGRAPH_PORT", "7687"))
username = os.getenv("MEMGRAPH_USERNAME")
password = os.getenv("MEMGRAPH_PASSWORD")

if not host or not username or not password:
    raise RuntimeError(
        "Memgraph credentials are missing from .env"
    )

print("Connecting to Memgraph...")

db = Memgraph(
    host=host,
    port=port,
    username=username,
    password=password,
    encrypted=True,
)

result = db.execute_and_fetch(
    "RETURN 'Memgraph connection successful' AS message"
)

print(next(result)["message"])