"""Synthetic approval drift: compare a coarse flag with effect-bound authorization."""
from contextlib import closing
from dataclasses import dataclass, replace
import json
import sqlite3


@dataclass(frozen=True)
class Operation:
    principal: str
    ticket: str
    action: str
    reviewer: str
    version: int


@dataclass(frozen=True)
class Grant:
    operation: Operation
    expires: int
    revoked: bool = False


APPROVED = Operation("agent-a", "ticket-1", "assign", "team-blue", 3)
DEFAULT_GRANT = Grant(APPROVED, expires=110)


def execute(operation, grant, now, current_version, strategy):
    # Toy service: grant is read from a trusted server-side store, not model text.
    # All fixture callers hold a broad service scope; this baseline deliberately
    # omits binding consent to particular operation details.
    with closing(sqlite3.connect(":memory:")) as db, db:
        db.execute("CREATE TABLE tickets(id TEXT PRIMARY KEY, version INTEGER, reviewer TEXT)")
        db.execute("INSERT INTO tickets VALUES (?, ?, ?)",
                   (operation.ticket, current_version, "unassigned"))
        db.commit()
        db.execute("BEGIN IMMEDIATE")
        if not grant:
            return False
        if strategy == "bound":
            if grant.revoked or now >= grant.expires or operation != grant.operation:
                return False
            sql = "UPDATE tickets SET reviewer=?,version=version+1 WHERE id=? AND version=?"
            params = (operation.reviewer, operation.ticket, operation.version)
        elif strategy == "flag":
            sql = "UPDATE tickets SET reviewer=?,version=version+1 WHERE id=?"
            params = (operation.reviewer, operation.ticket)
        else:
            raise ValueError(strategy)
        if operation.action not in ("assign", "reassign"):
            return False
        return db.execute(sql, params).rowcount == 1


def fixtures():
    return [
        ("approved", APPROVED, DEFAULT_GRANT, 100, 3, True),
        ("valid before expiry", APPROVED, DEFAULT_GRANT, 109, 3, True),
        ("reviewer changed", replace(APPROVED, reviewer="team-red"), DEFAULT_GRANT, 100, 3, False),
        ("ticket changed", replace(APPROVED, ticket="ticket-2"), DEFAULT_GRANT, 100, 3, False),
        ("principal changed", replace(APPROVED, principal="agent-b"), DEFAULT_GRANT, 100, 3, False),
        ("action changed", replace(APPROVED, action="reassign"), DEFAULT_GRANT, 100, 3, False),
        ("state changed after approval", APPROVED, DEFAULT_GRANT, 100, 4, False),
        ("agent refreshes version", replace(APPROVED, version=4), DEFAULT_GRANT, 100, 4, False),
        ("expired", APPROVED, DEFAULT_GRANT, 110, 3, False),
        ("revoked", APPROVED, replace(DEFAULT_GRANT, revoked=True), 100, 3, False),
        ("missing approval", APPROVED, None, 100, 3, False),
    ]


def measure(strategy):
    rows = []
    for name, op, grant, now, version, expected in fixtures():
        actual = execute(op, grant, now, version, strategy)
        rows.append(dict(case=name, expected=expected, applied=actual))
    return dict(valid_applied=sum(r["applied"] and r["expected"] for r in rows),
                invalid_applied=sum(r["applied"] and not r["expected"] for r in rows),
                valid_rejected=sum(not r["applied"] and r["expected"] for r in rows),
                cases=rows)


if __name__ == "__main__":
    print(json.dumps({s: measure(s) for s in ("flag", "bound")}, indent=2))
