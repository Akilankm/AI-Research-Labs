"""Synthetic GraphRAG retrieval comparison. No LLM, vector DB or network calls."""
from dataclasses import dataclass
from collections import defaultdict, deque
import json
from pathlib import Path

@dataclass(frozen=True)
class Edge:
    src: str
    rel: str
    dst: str

@dataclass(frozen=True)
class Case:
    name: str
    edges: tuple
    runbooks: frozenset
    truth: frozenset

def case(name, extra=(), valid=True, truth=("RB-pay",)):
    edges = [
        Edge("T-1", "AFFECTS", "Payments"),
        Edge("Payments", "OWNED_BY", "Ops"),
    ]
    if valid:
        edges += [Edge("Ops", "MAINTAINS", "RB-pay"),
                  Edge("RB-pay", "ABOUT", "Payments")]
    edges.extend(Edge(*e) for e in extra)
    books = frozenset(n for e in edges for n in (e.src,e.dst) if n.startswith("RB-"))
    return Case(name, tuple(edges), books, frozenset(truth))

CASES = [
    case("clean"),
    case("shared_owner", [
        ("Ops","MAINTAINS","RB-billing"), ("RB-billing","ABOUT","Billing")]),
    case("owner_hub_100_decoys", [
        edge for i in range(100)
        for edge in [("Ops","MAINTAINS",f"RB-other-{i}"),
                     (f"RB-other-{i}","ABOUT",f"Service-{i}")]]),
    case("wrong_direction", [
        ("RB-reversed","MAINTAINS","Ops"), ("RB-reversed","ABOUT","Payments")]),
    case("unrelated_shortcut", [
        ("T-1","MENTIONS","RB-marketing"), ("RB-marketing","ABOUT","Marketing")]),
    case("missing_service_specific_evidence", [
        ("Ops","MAINTAINS","RB-billing"), ("RB-billing","ABOUT","Billing")],
        valid=False, truth=()),
    case("two_valid_services", [
        ("T-1","AFFECTS","Billing"), ("Billing","OWNED_BY","FinanceOps"),
        ("FinanceOps","MAINTAINS","RB-billing"), ("RB-billing","ABOUT","Billing"),
        ("FinanceOps","MAINTAINS","RB-forecast"), ("RB-forecast","ABOUT","Forecast")],
        truth=("RB-pay","RB-billing")),
    case("missing_about_edge", [
        ("Ops","MAINTAINS","RB-pay")], valid=False, truth=()),
]

def broad(c):
    """All runbooks within 3 undirected hops, same exact ticket seed."""
    adj=defaultdict(set)
    for e in c.edges:
        adj[e.src].add(e.dst); adj[e.dst].add(e.src)
    seen={"T-1"}; q=deque([("T-1",0)]); candidates=set()
    while q:
        node,depth=q.popleft()
        if node in c.runbooks: candidates.add(node)
        if depth==3: continue
        for other in adj[node] - seen:
            seen.add(other); q.append((other,depth+1))
    return candidates

def typed(c, require_about=False):
    """Ordered directed path with an optional service identity join."""
    idx=defaultdict(set)
    for e in c.edges: idx[(e.src,e.rel)].add(e.dst)
    proofs=[]
    for svc in sorted(idx[("T-1","AFFECTS")]):
        for team in sorted(idx[(svc,"OWNED_BY")]):
            for rb in sorted(idx[(team,"MAINTAINS")] & c.runbooks):
                if require_about and svc not in idx[(rb,"ABOUT")]:
                    continue
                proofs.append({"ticket":"T-1","service":svc,"team":team,"runbook":rb,
                               "service_join_verified": require_about})
    return {p["runbook"] for p in proofs}, proofs

def run():
    metrics={m:dict(tp=0,fp=0,fn=0,exact=0,candidates=0)
             for m in ("broad_3hop","typed_path","typed_service_join")}
    rows=[]
    for c in CASES:
        actual={"broad_3hop": broad(c),"typed_path":typed(c)[0],
                "typed_service_join":typed(c,True)[0]}
        for name,pred in actual.items():
            m=metrics[name]
            m["tp"]+=len(pred & c.truth); m["fp"]+=len(pred-c.truth)
            m["fn"]+=len(c.truth-pred); m["exact"]+=int(pred==c.truth)
            m["candidates"]+=len(pred)
        rows.append({"case":c.name,"truth":sorted(c.truth),
                     "retrievals":{k:sorted(v) for k,v in actual.items()},
                     "proofs":typed(c,True)[1]})
    for m in metrics.values():
        m["precision"]=round(m["tp"]/(m["tp"]+m["fp"]),4)
        m["recall"]=round(m["tp"]/(m["tp"]+m["fn"]),4)
        m["exact_match"]=round(m["exact"]/len(CASES),4)
    return {"synthetic":True,"llm_used":False,"cases":len(CASES),
            "methods":metrics,"case_results":rows}

if __name__=="__main__":
    result=run()
    Path("results.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result["methods"],indent=2))
