"""例2: コマンドライン引数で値を渡し、結果を標準出力から読む。エラー処理も確認"""

import subprocess

from _common import build, exe

build()

nums = [1.5, 2.25, 3, -0.75]
r = subprocess.run(
    [exe("sum_args"), *map(str, nums)], capture_output=True, text=True, check=True
)
total = float(r.stdout)
print(f"sum({nums}) = {total}  (Python で計算: {sum(nums)})")

# 数値でない引数を渡すと Fortran 側が error stop 2 → 終了コード 2
r = subprocess.run([exe("sum_args"), "1", "abc"], capture_output=True, text=True)
print(f"不正な入力: returncode={r.returncode}, stderr 1行目={r.stderr.splitlines()[0]!r}")
