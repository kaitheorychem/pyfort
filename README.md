# pythonからのfortran連携調査
pythonからfortran使う場合のための連携方法を調査

- Python: [uv](https://docs.astral.sh/uv/) で管理 (`pyproject.toml`)
- Fortran: [fpm](https://fpm.fortran-lang.org/) で管理 (`fortran/fpm.toml`)

## 準備

```bash
sudo apt install gfortran   # Fortran コンパイラ
uv tool install fpm         # fpm (PyPI 配布版)
uv sync                     # numpy など
```

## 実行

```bash
uv run run_all.py              # 全部
uv run examples/ex1_hello.py   # 個別
```

各スクリプトは最初に `fpm install --prefix fortran/.local` を呼び、
`fortran/.local/bin/` に実行ファイル、`fortran/.local/lib/libfortlib.so` に共有ライブラリを置きます
(fpm の `build/` 以下はハッシュ付きのディレクトリ名なので、固定パスにするため)。

## 例

| 例 | Python 側 | Fortran 側 | 方法 |
|---|---|---|---|
| 1 | `examples/ex1_hello.py` | `fortran/app/hello.f90` | `subprocess` で起動し標準出力を受け取る |
| 2 | `examples/ex2_args.py` | `fortran/app/sum_args.f90` | コマンドライン引数で値を渡す / 終了コードでエラー検知 |
| 3 | `examples/ex3_stdin.py` | `fortran/app/stats_stdin.f90` | 標準入力で大量データを流し込む |
| 4 | `examples/ex4_file_io.py` | `fortran/app/heat1d.f90` | namelist 入力ファイル → 計算 → 出力ファイルを numpy で読む |
| 5 | `examples/ex5_ctypes.py` | `fortran/src/fortlib.f90` | `bind(C)` で書いた共有ライブラリを `ctypes` で直接呼ぶ (numpy 配列をコピーなしで渡す) |

### 使い分けの目安

- **1〜4 (別プロセス起動)**: Fortran コードはほぼ無改造でよい。既存のシミュレーションコードをパラメータを振って回すなら 4 のファイル経由が素直。起動コストやテキスト変換のコストがあるので細かい関数を何度も呼ぶのには向かない。
- **5 (ctypes)**: 関数呼び出しのオーバーヘッドが小さく、配列を共有メモリで渡せる。代わりに Fortran 側を `bind(C)` + `iso_c_binding` で書く必要があり、Python 側で引数の型宣言 (`argtypes`/`restype`) を正しく書かないとクラッシュする。2次元配列は列優先 (`order='F'`) に注意。
