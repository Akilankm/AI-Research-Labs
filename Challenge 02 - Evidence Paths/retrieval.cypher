// Reference template (not executed against Neo4j in this lab).
// Use a bound ticket UID, known schema, read-only credentials and query limits.
MATCH p = (t:Ticket {id: $ticket_id})-[:AFFECTS]->(s:Service)
          -[:OWNED_BY]->(team:Team)-[:MAINTAINS]->(r:Runbook)
MATCH (r)-[about:ABOUT]->(s)
RETURN DISTINCT t.id AS ticket, s.id AS service, team.id AS team,
       r.id AS runbook, p AS ownershipPath, about AS serviceProof
LIMIT $max_results;
