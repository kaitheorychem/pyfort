"""例6: 本命構成。Fortran(core) → C API層(bind(C)) → Python パッケージ fortlib

Fortran 担当: fortran/src/core/      (自由に書く)
Python 担当 : fortran/src/capi/      (C互換への機械的な変換)
              fortran/include/       (C ヘッダ。他言語向け)
              python/fortlib/        (使いやすく整理)
"""

import numpy as np

from _common import build

build()  # import より前に .so を用意

from fortlib import Chain, FortlibError  # noqa: E402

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
