"""例7: Python からの呼び出し粒度とパフォーマンス

同じ合計 N ステップを
  (a) Python から run(1) を N 回呼ぶ
  (b) run(N) を 1 回呼ぶ
で比べる。差 = Python→ctypes→Fortran の 1 回あたりの呼び出しコスト。
"""

import time

import numpy as np

from _common import build

build()

from fortlib import Chain  # noqa: E402
from fortlib import _capi  # noqa: E402


def bench(f):
    t0 = time.perf_counter()
    f()
    return time.perf_counter() - t0


N = 200_000
for n in [10, 1000]:
    c = Chain(n)
    c.positions = np.sin(np.linspace(0, np.pi, n))
    h = c._h

    t_batch = bench(lambda: c.run(N))
    t_wrap = bench(lambda: [c.run(1) for _ in range(N)])
    t_raw = bench(lambda: [_capi.chain_run(h, 1) for _ in range(N)])
    print(f"n={n:5d}: run({N}) 1回 = {t_batch:.3f}s | "
          f"生ctypesで run(1)x{N} = {t_raw:.3f}s | Chain.run(1)x{N} = {t_wrap:.3f}s | "
          f"1回あたりの上乗せ: 生ctypes {(t_raw - t_batch) / N * 1e6:.2f}us, "
          f"ラッパー込み {(t_wrap - t_batch) / N * 1e6:.2f}us")
