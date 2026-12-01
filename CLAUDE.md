# japan-etf-analyzer-sakura

## プロジェクト概要

日本のETF銘柄を探して分析するWebアプリケーション。さくらレンタルサーバー スタンダード対応。

## ドキュメント導線

| 目的 | 参照先 | 備考 |
|------|--------|------|
| 要件定義を確認したい | docs/01_要件定義.md | MVP機能、Phase 2機能 |
| アーキテクチャを確認したい | docs/02_アーキテクチャ設計.md | システム構成図、技術スタック詳細 |
| DB設計を確認したい | docs/03_データベース設計.md | ER図、テーブル定義 |
| API仕様を確認したい | docs/04_API設計.md | 基本仕様・エンドポイント一覧 |
| APIの詳細仕様を確認したい | docs/04a_エンドポイント詳細.md | リクエスト/レスポンス例 |
| API実装例を確認したい | docs/04b_実装サンプル.md | Flask/TypeScript実装例 |
| 画面設計の概要を確認したい | docs/05_画面設計.md | 画面一覧、遷移図 |
| 画面・モーダル仕様を確認したい | docs/05a_画面仕様.md | 各画面の詳細、ワイヤーフレーム |
| UIスタイルガイドを確認したい | docs/05b_UIスタイルガイド.md | コンポーネント、カラー、A11y |
| インフラ設計を確認したい | docs/06_インフラ設計.md | Docker構成、さくらサーバー対応 |
| メール通知仕様を確認したい | docs/06b_メール通知仕様.md | Daily Advisor 3種メール（朝=寄り付き前/夕=終値ベース完全状態、+alert）。件名「【寄り付き前】/【終値ベース】Daily Advisor / M/D」・本文・モバイルCSS・用語翻訳・前夜サマリJSON・スナップショット |
| テスト設計を確認したい | docs/07_テスト設計.md | テスト戦略・方針・概要 |
| テストケース詳細を確認したい | docs/07a_テストケース詳細.md | 個別テスト実装例 |
| おすすめ銘柄の評価設計を確認したい | docs/08_おすすめ銘柄設計.md | 5軸評価・6切り口・重み付けモデル |
| タグ付けルールを確認したい | docs/09_タグ付けルール.md | 6カテゴリ49タグ、付与基準 |
| バッチ処理設計を確認したい | docs/10_バッチ処理設計.md | スケジュール、依存関係、障害時対応 |
| さくらサーバー構築ガイド | docs/11_さくらレンタルサーバー構築ガイド.md | CGI+Flask汎用ノウハウ（他プロジェクト再利用可） |
| 個人投資戦略を確認したい | docs/12_personal_strategy.md | A群/B群目標配分、機械ルール、改訂履歴（SSOT） |
| 戦略書を改訂したい | docs/12a_戦略書改訂手順.md | target_holdings に新銘柄を追加・置換する際のチェックリスト、動作確認手順、落とし穴 |
| 銘柄評価の設計を確認したい | docs/13_銘柄評価設計.md | 上昇10×下落10、Top5重み×2、ネット中期スコア、criteria YAML スキーマ、観点追加手順、採点履歴 jsonl 仕様 |
| 銘柄を中期マッチ度で評価したい | .claude/skills/etf-rating/SKILL.md | `/etf-rating <code>` で単一銘柄評価、`/etf-rating all --send-mail` で全銘柄＋メール配信 |
| デモユーザーの取引分析をしたい | reports/demo/PROMPT.md | portfolio-analysis-v2スキルによる日次運用 |
| ポートフォリオ分析v2をしたい | .claude/skills/portfolio-analysis-v2/SKILL.md | /pf-v2（ブレインストーミング方式） |
| ポートフォリオ計画を対話確認・管理したい | .claude/skills/my-portfolio/SKILL.md | /my-portfolio（損益/配分/銘柄変更/メールプレビュー） |
| 今日の東証見通し・振り返り | .claude/skills/market-outlook/SKILL.md | /market-outlook（AM:朝の見通し / PM:夕方の振り返り） |
| 東証見通し・振り返り v2 | .claude/skills/market-outlook-v2/SKILL.md | /market-outlook-v2（データ自動取得+バリデーション） |
| 分析レポートをノート記事にしたい | .claude/skills/publish-report/SKILL.md | /publish-reportスキルで記事化 |
| X投稿文を自動生成したい | .claude/skills/market-x-draft/SKILL.md | /market-x-draft（market-outlook-v2レポートから3投稿生成） |
| X投稿を実行したい | .claude/skills/x-publish/SKILL.md | /x-publish（tmp_x_posts_v2.mdをXに投稿） |
| 日中マーケット観察を投稿したい | .claude/skills/market-intraday/SKILL.md | /market-intraday（東証取引中・米国プレマーケット・米国取引中の軽量観察投稿） |
| ノート記事のネタを記録したい | .claude/note-ideas.md | 独立記事ネタの蓄積・管理 |

