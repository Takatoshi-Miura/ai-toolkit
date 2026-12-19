# daily-notebooklm-research - セットアップ

## 1. スキルのアップロード

正本は `~/.claude/skills/daily-notebooklm-research/`。zipに含まれるファイル（SKILL.md・WORKFLOW-*.md・PUBLISH-ARCHIVE.md・CONFIG.md・SETUP.md・scripts/・assets/）を変えたら、毎回zipを作り直してClaude.aiの「スキル」に再アップロードする（正本を直しただけではルーチンに反映されない）。

```bash
bash ~/.claude/skills/daily-notebooklm-research/scripts/package_skill.sh
```

`~/Downloads/daily-notebooklm-research.zip` ができる。

## 2. ルーチンの登録

| 項目 | 値 |
|------|----|
| 環境 | Default（LINE用の環境は使わない。LINEの認証情報が登録されているため） |
| リポジトリ | なし |
| コネクタ | Google Drive のみ |
| 許可ツール | Bash, Read, Write, Skill, TodoWrite, WebSearch, WebFetch, Artifact |
| スケジュール | 毎日 2:29（日本時間） |

プロンプトは以下の形で書く。

```
daily-notebooklm-researchスキルを通常モードで実行して。無人実行

調査テーマ:
- <調べてほしいテーマ。1行に1件。なければ「なし」>
```

- ローカルのスケジュールタスクは無効にする（同じテーマを二重に調査するため）
- 上から順に、1日に通常テーマの件数分（CONFIG.mdの「セット数」− 予約枠1）ずつ消化する。消化したテーマは履歴で判定して飛ばすため、プロンプトから消さなくてもよい（文言を少しでも変えると別のテーマとして扱われる）

## 3. 動作確認

ルーチンを1回手動で実行し、以下を確認する。

- アーカイブの当日の行にセット数分のセットが増え、「URLをコピー」「プロンプトをコピー」で取り出せる
- 過去の月のセットも表示される
- 最終報告に、コネクタの再接続やURL確認の失敗が出ていない

## トラブルシューティング

| エラー | 対応 |
|-------|------|
| Google Driveコネクタのツールが存在しない・認証エラー | claude.ai の「設定 → コネクタ」で接続し直す。ルーチンのコネクタにも含まれているか確認する |
| `File not found` 等 | 対象ドキュメントへの閲覧権限と、CONFIG.md の URL を確認する |
| タブが検出されない（`--list-tabs` が空） | コネクタの出力書式が変わった可能性がある。`scripts/extract_tabs.py` 冒頭の仕様を見てタブ判定を直す |
| URL確認の `curl` がネットワーク制限で失敗する | WebFetchでの確認に切り替わる。気になる場合は環境のネットワーク許可を広げる |
| 追記を取り消したい・データが壊れた | アーティファクトの版の履歴から前の版に戻す |
