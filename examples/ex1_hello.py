"""例1: 一番シンプル。Fortran の実行ファイルを起動して標準出力を受け取る"""

import subprocess

from _common import build, exe

build()
result = subprocess.run([exe("hello")], capture_output=True, text=True, check=True)
print("Fortran の出力:", result.stdout.strip())
