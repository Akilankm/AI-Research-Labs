"""CPU-only scoring of a pinned, local safetensors checkpoint.
Adapted from the public model card's conditional yes/no logit scoring.
No remote code, paid compute, or private data.
"""
import json,os,sys,time
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM,AutoTokenizer
from fixtures import DEV,TEST
from lab import evaluate
MODEL=Path(os.environ.get("AI_LABS_MODEL_ROOT", str(Path.home() / "AI Project" / "Model Runtime")))/"models"/"Instinct-Reranker-0.8B-ca19763"
REV="ca19763f16090ee680b66c0964e18c1bbed3659a"
SYSTEM='Judge whether the Document meets the requirements based on the Query and the Instruct provided. Note that the answer can only be "yes" or "no".'
INSTRUCTION=os.environ.get("RERANK_INSTRUCTION", "Retrieve only passages that directly answer the specific query. Require the correct entity, plan, location, time, and approval or active status when specified. Mere topic relevance, proposals, revoked or expired records, and missing details are not sufficient.")
MAX_DOC_TOKENS=2048
def memory_guard():
    avail=next(int(x.split()[1]) for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:"))
    if avail<768*1024:raise RuntimeError("Low available memory; aborting safely")
def main():
    os.environ["HF_HUB_OFFLINE"]="1"
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    memory_guard()
    t=time.monotonic()
    tok=AutoTokenizer.from_pretrained(MODEL,padding_side="left",trust_remote_code=False,local_files_only=True)
    model,info=AutoModelForCausalLM.from_pretrained(MODEL,dtype=torch.float32,local_files_only=True,trust_remote_code=False,use_safetensors=True,output_loading_info=True)
    model.eval()
    print("Loaded",type(model).__name__, "loading info",json.dumps(info,default=str),file=sys.stderr,flush=True)
    # A randomly initialized text parameter would make these scores unreliable.
    if info.get("missing_keys") or info.get("mismatched_keys") or info.get("error_msgs"):
        raise RuntimeError("Unexpected model loading diagnostics; inspect before interpreting scores")
    def token_ids(words):
        return sorted({ids[0] for w in words for s in (w," "+w) if len(ids:=tok.encode(s,add_special_tokens=False))==1})
    yes,no=token_ids(["yes","Yes"]),token_ids(["no","No"])
    assert yes and no and not set(yes)&set(no)
    def prompt(q,d):
        doc=tok.decode(tok.encode(d,add_special_tokens=False)[:MAX_DOC_TOKENS])
        return tok.apply_chat_template([{"role":"system","content":SYSTEM},{"role":"user","content":f"<Instruct>: {INSTRUCTION}\n<Query>: {q}\n<Document>: {doc}"}],tokenize=False,add_generation_prompt=True,enable_thinking=False)
    def score(q,docs):
        memory_guard()
        enc=tok([prompt(q,d) for d in docs],padding=True,return_tensors="pt",add_special_tokens=False)
        with torch.inference_mode():
            logits=model(**enc,logits_to_keep=1).logits[:,-1,:].float()
            logp=torch.log_softmax(logits,dim=-1)
            result=torch.sigmoid(logp[:,yes].logsumexp(-1)-logp[:,no].logsumexp(-1)).tolist()
        return result
    result={}
    for split,fixtures in (("dev",DEV),("test",TEST)):
        rows=[]
        for i,(query,pairs) in enumerate(fixtures,1):
            docs,labels=map(list,zip(*pairs));scores=score(query,docs)
            assert len(scores)==len(docs) and all(0<=x<=1 for x in scores)
            rows.append({"query":query,"documents":docs,"labels":labels,"scores":scores})
            print(f"{split} {i}/{len(fixtures)}: {scores}",file=sys.stderr,flush=True)
        result[split]=rows
    report={"model_id":"srpone/zoowork-instinct-reranker-0.8b","revision":REV,"dtype":"float32","device":"cpu","threads":4,"instruction":INSTRUCTION,"yes_token_ids":yes,"no_token_ids":no,"forward_batches":len(DEV)+len(TEST),"scored_pairs":sum(len(p) for _,p in DEV+TEST),"loading_info":{"missing_keys":info.get("missing_keys"),"mismatched_keys":info.get("mismatched_keys"),"unexpected_keys":info.get("unexpected_keys")},"dev":result["dev"],"test":result["test"],"comparison":evaluate(result["dev"],result["test"]),"wall_s":round(time.monotonic()-t,2)}
    print(json.dumps(report,indent=2,default=lambda obj: sorted(obj) if isinstance(obj,set) else str(obj)))
if __name__=="__main__":main()
