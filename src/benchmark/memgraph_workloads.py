def point_lookup(db, node_id):
    return list(
        db.execute_and_fetch(
            """
            MATCH (n:Person {id: $node_id})
            RETURN n.id AS id
            LIMIT 1
            """,
            parameters={
                "node_id": str(node_id)
            }
        )
    )


def one_hop_traversal(db, node_id):
    return list(
        db.execute_and_fetch(
            """
            MATCH (n:Person {id: $node_id})
                  -[:KNOWS]->
                  (m:Person)

            RETURN m.id AS id
            LIMIT 5
            """,
            parameters={
                "node_id": str(node_id)
            }
        )
    )

def two_hop_traversal(db, node_id):
    return list(
        db.execute_and_fetch(
            """
            MATCH (n:Person {id: $node_id})
                  -[:KNOWS]->
                  (m:Person)

            WITH m
            LIMIT 5

            MATCH (m)-[:KNOWS]->(x:Person)

            RETURN x.id AS id
            LIMIT 5
            """,
            parameters={
                "node_id": str(node_id)
            }
        )
    )


def three_hop_traversal(db, node_id):
    return list(
        db.execute_and_fetch(
            """
            MATCH (n:Person {id: $node_id})
                  -[:KNOWS]->
                  (m:Person)

            WITH m
            LIMIT 5

            MATCH (m)-[:KNOWS]->(x:Person)

            WITH x
            LIMIT 5

            MATCH (x)-[:KNOWS]->(y:Person)

            RETURN y.id AS id
            LIMIT 5
            """,
            parameters={
                "node_id": str(node_id)
            }
        )
    )


def indexed_filtered_lookup(db, node_id):
    return list(
        db.execute_and_fetch(
            """
            MATCH (n:Person)
            WHERE n.id = $node_id
            RETURN n.id AS id
            LIMIT 1
            """,
            parameters={
                "node_id": str(node_id)
            }
        )
    )


def group_by_aggregation(db):
    return list(
        db.execute_and_fetch(
            """
            MATCH (n:Person)
            RETURN labels(n)[0] AS label,
                   count(n) AS count
            """
        )
    )