"""Run each lab in a separate subprocess to avoid similarly named modules."""
import os
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
env = dict(os.environ, PYTHONPATH=str(root), PYTHONDONTWRITEBYTECODE="1")
for lab in sorted(root.glob("Challenge *")):
    print(f"\n=== {lab.name} ===", flush=True)
    cmd = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"]
    subprocess.run(cmd, cwd=lab, env=env, check=True)
print("All lab test suites passed.")