## 開発環境

```bash
# Docker環境起動
docker compose up -d

# コマンド一覧
make help
```

## 技術スタック

| レイヤー | 開発環境 | 本番環境 |
|----------|----------|----------|
| バックエンド | Flask (Python 3.14、`backend/Dockerfile`) | Flask (Python 3.14、pyenv。既定は `setup.sh` の `PYTHON_VERSION`) |
| フロントエンド | React + Vite | ビルド済み静的ファイル |
| データベース | SQLite | SQLite 3.37.2 (2022-01-06) |
| 環境 | Docker Compose | さくらレンタルサーバー スタンダード |
| OS | Debian (Docker) | FreeBSD 13.0 |
| OpenSSL | - | システム 1.1.1k。Python は自前ビルドの 3.5（`~/local/openssl-3.5`）にリンク |

## 本番環境固有の設定

| 項目 | 開発環境 | 本番環境 |
|------|---------|---------|
| データベースパス | backend/data/etf.db | ./data/etf.db |
| 作業ディレクトリ | /app (コンテナ内) | ~/www/japan-etf-analyzer |
| Pythonスクリプト実行 | `docker compose exec backend python scripts/xxx.py` | `cd ~/www/japan-etf-analyzer && source backend/venv/bin/activate && python backend/scripts/xxx.py` |

**重要**: 本番環境でPythonスクリプトを実行する際は、必ず以下の2点を守ること:
1. プロジェクトルート（~/www/japan-etf-analyzer）から実行（データベースパスが相対パスのため）
2. venvをアクティベート（`source backend/venv/bin/activate`）してから実行

## ポート番号

| サービス | ホスト | コンテナ | URL |
|---------|--------|---------|-----|
| Frontend | 3902 | 3902 | http://localhost:3902 |
| Backend | 8902 | 8902 | http://localhost:8902 |

## テストユーザー

| User ID | Password | Username | 備考 |
|---------|----------|----------|------|
| test | testpass123 | test | テスト用 |
| demo | （スクリプト内定義） | demo | デモ表示用（ログイン不要） |

## ディレクトリ構成

```
backend/
├── src/
│   ├── app.py          # Flaskアプリケーション
│   ├── routes/         # ルーティング
│   ├── services/       # ビジネスロジック
│   ├── models/         # データモデル
│   └── config/         # 設定
└── tests/              # テスト

frontend/
├── src/
│   ├── components/     # Reactコンポーネント
│   ├── pages/          # ページコンポーネント
│   ├── api/            # APIクライアント
│   └── hooks/          # カスタムフック
└── public/             # 静的ファイル
```

## 定期バッチ

開発環境のバッチは **ホストcron + `scripts/cron-batch.sh`（ディスパッチャ）** で起動する。schedulerコンテナは2026-04-29に廃止済み（Dockerfile.scheduler / backend/crontab も削除）。

### ホストcron 1エントリ

```cron
*/5 * * * * /home/t_osaka/_mydev/_test_kabu/japan-etf-analyzer-sakura/scripts/cron-batch.sh >> /home/t_osaka/_mydev/_test_kabu/japan-etf-analyzer-sakura/logs/cron-batch.log 2>&1
```

5分間隔で起動し、内部で時刻判定して該当ジョブを `docker compose exec -T backend python3 scripts/<NAME>.py` で発火する。各バッチは `flock` で多重起動防止 + バックグラウンド並列実行。

### 環境プロファイル（`CRON_BATCH_PROFILE`）

| 値 | 用途 |
|---|---|
| `dev`（デフォルト） | 開発環境。全ジョブ実行（`JOB_PROFILES`（`scripts/cron-batch.sh`）で `dev` と指定したジョブを含む） |
| `prod` | 本番環境想定。`dev` 限定ジョブを除外 |

不正値（dev/prod以外）は `exit 2` で起動拒否される。`.env` の `CRON_BATCH_PROFILE` で設定。

### 集約ジョブ一覧（時刻はJST）

