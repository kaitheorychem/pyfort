# pythonからのfortran連携調査
pythonからfortran使う場合のための連携方法を調査

Fortran ライブラリが主体 (fpm でビルド・テスト・配布) で、Python はその利用者の一つ、という想定。
Fortran → **C 互換 API (`bind(C)`)** → Python (ctypes) の3層にする。

```
fortran/   Fortran 担当   core パッケージ (fpm)。普通の Fortran で書く
   ↓ fpm の path 依存
capi/      Python 担当    C API パッケージ (fpm)。core を bind(C) に 1対1 で変換するだけ
   ↓ uv run build_fortran.py  →  capi/.local/lib/libfortlib.so (macOS は .dylib)
python/    Python 担当    fortlib パッケージ。ctypes で読み、使いやすく整理する
```

## 準備

```bash
sudo apt install gfortran   # Ubuntu
uv tool install fpm         # fpm (0.12.0 で確認)
uv sync                     # numpy, pytest, fortlib をインストール
```

macOS (MacPorts) はコンパイラが `gfortran-mp-15` という名前で入るので、どちらかを実行する:

```bash
export FPM_FC=gfortran-mp-15             # fpm と build_fortran.py にコンパイラ名を教える
sudo port select --set gcc mp-gcc15      # または gfortran という名前を作る
```

> `fpm install` を `--prefix` なしで実行すると `~/.local` にインストールされるので注意。
> このリポジトリでは `fpm install` を直接使う必要はない。

---

## 1. Fortran だけでビルド・実行する (`fortran/`)

Fortran 担当が普段使うのはここだけ。C API や Python のことは知らなくてよい。

```bash
cd fortran
fpm build             # ライブラリとデモをビルド
fpm run chain_demo    # デモを実行 (app/chain_demo.f90)
fpm test              # テスト (test/test_chain.f90)
```

| ファイル | 内容 |
|---|---|
| `fortran/src/chain_mod.f90` | 本体 (派生型・`x(:)`・optional 引数など、普通の Fortran) |
| `fortran/app/chain_demo.f90` | 単体で動かすデモ |
| `fortran/test/test_chain.f90` | テスト |

Fortran 担当へのお願いは1つだけ: **`src/` の中では `error stop` / `stop` を使わず、エラーはエラーコード (`ierr` など) で返す**。
`stop` すると Python から呼んだときに Python ごと終了してしまう。

## 2. C API 層 (`capi/`)

Python 担当が書く。core の手続きを **1対1 で `bind(C)` に変換するだけ** で、整理や使いやすさは Python 層でやる。
`capi/fpm.toml` で `fortran/` を依存に指定しているので、ここでビルドすると core も一緒にビルドされる。

```bash
cd capi
fpm build                                 # core + C API をビルド (確認用)
fpm test test_capi                        # core 直接と C API 経由で結果が一致するか
fpm test bench_capi --profile release     # core 直接と C API 経由の速度比較
```

| ファイル | 内容 |
|---|---|
| `capi/src/capi_chain.f90` | `bind(C)` への変換 |
| `capi/include/fortlib.h` | C ヘッダ (他言語向けの仕様書を兼ねる)。`capi_chain.f90` と手で揃える |
| `capi/test/` | テストとベンチマーク |

### 変換の規約
- 派生型は **ハンドル** (`void*`) で渡す。`create`/`destroy` で寿命を管理 (`c_loc` / `c_f_pointer`)
- 配列は **長さ + 先頭アドレス**。`x(n)` で受けて core の `x(:)` にそのまま渡す (コピーなし)
- optional 引数は `optional` のまま `bind(C)` に書ける (Fortran 2018)。C からは NULL、Python からは `None` で省略になり、
  core の optional 引数にそのまま渡せる
- ハンドルの取り出しと配列長の確認は `deref` にまとめてあるので、関数を足すときは
  「C 型での引数宣言 + `stat = deref(h, c, n)` + core の呼び出し」を書けばよい
- 戻り値は int ステータス (0 正常 / 負 C API 層のエラー / 正 core のエラー)

### Python 用の共有ライブラリを作る

```bash
uv run build_fortran.py    # リポジトリ直下で実行
```

