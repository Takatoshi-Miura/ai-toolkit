# AI Toolkit

Claude CodeのカスタムスラッシュコマンドやAI活用のためのリソースをまとめたリポジトリです。

## 目的

今後のAI活用において、効率的な開発環境を構築し、再利用可能なリソースを体系的に管理することを目的としています。

## ディレクトリ構成

```
ai-toolkit/
├── .github/
│   └── workflows/     <- GitHub Actions ワークフロー定義
├── skills/            <- Claude Code Skills（自動発動する専門スキル）
├── cloud-routines/    <- Claude.aiにアップロードしてクラウドルーチンで動かすスキル
├── output-style/      <- Claude Codeの出力スタイル設定（キャラクター別応答スタイル）
├── scripts/           <- 自動化スクリプト（Python等）
└── README.md          <- このファイル
```

## Skills一覧

| カテゴリ | スキル名 | 説明 | 自動呼び出し |
|---------|---------|------|:------------:|
| 外部連携 | `google-drive-skill` | Google Drive（Sheets/Docs/Slides）の読み書き（値挿入・シート作成・セル結合・行列操作など） | ✅ |
| 外部連携 | `redmine-skill` | RedmineチケットURLからチケット詳細を取得・参照 | ✅ |
| 外部連携 | `github-skill` | Issue・PR・強制プッシュなどGitHub/Git操作全般 | ✅ |
| 環境管理 | `skill-manager` | プライベートスキル（~/.claude/skills/）の新規作成・更新・セルフチェック | ✅ |

## 定期実行スキル一覧

Claude Code のルーチン実行が起動主体のスキル。

| カテゴリ | スキル名 | 説明 |
|---------|---------|------|
| 通知 | `line-scheduled-recommender` | 実行時刻に応じて CONFIG.md のテーマを自動選択し、LINE グループに定期通知（お出かけ提案・読書推薦など複数テーマ対応） |
| 開発 | `sportsnote-ios-maintainer` | SportsNote iOSの開発・保守を無人実行（ナレッジ蓄積/issue作成/実装の3フロー） |
| 開発 | `sportsnote-ios-full-cycle` | `sportsnote-ios-maintainer`の3フローを1回ずつ直列実行するオーケストレーター |
| 開発 | `sportsnote-android-maintainer` | SportsNote Androidの開発・保守を無人実行（ナレッジ蓄積/issue作成/実装の3フロー） |
| 開発 | `sportsnote-android-full-cycle` | `sportsnote-android-maintainer`の3フローを1回ずつ直列実行するオーケストレーター |

> セットアップ手順は各スキルの `SETUP.md` を参照。

## クラウドルーチン一覧

`cloud-routines/` 配下のスキルは、zipにしてClaude.aiにアップロードし、Claude.aiのクラウドルーチンから実行する（Macの起動状態に関係なく動く）。シートやDriveの読み書きはClaude.aiのコネクタで行い、実行ごとに消えるデータはスキル外（スプレッドシート・Drive・アーティファクト）に置く。

| カテゴリ | スキル名 | 説明 |
|---------|---------|------|
| 健康管理 | `health-advisor` | 「食事」シートの摂取カロリー・PFC・歩数・睡眠時間を毎朝補完する記録フローと、健康診断結果PDFとガイドを踏まえた週次レポートをアーティファクト「からだ週報」に公開するレポートフローの2本立て |
| 情報収集 | `daily-notebooklm-research` | 毎朝、Claude Codeの新機能1件と通常テーマ（ルーチンの指定テーマ → Googleドキュメントのメモ）2件をWeb調査し、NotebookLM用のURLリスト・音声解説プロンプト・一言要約をアーティファクト「NotebookLM調査アーカイブ」に追記する。retrospectiveレポートの振り返り解説モードも持つ |

> `CONFIG.md` はテンプレート（`<...>` を自分の値に置き換える）。zipの作成・アップロード・ルーチン登録の手順は各スキルの `SETUP.md` を参照。

