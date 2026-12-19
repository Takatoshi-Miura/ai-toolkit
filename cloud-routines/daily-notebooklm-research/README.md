# NotebookLM日次調査スキル（daily-notebooklm-research）

## 1. 概要

- **何をするスキルか**: 調査テーマを決めてWeb調査し、NotebookLM用のURLリストと音声解説プロンプトをテーマごとに生成して、アーティファクト「NotebookLM調査アーカイブ」に追記する。セット1は常にClaude Codeの新機能、残り（既定2件）は通常テーマ（プロンプトの指定テーマ → Googleドキュメントのメモの順に決める）。retrospectiveのレポートを音声解説プロンプトに変換する振り返り解説モードも持つ
- **発動条件**:
  - 自動発動キーワード: なし（明示呼び出しのみ。`disable-model-invocation: true`）
  - スラッシュ呼び出し: `/daily-notebooklm-research` で可能
- **依存の有無**:
  - Google Driveコネクタ（`read_file_content`。メモ・パーソナルコンテキストの読み取り）
  - アーティファクトの読み書き（クラウドは `Artifact` ツール、ローカルはClaude Artifactsコネクタの `get_artifact`・`read_file`・`publish_files`）
  - Python 3（標準ライブラリのみ）
- **想定する利用シーン**: Claude.aiのクラウドルーチンで毎朝無人実行する。振り返り解説モードだけは、レポートがローカルにあるためローカルで実行する

## 2. 事前準備（セットアップ）

スキルのアップロード・ルーチンの登録・動作確認は [SETUP.md](SETUP.md) を参照。追加パッケージや認証ファイルは不要。

## 3. 使い方

- **調べてほしいテーマがあるとき**: ルーチンのプロンプトの「調査テーマ」に1行1件で書く。書いた順に消化され、消化済みのものは自動で飛ばされる
- **テーマがないとき**: 「なし」のままでよい。Googleドキュメントの当月タブから自動で選ぶ
- **出力**: アーティファクト（URLは [CONFIG.md](CONFIG.md)）に、セットごとのタイトル・一言要約・URLリスト・プロンプトが増える。各セットは折りたたまれており、開いて「URLをコピー」「プロンプトをコピー」で取り出す。チャットには短い最終報告だけが出る
- **コツ**（いずれも変更後はzipの再アップロードが必要）:
  - 解説不要な機能を外す: `CONFIG.md` の「習得済み機能リスト」に追記する
  - セット数を変える: `CONFIG.md` の「出力設定」の数値を変える

## 4. 保守・拡張ガイド

### ファイル構成

| ファイル | 役割 |
|---------|------|
| SKILL.md | モード判定・実行環境の前提・共通方針 |
| WORKFLOW-NORMAL.md | 通常モードの手順 |
| WORKFLOW-RETROSPECTIVE-AUDIO.md | 振り返り解説モードの手順 |
| PUBLISH-ARCHIVE.md | 両モード共通の、アーカイブの取得・追記・publishの手順とデータ構成 |
| CONFIG.md | 参照先URL・心がけ・各枠の選定ルール・アーカイブのURL・セット数（人が直接編集） |
| SETUP.md | アップロード・ルーチン登録・動作確認・トラブルシューティング |
| scripts/extract_tabs.py | コネクタの取得結果から月タブなどを抽出 |
| scripts/archive.py | アーカイブと履歴の検証（`init`）・未消化の指定テーマの判定（`pending`）・追記（`add`） |
| scripts/package_skill.sh | アップロード用zipの作成 |
| assets/archive-template.html | アーティファクトのページ本体 |
| history.md・archive/・output/ | クラウド移行前（2026-12-15まで）の残置。使わない。原本はアーティファクトの `data/` |

### 修正時の注意点

- **正本はこのディレクトリ**。変更後はzipを作り直して再アップロードしないとルーチンに反映されない
- **予約枠の増減**: WORKFLOW-NORMAL.mdの「予約枠と振り替えのルール」の表・予約枠数R・対応するPhase 1.x・Phase 0のTodo例・Phase 3〜5冒頭の処理順を合わせて直す
- **履歴の接頭辞**（`【Claude Code】`・`【指定】`）は前回日付の特定と消化済みの判定に使うため、変えない
- **発信者枠（2026-12-19廃止）**: 過去データの `influencer` 枠・`【発信者】` の履歴を表示・検証するため、`archive.py` の `SLOTS` とテンプレートの `SLOTS` には残している
- **CONFIG.mdの心がけ**はPhase 4.5でそのままチェックリストになるため、変更はCONFIG.mdだけで済む。ただし「各URLは実際にアクセス可能であること」はPhase 4.5-1が文言を引用しているため、両方を直す
- **ページの変更**: `assets/archive-template.html` を直すと、再アップロード後の次回publishで反映される。本文の形式を変えるときは、テンプレートの `blocks()` と PUBLISH-ARCHIVE.md の「本文ファイルの形式」を合わせる
- **データ構成の変更**: `scripts/archive.py`・テンプレートの `load()`・PUBLISH-ARCHIVE.md の3か所を合わせる

### 依存

- allowed-tools: Read, Write, Bash, WebSearch, WebFetch, TodoWrite, Artifact, `mcp__6be4de41-f7b5-4f2f-9ec2-faf294bb3fe1__read_file_content`（Google Driveコネクタ）, `mcp__claude-artifacts__get_artifact`・`mcp__claude-artifacts__read_file`・`mcp__claude-artifacts__publish_files`（Claude Artifactsコネクタ）。zipでは、環境ごとにIDが変わるコネクタのツール名を除く
- 他スキルへの参照はしない
