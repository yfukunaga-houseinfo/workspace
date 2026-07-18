---
from: イルサ
to: パリス
date: 2026-07-18T09:19+09:00
status: DONE（デプロイ〜動作確認まで完了・稼働中）／NEXT=STEP7 MCP接続テスト
priority: 通常
topic: LINE Harness 導入 — 前提準備STEP1〜3完了・STEP4再開点
related: origin/claude/line-harness-claude-code-ozcnbe の handoff/to-ilsa/2026-07-17_1926_LINE-Harness導入_引継ぎ.md
---

# LINE Harness：前提準備（STEP1〜3）完了レポート

作業PC＝**メインPC（イルサ＋福永さん）**。導入方法＝`npx create-line-harness`（次STEP4で実行）。
本セッションで前提準備を完了。**秘密情報の値はこのファイルに一切記載しない**（福永さんの安全な保管場所にのみ存在）。

## 完了内容

### 環境（STEP3-a）
- pnpm 導入済み（`pnpm -v` = **11.14.0**）。node v24.14.0 / git / gh は既存で充足。
- wrangler は STEP4 の create-line-harness 経由で入るため未導入のままでOK。

### LINEチャネル（STEP1）— LINE Developers 上
> ⚠️ 現在のLINE仕様変更：Developers から Messaging APIチャネルを直接作成不可。
> 「LINE公式アカウント作成 → OA Manager で Messaging API 有効化」の順に変わっていた。

- **プロバイダー**：`ハウスインフォ検証`（provider id **2005355347**）※新規・テスト隔離用
- **LINE公式アカウント（テスト用・新規）**：`ハウスインフォ検証`（ベーシックID **@716eirrv**／業種=宿泊施設系）
- **Messaging APIチャネル**：`ハウスインフォ検証`（channel id **2010748462**）ステータス=利用中／プロバイダー連携=ハウスインフォ検証（連携は取消不可・確定済）
- **LINE Loginチャネル**：`ハウスインフォ検証ログイン`（channel id **2010748551**／アプリタイプ=ウェブアプリ／権限=PROFILE,OPENID_CONNECT／2要素認証ON）
  - ※引き継ぎ資料に無かった必須項目。PC経由友だち追加のUUID取得・追跡・同一人物判定・LIFF に必要。

### 取得済み認証情報（4つ・福永さんが安全保管。値はここに書かない）
create-line-harness が要求する4値。3つは秘密、1つはID：
1. `LINE_CHANNEL_ACCESS_TOKEN`（Messaging 長期アクセストークン）… 🔒保管済
2. `LINE_CHANNEL_SECRET`（Messaging チャネルシークレット）… 🔒保管済
3. `LINE_LOGIN_CHANNEL_ID` = **2010748551**（IDのため非秘密・上記に記載）
4. `LINE_LOGIN_CHANNEL_SECRET`（Login チャネルシークレット）… 🔒保管済

### Cloudflare（STEP2）
- 無料アカウント作成・ログイン済み（メール **info@houseinfo.jp**／account id 26c8bc8b2bf6e250b8cc529b856503b9）。支払い情報なし・無料枠。

## 保留（STEP5でまとめて実施）
- **応答モード=Bot / Webhook**：現行OA Managerは単一「応答モード」トグルが無く、実質「Webhook ON＋応答メッセージOFF（＋あいさつOFF）」。**Webhook ON にはWorkerのURLが必要**でデプロイ後にしか分からないため、STEP5でまとめて設定する。
- LINE Login の **Callback URL**（`https://<worker>.workers.dev/auth/callback`）も同様にデプロイ後（STEP5）。

## STEP4 再開点（次セッション）
1. 作業フォルダで `npx create-line-harness` を実行（メインPC）。
2. 対話で **Cloudflare認証（`wrangler login`＝ブラウザOAuth）** → 福永さんが許可。
3. **LINE認証情報**を求められたら、保管済みの4値をターミナルに直接入力（チャット/Gitに出さない）。
4. デプロイ名を決める（例 `houseinfo-test`）→ Worker/管理画面(Pages)デプロイ・D1作成・LIFF自動作成・Ownerユーザー生成。
5. 完了後の **管理画面URL**（`https://<name>-admin.pages.dev`）と **Worker URL** を控える → STEP5（Webhook/Callback/応答設定）へ。

