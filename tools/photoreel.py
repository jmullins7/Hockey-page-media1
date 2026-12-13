"""Rink-photo reels (added 2026-12-13): real rink photography (assets/photos, credited in
assets/CREDITS.md) made to move like footage, with huge animated type on top, scored by
music.py (soundfont instruments) and real rink SFX (assets/audio/sfx).

Usage: python3 rinkreel.py spec.json out_dir/

Visual system
- Shots: Ken Burns push / pull / pan on stills (cv2.warpAffine, downsampled from a 1.3x
  oversized graded source so it stays sharp), consistent cool grade, film grain, vignette.
  A new shot every 3-5 s; cuts land on the music's bar grid.
- Transitions: "whip" (directional motion-blur slide with a short ice-flash) and "flash"
  (overexposed dip), alternating.
- Type: Anton headlines auto-fit to ~65-80% of frame width, word-by-word pop with
  overshoot; *starred* words sit on a solid red bar; soft shadow + per-beat dark scrim.
  Everything inside the FB safe zone: x 70..950, y 240..1530.
- Beat types: head, split (Debate Night: two shots on a diagonal split, SIDE A / SIDE B,
  one point at a time, scoreboard tally reveal), receipt (Season Ledger: thermal receipt
  prints line by line over a dim rink shot, SEASON TO DATE bar), clock (4 AM Club: big
  glowing clock with ticking minutes), end (dad's take + follow line).
- Frame 0 is the finished thumbnail (cover beat fully drawn, no animation at t=0); also
  written as <name>-cover.jpg.
"""
import json, math, os, random, subprocess, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
import score as music

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 30
X0, X1, Y0, Y1 = 72, 950, 250, 1520          # safe zone for anything important
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
INTER_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
INTER_XB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
INTER_SB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
MONO_B = os.path.expanduser("~/fonts/jbm/fonts/ttf/JetBrainsMono-Bold.ttf")
MONO_XB = os.path.expanduser("~/fonts/jbm/fonts/ttf/JetBrainsMono-ExtraBold.ttf")
MONO_M = os.path.expanduser("~/fonts/jbm/fonts/ttf/JetBrainsMono-Medium.ttf")
RED = (226, 40, 52)
WHITE = (255, 255, 255)
_F = {}


def F(path, size):
    k = (path, int(size))
    if k not in _F:
        _F[k] = ImageFont.truetype(path, int(size))
    return _F[k]


def ease_out_back(x, s=1.9):
    x = min(max(x, 0.0), 1.0) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- shots / grade
GRADES = {
    "cool": dict(expo=1.0, sat=0.78, shadow=(0.90, 0.98, 1.12), high=(1.0, 1.0, 1.02), lift=10, contrast=1.12),
    "night": dict(expo=0.72, sat=0.7, shadow=(0.82, 0.92, 1.2), high=(1.0, 0.98, 1.0), lift=8, contrast=1.18),
    "dim": dict(expo=0.62, sat=0.6, shadow=(0.9, 0.97, 1.1), high=(1, 1, 1), lift=6, contrast=1.05),
}
OVERSIZE = 1.3
_SRC = {}


def graded_source(path, crop=None, grade="cool", size=(W, H)):
    k = (path, tuple(crop or ()), grade, size)
    if k in _SRC:
        return _SRC[k]
    im = Image.open(os.path.join(ROOT, path)).convert("RGB")
    if crop:
        w, h = im.size
        im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
    tw, th = int(size[0] * OVERSIZE), int(size[1] * OVERSIZE)
    s = max(tw / im.width, th / im.height)
    im = im.resize((max(tw, int(im.width * s + 0.5)), max(th, int(im.height * s + 0.5))), Image.LANCZOS)
    out = grade_arr(np.asarray(im), grade)
    _SRC[k] = out
    return out


def grade_arr(arr, grade="cool"):
    a = arr.astype(np.float32) / 255.0
    g = GRADES[grade]
    a = a * g["expo"]
    lum = (a * [0.2126, 0.7152, 0.0722]).sum(-1, keepdims=True)
    a = lum + (a - lum) * g["sat"]
    a = 0.5 + (a - 0.5) * g["contrast"]
    sh = np.clip(1 - lum * 1.6, 0, 1)
    a = a * (sh * np.array(g["shadow"]) + (1 - sh) * np.array(g["high"]))
    a = a + g["lift"] / 255.0 * (1 - a)
    a = np.clip(a, 0, 1)
    return (a * 255).astype(np.uint8)


