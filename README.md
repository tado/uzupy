# uzupy

TidalCycles / Strudel 風のライブコーディングを Python で行うライブラリーです。
パターンの計算は Python が、発音は [SuperDirt](https://github.com/musikinformatik/SuperDirt) が担当します。

```python
from uzupy import *

d1 << s("bd*4")

d2 << (
    s("hh*8")
    .sometimes_by(0.2, fast(2))
    .room(0.3)
    .jux(rev)
)
```

まだ最小構成です。使える関数は[下の一覧](#使えるもの)のとおりです。

## インストール

環境づくりはすべて [uv](https://docs.astral.sh/uv/) が行います。Python を自分で入れる必要はありません。

1. uv を入れます。Mac で Homebrew を使っている場合は次のとおりです。ほかの方法は[公式の案内](https://docs.astral.sh/uv/getting-started/installation/)を見てください。

   ```bash
   brew install uv
   ```

2. uzupy を入れます。必要な Python も uv が用意します。

   ```bash
   uv tool install git+https://github.com/tado/uzupy
   ```

3. VS Code に拡張を入れます。

   ```bash
   uzupy vscode
   ```

   `uzupy` が見つからないと言われたら、`uv tool update-shell` を実行してターミナルを開き直してください。

4. 音を出すために、[SuperCollider と SuperDirt](https://tidalcycles.org/docs/getting-started/tidal_start/) を用意します。

更新するときは、次の 2 つを実行します。

```bash
uv tool upgrade uzupy
```

```bash
uzupy vscode
```

## 演奏する

1. SuperCollider で SuperDirt を起動します（ポート 57120）。
2. VS Code で Python のファイルを作り、`from uzupy import *` と書きます。`examples/first.py` も使えます。
3. ブロックの中にカーソルを置いて **Control+Enter** を押します。

| キー | 動作 |
|---|---|
| Control+Enter | 空行で区切られたブロック（選択中なら選択した行）を実行 |
| Control+Alt+H（Mac は Control+Option+H） | すべて止める |

- ほかのパターンは鳴り続けます。コードに間違いがあるときは、その行にエラーを表示し、前のパターンを鳴らし続けます。
- キーが効くのは `uzupy` を import しているファイルだけです。
- 終わらない処理を実行してしまったら、コマンドパレットの「uzupy: 再起動」を使います。

VS Code を使わないときは、ターミナルで `uzupy` を実行すると対話モードになります。

### ほかの Python パッケージと一緒に使う

曲のフォルダーを uv のプロジェクトにすると、その中のファイルはプロジェクトの環境で実行されます。

```bash
uv init songs
```

```bash
cd songs && uv add git+https://github.com/tado/uzupy
```

拡張は、ファイルから上へたどって最も近い `pyproject.toml` を見ます。そこに uzupy が書かれていればその環境を、
なければ `uv tool install` で入れた uzupy を使います。環境がまだ無いときは uv で用意します。

## Tidal との対応

| Tidal | uzupy |
|---|---|
| `d1 $ s "bd sn"` | `d1 << s("bd sn")` |
| `# room 0.5 # delay 0.8` | `.room(0.5).delay(0.8)` |
| `\|+ note "0 7"` | `.add(note("0 7"))` |
| `\|+\| note "0 7"` / `+\| note "0 7"` | `.add(note("0 7"), how="both")` / `how="right"` |
| `# lpf (range 400 8000 sine)` | `.lpf(sine.range(400, 8000))` |
| `# pF "myparam" 0.3` | `.ctrl(myparam=0.3)` |
| `jux rev $ ...` | `.jux(rev)` |
| `every 3 (rev . fast 2) $ ...` | `.every(3, fast(2).rev())` |
| `every 3 (# room 0.9) $ ...` | `.every(3, room(0.9))` |
| `off 0.125 (\|+ note 12) $ ...` | `.off(1/8, add(note(12)))` |
| `n ("0 1" + "<0 3>")` | `n(mini("0 1") + "<0 3>")` |

適用の順番に注意してください。Tidal は下から上へ、uzupy は上から下へ適用します。

## 使えるもの

- **ミニ記法**: `[a b]` `[a, b]` `<a b>` `{a b c}%4` `*` `/` `!` `@` `_` `~` `?` `|` `.` `..` `(3,8,2)` `bd:3`、音名（`c4` `ef5`）
- **変形**: `fast` `slow` `early` `late` `rev` `every` `off` `superimpose` `jux` `degrade_by` `sometimes_by` `sometimes`
- **組み合わせ**: `stack` `cat` `seq` `timecat`、`set` `add` `sub` `mul` `div`
- **連続信号**: `sine` `cosine` `saw` `isaw` `tri` `square` `rand` `irand`、`.range()` `.segment()`
- **演奏**: `d1`〜`d12`、`.silence()` `.mute()` `.unmute()`、`hush()` `setcps()` `superdirt(port=...)`
- **コントロール**: `src/uzupy/controls.py` の一覧。無いものは `.ctrl(名前=値)` で送れます

`s("bd*4").every(2, rev)` のようにパターンだけを実行すると、最初のサイクルのイベントを「出力」パネルの `uzupy` に表示します。

まだ無いもの: ミニ記法の和音（`c'maj`）、`chop` や `ply` などほかの変形、MIDI、Ableton Link、31 平均律など。

## 構成

```
src/uzupy/
├── core/          時間・イベント・パターン、連続信号と乱数
├── mini.py        ミニ記法のパーサー
├── controls.py    s, note, room など
├── transforms.py  jux(rev) や fast(2) を引数に渡すための仕組み
├── engine.py      時計とスケジューラー、d1〜d12
├── outputs/       OSC と SuperDirt
├── live.py        エディターからコードを受け取る
├── editor.py      VS Code 拡張を組み立てて入れる
└── vscode/        VS Code 拡張
```

## 開発

```bash
git clone https://github.com/tado/uzupy
```

`uv run` が Python と環境を用意します。

```bash
uv run python -m unittest
```

```bash
node --test tests/vscode/*.test.js
```

拡張を変えたときは `uv run uzupy vscode` で入れ直し、VS Code のウィンドウを再読み込みします。

`tests/golden/tidal.json` は本物の Tidal が返したイベントで、乱数も含めて uzupy と照合しています。
ケースを足したときは `uv run python -m tests.golden.generate` で作り直します（ghci と Tidal が必要）。

## ライセンス

GPL-3.0-or-later