| 時刻 | 曜日 | バッチ | プロファイル | ログ |
|------|------|--------|------------|------|
| `*/5` | 毎日（祝日含む） | `batch_monitor` | both | `batch_monitor.log` |
| 05:00 | 毎日（祝日含む） | `rotate_logs` | both | `rotate.log` |
| 06:00 | 月（祝日でも実行） | `sync_etf_from_jpx` → `update_scores_master --skip-dep-check` → `sync_historical_splits --all --rate-limit 3.0` | both | `master_sync.log` / `score_update.log` / `split_sync.log` |
| 16:00 | 平日（祝日スキップ） | `update_etf_data --smart --rate-limit 3.0` | both | `etf_update.log` |
| 16:00 | 平日（祝日スキップ） | `sync_from_minkabu --rate-limit 1.5` | both | `minkabu_sync.log` |
| `*/10 16-20` | 平日（祝日スキップ） | `update_scores` | both | `score_update.log` |
| 03:00 | 日 | `update_theme_etfs` | **dev** | `theme_etfs.log` |
| 07:00 | 平日（祝日スキップ） | `daily_advisor_morning`（寄り付き前: overnight市況＋前夜決定事項リマインダー） | **dev** | `advisor_morning.log` |
| 17:30 | 平日（祝日スキップ） | `daily_advisor_evening`（終値ベース完全状態: 銘柄別配分＋採用外＋売買プラン。前夜サマリJSON永続化） | **dev** | `advisor_evening.log` |
| 18:00 | 金（祝日でも実行） | `daily_advisor_weekly` | **dev** | `advisor_weekly.log` |
| 月-木 18:00 / 金 18:15 | 平日（祝日スキップ） | `etf_rating_daily`（target_holdings + watchlist 全銘柄を上昇10×下落10で採点、1通の短文メール配信＝件名で強い追い風/警戒件数を速報、本文は「今日の要点3行＋スコア一覧＋動きがあった銘柄（前日比±3pt以上）＋注意ポイント」でプレーン2,000字以内。銘柄別フル詳細は reports/etf-rating/ のレポートに委譲。金曜のみ 18:15 にずらすのは weekly 18:00 との並列回避） | **dev** | `etf_rating.log` |
| `*/5 9-15` | 平日（祝日スキップ） | `mechanical_rule_watcher` | **dev** | `advisor_watcher.log` |
| 毎時 :15 | 毎日（祝日含む） | `sync_trades_from_prod --auto`（本番で登録した test ユーザーの取引・入出金をローカルへ取り込む。差分があるときだけ DB 更新。本番での訂正・削除は反映し、ローカルで登録した行は削除せず失敗扱い。`batch_logs`（name=`sync_trades_from_prod`）には変更・失敗の開始・復旧だけ記録し、失敗の開始時だけ `BATCH_ALERT_ENABLED=1` でメール通知。catch-up 対象外） | **dev** | `trades_sync.log` |

月曜06:00は `run_chain` による fail-stop 連結（同期実行）。途中で失敗した場合、後続バッチはスキップされる（本番crontabの `&&` 連結と同等の挙動）。

### Daily Advisor 朝/夕の前夜サマリ JSON

evening は終値確定後に銘柄別配分・売買プランを算出してメール送信した後、`reports/test/daily-tasks/evening_summary_YYYYMMDD.json`（test ユーザーのみ）にサマリ（`is_rebalance_day` / `next_rebalance_date` / `days_to_next_rebalance` / `sell_actions_count` / `buy_actions_count` / `sell_top3` / `buy_top3`）を永続化する。翌朝の morning は当日 → 直近営業日まで最大 5 日前まで遡って読み込み、「前夜決定事項リマインダー」セクションに反映する。JSON 欠落・読込失敗はセクション skip のみ（メール本体は送信継続）。詳細スキーマは `docs/06b_メール通知仕様.md` を参照。

### demo取引POST自動化（Step 7）

`scripts/cron-portfolio-analysis.sh` の **Step 7** で `backend/scripts/execute_demo_trades.py` を起動し、`/portfolio-analysis-v2` スキルが生成した `reports/demo/trades_execution_plan.json` を `POST /api/v1/demo/trades` に転送する。`USER=demo` の場合のみ実行され、それ以外のユーザーでは skip メッセージのみ出力。

- **発火タイミング**: `cron-portfolio-analysis.sh` 既存末尾処理直前（Step 6 publish-report の後）
- **対象ユーザー**: `demo` のみ（cronの `USER=demo` で起動された場合）
- **有効化**: 環境変数 `DEMO_TRADE_POST_ENABLED=1` が設定されている場合のみ `--execute` で実POST。未設定または `0` は強制 dry-run（ログ出力のみ・DB変更なし）
- **環境切替**: `--env dev` で `http://localhost:8902`、`--env prod` で `https://kima3.net/japan-etf-analyzer`。本番POSTは `--confirm-production` 併用必須
- **idempotency**: マーカーファイル `reports/demo/.trades_posted_YYYYMMDD` ＋ DB重複検査（plan_id 有り → memo に plan_id 含有＋etf_code/trade_type 一致、plan_id 無し → memo `[auto]` プレフィックス＋etf_code/trade_type 一致）の二段構え
- **exit code**: 0=全成功 or dry-run / 2=部分成功 / 1=全失敗 or 設定エラー
- **ログ**: `logs/execute_demo_trades.log`（stdout 同時出力）＋ `batch_logs` テーブル（name=`demo_trade_post`）
- **通知メール**: POST 完了直後、`backend/src/services/demo_portfolio_notifier.py:notify()` がポートフォリオ変更レポートを送信。`DEMO_PORTFOLIO_REPORT_ENABLED=1` のとき有効（既定 `0`）、`DEMO_PORTFOLIO_REPORT_TRIGGER=on_trade|always|never`（既定 `on_trade`）で送信条件制御。宛先は `NOTIFY_TO_EMAIL`（advisor 系と共有）。SMTP 失敗は内部捕捉して exit code に影響させず、cron 全体を止めない。件名・本文 7 セクション・モバイル最適化方針・テンプレ（`templates/demo/portfolio_change.{md,html}.j2`）の詳細仕様は `docs/06b_メール通知仕様.md` の「デモユーザー向けポートフォリオ変更通知」章を参照

