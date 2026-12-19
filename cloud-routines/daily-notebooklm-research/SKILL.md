---
name: daily-notebooklm-research
description: 毎朝のクラウドルーチン用に、調査テーマを決めてWeb調査し、NotebookLM用のURLリストと音声解説プロンプトをテーマごとに生成する。生成するセット数はCONFIG.mdで制御し、セット1は常にClaude Codeの新機能を扱い、残りは指定テーマまたはメモから選ぶ。retrospectiveが作成した週次/月次レポートをストーリーテリング形式の音声解説プロンプトに変換する振り返り解説モードも持つ。
allowed-tools: Read, Write, Bash, WebSearch, WebFetch, TodoWrite, Artifact, mcp__6be4de41-f7b5-4f2f-9ec2-faf294bb3fe1__read_file_content, mcp__claude-artifacts__get_artifact, mcp__claude-artifacts__read_file, mcp__claude-artifacts__publish_files
user-invocable: true
disable-model-invocation: true
---

# daily-notebooklm-research

NotebookLMの音声解説（Audio Overview）に渡すURLリストとプロンプトを生成する。2つのワークフローを提供する。最初にどちらを行うかを判定し、対応するWORKFLOWファイルの手順に従うこと。

日本語で回答すること。

## Phase 0: モード判定

呼び出しプロンプトに「対象期間」「retrospectiveレポートファイルパス」が明示されている場合は**振り返り解説モード**、それ以外（ルーチン実行など）は**通常モード**と判定する。

| 判定 | 進む先 |
|------|--------|
| 通常モード（毎朝の無人実行、テーマ決定＋Web調査） | [WORKFLOW-NORMAL.md](WORKFLOW-NORMAL.md) |
| 振り返り解説モード（retrospectiveレポートの音声解説プロンプト化、Web調査なし。レポートがローカルにあるためローカル専用） | [WORKFLOW-RETROSPECTIVE-AUDIO.md](WORKFLOW-RETROSPECTIVE-AUDIO.md) |

判定後は、選ばれたWORKFLOWファイルのPhase構成（TodoWrite登録含む）に従って最後まで実行する。本ファイルのPhaseには戻らない。

## 実行環境の前提

クラウドルーチン・ローカルのClaude Codeのどちらでも動くように書いている。

- **`<SKILL_DIR>`**: このSKILL.mdがあるディレクトリの絶対パス。スキルディレクトリには書き込まない（アップロードしたスキルは書き換えられないため）
- **`<WORK>`**: システムプロンプトに示されたスクラッチパッドの中に作る作業ディレクトリ（例: `<スクラッチパッド>/nblm`）。スクラッチパッドの外のファイルはpublishできないことがあるため、`mktemp` などで外に作らない
- **実行日**: 日本時間の日付。クラウドはUTCで動くため、必ず `TZ=Asia/Tokyo date +%F` で取得する
- **永続データ**: 履歴とアーカイブはアーティファクト「NotebookLM調査アーカイブ」の `data/` だけに置く（[PUBLISH-ARCHIVE.md](PUBLISH-ARCHIVE.md)）
- **コネクタのツール名**: 接頭辞は環境ごとに異なるため、「Google Driveコネクタの `read_file_content`」のようにコネクタ名とツール名で指す。名前の末尾が一致するツールを探して使う
- **TodoWrite**: 使えない環境ではTodo登録を省略してよい

## 共通の設計方針

- 無人実行が前提のため、ユーザーへの質問はしない
- 他スキル（`google-drive-skill`等）は参照・呼び出ししない
- Google Driveコネクタが使えない場合もOAuthには切り替えない（トークン失効で定期実行が止まらないようにするため）
- 成果物（URLリスト・プロンプト）はチャットに表示せず、アーカイブに追記してpublishする。チャットには最終報告だけを書く

## 詳細リファレンス

- **設定**: [CONFIG.md](CONFIG.md)（人が直接編集）
- **アーカイブの取得・追記・publish**: [PUBLISH-ARCHIVE.md](PUBLISH-ARCHIVE.md)
- **アップロード・ルーチン登録・トラブルシューティング**: [SETUP.md](SETUP.md)
- **スクリプト**: `scripts/extract_tabs.py`（Googleドキュメントのタブ抽出）、`scripts/archive.py`（アーカイブの検証・追記）。使い方は各手順に書いてある
