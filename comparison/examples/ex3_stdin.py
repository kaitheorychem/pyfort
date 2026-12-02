"""例3: 標準入力でまとまったデータを流し込み、統計量を受け取る"""

import subprocess

import numpy as np

from _common import build, exe

build()

rng = np.random.default_rng(0)
data = rng.normal(loc=10.0, scale=2.0, size=100_000)

r = subprocess.run(
    [exe("stats_stdin")],
    input="\n".join(f"{x:.17g}" for x in data),
    capture_output=True,
    text=True,
    check=True,
)
n, mean, sd = r.stdout.split()
print(f"Fortran: n={n}, mean={float(mean):.6f}, sd={float(sd):.6f}")
print(f"numpy  : n={data.size}, mean={data.mean():.6f}, sd={data.std():.6f}")