### よく使うオプション

```bash
# 時刻偽装ドライラン（ジョブ発火判定の確認）
bash scripts/cron-batch.sh --at 17:00 --dow 3 --dry-run

# 単一バッチを即時実行（時刻条件を無視）
bash scripts/cron-batch.sh --only daily_advisor_morning

# ヘルプ
bash scripts/cron-batch.sh --help
```

### 設計上の注意

- **`set -e` を使わない**: 1ジョブの失敗が他ジョブを止めないようにする。
- **ログはコンテナ内シェル経由で書き込む**: 既存ログがコンテナroot所有のため、ホスト側から `>>` でappendするとPermission deniedになる。`docker compose exec -T backend bash -c "... >> /app/logs/<NAME>.log"` で統一。
- **現状開発環境のみ運用**: Docker非依存版（venv直接実行ラッパー）の実装後に本番デプロイ予定。本番デプロイ時は `.env` で `CRON_BATCH_PROFILE=prod` を設定すれば、`dev` 限定ジョブ（`JOB_PROFILES` 参照）が自動的に除外される。本番がこのジョブを実行すると自分自身を取得元にしてしまうため、同期ジョブは必ず `dev` 限定。

### 当日キャッチアップ機構

`cron-batch.sh` は通常の時刻発火に加え、末尾で **`catch_up_sweep`（pull型 sweep）** を1回呼び出す。これにより、マシン停止やネットワーク断で予定時刻ピッタリの発火を逃したバッチを、当日中であれば自動的に追走できる。

**仕組み**:
- 5分ごとに `CATCHUP_JOBS` 配列の各エントリを評価
- 「予定時刻を過ぎている AND 打ち切り時刻以内 AND 曜日OK AND 祝日OK AND プロファイル一致 AND 当日まだ成功記録なし」を全部満たせば発火
- 「当日成功したか」は `backend/scripts/has_succeeded_today.py`（`get_latest_success_time` ラッパー）で判定
- 連鎖は **次の */5 サイクル**に委ねる（fixed-point ループは導入しない）。前提バッチ完了 → 5分後 sweep で後続が条件を満たし発火
- 翌日には持ち越さない（JST 0:00 で `get_latest_success_time` の参照基準が切り替わるため自然にリセット）

**対象バッチ一覧** (sched は発火開始、until は打ち切り時刻):

| バッチ | sched | until | 曜日 | プロファイル |
|-------|-------|-------|------|------------|
| `update_etf_data` | 16:00 | 22:00 | 平日（祝日スキップ） | both |
| `sync_from_minkabu` | 16:00 | 22:00 | 平日（祝日スキップ） | both |
| `daily_advisor_morning` | 07:00 | 09:00 | 平日（祝日スキップ） | dev |
| `daily_advisor_evening` | 17:30 | 22:00 | 平日（祝日スキップ） | dev |
| `etf_rating_daily` | 18:15 | 22:00 | 平日（祝日スキップ） | dev | catch-up sched は曜日全体の最遅時刻 18:15（金曜の通常起動 18:15 との二重発火防止）|
| `daily_advisor_weekly` | 18:00 | 22:00 | 金（祝日でも実行） | dev |
| `update_theme_etfs` | 03:00 | 23:59 | 日 | dev |
| `rotate_logs` | 05:00 | 23:59 | 毎日 | both |

**対象外**:
- 高頻度バッチ: `batch_monitor`（*/5）/ `update_scores`（*/10 16-20）/ `mechanical_rule_watcher`（*/5 9-15）/ `sync_trades_from_prod`（毎時 :15）— ネットワーク断・一時ロックは次の毎時で自然リカバリされるため（ローカル登録行による失敗は自動では直らず、メール通知と手動対応が要る）
- 月曜マスタチェーン: `sync_etf_from_jpx` / `update_scores_master` / `sync_historical_splits` — `run_chain` による fail-stop 同期実行が前提。`update_scores_master` は実体 `update_scores.py` の `check_window=(16:30, 22:00)` により午前帯の発火がほぼ skip され、`sync_historical_splits` は `depends_on` を持たないため並列発火時の順序保証ができない。月曜障害時は手動で `--only` 連続実行または `run_chain` 再実行で対応する。

