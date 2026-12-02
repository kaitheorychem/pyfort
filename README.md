# pythonからのfortran連携調査
pythonからfortran使う場合のための連携方法を調査

- Python: [uv](https://docs.astral.sh/uv/) で管理 (`pyproject.toml`)
- Fortran: [fpm](https://fpm.fortran-lang.org/) で管理 (`fortran/fpm.toml`)

## 準備・実行

```bash
sudo apt install gfortran   # Fortran コンパイラ (Ubuntu)
                            # macOS (MacPorts): sudo port install gcc15 のあと、どちらか
                            #   sudo port select --set gcc mp-gcc15   (gfortran という名前を作る)
                            #   export FPM_FC=gfortran-mp-15          (fpm にコンパイラ名を教える)
uv tool install fpm         # fpm (PyPI 配布版, 0.12.0 で確認)
uv sync                     # numpy, pytest, fortlib (python/ 以下) をインストール

uv run build_fortran.py     # Fortran をビルドして fortran/.local/{bin,lib,include} に配置
uv run run_all.py           # 例を全部実行
uv run pytest               # Python 層のテスト
cd fortran && fpm test test_capi                        # C API 層のテスト
cd fortran && fpm test bench_capi --profile release     # core 直接 vs C API 経由の速度比較
```

## 採用する構成 (例6)

Fortran ライブラリが主体で fpm でビルド・テスト・配布し、Python はその利用者の一つ、という想定。

```
fortran/src/core/       Fortran 担当: 自由に書く (派生型, x(:), optional など何でも可)
        ↓
fortran/src/capi/       Python 担当: bind(C) への機械的な 1対1 変換 (整理はしない)
fortran/include/        Python 担当: C ヘッダ (他言語向けの仕様書を兼ねる)
        ↓ fpm で libfortlib.so (macOS は .dylib) にまとめてビルド
python/fortlib/         Python 担当: ctypes で読み、使いやすく整理 (クラス, numpy, 例外)
  _capi.py              .h と 1対1 の生の宣言
  chain.py              Python らしいクラス
```

### C API 層の規約
- 派生型は **ハンドル** (`void*`) で渡す。`create`/`destroy` で寿命管理 (`c_loc` / `c_f_pointer`)
- 配列は **長さ + 先頭アドレス**。明示形状 `x(n)` で受けて core の `x(:)` にそのまま渡す (コピーなし)
- optional 引数は「負なら省略」などの規約で変換
- 戻り値は int ステータス (0 正常 / 負 API層 / 正 core のエラー)。Python 側で例外に変換
- **ライブラリ内で `error stop` / `stop` を使わない** (Python プロセスごと落ちる)。core 側にもお願いが必要

### パフォーマンス (実測)
- **C API 層の中継コストはゼロ同然**: core 直接呼び出しとの差は計測ノイズ (±4%) 以内。
  1要素×1ステップを100万回呼ぶ最悪ケースでも差なし (`bench_capi`)
- **Python → ctypes の呼び出しは 1回 ~0.5–1 µs** (ex7)。Python のループで細かく呼ぶと効くので、
  `run(nsteps)` のように Fortran 側でまとめて回す粒度の API にする
- コピーが発生するのは: core が `allocatable` 引数を要求する場合 / 2次元配列を C順で渡す場合 (`order='F'` で持つ)

### 他言語から
`examples/c/use_chain.c` が C から直接呼ぶ例 (コンパイル方法はファイル先頭)。

## ハマりどころ
- **`fpm install` は変更がなくても毎回ファイルを上書きする**。`.so` を読み込み済みのプロセス
  (Jupyter など) がその後に新しいシンボルを引くとセグフォする。`build_fortran.py` は staging に
  install して変更分だけ `os.replace` で差し替えることで回避している。
  ただし読み込み済みのプロセスに新しい `.so` を反映するには再起動が必要。
- fpm がコンパイラを見つけられないと `<ERROR> *run*:Invalid command line` という分かりにくいエラーになる。
  MacPorts / Homebrew は `gfortran-mp-15` / `gfortran-15` のようなバージョン付きの名前で入るので、
  `FPM_FC` で名前を指定するか、`gfortran` という名前を用意する。
- fpm のデフォルトは debug ビルド。性能を見るときは `--profile release`。
- 発散チェックで `any(abs(x) > big)` と書くと NaN を見逃す (NaN との比較は常に偽)。
  `.not. all(abs(x) <= big)` と書く。

## 例一覧

| 例 | Python 側 | Fortran 側 | 方法 |
|---|---|---|---|
| 1 | `examples/ex1_hello.py` | `fortran/app/hello.f90` | `subprocess` で起動し標準出力を受け取る |
| 2 | `examples/ex2_args.py` | `fortran/app/sum_args.f90` | コマンドライン引数で値を渡す / 終了コードでエラー検知 |
| 3 | `examples/ex3_stdin.py` | `fortran/app/stats_stdin.f90` | 標準入力で大量データを流し込む |
| 4 | `examples/ex4_file_io.py` | `fortran/app/heat1d.f90` | namelist 入力ファイル → 計算 → 出力ファイルを numpy で読む |
| 5 | `examples/ex5_ctypes.py` | `fortran/src/fortlib.f90` | `bind(C)` で書いた関数を `ctypes` で直接呼ぶ最小例 |
| 6 | `examples/ex6_capi_package.py` | `fortran/src/{core,capi}/` | **採用構成**: core → C API 層 → Python パッケージ |
| 7 | `examples/ex7_bench_call_overhead.py` | 同上 | Python からの呼び出し粒度と速度 |

### 検討したが採用しなかったもの
- **f2py** (numpy 同梱): Fortran 側の改造なしで Python から呼べて手軽だが、ビルドを f2py (meson) が持つので
  fpm と二重管理になる。Python 専用で、core のわかりにくいインターフェイスがそのまま見える。
- **gfort2py**: `bind(C)` なしで fpm の `.so` + `.mod` を読めるが、Python 専用・gfortran 専用で、
  `.mod` 形式は gfortran のバージョンで変わりうる。
- **subprocess (例1〜4)**: 既存の大きなプログラムを丸ごと回すなら有力。細かい呼び出しには不向き。
