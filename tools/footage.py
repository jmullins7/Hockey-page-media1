"""Footage reels: real rink clips (Pexels, free commercial license) + huge typeset captions.

Usage: python3 footage.py spec.json out.mp4

Spec:
{
  "clips": [{"file": "path.mp4", "start": 0, "dur": 6, "pan": "lr"|"rl"|"none"}],
  "beats": [{"t0": 0, "t1": 3.2, "tag": "DEBATE NIGHT", "lines": ["UP 9-0 IN THE 3RD.", "DO YOU *KEEP SCORING?*"]}],
  "follow": "Follow for more from the rink.",
  "music": {"seed": 11, "bpm": 84, "prog": "am_f_c_g"},
  "srt": true
}
Optional: "accent": [r,g,b] per series (tag color); a beat may carry "panel" (receipt or
fieldcard, see render_panel) instead of "lines". Clip files resolve against $STOCK_DIR
(Pexels files downloaded at build time, not committed).
Words wrapped in *asterisks* get the accent color. Beat 0 must start at t0=0 so
frame 0 (Facebook's thumbnail) already shows the hook.
"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
import lib

W, H = 1080, 1920
ACCENT = (255, 210, 63)
BOX = (10, 12, 16, 228)
SAFE_TOP, SAFE_BOTTOM = 300, 1400   # keep clear of FB's top bar and bottom caption/buttons
SIDE = 70


def tokens(line):
    out, acc = [], False
    for part in line.split("*"):
        for w in part.split():
            out.append((w, acc))
        acc = not acc
    return out


def layout_line(fnt, toks, maxw):
    rows, cur = [], []
    for t in toks:
        trial = cur + [t]
        if cur and lib.text_w(fnt, " ".join(w for w, _ in trial)) > maxw:
            rows.append(cur); cur = [t]
        else:
            cur = trial
    if cur:
        rows.append(cur)
    return rows


def render_panel(img, beat, accent):
    """Panel beats (added 2026-12-10): a typeset card laid over the footage instead of big lines.
    style "receipt": torn thermal-paper strip, mono line items, dotted leaders, exact TOTAL and an
      optional running line (e.g. SEASON TO DATE). Rows reveal one per beat if split into beats.
    style "fieldcard": cream field-guide index card with a species name, a drawn skate-blade
      rule, and HABITAT / CALL / DIET / HOW TO SPOT rows."""
    pn = beat["panel"]
    d = ImageDraw.Draw(img)
    x0, x1 = SIDE, W - SIDE
    y = SAFE_TOP + 10
    if beat.get("tag"):
        tag_f = lib.font(lib.INTER_B, 44)
        tw = lib.text_w(tag_f, beat["tag"])
        d.rounded_rectangle([x0, y, x0 + tw + 44, y + 68], 14, fill=accent + (255,))
        d.text((x0 + 22, y + 34), beat["tag"], font=tag_f, fill=(255, 255, 255), anchor="lm")
        y += 92
    if pn["style"] == "receipt":
        mono = lib.font(lib.MONO_M, 40)
        monob = lib.font(os.path.expanduser("~/fonts/jbm/fonts/ttf/JetBrainsMono-ExtraBold.ttf"), 46)
        rows = pn["rows"]
        h = 150 + 62 * len(rows) + 90 + (70 if pn.get("running") else 0) + 40
        paper = Image.new("RGBA", (x1 - x0, h), (246, 243, 234, 250))
        pd = ImageDraw.Draw(paper)
        # thermal-paper grain + faint fold line
        rnd = __import__("random").Random(len(rows) * 7 + h)
        for _ in range(1400):
            px, py = rnd.randrange(paper.width), rnd.randrange(h)
            pd.point((px, py), fill=(220, 215, 200, 255))
        pd.line([(0, h // 2), (paper.width, h // 2)], fill=(232, 228, 216, 255), width=2)
        # torn zigzag bottom edge
        teeth = [(0, h - 18)]
        for i, tx in enumerate(range(0, paper.width + 24, 24)):
            teeth.append((tx, h if i % 2 else h - 18))
        teeth += [(paper.width, h), (paper.width, h + 2), (0, h + 2)]
        mask = Image.new("L", paper.size, 255)
        md = ImageDraw.Draw(mask)
        md.polygon([(0, h)] + teeth[1:-3] + [(paper.width, h)], fill=0)
        ink = (34, 34, 38)
        cx = paper.width // 2
        pd.text((cx, 52), pn.get("title", "").upper(), font=monob, fill=ink, anchor="mm")
        pd.text((cx, 100), pn.get("subtitle", ""), font=lib.font(lib.MONO, 30), fill=(110, 108, 100), anchor="mm")
        yy = 150
        upto = pn.get("upto", len(rows))   # (Dec 15) rows past `upto` keep their space but stay blank
        for ri, (lab, val) in enumerate(rows):
            if ri >= upto:
                yy += 62
                continue
            pd.text((34, yy), lab, font=mono, fill=ink, anchor="lm")
            vw = lib.text_w(mono, val)
            pd.text((paper.width - 34, yy), val, font=mono, fill=ink, anchor="rm")
            lw = lib.text_w(mono, lab)
            for dx in range(int(34 + lw + 14), int(paper.width - 34 - vw - 10), 16):
                pd.ellipse([dx, yy + 8, dx + 4, yy + 12], fill=(160, 156, 146))
            yy += 62
        pd.line([(34, yy - 18), (paper.width - 34, yy - 18)], fill=ink, width=3)
        if not pn.get("hide_total"):
            pd.text((34, yy + 26), pn["total"][0], font=monob, fill=ink, anchor="lm")
            pd.text((paper.width - 34, yy + 26), pn["total"][1], font=monob, fill=lib.RED, anchor="rm")
        yy += 90
        if pn.get("running") and not pn.get("hide_running"):
            pd.rectangle([20, yy - 14, paper.width - 20, yy + 50], fill=ink)
            pd.text((40, yy + 18), pn["running"][0], font=lib.font(lib.MONO_M, 36), fill=(246, 243, 234), anchor="lm")
            pd.text((paper.width - 40, yy + 18), pn["running"][1], font=monob, fill=accent, anchor="rm")
        paper.putalpha(Image.composite(paper.getchannel("A"), Image.new("L", paper.size, 0), mask))
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle([x0 + 10, y + 16, x1 + 10, y + h + 16], fill=(0, 0, 0, 150))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
        img.alpha_composite(paper.rotate(-1.2, expand=True, resample=Image.BICUBIC), (x0 - 8, y))
    elif pn["style"] == "fieldcard":
        rows = pn["rows"]
        lab_f = lib.font(lib.INTER_B, 30)
        val_f = lib.font(lib.INTER_SB, 44)
        name_f = lib.font(lib.ANTON, 96)
        cw = x1 - x0
        # pre-wrap values
        wrapped = []
        for lab, val in rows:
            words, lines, cur = val.split(), [], ""
            for w_ in words:
                t = (cur + " " + w_).strip()
                if lib.text_w(val_f, t) > cw - 80 and cur:
                    lines.append(cur); cur = w_
                else:
                    cur = t
            lines.append(cur)
            wrapped.append((lab, lines))
        h = 236 + sum(48 + 54 * len(ls) + 18 for _, ls in wrapped) + 30
        card = Image.new("RGBA", (cw, h), (243, 236, 219, 252))
        cd = ImageDraw.Draw(card)
        for ly in range(232, h, 54):   # index-card ruling
            cd.line([(0, ly), (cw, ly)], fill=(190, 208, 226, 255), width=2)
        cd.rectangle([0, 0, cw, 14], fill=accent)
        cd.line([(70, 14), (70, h)], fill=(232, 160, 160, 255), width=2)
        cd.text((90, 40), pn.get("kicker", "SPECIES NO. --"), font=lab_f, fill=(120, 100, 80))
        nm, ns = pn["name"].upper(), 96
        while ns > 60 and lib.text_w(name_f, nm) > cw - 120:   # (Dec 18) shrink long names to fit
            ns -= 4
            name_f = lib.font(lib.ANTON, ns)
        cd.text((88, 72 + (96 - ns) // 2), nm, font=name_f, fill=(30, 30, 34))
        # original drawn skate-blade rule under the name
        bx = 90
        cd.rounded_rectangle([bx, 214, bx + 340, 222], 4, fill=(60, 64, 72))
        cd.polygon([(bx + 340, 214), (bx + 370, 204), (bx + 372, 214), (bx + 344, 222)], fill=(60, 64, 72))
        yy = 256
        for lab, ls in wrapped:
            cd.text((90, yy), lab.upper(), font=lab_f, fill=accent)
            yy += 48
            for ln in ls:
                cd.text((90, yy), ln, font=val_f, fill=(30, 30, 34))
                yy += 54
            yy += 18
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle([x0 + 12, y + 18, x1 + 12, y + h + 18], fill=(0, 0, 0, 160))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
        img.alpha_composite(card.rotate(0.8, expand=True, resample=Image.BICUBIC), (x0 - 6, y))
    return img


def render_beat(beat, follow, path, accent=None):
    accent = tuple(accent) if accent else lib.RED
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if beat.get("panel"):
        img = render_panel(img, beat, accent)
        if follow:
            d = ImageDraw.Draw(img)
            ff = lib.font(lib.INTER_B, 42)
            fw = lib.text_w(ff, follow)
            d.rounded_rectangle([SIDE, SAFE_BOTTOM + 40, SIDE + fw + 40, SAFE_BOTTOM + 112], 12, fill=BOX)
            d.text((SIDE + 20, SAFE_BOTTOM + 76), follow, font=ff, fill=ACCENT, anchor="lm")
        img.save(path)
        return
    # biggest size where every written line stays on one row (down to 104px);
    # otherwise the biggest size that wraps into <= 6 rows
    maxw = W - 2 * SIDE - 60
    chosen = None
    for size in (150, 140, 130, 120, 112, 104):
        f = lib.font(lib.ANTON, size)
        if all(lib.text_w(f, ln.replace("*", "").upper()) <= maxw for ln in beat["lines"]):
            chosen = size
            break
    for size in ([chosen] if chosen else (150, 136, 124, 112, 100, 90)):
        f = lib.font(lib.ANTON, size)
        rows = []
        for ln in beat["lines"]:
            rows += layout_line(f, tokens(ln.upper()), maxw)
        if len(rows) <= 6:
            break
    lh = int(size * 1.12)
    tag_f = lib.font(lib.INTER_B, 44)
    tag = beat.get("tag")
    block_h = len(rows) * lh + (90 if tag else 0)
    y = max(SAFE_TOP, (SAFE_TOP + SAFE_BOTTOM) // 2 - block_h // 2 - 120)
    d = ImageDraw.Draw(img)
    if tag:
        tw = lib.text_w(tag_f, tag)
        d.rounded_rectangle([SIDE, y, SIDE + tw + 44, y + 68], 14, fill=accent + (255,))
        d.text((SIDE + 22, y + 34), tag, font=tag_f, fill=(255, 255, 255), anchor="lm")
        y += 90
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    boxes = []
    for r in rows:
        txt = " ".join(w for w, _ in r)
        rw = lib.text_w(f, txt)
        x0 = SIDE
        boxes.append((x0, y, r))
        sd.rounded_rectangle([x0 - 4, y - 4, x0 + rw + 56, y + lh + 4], 18, fill=(0, 0, 0, 120))
        y += lh + 10
    img = Image.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(14)), img)
    d = ImageDraw.Draw(img)
    for x0, yy, r in boxes:
        txt = " ".join(w for w, _ in r)
        rw = lib.text_w(f, txt)
        d.rounded_rectangle([x0, yy, x0 + rw + 52, yy + lh], 16, fill=BOX)
        x = x0 + 26
        for w, acc in r:
            d.text((x, yy + lh // 2 + 4), w, font=f, fill=ACCENT if acc else (255, 255, 255), anchor="lm")
            x += lib.text_w(f, w + " ")
    if follow:
        ff = lib.font(lib.INTER_B, 42)
        fw = lib.text_w(ff, follow)
        d.rounded_rectangle([SIDE, SAFE_BOTTOM - 10, SIDE + fw + 40, SAFE_BOTTOM + 62], 12, fill=BOX)
        d.text((SIDE + 20, SAFE_BOTTOM + 26), follow, font=ff, fill=ACCENT, anchor="lm")
    img.save(path)


def build(spec, out):
    tmp = tempfile.mkdtemp()
    # 1) footage: crop each clip to 9:16, gentle pan, slight darken + contrast
    parts = []
    for i, c in enumerate(spec["clips"]):
        p = os.path.join(tmp, f"c{i}.mp4")
        dur = c["dur"]
        pan = c.get("pan", "lr")
        if pan == "lr":
            xexpr = f"(iw-ow)*(0.35+0.3*t/{dur})"
        elif pan == "rl":
            xexpr = f"(iw-ow)*(0.65-0.3*t/{dur})"
        else:
            xexpr = "(iw-ow)/2"
        vf = (f"scale=-2:2112,crop=1188:2112:'{xexpr}':0,scale={W}:{H},fps=30,"
              "eq=contrast=1.08:brightness=-0.06:saturation=1.1,setsar=1")
        src = c["file"] if os.path.isabs(c["file"]) else os.path.join(os.environ.get("STOCK_DIR", "."), os.path.basename(c["file"]))
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(c.get("start", 0)), "-t", str(dur),
                        "-i", src, "-an", "-vf", vf, "-c:v", "libx264", "-preset", "veryfast",
                        "-crf", "18", p], check=True)
        parts.append(p)
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    base = os.path.join(tmp, "base.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                    "-c", "copy", base], check=True)
    total = sum(c["dur"] for c in spec["clips"])

    # 2) caption overlays
    beats = spec["beats"]
    inputs, chain, last = ["-i", base], [], "[0:v]"
    for i, b in enumerate(beats):
        png = os.path.join(tmp, f"b{i}.png")
        render_beat(b, spec.get("follow") if i == len(beats) - 1 else None, png, spec.get("accent"))
        inputs += ["-loop", "1", "-t", str(total), "-i", png]
        t0, t1 = b["t0"], b["t1"]
        fade_in = "" if t0 == 0 else f",fade=in:st={t0}:d=0.18:alpha=1"
        chain.append(f"[{i+1}:v]format=rgba{fade_in},fade=out:st={t1-0.15}:d=0.15:alpha=1[o{i}]")
        chain.append(f"{last}[o{i}]overlay=0:0:enable='between(t,{t0},{t1})'[v{i}]")
        last = f"[v{i}]"

    # 3) music
    m = spec.get("music", {})
    wav = os.path.join(tmp, "music.wav")
    lib.make_music(wav, total + 1, bpm=m.get("bpm", 84), seed=m.get("seed", 1), prog=m.get("prog", "am_f_c_g"))
    inputs += ["-i", wav]
    a = len(beats) + 1
    chain.append(f"[{a}:a]atrim=0:{total},afade=out:st={total-1.2}:d=1.2,volume=0.9[aud]")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(chain),
                    "-map", last, "-map", "[aud]", "-t", str(total), "-c:v", "libx264", "-preset", "veryfast",
                    "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", out], check=True)
    if spec.get("srt", True):
        cues = [(b["t0"], b["t1"], b.get("srt") or " ".join(l.replace("*", "") for l in b["lines"])) for b in beats]
        lib.write_srt(out.rsplit(".", 1)[0] + ".srt", cues)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", "0", "-i", out, "-frames:v", "1",
                    out.rsplit(".", 1)[0] + "-cover.jpg"], check=True)


if __name__ == "__main__":
    build(json.load(open(sys.argv[1])), sys.argv[2])