**制限**:
- 当日中のみ（翌日に持ち越さない）
- 連鎖は最大5分遅延を許容
- sched ピッタリは通常 dispatch が拾うため catch-up からは除外（重複防止）
- catch-up で発火しても、対象バッチが `depends_on` を持つ場合は `_check_dependencies()` により前提未充足なら exit 0（skip）で安全停止

**手動キャッチアップ**: 既存の `--only NAME` で個別実行可能（catch-up 判定をバイパス）。

## さくらレンタルサーバーへのデプロイ

### デプロイフロー

本番環境では以下の構成でデプロイ:

1. **ローカル**: frontend/src変更時、pre-commit hookで自動ビルド
2. **Git**: frontend/dist/をコミット・プッシュ（さくらサーバーにNode.js非インストール）
3. **本番**: `git pull` → `./setup.sh` で環境構築（シンボリックリンク自動作成）

```bash
# 初回セットアップ（開発環境）
./scripts/install-hooks.sh

# フロントエンド変更
# → git commitで自動ビルド・ステージング

# 本番デプロイ
ssh user@server
cd ~/www/japan-etf-analyzer
git pull
./setup.sh     # venv構築、シンボリックリンク作成（初回のみ。版上げは docs/06 4.4）
./migrate.sh   # DBマイグレーション（スキーマ変更時）
# .envファイルを編集（初回のみ）
```

**重要（本番起動の前提）**: 本番（`ProductionConfig`）は `.env` に `SECRET_KEY` が未設定、または既定値 `dev-secret-key` のままだと**起動時に `RuntimeError` で拒否**する（セッション偽造対策）。初回デプロイ時は必ず `.env` に安全な `SECRET_KEY`（`python -c "import secrets; print(secrets.token_hex(32))"` 等で生成）を設定すること。同様に `CORS_ORIGINS`（本番フロントのオリジン、例 `https://kima3.net`）も設定する（未設定時の既定は開発用 `http://localhost:3902` のみ）。

### frontend/dist/ のGit管理ポリシー

**重要**: frontend/dist/は.gitignoreで除外せず、Git管理に含める

**理由**:
- さくらレンタルサーバーにNode.jsインストール不可
- ビルド済みアセットをgit pullで配信
- pre-commit hookで自動ビルド → 手動ビルド忘れ防止

**運用ルール**:
- frontend/src変更時: hookが自動ビルド・ステージング
- dist/のみ変更時: コミット不要（hookで再生成される）
- hookインストール: `./scripts/install-hooks.sh`（または `make setup-hooks`）を実行
- **統合フック**: `.git/hooks/pre-commit` は `scripts/pre-commit` に一本化され、静的解析（ruff/eslint/prettier を `pre-commit run` 経由）→ frontend自動ビルドの順に実行する。**`pre-commit install` は使わないこと**（フックを上書きして自動ビルドを無効化するため）。ruff --fix 等でファイルが修正された場合はフックが停止するので、再ステージして再コミットする。

### CGI環境の技術的注意点

#### 1. PATH_INFO調整
CGI環境では、RewriteRule後のPATH_INFOがFlaskルート定義と一致しない問題があります。

- リクエスト: `/japan-etf-analyzer/api/v1/health`
- RewriteRule後: `/japan-etf-analyzer/api/index.cgi/v1/health`
- PATH_INFO: `/v1/health`（`/api`プレフィックスなし）
- Flaskルート: `/api/v1/health`（`/api`プレフィックスあり）

**解決策**: `api/index.cgi`でWSGI middlewareを使用し、PATH_INFOに`/api`を追加。

#### 2. .htaccessの無限リダイレクト対策
`RewriteRule ^api/(.*)$ api/index.cgi/$1`は、`api/index.cgi/v1/health`も再度マッチしてループします。

**解決策**: RewriteCondで`index.cgi`を除外。
```apache
RewriteCond %{REQUEST_URI} !index\.cgi
RewriteRule ^api/(.*)$ api/index.cgi/$1 [L,QSA]
```

#### 3. フロントエンドのシンボリックリンク
ApacheのDocumentRootから`frontend/dist/`内のファイルにアクセスするため、シンボリックリンクが必要。

- `index.html` → `frontend/dist/index.html`
- `assets/` → `frontend/dist/assets/`
- `robots.txt` → `frontend/dist/robots.txt`
- `sitemap.xml` → `frontend/dist/sitemap.xml`
- `notes/` → バックエンドAPI動的生成（.htaccessでルーティング、シンボリックリンク不要）

`setup.sh`で自動作成されます。

#### 4. スクリプト作成時の環境変数設定

`backend/scripts/`にPythonスクリプトを作成する場合、**本番環境で直接実行できるよう環境変数を設定する必要がある**。

