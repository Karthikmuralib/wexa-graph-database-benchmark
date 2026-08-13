"""
Neo4j benchmark workloads.

Each workload receives an active Neo4j session and executes
one representative database operation.
"""


def point_lookup(session, node_id):
    """Find one Person node by its ID."""
    result = session.run(
        """
        MATCH (n:Person {id: $node_id})
        RETURN n.id AS id
        """,
        node_id=node_id,
    )
    return result.single()


def one_hop_traversal(session, node_id):
    """Find nodes directly connected to a Person."""
    result = session.run(
        """
        MATCH (n:Person {id: $node_id})-->(m)
        RETURN count(m) AS count
        """,
        node_id=node_id,
    )
    return result.single()["count"]


def two_hop_traversal(session, node_id):
    """Traverse two relationship hops from a Person."""
    result = session.run(
        """
        MATCH (n:Person {id: $node_id})-->()-->(m)
        RETURN count(m) AS count
        """,
        node_id=node_id,
    )
    return result.single()["count"]


def three_hop_traversal(session, node_id):
    """Traverse three relationship hops from a Person."""
    result = session.run(
        """
        MATCH (n:Person {id: $node_id})-->()-->()-->(m)
        RETURN count(m) AS count
        """,
        node_id=node_id,
    )
    return result.single()["count"]


def relationship_count(session):
    """Count all relationships in the graph."""
    result = session.run(
        """
        MATCH ()-[r]->()
        RETURN count(r) AS count
        """
    )
    return result.single()["count"]


def node_count(session):
    """Count all nodes in the graph."""
    result = session.run(
        """
        MATCH (n)
        RETURN count(n) AS count
        """
    )
    return result.single()["count"]

def indexed_filtered_lookup(session, group_id):
    """Find Person nodes using the indexed group_id property."""
    result = session.run(
        """
        MATCH (n:Person {group_id: $group_id})
        RETURN count(n) AS count
        """,
        group_id=group_id,
    )
    return result.single()["count"]

def group_by_aggregation(session):
    """Group Person nodes by group_id and count each group."""
    result = session.run(
        """
        MATCH (n:Person)
        RETURN n.group_id AS group_id, count(n) AS count
        ORDER BY group_id
        """
    )

    return [record.data() for record in result]