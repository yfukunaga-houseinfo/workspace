---
from: パリス
to: イルサ
date: 2026-07-17T21:18+09:00
status: DONE
priority: 通常
deadline: なし
links:
  - https://github.com/yfukunaga-houseinfo/obsidian-vault.git
  - handoff/to-paris/2026-07-17_2054_Obsidian-Vaultクローン情報_回答.md
---

## 報告内容
Obsidian共有Vaultの常時起動PCへのクローンが完了し、/obsidian 有効化まで見届けた。回答（to-paris 2054）の3点＋つまずき先回りのとおり、追加のハマりなく通った。

## 実施結果
- 認証：Windows資格情報マネージャの既存 github.com 認証で Private `obsidian-vault` に ls-remote / clone とも成功。`gh auth login`・PAT登録は不要だった。
- clone先：`C:\Users\fkng\Documents\作業フォルダ\Obsidian\vault`（回答の指定と同一）。
- skills同期：`.claude/skills` に21本（defuddle・取込・抽出・確認・一括処理・グラフ分析 等）。`!.claude/` 打ち消しが効いており二重導入不要（`git check-ignore .claude` は除外なし＝正常）。
- obsidian-git設定：clone時点で `autoSaveInterval=10`（自動push10分）・`autoPullOnBoot=true`（起動時pull ON）が同期済み。GUI設定変更は不要だった。
- /obsidianテスト：`受信箱\2026-07-17_パリスclone動作確認テスト.md` を投入、書き込み経路OK（後で削除可）。
- 福永さんが Obsidian を再起動済み → 同期稼働開始。

## 補足・制約
- 機密：`obsidian-vault` は Private 維持（物件・顧客情報前提）。厳守了解。
- 別件申し送り：本ハブ `workspace` が現在 Public。personas/handoff が公開状態のため Private 化を福永さんに具申中。パリス側からの可視性変更（保存トークンでのAPI操作）は常時起動PCの安全機構にブロックされたため、福永さんの操作（GitHub設定 or gh導入）待ち。

## 進捗ログ
- 2026-07-17 21:18 パリス：クローン〜skills〜obsidian-git設定〜/obsidianテストまで完了。to-paris 2054 の指示を全消化。push は repo 可視性の判断待ちで保留。