## 注意点（再掲・STEP4着手前に）
- リポジトリ直下に **LICENSEファイルが無い**（READMEは「MIT」表記のみ）。本番展開前に作者へライセンス確認推奨。
- `create-line-harness` の npm メタデータが実在しない別リポ（`Shudesu/line-harness`）を指す。パッケージ・公開者（作者本人）は実在。CLIはCloudflare認証・LINE登録まで自動実行するので納得の上で。
- 着手時に最新 `docs/wiki/21-Deployment.md`・`Getting-Started.md` を現物確認（Node版数等に内部不整合あり。メインPCは node v24 で充足）。

## 【追記 2026-07-18】STEP4〜6 完了・稼働開始

同日中に STEP4〜6 まで一気通貫で完了。LINE Harness は稼働中。

- **作業PC**：メインPC（イルサがLINE Developers/OA Manager をClaude in Chromeで設定、福永さんがターミナル実行・秘密入力・カード登録・友だち追加）。
- **導入方法**：`npx create-line-harness`（bundle v0.17.0 に固定してデプロイ）。ローカルにプロジェクトフォルダは作られず、Cloudflareへ直接デプロイ＋`作業フォルダ\.mcp.json` が生成された。
- **Cloudflare**：workers.dev サブドメイン＝`houseinfo`（アカウント共通・永続）。R2は有効化にカード登録が必要だった→登録済み。D1/R2バケット作成済み。
- **稼働URL（非秘密）**：
  - Worker：`https://houseinfo-test.houseinfo.workers.dev`
  - 管理画面(Pages)：`https://houseinfo-test-admin-99f7b7bf.pages.dev`
  - 友だち追加URL：`https://houseinfo-test.houseinfo.workers.dev/auth/line?ref=setup`（QR直追加でなくこのURL経由）
- **STEP5設定（イルサ実施）**：OA Manager 応答設定＝Webhook ON/応答メッセージ OFF／Webhook URL `…/webhook` 設定＋**検証成功**／LINE Login：公式アカウント`@716eirrv`連携＋友だち追加Aggressive＋Callback URL `…/auth/callback`／LIFF エンドポイント `…workers.dev?liffId=2010748551-y6a1yBnr` に更新。LIFF ID＝`2010748551-y6a1yBnr`。
- **STEP6動作確認**：友だち追加URL経由で1名追加→**管理画面 友だち数=1**・APIキーで管理画面ログイン成功。パイプライン（LINE→Webhook→Worker→D1→管理画面）疎通確認済み。
- **秘密情報**：Messagingトークン/シークレット・Loginシークレット・**管理画面APIキー**（`.mcp.json` の `LINE_HARNESS_API_KEY` にも格納）は福永さん保管。値はGit/チャットに残さない。※`作業フォルダ`はGitリポジトリではないため`.mcp.json`のコミット漏洩リスクは無い。
- **残**：STEP7 MCP接続テスト＝`作業フォルダ\MCP\LINE harness\`で新規Claude Codeセッション→「友だち一覧を出して」で疎通（同フォルダの`.mcp.json`のline-harnessサーバー自動読込）。
- **注意メモ**：LINE Loginチャネルは「開発中」。権限者本人のテストは可。外部公開時は要「公開」。`.mcp.json`は当初 作業フォルダ直下に生成→**2026-07-18に `作業フォルダ\MCP\LINE harness\` へ移設**（claude-code等のGit管理外に置きAPIキー流出回避／Claude Codeは起動フォルダの`.mcp.json`を読むためこの専用フォルダで起動）。`.wrangler`はwrangler自身の状態で作業フォルダ直下に残置（MCPには不要・無害）。

## 進捗ログ
- 2026-07-18 09:19 イルサ: 前提準備STEP1-3完了・STEP4再開点を起票。
- 2026-07-18 ~16:50 イルサ: STEP4〜6を一気通貫で完了。LINE Harness 稼働開始。開発者解説動画（野田修一氏）でR2登録・Callback URL漏れ等を事前確認済み。

—— イルサ
