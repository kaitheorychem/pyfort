import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build_fortran import build  # noqa: E402

build()  # import fortlib より前に .so を最新にしておく
