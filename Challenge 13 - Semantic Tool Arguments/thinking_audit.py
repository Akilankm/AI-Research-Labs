"""Compare direct argument generation with native thinking enabled.
Same synthetic fixtures, checkpoint and conversion prompt as Challenge 13.
Save only final outputs, token counts and whether reasoning was emitted.
"""
import json, secrets, socket, subprocess, sys, time
import os
from pathlib import Path
import httpx
from lab import FIXTURES, RULES, DIRECT_SCHEMA, direct
from ai_labs_runtime import LocalGGUFModel
ROOT=Path(os.environ.get("AI_LABS_MODEL_ROOT", str(Path.home() / "AI Project" / "Model Runtime")))
BINARY=ROOT/'runtime'/'llama-b13852'/'llama-server'
WEIGHTS=ROOT/'models'/'MiniCPM5-15B-A2.5B-Q3_K_S.gguf'

class ThinkingJudge(LocalGGUFModel):
    def _start(self):
        if self._process is not None:return
        with socket.socket() as s:
            s.bind(('127.0.0.1',0)); port=s.getsockname()[1]
        token=secrets.token_hex(24)
        with Path(__file__).with_name('thinking-runtime.log').open('w') as log:
            self._process=subprocess.Popen(['nice','-n','10',str(BINARY),'-m',str(WEIGHTS),'--alias','minicpm5','--host','127.0.0.1','--port',str(port),'--api-key',token,'--ctx-size','4096','--threads','6','--threads-batch','6','--parallel','1','--n-gpu-layers','0','--reasoning','on','--reasoning-format','deepseek','--reasoning-budget','384','--min-p','0','--no-warmup','--jinja'],stdout=log,stderr=subprocess.STDOUT)
        self._client=httpx.Client(base_url=f'http://127.0.0.1:{port}',trust_env=False,headers={'Authorization':f'Bearer {token}'},timeout=180)
        deadline=time.monotonic()+180
        while time.monotonic()<deadline:
            if self._process.poll() is not None: raise RuntimeError('model failed to start')
            try:
                if self._client.get('/health',timeout=2).status_code==200:return
            except httpx.HTTPError:pass
            time.sleep(1)
        raise RuntimeError('server did not become ready')
    def score(self, request):
        avail=next(int(line.split()[1]) for line in Path('/proc/meminfo').read_text().splitlines() if line.startswith('MemAvailable:'))
        if avail < 512*1024: raise RuntimeError('Low memory; stopped for safety')
        self._start()
        system='Convert the requested NEW storage quota into an integer number of bytes. '+RULES+' Return only JSON.'
        payload={'model':'minicpm5','messages':[{'role':'system','content':system},{'role':'user','content':request}],'temperature':0,'max_tokens':512,'stream':False,'chat_template_kwargs':{'enable_thinking':True},'response_format':{'type':'json_schema','schema':DIRECT_SCHEMA}}
        t=time.monotonic(); r=self._client.post('/v1/chat/completions',json=payload);r.raise_for_status();data=r.json();c=data['choices'][0];msg=c['message'];content=msg.get('content') or ''; reason=msg.get('reasoning_content') or msg.get('reasoning') or ''
        # Retain counts, not reasoning text.
        out={'content':content,'reasoning_emitted':bool(reason),'reasoning_chars':len(reason),'finish_reason':c.get('finish_reason'),'usage':data.get('usage',{}),'wall_s':round(time.monotonic()-t,3)}
        try:
            if '<think>' in content: raise ValueError('unparsed thinking output')
            out['bytes']=direct(json.loads(content));out['accepted']=True
        except (ValueError,TypeError):out['bytes']=None;out['accepted']=False
        return out

if __name__=='__main__':
    model=ThinkingJudge();rows=[];t=time.monotonic()
    try:
        for idx,(request,expected) in enumerate(FIXTURES):
            row=model.score(request);row.update(case=idx+1,expected_bytes=expected,correct=row['accepted'] and row['bytes']==expected);rows.append(row)
            print(f'Completed {idx+1}/{len(FIXTURES)}; reasoning={row["reasoning_emitted"]}; correct={row["correct"]}',file=sys.stderr,flush=True)
        print(json.dumps({'calls':len(rows),'accepted':sum(r['accepted'] for r in rows),'correct':sum(r['correct'] for r in rows),'reasoning_emitted':sum(r['reasoning_emitted'] for r in rows),'wrong_accepted':sum(r['accepted'] and not r['correct'] for r in rows),'completion_tokens':sum(r['usage'].get('completion_tokens',0) for r in rows),'server_wall_s':round(time.monotonic()-t,2),'rows':rows},indent=2))
    finally:model.close()
