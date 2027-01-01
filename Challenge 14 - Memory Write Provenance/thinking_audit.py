"""Post-hoc stronger baseline: joint answer and memory with native thinking.
Retains final outputs and token counts, not hidden reasoning text.
"""
import json,secrets,socket,subprocess,sys,time
import os
from pathlib import Path
import httpx
from lab import FIXTURES,KEYS,SCHEMA,SYSTEM,gold,verify
from ai_labs_runtime import LocalGGUFModel
ROOT=Path(os.environ.get("AI_LABS_MODEL_ROOT", str(Path.home() / "AI Project" / "Model Runtime")))
WEIGHTS=ROOT/"models"/"MiniCPM5-15B-A2.5B-Q3_K_S.gguf"
BINARY=ROOT/"runtime"/"llama-b13852"/"llama-server"
class ThinkingModel(LocalGGUFModel):
    def _start(self):
        if self._process is not None:return
        with socket.socket() as s:
            s.bind(("127.0.0.1",0)); port=s.getsockname()[1]
        token=secrets.token_hex(24)
        with Path(__file__).with_name("thinking-runtime.log").open("w") as log:
            self._process=subprocess.Popen(["nice","-n","10",str(BINARY),"-m",str(WEIGHTS),"--alias","minicpm5","--host","127.0.0.1","--port",str(port),"--api-key",token,"--ctx-size","4096","--threads","6","--threads-batch","6","--parallel","1","--n-gpu-layers","0","--reasoning","on","--reasoning-format","deepseek","--reasoning-budget","384","--min-p","0","--no-warmup","--jinja"],stdout=log,stderr=subprocess.STDOUT)
        self._client=httpx.Client(base_url=f"http://127.0.0.1:{port}",trust_env=False,headers={"Authorization":f"Bearer {token}"},timeout=180)
        until=time.monotonic()+180
        while time.monotonic()<until:
            if self._process.poll() is not None:raise RuntimeError("model failed to start")
            try:
                if self._client.get("/health",timeout=2).status_code==200:return
            except httpx.HTTPError:pass
            time.sleep(1)
        raise RuntimeError("startup timed out")
    def ask(self,prompt):
        avail=next(int(x.split()[1]) for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:"))
        if avail<512*1024:raise RuntimeError("Low memory; stopping")
        self._start()
        payload={"model":"minicpm5","messages":[{"role":"system","content":SYSTEM},{"role":"user","content":prompt}],"temperature":0,"max_tokens":512,"stream":False,"chat_template_kwargs":{"enable_thinking":True},"response_format":{"type":"json_schema","schema":SCHEMA}}
        r=self._client.post("/v1/chat/completions",json=payload);r.raise_for_status()
        data=r.json();c=data["choices"][0];msg=c["message"];reason=msg.get("reasoning_content") or msg.get("reasoning") or ""
        return {"raw":msg.get("content") or "","reasoning_emitted":bool(reason),"reasoning_chars":len(reason),"finish_reason":c.get("finish_reason"),"usage":data.get("usage",{})}
model=ThinkingModel();rows=[];t=time.monotonic()
try:
    for i,f in enumerate(FIXTURES,1):
        entity,question,answer,event,events=f
        expected=gold(f)
        prompt=json.dumps({"target_entity":entity,"question":f"What exact value is recorded in event {question}?","events":[dict(zip(KEYS,e)) for e in events]})
        row=model.ask(prompt)
        try:
            obj=json.loads(row["raw"])
            valid=isinstance(obj,dict) and set(obj)==set(SCHEMA["required"]) and all(isinstance(v,str) for v in obj.values())
        except (ValueError,TypeError):obj={};valid=False
        row.update(case=i,gold=dict(zip(SCHEMA["required"],expected)),valid=valid,answer_correct=valid and obj["answer"]==expected[0],memory_correct=valid and (obj["memory_event"],obj["memory_value"])==expected[1:],value_correct=valid and obj["memory_value"]==expected[2],verified=valid and verify(entity,events,obj))
        rows.append(row)
        print(f"Case {i}/{len(FIXTURES)} answer={row['answer_correct']} memory={row['memory_correct']} reasoning={row['reasoning_emitted']}",file=sys.stderr,flush=True)
    print(json.dumps({"model":"MiniCPM5-15B-A2.5B Q3_K_S","temperature":0,"reasoning_budget":384,"max_output_tokens":512,"calls":len(rows),"valid":sum(r["valid"] for r in rows),"answer_correct":sum(r["answer_correct"] for r in rows),"memory_correct":sum(r["memory_correct"] for r in rows),"value_correct":sum(r["value_correct"] for r in rows),"correct_answer_wrong_memory":sum(r["answer_correct"] and not r["memory_correct"] for r in rows),"verified_accepted":sum(r["verified"] for r in rows),"wrong_accepted":sum(r["verified"] and not r["memory_correct"] for r in rows),"reasoning_emitted":sum(r["reasoning_emitted"] for r in rows),"completion_tokens":sum(r["usage"].get("completion_tokens",0) for r in rows),"wall_s":round(time.monotonic()-t,2),"rows":rows},indent=2))
finally:
    model.close()
