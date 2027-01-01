"""SQLite illustration: applicable policy vs policy known at decision time."""
import json
import sqlite3
from contextlib import closing

INF = "9999-12-31"
ROWS = [
    ("v1", "2027-01-01", INF, "2027-01-01", "2027-01-20", 100),
    ("v2", "2027-01-01", INF, "2027-01-20", "2027-01-25", 80),
    ("v2", "2027-01-01", "2027-02-01", "2027-01-25", INF, 80),
    ("v3", "2027-02-01", INF, "2027-01-25", INF, 120),
]


def lookup(service_day, knowledge_day, strategy="both", rows=ROWS):
    with closing(sqlite3.connect(":memory:")) as db, db:
        db.execute("CREATE TABLE policy(revision TEXT, effective_from TEXT, effective_to TEXT, "
                   "known_from TEXT, known_to TEXT, threshold INTEGER)")
        db.executemany("INSERT INTO policy VALUES (?,?,?,?,?,?)", rows)
        if strategy == "both":
            query = """SELECT revision, threshold FROM policy
                       WHERE effective_from <= ? AND ? < effective_to
                       AND known_from <= ? AND ? < known_to"""
            result = db.execute(query, (service_day, service_day, knowledge_day, knowledge_day)).fetchall()
        elif strategy == "latest":
            result = db.execute("SELECT revision, threshold FROM policy ORDER BY known_from DESC, effective_from DESC LIMIT 1").fetchall()
        elif strategy == "effective_only":
            result = db.execute("""SELECT revision,threshold FROM policy WHERE effective_from <= ?
                                   AND ? < effective_to ORDER BY known_from DESC LIMIT 1""",
                                (service_day, service_day)).fetchall()
        else:
            raise ValueError(strategy)
        if len(result) != 1:
            return None  # missing or ambiguous: no unsupported guess
        rev, threshold = result[0]
        return {"revision": rev, "limit": threshold, "amount_90_eligible": 90 <= threshold}


def demo():
    return {name: {s: lookup(valid, known, s) for s in ("latest", "effective_only", "both")}
            for name, valid, known in [
                ("historical_decision", "2027-01-10", "2027-01-15"),
                ("retrospective_review", "2027-01-10", "2027-01-30"),
                ("future_policy_known", "2027-02-02", "2027-01-30"),
                ("before_any_record", "2027-01-10", "2026-12-31"),
            ]}


if __name__ == "__main__":
    print(json.dumps(demo(), indent=2))
