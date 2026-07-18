#!/usr/bin/env python3
"""
Room-tour video renderer (Ken Burns + dissolve + 明朝テロップ + CTA).
Reusable for any room: edit STORY / TITLE / CTA or pass a JSON config.

Usage:
  python3 render_tour.py --aspect 9x16 --out out/ocean_9x16.mp4 [--preview]

--preview: if a scene image is missing, generate a labeled gradient placeholder
           so the motion/telop treatment can be reviewed before real photos.

Perf: scrim+vignette are precomputed once; frames are streamed to ffmpeg with a
bounded crossfade buffer (no whole-video-in-RAM).
"""
import argparse, json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_BOLD = os.path.join(HERE, "fonts", "NotoSerifJP-700.ttf")
FONT_REG  = os.path.join(HERE, "fonts", "NotoSerifJP-400.ttf")

FPS = 30
XFADE = 0.5
ZMAX = 1.09

TITLE = {
    "main": "淡路島の海を、独り占め。",
    "sub":  "KONA OCEAN CLUB ｜ OCEAN",
    "eng":  "AWAJI ISLAND  /  PRIVATE VILLA",
}
STORY = [
    {"img": "photos/01.jpg", "kind": "hero",    "hold": 3.2, "pal": (14,52,96),   "slot": "外観・海景"},
    {"img": "photos/02.jpg", "kind": "caption", "hold": 2.4, "main": "一面の海に開くリビング",       "pal": (168,150,120), "slot": "リビング"},
    {"img": "photos/03.jpg", "kind": "caption", "hold": 2.4, "main": "海を望むフィンランド式サウナ",  "pal": (120,78,52),   "slot": "サウナ"},
    {"img": "photos/04.jpg", "kind": "caption", "hold": 2.4, "main": "湯に浸かりながら、空と海を",    "pal": (40,120,130),  "slot": "ジャグジー / プール"},
    {"img": "photos/05.jpg", "kind": "caption", "hold": 2.4, "main": "最大8名・2ベッドルーム",       "pal": (150,140,150), "slot": "寝室"},
    {"img": "photos/06.jpg", "kind": "caption", "hold": 2.4, "main": "沈む夕日、満天の星",           "pal": (196,110,70),  "slot": "夕景 / 夜"},
    {"img": None,            "kind": "cta",     "hold": 2.8, "main": "1棟貸し ｜ 予約受付中", "sub": "app.kona-resort.jp", "pal": (10,26,46)},
]

def ease(t):
    t = 0.0 if t < 0 else (1.0 if t > 1 else t)
    return t*t*(3-2*t)

def text_w(font, s, tr):
    return (sum(font.getlength(c)+tr for c in s) - tr) if s else 0

def fitted(path, base_size, text, max_w):
    """Return (font, tracking) shrunk so tracked text fits within max_w."""
    size = base_size
    while size > 12:
        f = ImageFont.truetype(path, size); tr = max(1, int(size*0.06))
        if text_w(f, text, tr) <= max_w:
            return f, tr
        size -= 2
    f = ImageFont.truetype(path, size)
    return f, max(1, int(size*0.06))

