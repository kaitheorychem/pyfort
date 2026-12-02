"""examples/ex*.py を順番に全部実行する"""

import runpy
import sys
from pathlib import Path

ex_dir = Path(__file__).parent / "examples"
sys.path.insert(0, str(ex_dir))
for path in sorted(ex_dir.glob("ex*.py")):
    print(f"\n===== {path.name} =====")
    runpy.run_path(str(path), run_name="__main__")
