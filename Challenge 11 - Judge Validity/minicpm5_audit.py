"""Compare a recent MiniCPM5 15B-A2.5B Q3_K_S with the frozen 10-pair judge audit.
No external inference, no paid compute. This measures quantized local settings,
not a frontier-scale benchmark, architectural causation or whole-model ranking.
"""
import json
import secrets
import socket
import subprocess
import time
import os
from pathlib import Path
import httpx
from ai_labs_runtime import LocalGGUFModel

ROOT = Path(os.environ.get("AI_LABS_MODEL_ROOT", str(Path.home() / "AI Project" / "Model Runtime")))
WEIGHTS = ROOT / 'models' / 'MiniCPM5-15B-A2.5B-Q3_K_S.gguf'
BINARY = ROOT / 'runtime' / 'llama-b13852' / 'llama-server'
REPORT = Path(os.environ.get('AI_LABS_MINICPM_REPORT', str(Path(__file__).with_name('new-minicpm5-results.json'))))
LOG = Path(__file__).with_name('minicpm5-runtime.log')

class MiniCPMJudge(LocalGGUFModel):
    def _start(self):
        if self._process is not None:
            return
        if not WEIGHTS.is_file():
            raise FileNotFoundError('Verified model weights not ready')
        with socket.socket() as s:
            s.bind(('127.0.0.1', 0))
            port = s.getsockname()[1]
        token = secrets.token_hex(24)
        with LOG.open('w') as log:
            self._process = subprocess.Popen([
                'nice', '-n', '10', str(BINARY), '-m', str(WEIGHTS), '--alias', 'minicpm5',
                '--host', '127.0.0.1', '--port', str(port), '--api-key', token,
                '--ctx-size', '4096', '--threads', '6', '--threads-batch', '6',
                '--parallel', '1', '--n-gpu-layers', '0', '--reasoning', 'off',
                '--min-p', '0', '--no-warmup', '--jinja',
            ], stdout=log, stderr=subprocess.STDOUT)
        self._client = httpx.Client(base_url=f'http://127.0.0.1:{port}', trust_env=False,
                                   headers={'Authorization': f'Bearer {token}'}, timeout=180)
        deadline = time.monotonic() + 180
        while time.monotonic() < deadline:
            if self._process.poll() is not None:
                raise RuntimeError('Local server exited; inspect runtime log')
            try:
                if self._client.get('/health', timeout=2).status_code == 200:
                    return
            except httpx.HTTPError:
                pass
            time.sleep(1)
        raise RuntimeError('Local server startup timed out')

    def _chat(self, system, prompt, *, response_format=None, max_tokens=128):
        # Memory guard: stop on severe system-wide pressure, rather than force a run.
        avail = next(int(line.split()[1]) for line in Path('/proc/meminfo').read_text().splitlines()
                     if line.startswith('MemAvailable:'))
        if avail < 512 * 1024:
            raise RuntimeError('Low available memory; stopping local evaluation')
        self._start()
        payload = {'model':'minicpm5', 'messages':[{'role':'system','content':system},
                   {'role':'user','content':prompt}], 'temperature':0, 'max_tokens':max_tokens,
                   'stream':False, 'chat_template_kwargs':{'enable_thinking':False}}
        if response_format:
            payload['response_format'] = response_format
        response = self._client.post('/v1/chat/completions', json=payload)
        response.raise_for_status()
        return response.json()['choices'][0]['message']['content'].strip()

if __name__ == '__main__':
    from lab import audit
    if REPORT.exists():
        raise SystemExit('Existing report preserved; choose a new output for another run')
    model = MiniCPMJudge()
    raw_runs = []
    started = time.monotonic()
    try:
        for _ in range(3):
            result = audit(model.choose)
            raw_runs.append(result)
            print(f'Completed {len(raw_runs) * 20}/60 judgments', flush=True)
        stable = sum(len({(r['cases'][i]['first_order_choice'],r['cases'][i]['reverse_order_choice']) for r in raw_runs}) == 1 for i in range(10))
        consistent = sum(all(r['cases'][i]['same_physical_winner'] for r in raw_runs) for i in range(10))
        report = {'model':'MiniCPM5-15B-A2.5B','quantization':'bartowski Q3_K_S','revision':'8af4eab0f09d09d81cfcaaa5b6e6b85be3ee128a','pairs':10,'calls':60,'same_order_stable_pairs':stable,'always_swap_consistent_pairs':consistent,'correct_judgments':sum(r['correct_first']+r['correct_reverse'] for r in raw_runs),'wall_seconds':round(time.monotonic()-started,2),'temperature':0,'reasoning':False,'raw_runs':raw_runs}
        with REPORT.open('x') as output:
            json.dump(report, output, indent=2)
        print(json.dumps({k:v for k,v in report.items() if k!='raw_runs'}, indent=2), flush=True)
    finally:
        model.close()