def precompute_darken(W, H):
    """Return dict of (H,W,1) float multipliers for 'normal' and 'hero' scrims."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # vignette
    nx = (xx-W/2)/(W*0.72); ny = (yy-H/2)/(H*0.72)
    vig = np.clip(1-(nx*nx+ny*ny), 0, 1)**0.6
    vig_mult = 0.74 + 0.26*vig
    # bottom scrim (darken toward black)
    band = int(H*0.5); ys = np.arange(H, dtype=np.float32)
    frac = np.clip((ys-(H-band))/band, 0, 1)**1.4
    a_bottom = 0.55*frac
    bottom_mult = (1-a_bottom)[:, None]
    # top scrim (hero only)
    band2 = int(H*0.24)
    a_top = np.where(ys < band2, 0.42*(np.clip((band2-ys)/band2,0,1)**1.4), 0.0)
    top_mult = (1-a_top)[:, None]
    normal = (vig_mult * bottom_mult)[:, :, None]
    hero   = (vig_mult * bottom_mult * top_mult)[:, :, None]
    return {"normal": normal.astype(np.float32), "hero": hero.astype(np.float32)}

def make_placeholder(scene, W, H):
    top = np.array(scene.get("pal", (30,60,90)), dtype=np.float32)
    bot = top*0.35
    f = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    grad = (top*(1-f) + bot*f).astype(np.uint8)
    grad = np.broadcast_to(grad, (H, W, 3)).copy()
    img = Image.fromarray(grad, "RGB")
    d = ImageDraw.Draw(img, "RGBA")
    slot = scene.get("slot", "")
    if slot:
        d.text((W/2, H*0.42), "PHOTO", font=ImageFont.truetype(FONT_REG, int(H*0.05)),
               fill=(255,255,255,55), anchor="mm")
        d.text((W/2, H*0.50), slot, font=ImageFont.truetype(FONT_REG, int(H*0.024)),
               fill=(255,255,255,140), anchor="mm")
    d.text((W/2, H*0.95), "サンプル背景（本番は実写に差し替え）",
           font=ImageFont.truetype(FONT_REG, int(H*0.015)), fill=(255,255,255,120), anchor="mm")
    return img

def draw_line(d, cx, cy, text, font, tr, fill):
    """Draw a horizontally-centered, vertically-centered tracked line."""
    if not text:
        return
    asc = font.getmetrics()[0]
    top = cy - asc*0.62
    x = cx - text_w(font, text, tr)/2
    sh = (0, 0, 0, fill[3]*3//5)
    for c in text:
        d.text((x+2, top+2), c, font=font, fill=sh)
        d.text((x, top), c, font=font, fill=fill)
        x += font.getlength(c)+tr

def text_layer(scene, W, H, tprog):
    layer = Image.new("RGBA", (W, H), (0,0,0,0))
    d = ImageDraw.Draw(layer)
    a = int(255*ease(min(tprog*2,1.0))*ease(min((1-tprog)*2,1.0)))
    def col(v=255): return (255,255,255, a*v//255)
    mw = W*0.86
    kind = scene["kind"]
    if kind == "hero":
        f_e, te = fitted(FONT_REG,  int(H*0.019), TITLE["eng"],  W*0.90)
        f_m, tm = fitted(FONT_BOLD, int(H*0.058), TITLE["main"], mw)
        f_s, ts = fitted(FONT_REG,  int(H*0.026), TITLE["sub"],  mw)
        cy = H*0.65
        draw_line(d, W/2, cy, TITLE["eng"], f_e, te, col(205))
        d.line([(W/2-W*0.13, cy+H*0.028),(W/2+W*0.13, cy+H*0.028)], fill=col(150), width=2)
        draw_line(d, W/2, cy+H*0.078, TITLE["main"], f_m, tm, col())
        draw_line(d, W/2, cy+H*0.145, TITLE["sub"], f_s, ts, col(215))
    elif kind == "caption":
        f_m, tm = fitted(FONT_BOLD, int(H*0.046), scene["main"], mw)
        draw_line(d, W/2, H*0.80, scene["main"], f_m, tm, col())
    elif kind == "cta":
        f_b, tb = fitted(FONT_REG,  int(H*0.019), TITLE["sub"],       W*0.90)
        f_m, tm = fitted(FONT_BOLD, int(H*0.052), scene["main"],      W*0.84)
        f_s, ts = fitted(FONT_REG,  int(H*0.026), scene.get("sub",""), mw)
        draw_line(d, W/2, H*0.40, TITLE["sub"], f_b, tb, col(190))
        draw_line(d, W/2, H*0.47, scene["main"], f_m, tm, col())
        d.line([(W/2-W*0.11, H*0.525),(W/2+W*0.11, H*0.525)], fill=col(170), width=2)
        draw_line(d, W/2, H*0.57, scene.get("sub",""), f_s, ts, col(210))
    return layer

def scene_frames(scene, W, H, dark, preview, idx):
    n = int(round(scene["hold"]*FPS))
    p = os.path.join(HERE, scene["img"]) if scene.get("img") else None
    if p and os.path.exists(p):
        src = Image.open(p).convert("RGB")
    else:
        if not preview and scene["kind"] != "cta":
            raise FileNotFoundError(f"missing image: {scene.get('img')}")
        src = make_placeholder(scene, W, H)
    # base at max zoom, once
    sw, sh = src.size
    s = max(W/sw, H/sh)*ZMAX
    base = src.resize((max(1,int(sw*s)), max(1,int(sh*s))), Image.LANCZOS)
    bw, bh = base.size
    z0, z1 = (1.0, ZMAX) if idx % 2 == 0 else (ZMAX, 1.0)
    dmap = dark["hero"] if scene["kind"] == "hero" else dark["normal"]
    # pan anchors (start->end fraction of slack)
    anchors = [(0.5,0.5,0.5,0.5),(0.2,0.4,0.8,0.6),(0.8,0.6,0.2,0.4),
               (0.5,0.8,0.5,0.2),(0.4,0.2,0.6,0.8),(0.7,0.3,0.3,0.7)][idx % 6]
    sxf, syf, exf, eyf = anchors
    out = []
    for i in range(n):
        prog = i/max(1, n-1); e = ease(prog)
        z = z0*(1-e) + z1*e
        win_w = min(bw, int(W*ZMAX/z)); win_h = min(bh, int(H*ZMAX/z))
        slx, sly = bw-win_w, bh-win_h
        cx = (sxf*(1-e)+exf*e); cy = (syf*(1-e)+eyf*e)
        x = int(slx*cx); y = int(sly*cy)
        crop = base.crop((x, y, x+win_w, y+win_h)).resize((W, H), Image.LANCZOS)
        arr = (np.asarray(crop, dtype=np.float32) * dmap)
        frame = Image.fromarray(np.clip(arr,0,255).astype(np.uint8), "RGB")
        frame = Image.alpha_composite(frame.convert("RGBA"), text_layer(scene, W, H, prog)).convert("RGB")
        out.append(np.asarray(frame, dtype=np.uint8))
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--aspect", choices=["9x16","16x9","1x1"], default="9x16")
    ap.add_argument("--out", required=True)
    ap.add_argument("--preview", action="store_true")
    args = ap.parse_args()
    W, H = {"9x16":(1080,1920),"16x9":(1920,1080),"1x1":(1080,1080)}[args.aspect]
    dark = precompute_darken(W, H); k = int(round(XFADE*FPS))
    import imageio_ffmpeg
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    writer = imageio_ffmpeg.write_frames(
        args.out, (W,H), fps=FPS, codec="libx264", pix_fmt_in="rgb24", pix_fmt_out="yuv420p",
        macro_block_size=1, output_params=["-crf","19","-preset","medium","-movflags","+faststart"],
        ffmpeg_log_level="error")
    writer.send(None)
    prev_tail = None; total = 0
    for idx, scene in enumerate(STORY):
        fr = scene_frames(scene, W, H, dark, args.preview, idx)
        if prev_tail is None:
            for f in (fr[:-k] if k else fr):
                writer.send(f.tobytes()); total += 1
        else:
            for i in range(k):
                b = ease((i+1)/(k+1))
                m = (prev_tail[i]*(1-b)+fr[i]*b).astype(np.uint8)
                writer.send(m.tobytes()); total += 1
            for f in fr[k:-k] if k else fr:
                writer.send(f.tobytes()); total += 1
        prev_tail = fr[-k:] if k else []
        sys.stderr.write(f"scene {idx+1}/{len(STORY)} ok (emit total {total})\n"); sys.stderr.flush()
    for f in (prev_tail or []):
        writer.send(f.tobytes()); total += 1
    writer.close()
    print(json.dumps({"out":args.out,"W":W,"H":H,"frames":total,"seconds":round(total/FPS,2)}))

if __name__ == "__main__":
    main()
