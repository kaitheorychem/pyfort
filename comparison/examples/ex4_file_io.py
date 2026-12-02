"""例4: 入力ファイル(namelist)を Python で作り、Fortran に計算させ、出力ファイルを読む。
シミュレーションコードを Python からパラメータを振って回す典型パターン。"""

import subprocess
import tempfile
from pathlib import Path

import numpy as np

from _common import build, exe

build()

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    alpha = 1.0
    for nsteps in [100, 500, 2000]:
        inp, out = tmp / f"in_{nsteps}.nml", tmp / f"out_{nsteps}.dat"
        inp.write_text(
            f"&params\n  nx = 51, nsteps = {nsteps}, alpha = {alpha}, length = 1.0\n/\n"
        )
        subprocess.run([exe("heat1d"), inp, out], check=True)

        header = out.read_text().splitlines()[0]
        t = float(header.split("=")[1])
        x, T = np.loadtxt(out, unpack=True)
        # 厳密解: T = exp(-alpha*pi^2*t) sin(pi x)
        exact = np.exp(-alpha * np.pi**2 * t) * np.sin(np.pi * x)
        print(
            f"nsteps={nsteps:5d}: t={t:.4f}, T(0.5)={T[len(T) // 2]:.6f}, "
            f"厳密解={exact[len(T) // 2]:.6f}, 最大誤差={np.abs(T - exact).max():.2e}"
        )
