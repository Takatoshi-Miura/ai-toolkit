# アーカイブの取得・追記・publish

アーティファクト「NotebookLM調査アーカイブ」を読み書きする手順。各WORKFLOWから呼ばれる。URLとslugは [CONFIG.md](CONFIG.md) の「アーカイブ（アーティファクト）」。

## 目次
- データの構成
- 使うツール
- 手順1: 取得 → 手順2: 作業用一式の作成 → 手順3: セットの追記 → 手順4: 実行メモの追記 → 手順5: publish → 手順6: 拒否された場合のやり直し
- 本文ファイルの形式

## データの構成

| ファイル | 内容 |
|---------|------|
| `data/months.json` | アーカイブがある月の一覧 |
| `data/entries-YYYY-MM.json` | その月のセット。読み書きするのは実行月の分だけ |
| `data/history.md` | 調査済みテーマの履歴（重複調査を避けるために使う） |

## 使うツール

`Artifact` ツールがあればそれを使い（クラウド）、なければClaude Artifactsコネクタを使う（ローカル）。

| 操作 | `Artifact` ツール | Claude Artifactsコネクタ |
|------|------------------|------------------------|
| 版の確認 | `action: "read"`、`url` のみ（ページを閲覧済みにしないとpublishが拒否される） | `get_artifact` の `version` と `read` を控える |
| ファイルの取得 | `action: "read"`、`url` と `paths` | `read_file`、`slug` と `paths` |
| publish | `action: "publish"`、`url`・`label` と、手順2の `file_path`・`root`・`files` | `publish_files`、`slug`・`base_version`（控えた `version`）・`label` と、`files` に手順2の `publish_files`。控えた `read` が `owner` 以外なら `shared_live` にその値を渡す |

title・iconは渡さない（既存の値を保つ）。

## 手順1: 取得

1. 版を確認する
2. `data/months.json` と `data/history.md` を取得する
3. `months.json` に実行月があれば、`data/entries-<実行月>.json` も取得する（なければ、その月の初回なので取得しない）

取得したファイルの保存先はツール結果に表示される。

## 手順2: 作業用一式の作成

```bash
python3 <SKILL_DIR>/scripts/archive.py init --date <実行日> \
  --months <months.jsonの保存先> --history <history.mdの保存先> \
  [--entries <entries-YYYY-MM.jsonの保存先>] --out-dir <WORK>/artifact
```

出力の `history` は履歴ファイルのパス（以下 `<HISTORY>`）。`file_path`・`root`・`files`・`publish_files` は手順5で使う。

手順1・2のどちらかが失敗した場合は、1回だけやり直す。それでも失敗したら、調査もpublishもせずに終了し、理由を最終報告に書く（履歴なしで進めると重複調査になり、空のデータでpublishすると過去分が消えるため）。

## 手順3: セットの追記

Writeツールで本文を `<WORK>/set<番号>.md` に保存し（形式は「本文ファイルの形式」）、追記する。アーカイブと履歴の両方に1件ずつ入る。

```bash
python3 <SKILL_DIR>/scripts/archive.py add --dir <WORK>/artifact --date <実行日> \
  --slot <枠> --title "<タイトル>" --summary "<一言要約>" --body-file <WORK>/set<番号>.md \
  --history-theme "<履歴のテーマ>" --reviews "<セルフレビュー試行回数（未解決事項）>"
```

`--summary` はタイトルの下に表示される一言要約（CONFIG.mdの「出力設定」）。memo以外の枠では必須。

| 枠 | `--slot` | `--title` | `--history-theme` |
|----|---------|-----------|------------------|
| Claude Code新機能枠 | `claude` | 機能名を含む見出し（`【Claude Code】` は付けない） | `【Claude Code】<機能名>` |
| 通常テーマ（プロンプトの指定テーマ） | `theme` | テーマ名 | `【指定】「<プロンプトに書かれた文言そのまま>」` |
| 通常テーマ（フォールバック調査） | `theme` | テーマ名 | テーマ名 |
| 振り返り解説モード | `retro` | `<対象期間>の振り返り` | `<対象期間>の振り返り` |

- 接頭辞は前回日付の特定と消化済みの判定に使うため、変えない
- `--history-theme` の末尾には、選んだ理由・見送った候補を（ ）で短く添えてよい
- タイトル等にバッククォートや `$` が含まれる場合は、シングルクォートで囲む（シェルに実行・展開されるため）
- `added: false` は同じ日付・枠・タイトルの再実行で、本文を置き換えたことを示す

## 手順4: 実行メモの追記

全セットの追記後に1回だけ行う。テーマの選び方（見送った候補と理由）、振り替え・件数不足、利用者への注意などを箇条書きで `<WORK>/memo.md` に書き、`--slot memo --title "実行メモ <HH:MM>"`（日本時間の現在時刻。同じ日の再実行で前のメモを上書きしないため）で追記する（`--history-theme`・`--reviews` は付けない）。書くことがなければ省略する。

## 手順5: publish

「使うツール」の表に従ってpublishする。`label` は `"<実行日> <モード名>"`（例: `2026-12-10 通常モード`）。ほかの月のファイルは渡さなくてもそのまま残る。

## 手順6: 拒否された場合のやり直し

別の実行が先に更新した可能性があるため、`force` は使わずに以下を行う（publishは合計3回まで）。

1. 手順1で最新版を取得し直す
2. 手順2を、`--out-dir` を新しいディレクトリ（例: `<WORK>/artifact2`）にし、`--carry <前回の--out-dir>` を付けて実行する（追記した分が最新版に引き継がれる）
3. 手順5を、2の出力の値で実行する

3回とも失敗した場合、またはツールが使えない場合は、成果を失わないように、各セットの本文をチャットに表示し、最終報告に「アーカイブのpublishに失敗」とエラー内容を書く。

## 本文ファイルの形式

1セット＝1ファイル（Markdown）。見出し（タイトル）は本文に含めない。

````markdown
```
https://example.com/a
https://example.com/b
```

```
<NotebookLM用プロンプト>
```

**未解決事項：** <あれば。なければこの行は書かない>
````

- 最初のコードブロックはURLのみ（番号・説明なし）、2つ目のコードブロックはプロンプト。ページの「URLをコピー」「プロンプトをコピー」ボタンはこの2つを使う
- 振り返り解説モードはURLリストがないため、プロンプトのコードブロックだけにする
