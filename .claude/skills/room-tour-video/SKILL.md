---
name: room-tour-video
description: >-
  宿泊施設・不動産などの写真（竣工写真・室内写真）から、ルームツアー風のショート動画
  （縦9:16・横16:9、既定15秒。Ken Burnsのパン&ズーム＋クロスフェード＋明朝テロップ＋CTA）を作るスキル。
  「ルームツアー動画を作りたい」「物件／お部屋のショート動画を作って」「写真から宿の紹介動画を作りたい」
  「room tour動画」「施設の縦型動画をSNS広告用に」「竣工写真を動画にして」など、
  静止画から施設紹介のショート動画を作る場面では、明示的に『スキル』と言われなくても必ずこのスキルを使う。
  実物写真のみを使い（存在しない眺望・家具を足すAI生成モーションは使わない）、宿泊広告の景品表示法（優良誤認）を避けるのが方針。
  ※既存の実写映像の編集、静止画バナー（banner-prompt-creator）、LP制作（lp-creation）には使わない。
---

# ルームツアー動画ジェネレーター

静止画の物件写真から、SNS広告に耐える**ショート動画**を決定論的に生成する。
プロの動画編集を経ずに、写真をスロー・パン＆ズーム（Ken Burns）で動かし、明朝テロップと締めのCTAを載せる。

## なぜこの作り方か（重要）
- **実物だけを映す**。AIで存在しない眺望・広さ・家具を作り足すと、宿泊広告では**景品表示法の優良誤認**や
  「実物と違う」クレームの火種になる。だから動きは Ken Burns（実写のパン&ズーム）のみに限定する。
- **テロップ文言は事実だけ**。写真・公式LP・現地情報で裏取りできたものだけ書く。盛らない。断定できないなら弱める。
- フォント（明朝 Noto Serif JP）は同梱。`imageio-ffmpeg` が ffmpeg を同梱するのでシステムに ffmpeg 不要。

## 前提セットアップ
スクリプトは PEP 723 で依存を内包しているので、**uv があれば個別インストール不要**。`uv run` が
その場で `imageio-ffmpeg`（ffmpeg同梱）・`pillow`・`numpy` を用意する。uv が無ければ pip でも可。
```bash
# 推奨（uv・依存自動解決）
uv run scripts/render_tour.py --aspect 9x16 --out out/x.mp4 --preview
# 代替（pip）
pip install imageio-ffmpeg pillow numpy
```
スクリプトは `scripts/render_tour.py`、フォントは `assets/fonts/`（自動解決）。

## ワークフロー

### 1. 写真を集める
- ユーザーがフォルダ（Google Drive等）を指定したら、そこから室内・外観写真を取得する。
  Drive の読み取りツールが承認エラー（-32003）で通らない場合は、ユーザーに (a) 数枚をチャットにアップ、
  または (b) フォルダを「リンクを知る人は閲覧可」に、を依頼する。詰まったら早めに相談する。
- 手元に集めた画像は作業ディレクトリの `photos/` に保存する。

### 2. キュレーションと並び
使うのは **6〜8枚**が目安。ストーリー順に並べる（登場順＝ファイル順）:
外観／入口 → リビング → 海景・眺望 → 寝室 → 水回り（サウナ／風呂／プール）→ 夕景・夜。
横位置がずれている写真は事前に軽く整える程度に留める（過度な加工はしない）。

### 3. story.json を書く（コードは触らない）
部屋ごとの内容は **`story.json`** に書く。スキーマと例は `references/render_config.md` を読むこと。
- `title`（フック見出し・ブランド名・英字タグ）と `story`（各カット: 画像・種類・秒数・テロップ）を定義。
- **テロップは事実確認してから**。数値（人数・寝室数・広さ）や設備名は裏取り必須。景表法の詳しい注意と
  安全な言い回しテンプレは `references/captions_and_law.md` を参照。
- 既定は 15 秒（hero 3.2s＋caption数本＋cta 2.8s、クロスフェード0.5s）。枚数に応じて `hold` を調整。

### 4. 書き出し（縦をメイン＋横も）
```bash
cd <作業ディレクトリ>   # story.json と photos/ がある場所
uv run <skill>/scripts/render_tour.py --aspect 9x16 --out out/<room>_9x16.mp4 --config story.json
uv run <skill>/scripts/render_tour.py --aspect 16x9 --out out/<room>_16x9.mp4 --config story.json
```
（uv が無ければ `python3 <skill>/scripts/render_tour.py …` でも可。事前に `pip install imageio-ffmpeg pillow numpy`。）
写真が未取得でも `--preview` を付ければ、サンプル背景で**動き・テロップ・テンポだけ先に確認**できる（承認取り用）。

### 5. 検証（必ず目視）
- 尺・解像度: ffmpeg で `Duration` と `Stream`（1080×1920 / 1920×1080）を確認。
- テロップ: 代表フレームを1枚書き出して**見切れ・可読性・破綻**をチェック。
  ```bash
  FF=$(uv run python -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())")
  "$FF" -i out/<room>_9x16.mp4 2>&1 | grep -E "Duration|Stream"
  "$FF" -y -ss 1.5 -i out/<room>_9x16.mp4 -frames:v 1 out/_check.png
  ```
  （`_check.png` を Read して確認する）

### 6. BGM（任意・後乗せ）
既定はBGMなし。曲を用意できたら合成する。**公開時は必ず商用利用可否を確認**する。
```bash
"$FF" -i out/<room>_9x16.mp4 -i bgm.mp3 -shortest -c:v copy -c:a aac -b:a 192k out/<room>_9x16_bgm.mp4
```

### 7. 納品
- 完成 MP4 は `SendUserFile`（display: render）でチャットに提示し、すぐプレビューできるようにする。
- Drive等への保存や外部共有・共有設定変更は、**実行前に内容を提示して承認**を得てから行う（勝手に共有しない）。

## 出力仕様
- 9:16 = 1080×1920（SNS縦・主軸） / 16:9 = 1920×1080（YouTube・LP） / 1:1 = 1080×1080。
- H.264 / yuv420p / 30fps / faststart。既定15秒。

## 参照ファイル
- `references/render_config.md` — `story.json` のスキーマ・全項目・記入例（まずこれを読む）。
- `references/captions_and_law.md` — 景表法に配慮したテロップの書き方・安全な言い回しテンプレ。

## つまずきやすい点
- **写真枚数と story の数が不一致** → `story` の行を写真に合わせて増減。`img` はファイル名一致で。
- **フォントが見つからない** → スクリプトは `assets/fonts/` を自動解決。別配置なら同梱を保つ。
- **Drive が -32003** → セッションのツール承認が要る。実写が取れないときは `--preview` で見本を先に出し、
  実写の受け渡し方法をユーザーに相談する。
