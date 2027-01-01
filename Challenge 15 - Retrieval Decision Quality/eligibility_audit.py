"""Independent second-stage eligibility verification on original frozen test cases.
The verifier sees raw texts, not labels, reranker scores or prior results.
"""
import json,sys,time
from pathlib import Path
from fixtures import TEST
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"Challenge 11 - Judge Validity"))
import minicpm5_audit as backend
backend.LOG=Path(__file__).with_name("eligibility-runtime.log")
IDS=("doc_a","doc_b","doc_c")
SCHEMA={"type":"object","properties":{x:{"type":"boolean"} for x in IDS},"required":list(IDS),"additionalProperties":False}
SYSTEM="""You are an enterprise evidence eligibility checker. For each document independently, mark true only if its text directly establishes the exact fact requested, including the correct entity, geography, product, timeframe and approval or active status when specified. Do not treat draft, proposed, expired, cancelled, revoked, missing or differently scoped details as sufficient. Mere similarity or topical relevance is false. Mark every eligible document true, even if more than one is present. If no document establishes the requested fact, all three must be false. Output only JSON."""
def parse(raw):
    obj=json.loads(raw)
    if not isinstance(obj,dict) or set(obj)!=set(IDS) or not all(type(v)==bool for v in obj.values()):raise ValueError("invalid eligibility object")
    return {i for i,k in enumerate(IDS) if obj[k]}
def metrics(rows,field):
    result=dict(tp=0,fp=0,fn=0,answered=0,answerable_with_support=0,correct_abstentions=0,all_negative_answered=0)
    for row in rows:
        actual={i for i,y in enumerate(row["labels"]) if y};selected=set(row[field])
        result["tp"]+=len(actual&selected);result["fp"]+=len(selected-actual);result["fn"]+=len(actual-selected);result["answered"]+=bool(selected)
        if actual:result["answerable_with_support"]+=bool(actual&selected)
        else:
            result["correct_abstentions"]+=not selected;result["all_negative_answered"]+=bool(selected)
    tp,fp,fn=result["tp"],result["fp"],result["fn"]
    result["document_f1"]=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0.0
    return result
def run():
    previous=json.loads(Path(__file__).with_name("results.json").read_text())
    threshold=previous["comparison"]["dev_threshold"]
    model=backend.MiniCPMJudge();rows=[];t=time.monotonic()
    try:
        for i,(q,pairs) in enumerate(TEST,1):
            docs,labels=map(list,zip(*pairs));g=previous["test"][i-1]
            assert g["query"]==q and g["documents"]==docs and g["labels"]==labels
            prompt=json.dumps({"question":q,"documents":dict(zip(IDS,docs))})
            raw=model._chat(SYSTEM,prompt,response_format={"type":"json_schema","schema":SCHEMA},max_tokens=96)
            try: verified=parse(raw);valid=True
            except(ValueError,TypeError):verified=set();valid=False
            scores=g["scores"]; top={max(range(len(scores)),key=lambda j:(scores[j],-j))}
            row={"case":i,"query":q,"documents":docs,"labels":labels,"raw":raw,"valid":valid,
                 "verifier_only":sorted(verified),"fixed_threshold_plus_verifier":sorted({j for j,x in enumerate(scores) if x>=.5}&verified),
                 "top1_plus_verifier":sorted(top&verified),"dev_threshold_plus_verifier":sorted({j for j,x in enumerate(scores) if x>=threshold}&verified)}
            rows.append(row);print(f"Test {i}/{len(TEST)} eligible={sorted(verified)} valid={valid}",file=sys.stderr,flush=True)
        policies=("verifier_only","fixed_threshold_plus_verifier","top1_plus_verifier","dev_threshold_plus_verifier")
        return {"verifier_model":"MiniCPM5-15B-A2.5B Q3_K_S","temperature":0,"thinking":False,"calls":len(rows),"valid":sum(r["valid"] for r in rows),"comparison":{p:metrics(rows,p) for p in policies},"wall_s":round(time.monotonic()-t,2),"rows":rows}
    finally:model.close()
if __name__=="__main__":print(json.dumps(run(),indent=2))