def kb_frame(src, u, move, focus, size=(W, H), zoom=0.12):
    """Ken Burns on an oversized source. u in [0,1] over the shot."""
    sh, sw = src.shape[:2]
    dw, dh = size
    base = max(dw / sw, dh / sh)  # scale at which the source exactly covers
    ue = ease(u) * 0.6 + u * 0.4
    if move == "push":
        z = 1 + zoom * ue
    elif move == "pull":
        z = 1 + zoom * (1 - ue)
    else:
        z = 1 + zoom * 0.5
    s = base * z
    fx, fy = focus
    cx, cy = fx * sw, fy * sh
    if move in ("panl", "panr"):
        span = (sw - dw / s) * 0.35
        cx += (span * (ue - 0.5)) * (1 if move == "panl" else -1)
    if move in ("panu", "pand"):
        span = (sh - dh / s) * 0.35
        cy += (span * (ue - 0.5)) * (1 if move == "pand" else -1)
    hx, hy = dw / (2 * s), dh / (2 * s)
    cx = min(max(cx, hx), sw - hx)
    cy = min(max(cy, hy), sh - hy)
    M = np.array([[s, 0, dw / 2 - s * cx], [0, s, dh / 2 - s * cy]], np.float32)
    return cv2.warpAffine(src, M, (dw, dh), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


STOCK = os.environ.get("STOCK_DIR", os.path.expanduser("~/stock"))
_CLIPS = {}


class ClipReader:
    """Real video shots (added 2026-12-13): a persistent ffmpeg pipe per shot that crops the
    clip to 9:16 around focus_x, scales to 1080x1920 and is read frame by frame in render
    order; frames are graded with the same look as the stills."""
    def __init__(self, shot):
        f = os.path.join(STOCK, shot["clip"] + ".mp4")
        if not os.path.exists(f):
            lib = json.load(open(os.path.join(ROOT, "assets", "library.json")))
            url = next(c["url"] for c in lib["clips"] if c["id"] == shot["clip"])
            os.makedirs(STOCK, exist_ok=True)
            subprocess.run(["curl", "-s", "-L", "-o", f, url], check=True)
        fx = shot.get("focus", (0.5, 0.5))[0]
        dur = shot["t1"] - shot["t0"] + 1.0
        vf = f"crop=ih*9/16:ih:(iw-ih*9/16)*{fx}:0,scale={W}:{H}:flags=lanczos,fps={FPS}"
        if shot.get("speed"):
            vf = f"setpts=PTS/{shot['speed']}," + vf
        self.p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", str(shot.get("start", 0)), "-t", str(dur * shot.get("speed", 1)),
                                   "-i", f, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.idx, self.last, self.grade = -1, None, shot.get("grade", "cool")

    def frame(self, n):
        while self.idx < n:
            buf = self.p.stdout.read(W * H * 3)
            if len(buf) < W * H * 3:
                break
            self.last = grade_arr(np.frombuffer(buf, np.uint8).reshape(H, W, 3), self.grade)
            self.idx += 1
        return self.last


def shot_at(shots, t, size=(W, H)):
    for i, s in enumerate(shots):
        if s["t0"] <= t < s["t1"] or i == len(shots) - 1:
            u = (t - s["t0"]) / max(0.01, s["t1"] - s["t0"])
            if s.get("clip"):
                key = (s["clip"], s["t0"])
                if key not in _CLIPS:
                    _CLIPS[key] = ClipReader(s)
                fr = _CLIPS[key].frame(max(0, int(round((t - s["t0"]) * FPS))))
                return i, kb_frame(fr, min(max(u, 0), 1.05), s.get("move", "push"), (0.5, 0.5), size, s.get("zoom", 0.06))
            src = graded_source(s["img"], s.get("crop"), s.get("grade", "cool"), size)
            return i, kb_frame(src, min(max(u, 0), 1.05), s.get("move", "push"), s.get("focus", (0.5, 0.5)), size, s.get("zoom", 0.12))


def background(shots, t, trans_len=0.24):
    i, fr = shot_at(shots, t)
    # transitions straddle each cut: last half of prev shot / first half of next
    for j in range(1, len(shots)):
        tc = shots[j]["t0"]
        if abs(t - tc) < trans_len / 2:
            p = (t - (tc - trans_len / 2)) / trans_len
            _, a = shot_at(shots, tc - 0.001 - (trans_len / 2 - (t - (tc - trans_len / 2))) * 0)
            _, b = shot_at(shots, tc + 0.001)
            style = shots[j].get("trans", "whip" if j % 2 else "flash")
            if style == "whip":
                off = int(ease(p) * W)
                fr = np.empty_like(a)
                fr[:, :W - off] = a[:, off:]
                fr[:, W - off:] = b[:, :off]
                k = int(9 + 70 * math.sin(math.pi * p))
                fr = cv2.blur(fr, (k, 1))
                fl = 0.28 * math.sin(math.pi * p)
                fr = (fr * (1 - fl) + 255 * fl).astype(np.uint8)
            else:
                fl = math.sin(math.pi * p) ** 2 * 0.85
                base = a if p < 0.5 else b
                fr = (base * (1 - fl) + np.array([235, 245, 255]) * fl).astype(np.uint8)
            break
    return fr


_VIG = None
_GRAIN = None


def finish(fr, frame_no, scrim=0.42, scrim_mid=0.55):
    """Scrim (darkens the text band), vignette, film grain."""
    global _VIG, _GRAIN
    if _VIG is None:
        y = np.linspace(-1, 1, H)[:, None]
        x = np.linspace(-1, 1, W)[None, :]
        r = np.sqrt(x ** 2 * 0.9 + y ** 2 * 0.55)
        _VIG = np.clip(1 - 0.36 * np.clip(r - 0.35, 0, 1) ** 1.4, 0, 1).astype(np.float32)
        rng = np.random.default_rng(3)
        _GRAIN = [cv2.resize(rng.normal(0, 7.5, (H // 2, W // 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR) for _ in range(6)]
    yy = np.linspace(0, 1, H)[:, None]
    band = np.exp(-((yy - scrim_mid) / 0.33) ** 2)
    top = np.clip((0.16 - yy) / 0.16, 0, 1) * 0.5
    bot = np.clip((yy - 0.82) / 0.18, 0, 1) * 0.55
    mult = (1 - scrim * band - top - bot) * _VIG
    out = fr.astype(np.float32) * mult[..., None] + _GRAIN[frame_no % 6][..., None]
    return np.clip(out, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- type
def tokens(line):
    """Words; consecutive *accent* words merge into one token so they share one red bar."""
    out, acc = [], False
    for part in line.split("*"):
        if acc and part.strip():
            out.append((" ".join(part.split()), True))
        else:
            for w in part.split():
                out.append((w, False))
        acc = not acc
    return out


def fit_size(lines, maxw, maxsize, font=ANTON, minsize=60):
    size = maxsize
    while size > minsize:
        f = F(font, size)
        sp = f.getlength(" ")
        if all(sum(f.getlength(w) for w, _ in tokens(l)) + sp * 0.9 * (len(tokens(l)) - 1) + 40 * sum(a for _, a in tokens(l)) <= maxw for l in lines):
            return size
        size -= 4
    return minsize


_WORD = {}


def word_img(w, size, accent, color=WHITE, bar=RED, font=ANTON):
    k = (w, size, accent, color, bar, font)
    if k in _WORD:
        return _WORD[k]
    f = F(font, size)
    asc, desc = f.getmetrics()
    tw = int(f.getlength(w)) + 2
    padx, pady = (18, 4) if accent else (0, 0)
    shadow = 14
    im = Image.new("RGBA", (tw + 2 * padx + 2 * shadow, asc + desc + 2 * pady + 2 * shadow), (0, 0, 0, 0))
    sh = Image.new("L", im.size, 0)
    ds = ImageDraw.Draw(sh)
    if accent:
        ds.rectangle([shadow, shadow + int(asc * 0.12), shadow + tw + 2 * padx, shadow + asc + 2 * pady + int(desc * 0.25)], fill=150)
    else:
        ds.text((shadow + padx + 3, shadow + pady + 6), w, font=f, fill=200)
    sh = sh.filter(ImageFilter.GaussianBlur(9))
    im.putalpha(sh)
    im = Image.composite(Image.new("RGBA", im.size, (0, 0, 0, 255)), Image.new("RGBA", im.size, (0, 0, 0, 0)), sh)
    d = ImageDraw.Draw(im)
    if accent:
        d.rectangle([shadow, shadow + int(asc * 0.12), shadow + tw + 2 * padx, shadow + asc + 2 * pady + int(desc * 0.25)], fill=bar + (255,))
    d.text((shadow + padx, shadow + pady), w, font=f, fill=color + (255,))
    _WORD[k] = (im, shadow, padx)
    return _WORD[k]


def layout_block(lines, size, y_center, x_left=X0, align="left", lh=1.04, maxw=X1 - X0, font=ANTON):
    """Returns list of (word, accent, x, y) positions (top-left of glyph box)."""
    f = F(font, size)
    asc, desc = f.getmetrics()
    sp = f.getlength(" ") * 0.9
    lineh = int(size * lh * 1.18)
    total_h = lineh * len(lines)
    y = int(y_center - total_h / 2)
    out = []
    for l in lines:
        toks = tokens(l)
        widths = [f.getlength(w) + (36 if a else 0) for w, a in toks]
        lw = sum(widths) + sp * (len(toks) - 1)
        x = x_left if align == "left" else x_left + (maxw - lw) / 2
        for (w, a), ww in zip(toks, widths):
            out.append((w, a, int(x), y))
            x += ww + sp
        y += lineh
    return out


def draw_words(canvas, placed, size, t, t_start, stagger=0.11, dur=0.2, static=False, color=WHITE, font=ANTON, alpha=1.0):
    for i, (w, a, x, y) in enumerate(placed):
        im, sh, padx = word_img(w, size, a, color=color, font=font)
        tw = t_start + i * stagger
        if static:
            p = 1.0
        else:
            if t < tw:
                continue
            p = (t - tw) / dur
        if p >= 1 and alpha >= 1:
            canvas.alpha_composite(im, (x - sh - (padx if a else 0) + (18 if a else 0), y - sh))
            continue
        s = 0.55 + 0.45 * ease_out_back(min(p, 1))
        al = min(1, max(0, p * 3)) * alpha
        nw, nh = max(1, int(im.width * s)), max(1, int(im.height * s))
        sim = im.resize((nw, nh), Image.BILINEAR)
        if al < 1:
            sim.putalpha(sim.getchannel("A").point(lambda v: int(v * al)))
        cx = x - sh + im.width / 2 + (18 if a else 0) - (padx if a else 0)
        cy = y - sh + im.height / 2 + 30 * (1 - min(p, 1))
        canvas.alpha_composite(sim, (int(cx - nw / 2), int(cy - nh / 2)))


def pill(canvas, text, x, y, color=RED, size=40, fg=WHITE, alpha=1.0):
    f = F(INTER_XB, size)
    tw = f.getlength(text)
    d = ImageDraw.Draw(canvas)
    a = int(255 * alpha)
    d.rounded_rectangle([x, y, x + tw + 44, y + size * 1.65], 12, fill=color + (a,))
    d.text((x + 22, y + size * 0.82), text, font=f, fill=fg + (a,), anchor="lm")
    return x + tw + 44


def sub_text(canvas, text, y, size=44, alpha=1.0, maxw=X1 - X0, box=True, color=WHITE, x=X0):
    f = F(INTER_B, size)
    words, rows, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if f.getlength(trial) > maxw - 40 and cur:
            rows.append(cur); cur = w
        else:
            cur = trial
    rows.append(cur)
    lh = int(size * 1.3)
    h = lh * len(rows) + 30
    a = int(255 * alpha)
    d = ImageDraw.Draw(canvas)
    if box:
        wmax = max(f.getlength(r) for r in rows) + 40
        d.rounded_rectangle([x, y, x + wmax, y + h], 14, fill=(8, 12, 18, int(205 * alpha)))
    for i, r in enumerate(rows):
        d.text((x + 20, y + 15 + i * lh), r, font=f, fill=color + (a,))
    return y + h


# ---------------------------------------------------------------- beat renderers
def beat_alpha(b, t, fade_out=0.16):
    if b.get("hold_to_end"):
        return 1.0
    return min(1.0, max(0.0, (b["t1"] - t) / fade_out))


def r_head(cv, b, t, spec):
    static = b.get("static_at_0") and t < b.get("anim_from", 99)
    a = beat_alpha(b, t)
    y = Y0
    if b.get("kicker"):
        pill(cv, b["kicker"], X0, y, color=tuple(spec.get("accent", RED)), alpha=a)
    lines = b["lines"]
    size = b.get("size") or fit_size(lines, X1 - X0, b.get("maxsize", 230))
    yc = b.get("yc", 760)
    placed = layout_block(lines, size, yc, align=b.get("align", "left"))
    draw_words(cv, placed, size, t, b["t0"] + b.get("delay", 0.05), stagger=b.get("stagger", 0.1), static=bool(static) or b.get("static", False), alpha=a)
    if b.get("sub"):
        ts = b["t0"] + b.get("sub_at", 0.9)
        if static or t >= ts:
            al = 1 if static else min(1, (t - ts) / 0.2)
            last_y = placed[-1][3] + int(size * 1.25)
            sub_text(cv, b["sub"], last_y + 30, size=b.get("sub_size", 46), alpha=al * a)


def r_split(cv, b, t, spec, fr_out):
    """Draws the split background into fr_out (numpy) and overlays into cv."""
    imgs = b["shots"]
    half = (W // 2 + 140, H)
    u = (t - b["t0"]) / (b["t1"] - b["t0"])
    A = kb_frame(graded_source(imgs[0]["img"], imgs[0].get("crop"), imgs[0].get("grade", "cool"), half), u, "push", imgs[0].get("focus", (0.5, 0.5)), half)
    B = kb_frame(graded_source(imgs[1]["img"], imgs[1].get("crop"), imgs[1].get("grade", "cool"), half), u, "pull", imgs[1].get("focus", (0.5, 0.5)), half)
    # diagonal divider: slope set per episode
    slope = b.get("slope", 0.16)
    xs = (W / 2 + (np.arange(H) - H / 2) * slope).astype(int)
    intro = ease((t - b["t0"]) / 0.35)
    shift = int((1 - intro) * W * 0.6)
    full = np.zeros((H, W, 3), np.uint8)
    for side, img in ((0, A), (1, B)):
        pass
    xx = np.arange(W)[None, :]
    mask = xx < xs[:, None] - shift * 0  # left side
    Aw = np.zeros((H, W, 3), np.uint8); Aw[:, :half[0]] = A
    Bw = np.zeros((H, W, 3), np.uint8); Bw[:, W - half[0]:] = B
    full = np.where(mask[..., None], Aw, Bw)
    # tint each side subtly with its colour
    ca = np.array(b.get("color_a", (226, 40, 52)), np.float32)
    cb = np.array(b.get("color_b", (40, 120, 230)), np.float32)
    full = full.astype(np.float32)
    full = np.where(mask[..., None], full * 0.8 + ca * 0.12, full * 0.8 + cb * 0.12)
    fr_out[:] = np.clip(full, 0, 255).astype(np.uint8)
    d = ImageDraw.Draw(cv)
    # divider line drawn in from the top
    L = int(H * intro)
    pts = [(W / 2 + (0 - H / 2) * slope, 0), (W / 2 + (L - H / 2) * slope, L)]
    d.line(pts, fill=(255, 255, 255, 255), width=12)
    # side labels
    fA = b["sides"][0]; fB = b["sides"][1]
    sz = fit_size([fA, fB], 400, 120)
    for i, (lab, col, x) in enumerate(((fA, ca, X0), (fB, cb, W / 2 + 40))):
        tt = b["t0"] + 0.25 + 0.3 * i
        if t < tt:
            continue
        p = min(1, (t - tt) / 0.2)
        pill(cv, "SIDE A" if i == 0 else "SIDE B", int(x), Y0, color=tuple(int(c) for c in col), size=34, alpha=p)
        placed = layout_block([lab], sz, Y0 + 170, x_left=int(x), maxw=400)
        draw_words(cv, placed, sz, t, tt, stagger=0.06)
    # points one at a time in a card in the lower-middle
    pts_ = b["points"]
    for k, (side, text, tp) in enumerate(pts_):
        tn = pts_[k + 1][2] if k + 1 < len(pts_) else b.get("tally_at", b["t1"])
        if not (tp <= t < tn):
            continue
        p = ease((t - tp) / 0.22)
        col = tuple(int(c) for c in (ca if side == 0 else cb))
        f = F(INTER_XB, 58)
        words, rows, cur = text.split(), [], ""
        for w in words:
            trial = (cur + " " + w).strip()
            if f.getlength(trial) > 760 and cur:
                rows.append(cur); cur = w
            else:
                cur = trial
        rows.append(cur)
        bh = 110 + 76 * len(rows)
        y = 880
        xoff = int((1 - p) * (-300 if side == 0 else 300))
        card = Image.new("RGBA", (X1 - X0, bh), (0, 0, 0, 0))
        cd = ImageDraw.Draw(card)
        cd.rounded_rectangle([0, 0, X1 - X0 - 1, bh - 1], 22, fill=(10, 14, 20, int(225 * p)))
        cd.rectangle([0, 0, 16, bh - 1], fill=col + (int(255 * p),))
        cd.text((44, 28), ("SIDE A  ·  " + fA) if side == 0 else ("SIDE B  ·  " + fB), font=F(INTER_XB, 32), fill=col + (int(255 * p),))
        for i, r in enumerate(rows):
            cd.text((44, 80 + i * 76), r, font=f, fill=(255, 255, 255, int(255 * p)))
        cv.alpha_composite(card, (X0 + xoff, y))
    # tally reveal: scoreboard
    ta = b.get("tally_at")
    if ta and t >= ta:
        p = ease((t - ta) / 0.3)
        na = sum(1 for s, _, _ in pts_ if s == 0); nb = len(pts_) - na
        bw, bh = X1 - X0, 330
        board = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        bd = ImageDraw.Draw(board)
        bd.rounded_rectangle([0, 0, bw - 1, bh - 1], 24, fill=(6, 8, 12, int(240 * p)))
        bd.rounded_rectangle([8, 8, bw - 9, bh - 9], 18, outline=(255, 255, 255, int(70 * p)), width=3)
        dig = F(MONO_XB, 150)
        for i, (n, col, lab) in enumerate(((na, ca, fA), (nb, cb, fB))):
            cx = bw * (0.25 + 0.5 * i)
            bd.text((cx, 120), str(n), font=dig, fill=tuple(int(c) for c in col) + (int(255 * p),), anchor="mm")
            bd.text((cx, 255), lab, font=F(INTER_XB, 40), fill=(255, 255, 255, int(255 * p)), anchor="mm")
        bd.text((bw / 2, 120), "–", font=dig, fill=(255, 255, 255, int(200 * p)), anchor="mm")
        y = 640 - int((1 - p) * 80)
        cv.alpha_composite(board, (X0, y))
        q = b.get("question")
        tq = b.get("question_at", ta + 0.6)
        if q and t >= tq:
            qs = fit_size(q, X1 - X0, 170)
            placed = layout_block(q, qs, 1240)
            draw_words(cv, placed, qs, t, tq, stagger=0.09)


def r_receipt(cv, b, t, spec):
    a = beat_alpha(b, t)
    rows = b["rows"]
    t_rows = b["row_times"]
    x0, x1 = X0 + 10, X1 - 10
    pw = x1 - x0
    mono = F(MONO_B, 40)
    monob = F(MONO_XB, 50)
    head_h, row_h = 190, 64
    total_h = head_h + row_h * len(rows) + 150
    paper = Image.new("RGBA", (pw, total_h), (0, 0, 0, 0))
    pd = ImageDraw.Draw(paper)
    pd.rectangle([0, 0, pw, total_h], fill=(247, 244, 236, 250))
    rnd = random.Random(7)
    for _ in range(900):
        pd.point((rnd.randrange(pw), rnd.randrange(total_h)), fill=(222, 216, 202, 255))
    # torn bottom edge
    teeth = [(i * 24, total_h - (0 if i % 2 else 14)) for i in range(pw // 24 + 2)]
    pd.polygon([(0, total_h)] + teeth + [(pw, total_h)], fill=(0, 0, 0, 0))
    ink = (24, 24, 28, 255)
    pd.text((pw / 2, 52), b.get("store", "THE SEASON LEDGER"), font=F(MONO_XB, 44), fill=ink, anchor="mm")
    pd.text((pw / 2, 104), b["title"], font=F(MONO_M, 34), fill=(70, 70, 76, 255), anchor="mm")
    pd.line([(30, 150), (pw - 30, 150)], fill=(60, 60, 60, 255), width=3)
    shown = sum(1 for tr in t_rows if t >= tr)
    for i, (lab, amt) in enumerate(rows[:shown]):
        y = head_h + i * row_h
        pd.text((34, y), lab, font=mono, fill=ink)
        s = f"${amt:,.2f}"
        pd.text((pw - 34, y), s, font=mono, fill=ink, anchor="ra")
        lw = mono.getlength(lab) + 34 + 14
        rw = pw - 34 - mono.getlength(s) - 14
        xx = lw
        while xx < rw:
            pd.point((xx, y + 32), fill=(120, 120, 120, 255)); xx += 12
    y_tot = head_h + row_h * len(rows) + 20
    if t >= b["total_at"]:
        pd.line([(30, y_tot - 8), (pw - 30, y_tot - 8)], fill=(60, 60, 60, 255), width=3)
        pd.text((34, y_tot + 14), "TOTAL", font=monob, fill=ink)
        pd.text((pw - 34, y_tot + 14), f"${b['total']:,.2f}", font=monob, fill=(200, 30, 40, 255), anchor="ra")
    # printing reveal: paper slides down out of a "slot" at the top
    vis_rows = shown + (2 if t >= b["total_at"] else 0)
    vis_h = min(total_h, head_h + row_h * vis_rows + 40) if t >= t_rows[0] - 0.2 else head_h
    p_in = ease((t - b["t0"]) / 0.35)
    crop = paper.crop((0, total_h - vis_h, pw, total_h)) if False else paper.crop((0, 0, pw, vis_h))
    if a < 1:
        crop.putalpha(crop.getchannel("A").point(lambda v: int(v * a)))
    # slight tilt for a real-paper feel
    crop = crop.rotate(-1.2, resample=Image.BICUBIC, expand=True)
    y_top = Y0 + 110 - int((1 - p_in) * 200)
    cv.alpha_composite(crop, (x0 - 10, y_top))
    if b.get("kicker"):
        pill(cv, b["kicker"], X0, Y0 - 10, color=tuple(spec.get("accent", RED)), alpha=a)
    # SEASON TO DATE bar
    if t >= b["std_at"]:
        p = ease((t - b["std_at"]) / 0.3)
        val = b["std_prev"] + (b["std_new"] - b["std_prev"]) * ease((t - b["std_at"]) / 0.9)
        d = ImageDraw.Draw(cv)
        yb = 1375
        d.rectangle([X0, yb, X1, yb + 140], fill=RED + (int(245 * p * a),))
        d.text((X0 + 28, yb + 22), "SEASON TO DATE", font=F(INTER_XB, 36), fill=(255, 255, 255, int(255 * p * a)))
        d.text((X1 - 28, yb + 70), f"${val:,.2f}", font=F(ANTON, 92), fill=(255, 255, 255, int(255 * p * a)), anchor="rm")


def r_clock(cv, b, t, spec):
    a = beat_alpha(b, t)
    hh, mm = b["start"]
    ticks = b.get("ticks", [])
    add = sum(1 for tk in ticks if t >= tk)
    m = mm + add
    txt = f"{hh + m // 60}:{m % 60:02d}"
    size = b.get("size", 300)
    f = F(MONO_XB, size)
    glow_col = tuple(b.get("glow", (255, 70, 52)))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    yc = b.get("yc", 600)
    flick = 1.0 if (t - b["t0"]) > 0.3 else (0.3 if int((t - b["t0"]) * 20) % 2 else 1.0)
    d.text((X0 + (X1 - X0) / 2, yc), txt, font=f, fill=glow_col + (int(255 * a * flick),), anchor="mm")
    d.text((X1 - 10, yc + size * 0.62), b.get("ampm", "AM"), font=F(MONO_XB, 64), fill=glow_col + (int(230 * a * flick),), anchor="rm")
    glow = layer.filter(ImageFilter.GaussianBlur(28))
    glow2 = layer.filter(ImageFilter.GaussianBlur(8))
    cv.alpha_composite(glow); cv.alpha_composite(glow); cv.alpha_composite(glow2); cv.alpha_composite(layer)
    if b.get("kicker"):
        pill(cv, b["kicker"], X0, Y0, color=tuple(spec.get("accent", RED)), alpha=a)
    if b.get("lines"):
        size2 = b.get("line_size") or fit_size(b["lines"], X1 - X0, 150)
        placed = layout_block(b["lines"], size2, b.get("lines_yc", 1080))
        draw_words(cv, placed, size2, t, b["t0"] + b.get("lines_at", 0.35), stagger=0.09, alpha=a)


def r_end(cv, b, t, spec):
    a = beat_alpha(b, t, 0.3)
    size = b.get("size") or fit_size(b["lines"], X1 - X0, 140)
    placed = layout_block(b["lines"], size, b.get("yc", 700))
    draw_words(cv, placed, size, t, b["t0"] + 0.05, stagger=0.07, alpha=a)
    if b.get("sub"):
        ts = b["t0"] + b.get("sub_at", 1.0)
        if t >= ts:
            last_y = placed[-1][3] + int(size * 1.3)
            sub_text(cv, b["sub"], last_y + 20, size=46, alpha=min(1, (t - ts) / 0.25) * a)
    tf = b.get("follow_at")
    if tf and t >= tf:
        p = ease((t - tf) / 0.25)
        d = ImageDraw.Draw(cv)
        f = F(INTER_XB, 46)
        txt = spec.get("follow", "Follow for more from the rink.")
        y = 1400
        w = f.getlength(txt) + 60
        d.rounded_rectangle([X0, y, X0 + w, y + 86], 43, fill=(255, 255, 255, int(240 * p * a)))
        d.text((X0 + 30, y + 43), txt, font=f, fill=(12, 14, 18, int(255 * p * a)), anchor="lm")


# ---------------------------------------------------------------- build
def events_from(spec):
    ev = []
    for s in spec["shots"][1:]:
        ev.append({"t": s["t0"], "kind": "cut"})
    for b in spec["beats"]:
        if b["type"] in ("head", "end") and b["t0"] > 0.2:
            ev.append({"t": b["t0"], "kind": "pop"})
        if b["type"] == "split":
            ev.append({"t": b["t0"], "kind": "reveal"})
            for side, _, tp in b["points"]:
                ev.append({"t": tp, "kind": "reveal" if side == 0 else "pop"})
            if b.get("tally_at"):
                ev.append({"t": b.get("question_at", b["tally_at"] + 0.6), "kind": "final"})
        if b["type"] == "receipt":
            ev += [{"t": tr, "kind": "line"} for tr in b["row_times"]]
            ev.append({"t": b["total_at"], "kind": "total"})
        if b["type"] == "clock":
            ev += [{"t": tk, "kind": "tick"} for tk in b.get("ticks", [])]
            ev.append({"t": b["t0"], "kind": "pop"})
    return ev


def srt_time(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def write_srt(path, cues):
    with open(path, "w") as f:
        for i, (a, b, txt) in enumerate(cues, 1):
            f.write(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{txt}\n\n")


def build(spec, outdir):
    name = spec["name"]
    dur = spec["duration"]
    os.makedirs(outdir, exist_ok=True)
    tmp = os.path.join(outdir, ".tmp_" + name)
    os.makedirs(tmp, exist_ok=True)
    # ---- audio
    au = spec["audio"]
    ev = events_from(spec)
    logo_t = [0.04] + ([spec["follow_at"] - 60 / au["bpm"] * 1.0] if spec.get("follow_at") else [])
    mid = music.compose(au["series"], dur + 1.0, au["bpm"], au["key"], au.get("mode", "major"), au["seed"], au["prog"], ev, logo_times=logo_t)
    music.render_midi(mid, os.path.join(tmp, "music.wav"), gain=au.get("gain", 0.5))
    sfx = []
    for s in spec.get("sfx", []):
        s = dict(s); s["file"] = os.path.join(ROOT, s["file"]); sfx.append(s)
    # auto: whoosh on every head/end beat entrance and each split point
    wh = spec.get("whoosh")
    if wh:
        for e in ev:
            if e["kind"] in ("pop", "reveal", "cut") and e["t"] > 0.3:
                sfx.append({"file": os.path.join(ROOT, wh["file"]), "t": max(0, e["t"] - wh.get("lead", 0.12)), "gain": wh.get("gain", -14),
                            "dur": wh.get("dur", 0.45), "start": wh.get("start", 0), "duck": -3})
    music.mix(os.path.join(tmp, "music.wav"), dur, sfx, os.path.join(tmp, "mix.wav"), tape=au.get("tape", False))
    stats = music.loudnorm(os.path.join(tmp, "mix.wav"), os.path.join(tmp, "final.wav"))
    # ---- video
    vid = os.path.join(tmp, "video.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-b:v", "7M", "-maxrate", "9M", "-bufsize", "14M", "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    nfr = int(round(dur * FPS))
    cover = None
    for fi in range(nfr):
        t = fi / FPS
        active = [b for b in spec["beats"] if b["t0"] <= t < b["t1"] or (b is spec["beats"][-1] and t >= b["t0"])]
        split = next((b for b in active if b["type"] == "split"), None)
        if split:
            fr = np.zeros((H, W, 3), np.uint8)
            cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            r_split(cv, split, t, spec, fr)
            fr = finish(fr, fi, scrim=0.25)
        else:
            fr = background(spec["shots"], t)
            sc = max([b.get("scrim", 0.42) for b in active] or [0.42])
            fr = finish(fr, fi, scrim=sc, scrim_mid=active[0].get("scrim_mid", 0.5) if active else 0.5)
            cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for b in active:
            if b["type"] == "head":
                r_head(cv, b, t, spec)
            elif b["type"] == "receipt":
                r_receipt(cv, b, t, spec)
            elif b["type"] == "clock":
                r_clock(cv, b, t, spec)
            elif b["type"] == "end":
                r_end(cv, b, t, spec)
        base = Image.fromarray(fr).convert("RGBA")
        base.alpha_composite(cv)
        out = base.convert("RGB")
        if fi == 0:
            cover = out.copy()
        p.stdin.write(out.tobytes())
    p.stdin.close(); p.wait()
    mp4 = os.path.join(outdir, name + ".mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", os.path.join(tmp, "final.wav"), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", "-movflags", "+faststart", mp4], check=True)
    cover.save(os.path.join(outdir, name + "-cover.jpg"), quality=92)
    write_srt(os.path.join(outdir, name + ".srt"), spec["srt"])
    json.dump({"loudness": stats}, open(os.path.join(tmp, "stats.json"), "w"))
    print(name, "loudness", stats)
    return stats


def render_frame(spec, t, fi=0):
    active = [b for b in spec["beats"] if b["t0"] <= t < b["t1"] or (b is spec["beats"][-1] and t >= b["t0"])]
    split = next((b for b in active if b["type"] == "split"), None)
    if split:
        fr = np.zeros((H, W, 3), np.uint8)
        cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        r_split(cv, split, t, spec, fr)
        fr = finish(fr, fi, scrim=0.25)
    else:
        fr = background(spec["shots"], t)
        sc = max([b.get("scrim", 0.42) for b in active] or [0.42])
        fr = finish(fr, fi, scrim=sc, scrim_mid=active[0].get("scrim_mid", 0.5) if active else 0.5)
        cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for b in active:
        {"head": r_head, "receipt": r_receipt, "clock": r_clock, "end": r_end}.get(b["type"], lambda *a: None)(cv, b, t, spec)
    base = Image.fromarray(fr).convert("RGBA")
    base.alpha_composite(cv)
    return base.convert("RGB")


if __name__ == "__main__":
    spec = json.load(open(sys.argv[1]))
    if len(sys.argv) > 3:  # preview: photoreel.py spec.json outdir t1,t2,...
        for t in [float(x) for x in sys.argv[3].split(",")]:
            _CLIPS.clear()
            render_frame(spec, t).save(os.path.join(sys.argv[2], f"prev-{spec['name'][:7]}-{t:05.2f}.jpg"), quality=85)
    else:
        build(spec, sys.argv[2])
