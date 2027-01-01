# Approval binding for business actions

Hypothesis: a human approval is not a general permission to execute whatever the agent ultimately decides. It should bind to the operation's material details and to the business state on which the decision depends.

Input: authenticated principal, requested operation, resource, material arguments, approved resource revision, server-side grant and expiry. Process: final server-side authorization check and conditional update against current resource version. Output: applied/rejected effect with auditable reason in production (fixture only records outcome). Customer: enterprise workflow teams needing human approval across agent handoffs, delays, and retries. Value: avoid unintended assignments, stale-authority updates, and unnecessary rework.

11 synthetic fixtures: two valid, eight with drift or invalidated approval, one with no approval. A deliberately coarse approval flag allows both valid and eight invalid effects. Bound authorization permits both valid effects and rejects all nine invalid/missing approvals. Four tests cover the fixture table, baseline, and regressions.

```bash
python3 -m unittest -v
python3 lab.py
```

This is a toy comparison with broad API scope and a trusted in-process grant, not a production security implementation. No real authentication, OAuth token validation, signing, external API, race across independent services, or malicious actor is simulated. Real systems must enforce identity and scopes separately, retrieve authoritative grant/time/revocation server-side, verify actual material business constraints, atomically check them with the write (or use a supported conditional mutation), and persist an audit record and replay-safe business intent where applicable. Broad delegation is appropriate for some low-risk actions; bind significant parameters or valid ranges, not incidental wording or irrelevant state. A stale grant must be re-evaluated or reapproved if material facts change. A conditional update does not establish user consent by itself.

Sources:
- https://datatracker.ietf.org/doc/html/rfc9396 (fine-grained OAuth authorization details; not an implementation of RFC 9396)
- https://www.rfc-editor.org/rfc/rfc9110.html#section-13.1.1 (HTTP If-Match precondition)
- https://cheatsheetseries.owasp.org/cheatsheets/Transaction_Authorization_Cheat_Sheet.html (final server-side authorization, material transaction details)

Career leverage: demonstrate how an AI architect translates human consent into enforceable business constraints and safe state transitions rather than relying on a supervisor prompt.
