# run-length-encoder 構築レポート（チケット190）

- slug: u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58
- ブランチ: maint/run-length-encoder-build-190
- 状態: **完了**（構築・自作ケース検証まで。bundle 作成・kit check・submit は後続の提出チケットの担当）
- 構築コミット SHA: `1853d8235672932842d055182df2afb9ef1ea3cc`（提出物 main.py / LICENSE / README.md の最終状態）。この後のコミットはこのレポートの更新だけで、提出物は変えていない。提出チケットは watcher が push したブランチ先端を参照してよい（先端で bundle と kit check をやり直すこと）。

## 段階記録

### 0. 前提確認
- setup189: `~/claude-queue/results/189.result.md` が status: done / pushed: yes。clone 先 `~/claude-queue/artifacts/run-length-encoder`（HEAD `a176295`）。
- `/usr/local/bin/gh auth status`: `Logged in to github.com account shin9898 (keyring)`、Active account: true。
- `python3 --version`: `Python 3.13.2`（3.13 系。kit の実行環境 python3.13 と同系）。
- bundle 素材 `~/claude-queue/assets/makefun/prompt-free0.txt` と `redact.txt` の存在を `test -e` で確認（中身は開いていない）。

### 1. 資格情報
- `~/claude-queue/.makefun/credentials`: `test -e` で存在のみ確認 → exists。中身は開いていない。

### 2. requirements
- `GET https://make.fun/api/competitions/<slug>/requirements` → HTTP 200
- competition.status: `open`、harness: `program/v1`
- entry_fee: `null`（参加費 $0、統括確認と一致）
- deadlines.entries_close: `2026-12-24T02:00:00.000Z`（= 2026-12-24 11:00 JST、締切前）
- Deliverables（repo_file）: `LICENSE`（必須、OSI 承認ライセンス）、`main.py`（必須、リポジトリ直下、python3.13）、`.makefun/owner.json`（任意: リポジトリ owner が make.fun アカウントの GitHub login と異なる場合のみ）
- checks（repo 系）: `repo_owner`、`repo_public`、`repo_created_after_open`、`repo_readme`（README に3つのライブバッジと make.fun へのリンク）、`repo_about`（189 で設定済み）

### 3. kit 再取得と bundle_sha256 照合
- `GET https://make.fun/c/<slug>/kit` → HTTP 200、application/gzip（kit.tgz の sha256: `ed5a5c1dabc7dccbbf3083bfea97ba1c7daeaf25c20d8a1bfd2c55b11144acc5`）
- 展開先: `~/claude-queue/artifacts/run-length-encoder-190/kit/`（リポジトリ外）

| 取得元 | bundle_sha256 |
|---|---|
| kit 側 `kit.json` | `aaa35f1c36af03a70215345db4d93487ec15fd0b914d75c90ed7901fdeaa110c` |
| kit 側 `competition.yaml` 冒頭コメント | `aaa35f1c36af03a70215345db4d93487ec15fd0b914d75c90ed7901fdeaa110c` |
| サイト側 `GET /api/competitions/<slug>/kit` | `aaa35f1c36af03a70215345db4d93487ec15fd0b914d75c90ed7901fdeaa110c` |
| サイト側 requirements `escrow.hashes.rules_sha256` | `aaa35f1c36af03a70215345db4d93487ec15fd0b914d75c90ed7901fdeaa110c` |

→ **一致**。受付中・締切前・entry_fee null のため続行した。

### 4. 入出力形式の根拠（ブリーフと kit の食い違い。kit を正とした）
kit にスターター（雛形コード）は同梱されていない（`program/scorer/` は採点側）。形式は kit の `competition.yaml` rules と `examples/` で確定できたため、止めずに進めた。

| 項目 | 公開ブリーフ | kit（competition.yaml rules / examples） | 採用 |
|---|---|---|---|
| エントリポイント | 記載なし | リポジトリ直下 `main.py` を `python3 -P -s main.py` で実行。cwd はリポジトリではない（リポジトリは `/bot`）。標準ライブラリのみ | kit どおり `main.py` 1ファイル |
| 入力 | 標準入力から1行 | **`/input/<id>.in`（/input の唯一のファイル）を読む。標準入力は閉じている** | kit: ファイル入力 |
| 出力 | 標準出力 | **`/output/<id>.out` に書く。標準出力は読まれない**（print だけだと不合格） | kit: ファイル出力 |
| 行末 | 記載なし | 入力は a-z 1〜900,000 文字＋LF 1つ。隠しテストに LF 欠落・CR は無いが、LF / CR LF / 無しのどれでも行末を落としてから符号化すべき | 末尾の `\r` `\n` を除去 |
| 空入力 | 記載なし | 1 文字以上と明記（空入力は無い） | 0 文字なら空出力（保険） |
| 比較 | 完全一致 | 1行。行末の空白・CR LF・最後の LF の有無は不問 | 末尾 LF なしで出力 |

