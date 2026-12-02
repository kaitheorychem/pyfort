"""C API (capi/include/fortlib.h) の生の宣言。ここは .h と 1対1 で機械的に対応させる。"""

import ctypes
import os
import sys
from pathlib import Path

import numpy as np
from numpy.ctypeslib import ndpointer

# 共有ライブラリの拡張子は OS で違う (Linux: .so, macOS: .dylib, Windows: .dll)
_LIBNAME = {"darwin": "libfortlib.dylib", "win32": "libfortlib.dll"}.get(sys.platform, "libfortlib.so")
_DEFAULT = Path(__file__).resolve().parents[2] / "capi" / ".local" / "lib" / _LIBNAME
LIB_PATH = Path(os.environ.get("FORTLIB_PATH", _DEFAULT))

if not LIB_PATH.exists():
    raise ImportError(
        f"{LIB_PATH} がありません。先に `uv run build_fortran.py` を実行してください"
    )
lib = ctypes.CDLL(str(LIB_PATH))

c_int, c_double, c_void_p = ctypes.c_int, ctypes.c_double, ctypes.c_void_p
dvec = ndpointer(np.float64, ndim=1, flags="C_CONTIGUOUS")  # 型・連続性が違えば ctypes がエラーにする (黙ってコピーしない)


def _decl(name, argtypes, restype):
    f = getattr(lib, name)
    f.argtypes, f.restype = argtypes, restype
    return f


c_double_p = ctypes.POINTER(c_double)  # optional 引数: None を渡すと NULL (=省略)
chain_create = _decl("fortlib_chain_create", [c_int, c_double_p, c_double_p], c_void_p)
chain_destroy = _decl("fortlib_chain_destroy", [c_void_p], None)
chain_size = _decl("fortlib_chain_size", [c_void_p], c_int)
chain_set_positions = _decl("fortlib_chain_set_positions", [c_void_p, c_int, dvec], c_int)
chain_get_state = _decl("fortlib_chain_get_state", [c_void_p, c_int, dvec, dvec], c_int)
chain_run = _decl("fortlib_chain_run", [c_void_p, c_int], c_int)
chain_energy = _decl("fortlib_chain_energy", [c_void_p, ctypes.POINTER(c_double)], c_int)


def optional(x: float | None):
    """optional 引数用: None ならそのまま (NULL)、値があればポインタにして渡す"""
    return None if x is None else ctypes.byref(c_double(x))


class FortlibError(RuntimeError):
    pass


_API_ERRORS = {-1: "ハンドルが NULL です", -2: "配列の長さが合いません"}


def check(stat: int, core_errors: dict[int, str] | None = None) -> None:
    """ステータスコードを例外に変換する"""
    if stat == 0:
        return
    msg = _API_ERRORS.get(stat) or (core_errors or {}).get(stat) or "不明なエラー"
    raise FortlibError(f"{msg} (status={stat})")