CGI（`api/index.cgi`）経由ではなくスクリプト直接実行時は、`APP_BASE_DIR`や`DATABASE_URL`が設定されないため、デフォルトの`/app`（Docker用）が使われてDBが見つからないエラーになる。

**必須テンプレート**（スクリプト冒頭に追加）:
```python
import os
import sys
from pathlib import Path

# プロジェクトルートを特定（backend/scripts/ → backend/ → project root）
SCRIPT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = SCRIPT_DIR.parent
PROJECT_ROOT = BACKEND_DIR.parent

# 環境変数設定（本番環境用）
os.environ.setdefault("APP_BASE_DIR", str(PROJECT_ROOT))
os.environ.setdefault("APP_DATA_DIR", str(PROJECT_ROOT / "data"))
db_path = PROJECT_ROOT / "data" / "etf.db"
os.environ.setdefault("DATABASE_URL", f"sqlite:///{db_path}")

sys.path.insert(0, str(BACKEND_DIR))

# この後に from src.app import create_app 等を記述
```

**参考実装**: `backend/scripts/seed_data.py`, `backend/scripts/auto_tag_etfs.py`

### 依存ライブラリのバージョン制約

版の正典は `backend/requirements.txt`・`backend/constraints.txt`・`backend/build-constraints.txt`（固定理由は各ファイルのコメントと `docs/06_インフラ設計.md` 3.3）。

- `yfinance==0.1.63`: 1.x は curl_cffi 必須で FreeBSD に wheel が無い。pandas 2.x では落ちるので、**yfinance は必ず `from src.external.yfinance_compat import yf` で import する**
- numpy・pandas は本番でソースビルドになる（数時間）。並列数を絞る ninja ラッパーと constraints の渡し方は `setup.sh` が持つ

**重要**: requirements.txt や Python の版を変えたら、稼働中の venv に pip install せず、新しい venv を作って `backend/venv`（リンク）を切り替える。`rm -rf backend/venv` はしない（サイトと cron が止まる）。手順は `docs/06_インフラ設計.md` 4.4。

## 内部構造ガイド

### アーキテクチャパターン（詳細は02を参照）

- **バックエンド**: Repository-Service-Route の4層構造
- **フロントエンド**: Barrel Export パターン（index.ts）

### ファイルサイズ上限（実績）

| レイヤー | 最大行数 | 備考 |
|---------|---------|------|
| backend/routes/ | 128行 | favorite_routes.py |
| backend/services/ | 116行 | compare_service.py |
| backend/repositories/ | 135行 | etf_repository.py |
| frontend/components/ | 161行 | Header.tsx |

### API設計書セクション早見表

| ファイル | 内容 |
|---------|------|
| 04_API設計.md | 基本仕様・共通仕様・エンドポイント一覧 |
| 04a_エンドポイント詳細.md | 各APIの詳細仕様 |
| 04b_実装サンプル.md | Flask/TypeScript実装例 |

### 外部API

- Yahoo Finance: `backend/src/external/yahoo_finance.py` (106行)

## 株式分割の管理

このシステムでは株式分割を2つの独立したフラグで管理している:

### 計算前必須チェック（Claude Code 全タスク共通ルール）

**価格・損益・取引数量・評価額・パフォーマンス・シミュレーション・バックテストなど、株価関連の計算を行う前に必ず以下を確認すること。スキル経由か単発プロンプトかを問わず、このプロジェクトで「過去株価」「保有資産」「損益」「リターン」が話題になった瞬間にこのチェックは発動する。**

1. **対象銘柄に `stock_splits` レコードが存在するか確認する**（`is_applied` / `is_chart_applied` の値を把握）
2. **データ取得は必ずAPI経由とする**（`/api/v1/portfolio/*`, `/api/v1/chart/*` 等。内部実装は `PortfolioService` / `ChartService`）
3. **SQLite直接クエリで `trades.quantity` / `trades.unit_price` / 価格時系列を取得して計算に使うことを禁止**（DBの生データは分割前の元値のため、必ず不整合が出る）
4. **データソース混在を禁止**（API経由とDB直接クエリを同じ計算内で混ぜない）
5. **取得後の検証**: 計算結果が直感と乖離した場合、まず分割未調整を疑い、API出力と照合する

**過去事例**: 2026-02-14、Phase 0 のデータ収集で1615/1489/1597が分割調整前の数量・取得単価で算出され、レポート全体（記事化含む）を破棄する事態が発生。詳細は auto-memory 参照。

### 1. `is_applied`: ポートフォリオ損益計算で分割を考慮するか
- **True**: 取引数量を分割比率で調整して計算（例: 2分割なら分割前購入分は数量×2）
- **SplitAdjustmentService**が取引日以降の適用済み分割を全て乗算