公開例（`examples/input/*.in` → `examples/reference/*.out`、`od -c` で確認）: `aaabbc\n` → `a3b2c1\n`、`abcd\n` → `a1b1c1d1\n`、`zzzzzzzzzz\n` → `z10\n`。

### 5. 実装
- `main.py`（リポジトリ直下、標準ライブラリのみ、`os` と `sys` だけを import）。`python3 -P -s main.py` で、`/input` の唯一の `.in` を読み `/output/<id>.out` に書く。ローカル確認用に `main.py <in> <out>` の2引数形式も受ける。
- 方式: 入力を bytes のまま読み、末尾の `\r` `\n` を除いてから、行全体を1つの big int `v` にする。`v ^ (v << 8)` を bytes に戻すと、連の終わり（最後の文字を含む）だけが非ゼロのバイトになる。
  - 文字: 非ゼロを 0xFF にした mask と `v` の AND を取り、0 を `translate(None, b'\0')` で消す → 各連の文字。
  - 長さ: 0 を `'0'`、非ゼロを LF にして `splitlines(True)` → 各断片の長さがそのまま連の長さ。
  - 出力: 文字と長さを1つのリストに交互に詰め、`(b'%c%d' * k) % tuple(...)` で一度に組み立てる。
  - 文字ごと・連ごとに Python のバイトコードが走る箇所は無い（すべて C 実装の組み込み処理）。0 文字・1 文字も同じ式で正しく扱える。
- `LICENSE`: MIT（1行目 `SPDX-License-Identifier: MIT`、著作権者は GitHub アカウント名 shin9898）。
- `README.md`: requirements の `how_to_submit.readme_template` に従い、3つのライブバッジ（owner/repo = shin9898/run-length-encoder）、bounty ページへのリンク、make.fun へのリンクを入れた。referral code は make.fun API キーが要るため入れていない（任意項目。テンプレートの `ref=` パラメータごと省いた）。

#### エントリポイントの書き方（R11 / 167 の教訓）
`main.py` の内容は、書く前にも書いた後にもツール結果（cat・読み返し・コマンド出力）に表示していない。Write/Edit で次の3段に分けて書いた。
1. Write: SPDX 行・説明・import、入出力パスの決定と読み書きを行う `main()`、`encode()` はプレースホルダ
2. Edit: 変換表 `_MASK` / `_SPLIT` の定義と、`encode()` の前半（big int 化と XOR による連の終わりの印付け）
3. Edit: `encode()` の後半（文字の抽出、長さの抽出、`%` による出力組み立て）

方式の比較は、リポジトリ外の `~/claude-queue/artifacts/run-length-encoder-190/test/` に置いた別のベンチマーク用スクリプトで行った（提出物には含めない）。

#### 性能判断（ローカル Mac、Python 3.13.2）
関数単体（入力を読んだ後の処理だけ、5回の最小、隠しテストの説明に沿って自作した f01〜f10 相当の合計）:

| 方式 | 合計 ms |
|---|---|
| 素朴ループ（1文字ずつ比較） | 197.0 |
| groupby の各グループを C の `map` だけで処理 | 366.9（ループより遅い。3回の最小） |
| XOR 方式で文字の抽出に `bytes.replace(b'\0', b'')` | 221.9（replace が 1 回 13〜15ms。3回の最小） |
| **XOR 方式 + `translate` で削除 + `from_bytes` を1回に（採用）** | **122.3** |
| 同上で出力を `str` の連結で組み立て | 194.4 |
| 同上で `zip` + `chain` からタプルを作る | 152.9 |

プロセス全体の CPU 時間（user+sys、`python3 -P -s`、15 回中の上下 2 回ずつを除いた平均、自作 f01〜f10 の合計）:

| プログラム | 合計 | null 差し引き |
|---|---|---|
| null（`pass` だけ） | 143.0 ms | — |
| kit が説明する参照方式（groupby + `len(list(g))`） | 455.9 ms | 312.9 ms |
| **main.py** | 280.8 ms | **137.8 ms** |

1 テストあたりの最大は f09 相当の 37.8 ms（null 込み）。上限（1.3 秒 / 0.75 秒）には十分余裕がある。

### 6. 動作確認（実行記録）
作業ディレクトリ: `~/claude-queue/artifacts/run-length-encoder-190/test/`（リポジトリ外）。`python3 -P -s main.py <in> <out>` を cwd `/` で実行し（cwd がリポジトリでない採点環境に合わせた）、出力ファイルのバイト列を比べた。

| ケース | 入力 | 結果 |
|---|---|---|
| kit 公開例 ex1-brief（公開サンプル） | `aaabbc\n` | `a3b2c1`、参照出力（行末除く）とバイト一致 |
| kit 公開例 ex2-brief | `abcd\n` | `a1b1c1d1`、一致 |
| kit 公開例 ex3-brief | `zzzzzzzzzz\n` | `z10`、一致 |
| 公開サンプル・末尾改行なし | `aaabbc` | `a3b2c1` |
| 公開サンプル・CR LF | `aaabbc\r\n` | `a3b2c1` |
| 単一文字のみ | `g\n` / `g` / `g\r\n` | `g1`（3通りとも） |
| 文字の戻り | `abba\n` | `a1b2a1` |
| 全て同じ文字の長い行 | `f`×900,000 + `\n` / LF なし、`z`×900,000 + `\r\n` | `f900000` / `f900000` / `z900000` |
| 1 バイト・2 バイトカウンタの境目 | `a`×255 `b`×256 `c`×65,535 `d`×65,536 | `a255b256c65535d65536` |
| 隠しテストの説明に沿った自作 f01〜f10 | 1 文字〜約 103 万文字（長さ 1 だけの連、2 文字・26 文字のランダム、短い連の中の長い連、9/10/99/100/…/100,000 の境目の連など） | groupby で素直に書いた参照実装と 10 件とも一致 |
| ランダム比較 | 300 件（文字種 1/2/3/26、長さ 1〜5 万、長い連を混ぜた行、行末 LF / なし / CR LF） | 参照実装と 300 件とも一致 |

合計 324 件 PASS / 0 件 FAIL。

- 引数なしの採点時レイアウト（`/input` の唯一の `.in` を読み `/output/<id>.out` に書く）はローカルに `/input` を作れないため未実行。実地確認は提出チケットの kit check で行う。

### 7. 担当外（後続の提出チケットの担当）
- bundle 作成（`node cli/makefun.mjs bundle`、prompt-free0.txt / redact.txt を使う）、kit check、署名つき submit は行っていない（submit 0 回）。
- `.makefun/owner.json` の要否（shin9898 が make.fun アカウントの GitHub login と一致するか）は未確認。submit 前に確認が要る。
- README の referral code は未記入（任意）。

## ブランチの差分（main...HEAD、レポート最終化前の時点）
```
 LICENSE                                      | 23 +++++++++++++
 README.md                                    | 19 ++++++++++-
 docs/audits/run-length-encoder-report-190.md | 51 ++++++++++++++++++++++++++++
 main.py                                      | 45 ++++++++++++++++++++++++
 4 files changed, 137 insertions(+), 1 deletion(-)
```
ファイル一覧（HEAD）: `LICENSE`, `README.md`, `docs/audits/run-length-encoder-report-190.md`, `main.py`（リポジトリ約 20 KB、上限 1 MiB）

## 矛盾・気づき
- 公開ブリーフ（指示書）は「標準入力から読み標準出力へ書く」だが、kit の rules は「`/input/<id>.in` を読み `/output/<id>.out` に書く。標準入力は閉じ、標準出力は読まれない」。指示書の前提どおり kit を正とした。
- kit にスターター（雛形コード）は同梱されていない。入出力形式は `competition.yaml` の rules と `examples/` で確定した。
- 指示書の検証コマンド「公開サンプルで期待出力」は stdin/stdout 前提に読めるが、main.py はファイル入出力のため、引数で入出力ファイルを渡して確かめた。

## 資格情報の扱い
make.fun の credentials と gh トークンは存在確認だけで、値は読んでいない・出力していない・コピーしていない。
