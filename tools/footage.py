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


def render_beat(beat, follow, path):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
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
        d.rounded_rectangle([SIDE, y, SIDE + tw + 44, y + 68], 14, fill=lib.RED + (255,))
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
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(c.get("start", 0)), "-t", str(dur),
                        "-i", c["file"], "-an", "-vf", vf, "-c:v", "libx264", "-preset", "veryfast",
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
        render_beat(b, spec.get("follow") if i == len(beats) - 1 else None, png)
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
        cues = [(b["t0"], b["t1"], " ".join(l.replace("*", "") for l in b["lines"])) for b in beats]
        lib.write_srt(out.rsplit(".", 1)[0] + ".srt", cues)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", "0", "-i", out, "-frames:v", "1",
                    out.rsplit(".", 1)[0] + "-cover.jpg"], check=True)


if __name__ == "__main__":
    build(json.load(open(sys.argv[1])), sys.argv[2])