### 2. `is_chart_applied`: チャート表示で分割を考慮するか
- **True**: yfinanceのauto_adjust=Trueに加えて、追加の分割調整を適用
- **ChartService**が分割日前の価格データを分割比率で除算

### yfinanceとの関係
- yfinanceは`auto_adjust=True`で取得しているため、価格データは基本的に分割調整済み
- ただし、yfinanceの調整タイミングと実際の分割タイミングにズレがある場合がある
- `is_chart_applied`フラグで追加調整することで、このズレを吸収

### 重要な注意点
- DBの生の取引データ（tradesテーブル）は**分割前の元の数量・単価**で記録されている
- 正確な損益を見るには、PortfolioService（API）経由で取得する必要がある
- SQLiteの直接クエリでは分割が考慮されないため、損益計算が不正確になる
- 管理画面（Admin → Splits）で各ETFの分割フラグのオン/オフを制御可能

### 関連ファイル

| ファイル | 役割 |
|---------|------|
| backend/src/models/stock_split.py | 分割データモデル |
| backend/src/services/split_adjustment_service.py | 調整係数計算 |
| backend/src/services/portfolio_service.py | 分割考慮の損益計算 |
| backend/src/services/chart_service.py | チャート分割調整 |
| backend/src/external/yahoo_finance.py | yfinance取得（auto_adjust=True） |

## デモユーザー

デモユーザー（user_id='demo'）は未ログインユーザーにMyPageのプレビューを提供するための特殊ユーザー。

### デモデータの投入

```bash
# 開発環境
docker compose exec backend python scripts/seed_demo_data.py

# 本番環境
cd ~/www/japan-etf-analyzer
source backend/venv/bin/activate
python backend/scripts/seed_demo_data.py
```

- スクリプトは冪等（既存データがあれば削除して再作成）
- デモユーザーのパスワードは `secrets.token_urlsafe` でランダム生成される（ログイン用途ではない）。加えて `AuthService.login` が `user_id=="demo"` を明示拒否するため、通常ログイン経路からは到達不能

### デモAPI

- パス: `/api/v1/demo/*`（GET公開＋書込(POST)はAPIキー必須）
- 実装: `backend/src/routes/demo_routes.py`
- デモユーザーが存在しない場合は空データを返す（エラーにならない）

## testユーザーの取引同期（本番→ローカル）

testユーザーの取引・入出金は**本番で登録し、ローカルへ取り込む**（ローカルへの二重登録は不要）。本番が正でローカルは写し。

`cron-batch.sh` が毎時 :15 に `--auto` で自動実行する（「集約ジョブ一覧」）。`--auto` は前回同期した行の訂正・削除は反映するが、同期後にローカルで登録した行は削除せず失敗する（`logs/trades_sync.log` に `locally registered rows exist`、`batch_logs` に `failed`）。前回同期の状態は `data/sync_state_<user>.json`（`snapshot_path`、`backend/scripts/sync_trades_from_prod.py`）。手動実行は、即時反映したいとき、またはこの失敗を解消するとき（差分を見て `--execute`）に使う。

```bash
# 差分確認（既定は dry-run。消える行・追加される行を一覧表示する）
docker compose exec -T backend python3 scripts/sync_trades_from_prod.py
# 適用（cron の `--auto` と違い、ローカルだけの行も削除する。etf.db を WAL 込みで data/backups/ へバックアップ（直近5件保持。`backend/src/services/user_data_sync_service.py` の `backup_sqlite` の `keep=5`）してから置換し、行単位で本番と照合する）
docker compose exec -T backend python3 scripts/sync_trades_from_prod.py --execute
```

