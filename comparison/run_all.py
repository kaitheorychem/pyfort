"""比較用の例 comparison/examples/ex*.py を順番に全部実行する (例ごとに別プロセス)

    uv run comparison/run_all.py
"""

import subprocess
import sys
from pathlib import Path

ex_dir = Path(__file__).parent / "examples"
failed = []
for path in sorted(ex_dir.glob("ex*.py")):
    print(f"\n===== {path.name} =====", flush=True)
    if subprocess.run([sys.executable, path.name], cwd=ex_dir).returncode != 0:
        failed.append(path.name)
if failed:
    sys.exit(f"\nFAILED: {failed}")
