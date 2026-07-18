# story.json スキーマ（--config で読み込む）

部屋ごとの内容をこの JSON に書く。`render_tour.py --config story.json` で反映される。
`img` の相対パスは **story.json のあるディレクトリ基準**で解決される（photos/ を隣に置くのが楽）。

## トップレベル
| キー | 必須 | 内容 |
|------|------|------|
| `title` | 任意 | フック（hero）シーンで使う見出し3種。未指定なら組み込み既定を使用。 |
| `story` | 推奨 | 各カットの配列（登場順）。未指定なら組み込み既定（OCEAN）を使用。 |

### title
| キー | 内容 | 例 |
|------|------|----|
| `main` | フックの主見出し（明朝ボールド・幅に自動フィット） | `"淡路島の海を、独り占め。"` |
| `sub`  | ブランド／棟名（heroとctaの小見出し） | `"KONA OCEAN CLUB ｜ OCEAN"` |
| `eng`  | 英字タグ（雰囲気づけ） | `"AWAJI ISLAND  /  PRIVATE VILLA"` |

### story[] の各要素
| キー | 必須 | 内容 |
|------|------|------|
| `kind` | ○ | `"hero"`（冒頭フック）/ `"caption"`（ハイライト字幕）/ `"cta"`（締め）。通常 hero1つ＋caption数本＋cta1つ。 |
| `img`  | caption/heroは○ | 画像パス（story.json基準の相対 or 絶対）。`cta` は背景不要なら `null`。 |
| `hold` | ○ | 表示秒数（クロスフェード分は内部で調整）。目安 hero≈3.2 / caption≈2.4 / cta≈2.8。 |
| `main` | caption/ctaは○ | テロップ本文。**事実だけ**。長すぎると自動縮小されるが、短く力強い方が良い。 |
| `sub`  | ctaで使用 | CTA下の一行（URL等）。 |
| `pal`  | 任意 | `--preview` 時のサンプル背景色 `[R,G,B]`。本番写真があれば無視される。 |
| `slot` | 任意 | `--preview` 時に表示する枠ラベル（例 `"リビング"`）。 |

## 尺の考え方
総尺 ＝ Σ`hold` −（シーン数−1）×0.5秒（クロスフェード重なり）。
15秒に収めたいなら Σ`hold` ≈ 18秒（例: hero3.2 + caption5本×2.4 + cta2.8 = 18.0 → 15.0秒）。

## 記入例（OCEAN・7シーン・15秒）
```json
{
  "title": {
    "main": "淡路島の海を、独り占め。",
    "sub":  "KONA OCEAN CLUB ｜ OCEAN",
    "eng":  "AWAJI ISLAND  /  PRIVATE VILLA"
  },
  "story": [
    {"kind": "hero",    "img": "photos/01.jpg", "hold": 3.2, "slot": "外観・海景"},
    {"kind": "caption", "img": "photos/02.jpg", "hold": 2.4, "main": "一面の海に開くリビング"},
    {"kind": "caption", "img": "photos/03.jpg", "hold": 2.4, "main": "海を望むフィンランド式サウナ"},
    {"kind": "caption", "img": "photos/04.jpg", "hold": 2.4, "main": "湯に浸かりながら、空と海を"},
    {"kind": "caption", "img": "photos/05.jpg", "hold": 2.4, "main": "最大8名・2ベッドルーム"},
    {"kind": "caption", "img": "photos/06.jpg", "hold": 2.4, "main": "沈む夕日、満天の星"},
    {"kind": "cta",     "img": null,            "hold": 2.8, "main": "1棟貸し ｜ 予約受付中", "sub": "app.kona-resort.jp"}
  ]
}
```

## カット数を変えるとき
- 写真が5枚しかない → caption を4本に減らし、各 `hold` を少し伸ばして15秒前後に。
- じっくり見せたい（30秒） → caption を増やし Σ`hold` ≈ 33秒に。
- `img` のファイル名は `photos/` 内と完全一致させること（`.png` なら拡張子も合わせる）。
