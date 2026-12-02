"""Fortran の chain_mod を Python らしく包んだクラス"""

import ctypes

import numpy as np

from . import _capi

_RUN_ERRORS = {1: "nsteps は 0 以上にしてください", 2: "計算が発散しました (dt が大きすぎる可能性)"}


class Chain:
    """両端を壁に固定したバネ鎖。

    >>> with Chain(100, k=2.0) as c:
    ...     c.positions = np.sin(np.linspace(0, np.pi, 100))
    ...     c.run(1000)
    ...     print(c.energy)
    """

    def __init__(self, n: int, k: float | None = None, dt: float | None = None):
        # None はそのまま NULL として渡り、Fortran 側で「省略」になる
        h = _capi.chain_create(n, _capi.optional(k), _capi.optional(dt))
        if not h:
            raise ValueError(f"n は 2 以上にしてください (n={n})")
        self._h = h
        self.n = n

    # --- 寿命管理: with 文 / del / GC のどれでも Fortran 側のメモリを解放 ---
    def close(self) -> None:
        if getattr(self, "_h", None):
            _capi.chain_destroy(self._h)
            self._h = None

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def __del__(self):
        self.close()

    @property
    def _handle(self):
        if not self._h:
            raise _capi.FortlibError("close 済みの Chain です")
        return self._h

    # --- 状態の読み書き (numpy 配列) ---
    def _state(self) -> tuple[np.ndarray, np.ndarray]:
        x, v = np.empty(self.n), np.empty(self.n)
        _capi.check(_capi.chain_get_state(self._handle, self.n, x, v))
        return x, v

    @property
    def positions(self) -> np.ndarray:
        return self._state()[0]

    @positions.setter
    def positions(self, x) -> None:
        x = np.ascontiguousarray(x, dtype=np.float64)  # 既に float64 連続ならコピーしない
        if x.shape != (self.n,):
            raise ValueError(f"shape が違います: {x.shape} != ({self.n},)")
        _capi.check(_capi.chain_set_positions(self._handle, self.n, x))

    @property
    def velocities(self) -> np.ndarray:
        return self._state()[1]

    @property
    def energy(self) -> float:
        e = ctypes.c_double()
        _capi.check(_capi.chain_energy(self._handle, ctypes.byref(e)))
        return e.value

    # --- 計算 ---
    def run(self, nsteps: int) -> "Chain":
        _capi.check(_capi.chain_run(self._handle, nsteps), _RUN_ERRORS)
        return self

    def __repr__(self) -> str:
        return f"Chain(n={self.n}, energy={self.energy:.6g})" if self._h else "Chain(closed)"
