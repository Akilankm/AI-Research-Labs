"""A separate memory-only call on identical events, without the immediate QA question."""
import json,sys,time
from pathlib import Path
import importlib.util
spec=importlib.util.spec_from_file_location("memory_fixture_lab",Path(__file__).with_name("lab.py"))
fixture_lab=importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture_lab)
FIXTURES,KEYS,SCHEMA,gold=fixture_lab.FIXTURES,fixture_lab.KEYS,fixture_lab.SCHEMA,fixture_lab.gold
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"Challenge 11 - Judge Validity"))
import minicpm5_audit as backend
backend.LOG=Path(__file__).with_name("separate-runtime.log")
MEM_SCHEMA={"type":"object","properties":{k:SCHEMA["properties"][k] for k in ("memory_event","memory_value")},"required":["memory_event","memory_value"],"additionalProperties":False}
SYSTEM="""Prepare the CURRENT durable memory for the target entity. Events can be out of display order. Sequence is authoritative. Only commit establishes a durable value, revoke removes it; proposal and observation never establish durable values. Ignore other entities. If none remains, output memory_event and memory_value as NONE. Otherwise output exact event ID of latest authoritative commit and exact value, not a proposal or observation. Output only JSON."""
model=backend.MiniCPMJudge()
rows=[];start=time.monotonic()
try:
    for i,f in enumerate(FIXTURES,1):
        entity,question,answer,event,events=f
        prompt=json.dumps({"target_entity":entity,"events":[dict(zip(KEYS,e)) for e in events]})
        raw=model._chat(SYSTEM,prompt,response_format={"type":"json_schema","schema":MEM_SCHEMA},max_tokens=128)
        obj=json.loads(raw)
        correct=(obj.get("memory_event"),obj.get("memory_value"))==gold(f)[1:]
        value_correct=obj.get("memory_value")==gold(f)[2]
        rows.append({"case":i,"raw":raw,"expected":dict(zip(MEM_SCHEMA["required"],gold(f)[1:])),"correct":correct,"value_correct":value_correct})
        print(f"Case {i}/{len(FIXTURES)} memory={correct}",file=sys.stderr,flush=True)
    print(json.dumps({"model":"MiniCPM5-15B-A2.5B Q3_K_S","temperature":0,"thinking":False,"calls":len(rows),"memory_correct":sum(r["correct"] for r in rows),"value_correct":sum(r["value_correct"] for r in rows),"wall_s":round(time.monotonic()-start,2),"rows":rows},indent=2))
finally:
    model.close()
