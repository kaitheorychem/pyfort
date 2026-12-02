"""例5: プロセスを起動せず、fpm でビルドした共有ライブラリ(.so)を ctypes で直接呼ぶ。
numpy 配列のメモリをコピーなしで Fortran に渡せる。"""

import ctypes

import numpy as np
from numpy.ctypeslib import ndpointer

from _common import build, shared_lib

build()
lib = ctypes.CDLL(str(shared_lib("comparison")))

# --- 関数の型を宣言 (間違えると落ちるので重要) ---
f64 = ctypes.c_double
i32 = ctypes.c_int
vec = ndpointer(np.float64, flags="C_CONTIGUOUS")
mat_f = ndpointer(np.float64, ndim=2, flags="F_CONTIGUOUS")

lib.add.argtypes, lib.add.restype = [f64, f64], f64
lib.dot.argtypes, lib.dot.restype = [i32, vec, vec], f64
lib.scale_inplace.argtypes, lib.scale_inplace.restype = [i32, vec, f64], None
lib.matmul_c.argtypes = [i32, i32, i32, mat_f, mat_f, mat_f]
lib.matmul_c.restype = None

# スカラー
print("add(1.5, 2.25) =", lib.add(1.5, 2.25))

# 1次元配列
x = np.arange(1.0, 6.0)
y = np.ones(5) * 2
print("dot(x, y) =", lib.dot(x.size, x, y), " numpy:", x @ y)

# in-place 書き換え
lib.scale_inplace(x.size, x, 10.0)
print("scale_inplace(x, 10) ->", x)

# 2次元配列 (Fortran は列優先なので order='F')
rng = np.random.default_rng(1)
A = np.asfortranarray(rng.random((3, 4)))
B = np.asfortranarray(rng.random((4, 2)))
C = np.empty((3, 2), order="F")
lib.matmul_c(3, 4, 2, A, B, C)
print("matmul 一致:", np.allclose(C, A @ B))
