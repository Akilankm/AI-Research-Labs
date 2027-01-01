"""Synthetic fault injection: retry a business operation after an ambiguous timeout."""
import json
from contextlib import closing
import sqlite3
import tempfile
from pathlib import Path


class UnknownOutcome(Exception):
    pass


class IntentConflict(Exception):
    pass


def apply(db_path, key, amount, fault=None, idempotent=True):
    """Toy receiver: key, payload and effect commit in the SAME transaction."""
    with closing(sqlite3.connect(db_path)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS effects(id INTEGER PRIMARY KEY, "
                   "intent TEXT, amount INTEGER)")
        db.execute("CREATE TABLE IF NOT EXISTS receipts(intent TEXT PRIMARY KEY, "
                   "amount INTEGER, effect_id INTEGER)")
        # Serializes writers here; production needs equivalent transactional semantics.
        db.execute("BEGIN IMMEDIATE")
        if idempotent:
            row = db.execute("SELECT amount,effect_id FROM receipts WHERE intent=?",
                             (key,)).fetchone()
            if row:
                if row[0] != amount:
                    raise IntentConflict(key)
                return row[1]
        if fault == "before_commit":
            raise UnknownOutcome("no commit")
        result = db.execute("INSERT INTO effects(intent,amount) VALUES (?,?)",
                            (key, amount)).lastrowid
        if idempotent:
            db.execute("INSERT INTO receipts VALUES (?,?,?)", (key, amount, result))
    if fault == "after_commit":
        raise UnknownOutcome("commit, response lost")
    return result


def trial(strategy):
    with tempfile.TemporaryDirectory() as folder:
        db = Path(folder) / "receiver.sqlite"
        unresolved = 0
        for i in range(60):
            key = f"approved-operation-{i}"  # persisted business intent, not a retry ID
            fault = (None, "before_commit", "after_commit")[i % 3]
            try:
                apply(db, key, 100, fault, strategy == "idempotent")
            except UnknownOutcome:
                if strategy == "stop_on_unknown":
                    unresolved += 1
                    continue
                apply(db, key, 100, idempotent=strategy == "idempotent")
        with closing(sqlite3.connect(db)) as conn:
            rows = conn.execute("SELECT intent, COUNT(*) FROM effects GROUP BY intent").fetchall()
        count = sum(n for _, n in rows)
        return {"intents": 60, "confirmed_by_caller": 60 - unresolved,
                "unresolved_by_caller": unresolved, "actual_effects": count,
                "duplicate_effects": count - len(rows),
                "missing_effects": 60 - len(rows)}


if __name__ == "__main__":
    print(json.dumps({name: trial(name) for name in
                      ("blind_retry", "stop_on_unknown", "idempotent")}, indent=2))
