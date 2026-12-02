"""Python から fortlib を使う例

事前に `uv run build_fortran.py` で共有ライブラリを作っておく。
    uv run examples/use_chain.py
"""

import numpy as np

from fortlib import Chain, FortlibError

n = 100
with Chain(n, k=2.0, dt=1e-3) as chain:
    chain.positions = np.sin(np.linspace(0, np.pi, n))
    print("初期:", chain)
    chain.run(10_000)
    print("10000ステップ後:", chain, " (エネルギー保存)")
    print("中央付近の位置:", chain.positions[n // 2 - 2 : n // 2 + 2].round(4))

try:
    Chain(10).run(-5)
except FortlibError as e:
    print("Fortran 側のエラーは Python の例外になる:", e)