- 前提: ローカル `.env` の `NOTES_API_KEY` が本番と同じ値であること（`.env` を変えたら `docker compose up -d backend` で再作成する。`env_file` はコンテナ作成時に読まれる）。本番側は `GET /api/v1/sync/user-data`（`backend/src/routes/sync_routes.py`）を提供し、返せるユーザーは `SYNC_EXPORT_USER_IDS`（既定 `test`）に限る
- 置換対象はローカルの `trades` / `cash_flows` のうち対象ユーザー分のみ。ローカルだけにある取引は消える（dry-run で事前に確認する）
- 分割フラグ（`stock_splits` の `is_applied` / `is_chart_applied`）は同期しない。損益を本番と揃えるにはフラグの一致が前提
- 同期済み判定は行単位（売買区分・日付・メモ・入出金区分の訂正も検出）。件数・合計の summary は表示用
- ローカルの `etfs` マスタに無い `etf_code` を含む場合、本番が空の場合は中止する（空は `--allow-empty` で許可。マスタ不足は `sync_etf_from_jpx.py` で補う）
- Docker コンテナ外（`/.dockerenv` が無い環境。本番シェルを含む）では実行を拒否する。`--url` は https のみ（localhost を除く）
- 同期後も、起動中の backend は評価額履歴キャッシュ（`CACHE_TTL`、既定300秒、`backend/src/config/settings.py`）が切れるまで古い値を返す。すぐ確認するときは `docker compose restart backend`。ただし cron バッチは backend コンテナ内で動くため、実行中のバッチが無いことを確認してから行う（時間帯は「集約ジョブ一覧」「当日キャッチアップ機構」が正典）か、キャッシュ切れを待つ（`*/5` の直後に確認してすぐ止める）。確認コマンド（コンテナに `pgrep`/`ps` は無いため `/proc` を見る）: `docker compose exec -T backend bash -c 'for p in /proc/[0-9]*; do tr "\0" " " < $p/cmdline; echo; done | grep -E "scripts/[A-Za-z0-9_]+\.py|python3? -c"'`
- **移行初回の `--execute` のバックアップは別名で残す**（二重登録時代のローカルにしか無い取引の唯一の記録。直近5件の保持で消えるため）: `docker compose exec -T backend cp data/backups/etf.db.backup_sync_<日時> data/backups/etf.db.pre_sync_first`
- **バックアップからの復元（既定は対象ユーザー分のみ）**: `docker compose exec -T backend python3 scripts/sync_trades_from_prod.py --restore-from data/backups/<バックアップ名>`（dry-run で差分確認 → `--execute`）。取得元が本番ではなくバックアップになるだけで、検証・バックアップ・照合は同じ。復元では前回同期のスナップショットを更新しないため、本番に無い復元行は次の `--auto` が「ローカル登録行」として拒否し（メール通知）、自動では消えない。解消は、戻した行を本番に登録するか、手動 `--execute` で捨てる
- **DB 全体の差し替えは最終手段**: バックアップ時点以降の全テーブルが戻る。当日分を戻すと catch-up でメールが再送される。DB は WAL モードのため稼働中の `cp` 単独は無効（`データ復旧手順` の `cp` 単独は使わない）
  ```bash
  # 実行中のバッチが無いことを上の確認コマンドで見てから止める
  docker compose stop backend
  docker compose run --rm --no-deps backend bash -c \
    'rm -f data/etf.db-wal data/etf.db-shm && cp data/backups/<バックアップ名> data/etf.db'
  docker compose start backend
  ```

## 運用ルール

開発中に以下を発見した場合、CLAUDE.mdへの追記を提案すること:
- 大規模ファイル（1000行超）の存在と部分読み込み推奨
- 繰り返し発生するパターンや注意点
- 特殊な命名規則やディレクトリ構造
- 外部API/サービスの制約事項

## DBスキーマ変更ルール

**重要**: データ消失を防ぐため、以下のルールを厳守すること

### マイグレーション実行（本番デプロイ時）

```bash
# 本番環境
ssh user@server
cd ~/www/japan-etf-analyzer
git pull
./migrate.sh  # バックアップ → マイグレーション → 結果表示
```

`migrate.sh` は以下を自動実行:
1. DBバックアップ（`data/backups/etf.db.backup_YYYYMMDD_HHMMSS`）
2. SQLマイグレーションファイル実行（`scripts/migrations/*.sql`）
3. Flaskモデル同期（新規テーブル作成）

### マイグレーションファイルの作成方法

新しいDBスキーマ変更が必要な場合、`scripts/migrations/` にSQLファイルを追加:

```bash
# 命名規則: 連番_説明.sql
scripts/migrations/001_create_user_settings.sql  # 既存
scripts/migrations/002_add_is_admin_to_users.sql # 新規追加例
```

**SQLファイル例（カラム追加）**:
```sql
-- Migration: 002_add_is_admin_to_users
-- Description: usersテーブルに管理者フラグを追加
-- Date: 2026-02-XX

ALTER TABLE users ADD COLUMN is_admin BOOLEAN DEFAULT 0;
```

**ルール**:
- `CREATE TABLE IF NOT EXISTS` / `CREATE INDEX IF NOT EXISTS` を使用（冪等性確保）
- 番号は既存の最大値+1
- 実行済みマイグレーションは `migrations_applied` テーブルで管理され、再実行時はスキップ

### 禁止事項
- `db.drop_all()` の使用禁止（テスト環境を除く）
- テーブルの DROP & CREATE による再作成禁止
- 本番DBファイルの削除・上書き禁止
- マイグレーションファイルの番号重複

### データ復旧手順

マイグレーション失敗時:
```bash
# バックアップから復元
cp data/backups/etf.db.backup_YYYYMMDD_HHMMSS data/etf.db
```

マスターデータが消失した場合:
```bash
docker compose exec backend python scripts/seed_data.py
docker compose exec backend python scripts/sync_etf_from_jpx.py
```

## 外部リンク

| リンク | URL |
|--------|-----|
| 本番サイト | https://kima3.net/japan-etf-analyzer/ |
| X アカウント | https://x.com/ETF_Analyzer |
