"""fortlib の Python インターフェイス (C API を ctypes で包み、使いやすく整理する層)"""

from ._capi import FortlibError
from .chain import Chain

__all__ = ["Chain", "FortlibError"]
