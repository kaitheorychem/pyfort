"""Python から使う共有ライブラリ capi/.local/lib/libfortlib.{so,dylib} を作る。

    uv run build_fortran.py

やっていること:
  1. capi/ で `fpm install` (release)
     → core (fortran/) と C API (capi/src/) をまとめた静的ライブラリ libfortlib.a ができる
  2. gfortran で libfortlib.a を 1つの共有ライブラリに変換
  3. 中身が変わったときだけ capi/.local/lib/ のファイルを差し替える

コンパイラは環境変数 FPM_FC (なければ gfortran)。例: FPM_FC=gfortran-mp-15

(3 の理由) 上書きすると、そのライブラリを読み込み済みの Python プロセス
(Jupyter など) がセグフォする。os.replace で別ファイルに差し替えれば、
読み込み済みのプロセスは古いものを使い続けられる (反映には再起動が必要)。
"""

import filecmp
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CAPI_DIR = ROOT / "capi"
STAGING = CAPI_DIR / "build" / "install-staging"
LIB_DIR = CAPI_DIR / ".local" / "lib"

if sys.platform == "darwin":
    LIB_NAME = "libfortlib.dylib"
    # -all_load: .a の中身を全部取り込む (使われていない関数も捨てない)
    LINK = ["-dynamiclib", "-Wl,-all_load", "-Wl,-install_name,@rpath/" + LIB_NAME]
else:
    LIB_NAME = "libfortlib.so"
    LINK = ["-shared", "-Wl,--whole-archive", "{archive}", "-Wl,--no-whole-archive"]

LIB_PATH = LIB_DIR / LIB_NAME


def _run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        sys.exit(f"失敗: {' '.join(map(str, cmd))}\n{r.stdout}{r.stderr}")


def build(profile: str = "release") -> bool:
    """ビルドして、ライブラリを更新したら True を返す"""
    fc = os.environ.get("FPM_FC", "gfortran")
    if shutil.which(fc) is None:
        sys.exit(f"コンパイラ {fc!r} が見つかりません。FPM_FC で指定してください (例: FPM_FC=gfortran-mp-15)")

    # 1. fpm で core + C API を静的ライブラリにする
    _run(["fpm", "install", "--profile", profile, "--prefix", str(STAGING)], cwd=CAPI_DIR)
    archive = STAGING / "lib" / "libfortlib.a"

    # 2. 共有ライブラリに変換
    new = STAGING / LIB_NAME
    link = [a.format(archive=archive) for a in LINK]
    if sys.platform == "darwin":
        link.append(str(archive))
    _run([fc, *link, "-o", str(new)])

    # 3. 変わったときだけ差し替え
    if LIB_PATH.exists() and filecmp.cmp(new, LIB_PATH, shallow=False):
        return False
    LIB_DIR.mkdir(parents=True, exist_ok=True)
    tmp = LIB_PATH.with_name(LIB_NAME + ".tmp")
    shutil.copy2(new, tmp)
    os.replace(tmp, LIB_PATH)
    return True


if __name__ == "__main__":
    updated = build()
    print(f"{'updated' if updated else 'up to date'}: {LIB_PATH.relative_to(ROOT)}")
