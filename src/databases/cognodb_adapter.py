from databases.base_adapter import BaseGraphAdapter
from neo4j import GraphDatabase


class CognoDBAdapter(BaseGraphAdapter):

    def __init__(self, uri, username, password):
        self.driver = GraphDatabase.driver(
            uri,
            auth=(username, password)
        )

    def verify_connection(self):
        self.driver.verify_connectivity()
        return True

    def execute_query(self, query, parameters=None):
        with self.driver.session() as session:
            result = session.run(
                query,
                parameters or {}
            )
            return [record.data() for record in result]

    def close(self):
        self.driver.close()