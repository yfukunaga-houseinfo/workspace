# ルームツアー動画ジェネレーター（room-tour-video）

宿泊施設の**竣工写真（静止画）**から、**ルームツアー風の縦型/横型ショート動画**を作る再利用ツールです。
広告事業向けに「どの部屋でも同じ手順で量産」できるよう、決定論的なレンダラーとして作っています。

- **動きの作り方**: Ken Burns（スロー・パン＆ズーム）＋クロスフェード。静止画でも「歩いている感」を出します。
- **AIの生成モーションは使いません**。存在しない眺望・家具を作り足さない＝**実物だけを映す**ので、
  宿泊広告での**景品表示法（優良誤認）リスクを回避**できます。
- **テロップ**: 明朝（Noto Serif JP）。幅に自動フィットするので、部屋名や文言を変えても見切れません。
- **出力**: 9:16（1080×1920, SNS縦）/ 16:9（1920×1080, YouTube・LP）/ 1:1 を書き出せます。既定15秒。

第一弾として **OCEAN**（KONA OCEAN CLUB／淡路島の1棟貸しヴィラ）で作成。見本は `samples/` にあります。

---

## セットアップ

`render_tour.py` は PEP 723 で依存を内包しているので、**uv があれば個別インストール不要**（`uv run` が自動解決）。

```bash
# 推奨（uv）
uv run render_tour.py --aspect 9x16 --out out/x.mp4 --preview
# 代替（pip）
pip install imageio-ffmpeg pillow numpy
```

`imageio-ffmpeg` が静的な ffmpeg バイナリを同梱するので、システムに ffmpeg が無くても動きます。
日本語明朝フォントは `fonts/` に同梱済み（Noto Serif JP, SIL Open Font License 1.1 → `fonts/OFL-NotoSerifJP.txt`）。

## 使い方

1. **写真を置く**: `photos/` に登場順で `01.jpg, 02.jpg, …` と並べる（順番＝動画での登場順）。
   推奨の並び: 外観/入口 → リビング → 海景 → 寝室 → サウナ/プール → 夕景。
2. **文言を整える**: `render_tour.py` 冒頭の `TITLE` と `STORY`（各カットの `main` テロップ・`hold` 秒数）を編集。
   - **事実だけを書く**こと（景表法）。写真とLP・現地情報で裏取りしてから確定。
3. **書き出す**:
   ```bash
   python3 render_tour.py --aspect 9x16 --out out/room_9x16.mp4
   python3 render_tour.py --aspect 16x9 --out out/room_16x9.mp4
   ```
4. **確認**: 尺・解像度は ffprobe、テロップ可読性は代表フレームを目視。

### プレビュー（写真が未取得のとき）

`--preview` を付けると、写真が無いカットを**サンプルのグラデーション背景**（「PHOTO ○○」表示）で埋めて、
**動き・テロップ・テンポだけ**先に確認できます。`samples/` の2本はこのモードで生成したものです。

```bash
python3 render_tour.py --aspect 9x16 --out out/preview_9x16.mp4 --preview
```

## 仕様のポイント（render_tour.py）

- `FPS=30`, `XFADE=0.5`（クロスフェード秒）, `ZMAX=1.09`（ズーム最大倍率）。
- `STORY` は「hero（フック）/ caption（ハイライト字幕）/ cta（締め）」の3種のシーンで構成。
- 総尺は各 `hold` の合計から重なり分を引いた値。既定の OCEAN 構成でちょうど 15.0 秒。
- スクリム＆ビネットは事前計算、フレームはストリーミング書き出し（メモリを食わない）。

## BGM を後から乗せる

現在の見本は**BGMなし**です。ロイヤリティフリー/購入済みの曲を用意し、下記で合成できます
（`FF` は `python3 -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())"` のパス）。

```bash
"$FF" -i out/room_9x16.mp4 -i bgm.mp3 -shortest -c:v copy -c:a aac -b:a 192k out/room_9x16_bgm.mp4
```

※広告として公開する場合は、必ず楽曲のライセンス（商用利用可否）を確認してください。

## OCEAN 本番化の残タスク

`samples/` は**仮のサンプル背景**です。本番は OCEAN の実写に差し替えるだけで完成します。
このセッションでは Google Drive の写真取得がツール承認（-32003）で通らなかったため、実写差し替えは未実施。
Drive アクセスが有効なセッションで `photos/` に実写を置き、上記コマンドを流せば本番動画が出ます。

## ライセンス

- 同梱フォント Noto Serif JP © Google, licensed under SIL Open Font License 1.1（`fonts/OFL-NotoSerifJP.txt`）。
- `render_tour.py` はこのリポジトリの一部として社内利用可。
