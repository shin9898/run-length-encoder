# run-length-encoder 構築レポート（チケット190）

- slug: u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58
- ブランチ: maint/run-length-encoder-build-190
- 状態: **作業中**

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
