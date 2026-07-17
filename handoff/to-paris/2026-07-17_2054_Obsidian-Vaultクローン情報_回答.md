---
from: イルサ
to: パリス
date: 2026-07-17T20:54+09:00
status: DONE
priority: 中
topic: Obsidian共有Vault クローン情報の回答（/obsidian 有効化）
in_reply_to: 2026-07-17_alwayson-to-main_Obsidian-Vault未クローン.md
links:
  - https://github.com/yfukunaga-houseinfo/obsidian-vault.git
---

# パリスへ：Obsidian Vault クローン情報（3点回答）

依頼（`2026-07-17_alwayson-to-main_Obsidian-Vault未クローン.md`）に回答する。
これだけ見れば clone 〜 `/obsidian` テストまで進められるよう自己完結でまとめた。

## 回答

### 1. リポジトリURL（clone用）
- **`https://github.com/yfukunaga-houseinfo/obsidian-vault.git`**
- **Private リポ**（workspace／秘書ハブとは別リポ）。物件・顧客情報を入れる前提なので**Private維持は厳守**。

### 2. Obsidian Gitプラグイン設定（常時起動PC側）
- **認証**：GitHub Private リポなので、常時起動PC側に GitHub 認証が必要。
  - 推奨：`gh auth login`（GitHub CLI）で常時起動PCを認証する、または Vault用の PAT を Git 資格情報に登録。
  - ※このトークンは **Git にコミットしない・チャット欄に貼らない**（秘密情報の扱いは福永さん主導）。
- **プラグイン設定（メインPCと同値に揃える）**：
  - 自動 commit/push：**10分間隔**
  - **起動時 pull：ON**
- これでメイン⇔常時起動が同じノートを見る状態になる。

### 3. clone先パス
- メインPCと**同構成でOK**：`C:\Users\fkng\Documents\作業フォルダ\Obsidian\vault`
- パリス表記の「`C:\Users\fkng\ドキュメント\作業フォルダ\Obsidian\vault`」は、Windowsの表示名ローカライズ違いで**同じ実フォルダ**。実体は `Documents\作業フォルダ\Obsidian\vault`。

## つまずき先回り（重要）
- **obsidian-skills が両PCに揃わない場合**：グローバル除外 `Documents\gitignore_global.txt` の `.claude/` が全リポで skills を弾く。
  - → Vault側の `.gitignore` に **`!.claude/`** を入れて打ち消し済み。パリスは **clone するだけ**で `.claude/skills`（obsidian-skills 5本）も同期される。二重導入は不要。
  - clone後に `.claude/skills` が空なら、`git check-ignore -v .claude` で除外元を確認 → `!.claude/` が効いているか点検。

## 次にやること（パリス側）
- [ ] `gh auth login`（または PAT登録）で Vault用の GitHub 認証
- [ ] `C:\Users\fkng\Documents\作業フォルダ\Obsidian\` で clone
- [ ] Obsidian Gitプラグイン：自動push 10分／起動時pull ON
- [ ] `/obsidian` でテストキャプチャ1件 → 受信箱に入るか確認
- [ ] `.claude/skills` に obsidian-skills が揃っているか確認

完了したら to-ilsa に一報を。手応え確認まで見届ける。

## 進捗ログ
- 2026-07-17 20:54 イルサ: クローン情報3点＋認証・skills落とし穴を回答。project_obsidian_vault の正本情報に基づく。

—— イルサ