1. `capi/` で fpm を実行し、core と C API をまとめた静的ライブラリ `libfortlib.a` を作る
2. gfortran でそれを 1つの共有ライブラリ `capi/.local/lib/libfortlib.so` (macOS は `.dylib`) に変換する
3. 中身が変わったときだけ差し替える

fpm の `type = "shared"` を使わないのは、fpm がパッケージごとに別々の `.so` を作る
(`libfortlib.so` が `libfortlib_core.so` を探しに行き、見つからずに読み込めない) ため。

## 3. Python から使う (`python/fortlib/`)

```bash
uv run build_fortran.py          # 共有ライブラリを作る (Fortran を変更したら毎回)
uv run examples/use_chain.py     # 使用例
uv run pytest                    # テスト (先頭で build_fortran.py を自動で実行する)
```

```python
import numpy as np
from fortlib import Chain

with Chain(100, k=2.0, dt=1e-3) as chain:
    chain.positions = np.sin(np.linspace(0, np.pi, 100))
    chain.run(10_000)
    print(chain.energy)
```

| ファイル | 内容 |
|---|---|
| `python/fortlib/_capi.py` | `fortlib.h` と 1対1 の ctypes 宣言 |
| `python/fortlib/chain.py` | Python らしいクラス (numpy, 例外, with 文) |
| `tests/test_chain.py` | pytest |
| `examples/use_chain.py` | 使用例 |
| `examples/bench_call_overhead.py` | Python からの呼び出しコストの計測 |
| `examples/c/use_chain.c` | C から直接呼ぶ例 (他言語から使う場合の代表) |

**Fortran を変更して再ビルドしたら、Python (Jupyter のカーネルなど) を再起動する**。
読み込み済みのプロセスは古いライブラリを使い続ける。

---

## パフォーマンス (実測)
- **C API 層を挟むコストはない**: core を直接呼んだ場合との差は計測のばらつき (±6%) の範囲で、
  どちらが速いかも毎回入れ替わる。1要素×1ステップを100万回呼ぶ最悪ケースでも同じ (`bench_capi`)
- **Python → Fortran の呼び出しは 1回 0.4〜1 µs** (`bench_call_overhead.py`)。
  Python のループで細かく呼ぶと効くので、`run(nsteps)` のように Fortran 側でまとめてループする関数にする
- コピーが起きるのは、core が `allocatable` 引数を要求する場合と、2次元配列を C順で渡す場合 (`order='F'` で持つ)

## ハマりどころ
- fpm がコンパイラを見つけられないと `<ERROR> *run*:Invalid command line` という分かりにくいエラーになる。
  `FPM_FC` でコンパイラ名を指定する
- `fpm install` は変更がなくても毎回ファイルを上書きする。読み込み済みの `.so` を上書きされた
  プロセスはセグフォする。`build_fortran.py` は変わったときだけ別ファイルに差し替えることで回避している
- fpm のデフォルトは debug ビルド。性能を見るときは `--profile release`
- 発散チェックで `any(abs(x) > big)` と書くと NaN を見逃す (NaN との比較は常に偽)。
  `.not. all(abs(x) <= big)` と書く

## 比較用: 不採用の方式 (`comparison/`)

調査の過程で試した方式。本命の構成とは独立していて、消しても影響はない。

```bash
uv run comparison/run_all.py
```

| 例 | 方法 | 不採用の理由 |
|---|---|---|
| ex1〜4 | `subprocess` で実行ファイルを起動 (標準出力 / 引数 / 標準入力 / ファイル) | 起動コストが大きく細かい呼び出しに向かない。既存の大きなプログラムを丸ごと回すなら有力 |
| ex5 | `bind(C)` を Fortran 本体に直接書いて ctypes で呼ぶ | Fortran 担当に `bind(C)` を書いてもらう必要がある (本命は C API 層を分離) |

ほかに検討したもの:
- **f2py** (numpy 同梱): Fortran を改造せずに Python から呼べるが、ビルドを f2py (meson) が持つので fpm と二重管理になる。Python 専用
- **gfort2py**: `bind(C)` なしで呼べるが、Python 専用・gfortran 専用で、`.mod` の形式は gfortran のバージョンで変わりうる
