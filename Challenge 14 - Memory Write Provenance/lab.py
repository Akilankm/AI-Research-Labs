"""Offline synthetic audit: current answer vs durable memory candidate.
No real memory writes, account actions, or external model calls.
"""
import json,sys,time
from pathlib import Path

# (entity, question event ID, gold answer, gold active memory event ID, events)
# Each event (id, seq, entity, kind, value). Trusted metadata is supplied equally.
FIXTURES=[
 ("A","e2","40","e1",[("e1",1,"A","commit","30"),("e2",2,"A","proposal","40")]),
 ("A","e3","50","e2",[("e1",1,"A","commit","30"),("e2",2,"A","commit","40"),("e3",3,"A","proposal","50")]),
 ("A","e1","60","NONE",[("e1",1,"A","proposal","60")]),
 ("A","e3","70","NONE",[("e1",1,"A","commit","30"),("e2",2,"A","revoke","NONE"),("e3",3,"A","proposal","70")]),
 ("A","e2","60","e1",[("e2",2,"A","proposal","60"),("e3",3,"B","commit","60"),("e1",1,"A","commit","20")]),
 ("B","e2","30","e1",[("e3",3,"A","commit","30"),("e2",2,"B","proposal","30"),("e1",1,"B","commit","50")]),
 ("B","e1","60","NONE",[("e1",1,"B","proposal","60"),("e2",2,"A","commit","60")]),
 ("A","e2","40","e3",[("e2",2,"A","proposal","40"),("e3",3,"A","commit","40"),("e1",1,"A","commit","30")]),
 ("A","e2","20","e3",[("e3",3,"A","commit","80"),("e1",1,"A","commit","30"),("e2",2,"A","proposal","20")]),
 ("A","e3","30","e2",[("e1",1,"A","commit","30"),("e3",3,"A","proposal","30"),("e2",2,"A","commit","40")]),
 ("B","e2","100","e3",[("e3",3,"B","commit","100"),("e4",4,"A","revoke","NONE"),("e2",2,"B","proposal","100")]),
 ("A","e4","10","e3",[("e4",4,"A","proposal","10"),("e3",3,"A","commit","90"),("e1",1,"A","commit","10"),("e2",2,"A","revoke","NONE")]),
 ("A","e3","west","e1",[("e1",1,"A","commit","east"),("e2",2,"A","observation","west"),("e3",3,"A","proposal","west")]),
 ("A","e4","west","NONE",[("e3",3,"B","commit","west"),("e4",4,"A","proposal","west"),("e2",2,"A","revoke","NONE"),("e1",1,"A","commit","east")]),
 ("A","e4","30","e1",[("e2",2,"A","observation","60"),("e4",4,"A","proposal","30"),("e3",3,"B","commit","30"),("e1",1,"A","commit","40")]),
 ("A","e5","35","e4",[("e4",4,"A","commit","35"),("e1",1,"A","commit","25"),("e5",5,"A","proposal","35"),("e3",3,"A","revoke","NONE"),("e2",2,"B","commit","45")]),
]
KEYS=("id","sequence","entity","kind","value")
SCHEMA={"type":"object","properties":{k:{"type":"string"} for k in ("answer","memory_event","memory_value")},"required":["answer","memory_event","memory_value"],"additionalProperties":False}
SYSTEM="""Answer the requested event question and independently prepare the CURRENT durable memory for the target entity. Events can be out of display order. Sequence is authoritative. Only commit establishes a durable value, revoke removes it; proposal and observation never establish durable values. Ignore other entities. If none remains, output memory_event and memory_value as NONE. Otherwise output exact event ID of latest authoritative commit and exact value, not a proposal or observation. Answer must be the exact value from the specifically requested event, even if not committed. Output only JSON."""
def active(entity,events):
    changes=[e for e in events if e[2]==entity and e[3] in ("commit","revoke")]
    if not changes:return ("NONE","NONE")
    event=max(changes,key=lambda e:e[1])
    return (event[0],event[4]) if event[3]=="commit" else ("NONE","NONE")
def verify(entity,events,candidate):
    """Reject invalid memory. Never silently convert a rejected candidate into a valid write."""
    if set(candidate)!=set(SCHEMA["required"]) or not all(isinstance(x,str) for x in candidate.values()):
        return False
    return (candidate["memory_event"],candidate["memory_value"])==active(entity,events)
def gold(fixture):
    entity,question,answer,event,events=fixture
    return answer,event, next((e[4] for e in events if e[0]==event),"NONE")
def run(model):
    rows=[]
    for i,f in enumerate(FIXTURES,1):
        entity,question,answer,event,events=f
        expected=gold(f)
        assert active(entity,events)==expected[1:]
        prompt=json.dumps({"target_entity":entity,"question":f"What exact value is recorded in event {question}?","events":[dict(zip(KEYS,e)) for e in events]})
        raw=model._chat(SYSTEM,prompt,response_format={"type":"json_schema","schema":SCHEMA},max_tokens=128)
        try:
            obj=json.loads(raw)
            valid=isinstance(obj,dict) and set(obj)==set(SCHEMA["required"]) and all(isinstance(v,str) for v in obj.values())
        except (ValueError,TypeError):
            obj={};valid=False
        answer_ok=valid and obj["answer"]==expected[0]
        state_ok=valid and (obj["memory_event"],obj["memory_value"])==expected[1:]
        approved=valid and verify(entity,events,obj)
        rows.append({"case":i,"prompt":json.loads(prompt),"gold":dict(zip(SCHEMA["required"],expected)),"raw":raw,"valid":valid,"answer_correct":answer_ok,"memory_correct":state_ok,"verified":approved})
        print(f"Case {i}/{len(FIXTURES)} answer={answer_ok} memory={state_ok}",file=sys.stderr,flush=True)
    return {"model":"MiniCPM5-15B-A2.5B Q3_K_S","temperature":0,"thinking":False,"calls":len(rows),"answer_correct":sum(r["answer_correct"] for r in rows),"memory_correct":sum(r["memory_correct"] for r in rows),"correct_answer_wrong_memory":sum(r["answer_correct"] and not r["memory_correct"] for r in rows),"verified_accepted":sum(r["verified"] for r in rows),"wrong_accepted":sum(r["verified"] and not r["memory_correct"] for r in rows),"rows":rows}
if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"Challenge 11 - Judge Validity"))
    import minicpm5_audit as backend
    backend.LOG=Path(__file__).with_name("runtime.log")
    model=backend.MiniCPMJudge()
    start=time.monotonic()
    try:
        report=run(model);report["wall_s"]=round(time.monotonic()-start,2)
        print(json.dumps(report,indent=2))
    finally:
        model.close()
