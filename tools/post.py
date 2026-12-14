"""Daily normal post (image) renderer, added 2026-12-13. 1080x1350 portrait.

Usage: python3 post.py spec.json out.jpg

style "thisorthat": real rink photo (graded like the reels), kicker pill, huge Anton
question, two big pick-a-side panels (A / B) with the red accent, small Page name footer.
style "quote": real rink photo, one big relatable line, Page name footer.
style "card" (Dec 14): original text-post card (the Page's avatar mark, name, time line and the
post text in Inter) floating over a dimmed, blurred real rink photo. No platform logos, no
fake like/share counts.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
import photoreel as R

PW, PH = 1080, 1350


def render_card(spec, out):
    src = R.graded_source(spec["photo"], spec.get("crop"), spec.get("grade", "cool"), (PW, PH))
    fr = R.kb_frame(src, 0.5, "none", spec.get("focus", (0.5, 0.5)), (PW, PH), zoom=0.0)
    bg = Image.fromarray(np.clip(fr.astype(np.float32) * 0.62, 0, 255).astype(np.uint8))
    bg = bg.filter(ImageFilter.GaussianBlur(3)).convert("RGBA")
    body_f = R.F(R.INTER_SB, spec.get("size", 54))
    cw = PW - 2 * 64
    rows = []
    for para in spec["text"].split("\n"):
        cur = ""
        for w in para.split():
            t = (cur + " " + w).strip()
            if body_f.getlength(t) > cw - 100 and cur:
                rows.append(cur); cur = w
            else:
                cur = t
        rows.append(cur)
    lh = int(spec.get("size", 54) * 1.36)
    ch = 60 + 120 + 40 + lh * len(rows) + 40 + 70
    cx0, cy0 = 64, (PH - ch) // 2 - 20
    sh = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([cx0 + 8, cy0 + 22, cx0 + cw + 8, cy0 + ch + 22], 36, fill=(0, 0, 0, 170))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
    d = ImageDraw.Draw(bg)
    d.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + ch], 36, fill=(250, 250, 248, 255))
    ax, ay = cx0 + 50, cy0 + 60
    d.ellipse([ax, ay, ax + 110, ay + 110], fill=R.RED + (255,))
    d.text((ax + 55, ay + 58), "BHD", font=R.F(R.ANTON, 44), fill=(255, 255, 255), anchor="mm")
    d.text((ax + 140, ay + 18), spec.get("name", "Broke Hockey Dad"), font=R.F(R.INTER_XB, 46), fill=(18, 20, 24))
    d.text((ax + 140, ay + 74), spec.get("meta", ""), font=R.F(R.INTER_B, 32), fill=(120, 124, 132))
    y = ay + 160
    for r in rows:
        d.text((ax, y), r, font=body_f, fill=(22, 24, 28))
        y += lh
    d.line([(ax, cy0 + ch - 70), (cx0 + cw - 50, cy0 + ch - 70)], fill=(226, 226, 222), width=2)
    d.text((ax, cy0 + ch - 36), spec.get("foot", ""), font=R.F(R.INTER_B, 28), fill=(140, 144, 150), anchor="lm")
    bg.convert("RGB").save(out, quality=93)


def render(spec, out):
    if spec["style"] == "card":
        return render_card(spec, out)
    src = R.graded_source(spec["photo"], spec.get("crop"), spec.get("grade", "cool"), (PW, PH))
    fr = R.kb_frame(src, 0.5, "none", spec.get("focus", (0.5, 0.5)), (PW, PH), zoom=0.0)
    a = fr.astype(np.float32)
    yy = np.linspace(0, 1, PH)[:, None]
    mult = 1 - 0.62 * np.clip((0.62 - yy) / 0.62, 0, 1) ** 0.8 - 0.35 * np.clip((yy - 0.6) / 0.4, 0, 1)
    a = a * mult[..., None]
    rng = np.random.default_rng(5)
    a += rng.normal(0, 5, a.shape[:2])[..., None]
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    cv = Image.new("RGBA", img.size, (0, 0, 0, 0))
    x0, x1 = 70, PW - 70
    y = 80
    if spec.get("kicker"):
        R.pill(cv, spec["kicker"], x0, y, size=38)
        y += 100
    lines = spec["lines"]
    size = R.fit_size(lines, x1 - x0, spec.get("maxsize", 190))
    placed = R.layout_block(lines, size, y + len(lines) * size * 0.62, x_left=x0, maxw=x1 - x0)
    R.draw_words(cv, placed, size, 0, 0, static=True)
    y = placed[-1][3] + int(size * 1.35)
    d = ImageDraw.Draw(cv)
    if spec["style"] == "thisorthat":
        opts = spec["options"]
        gap = 26
        bw = (x1 - x0 - gap) // 2
        bh = spec.get("box_h", 330)
        yb = max(y + 30, PH - bh - 170)
        for i, (lab, txt) in enumerate(zip(("A", "B"), opts)):
            bx = x0 + i * (bw + gap)
            col = R.RED if i == 0 else (40, 120, 230)
            d.rounded_rectangle([bx, yb, bx + bw, yb + bh], 26, fill=(8, 11, 16, 225))
            d.rounded_rectangle([bx, yb, bx + bw, yb + 14], 7, fill=col + (255,))
            d.ellipse([bx + 30, yb + 44, bx + 120, yb + 134], fill=col + (255,))
            d.text((bx + 75, yb + 89), lab, font=R.F(R.ANTON, 66), fill=(255, 255, 255, 255), anchor="mm")
            osz = R.fit_size([txt], bw - 60, 92, minsize=40) if "\n" not in txt else 80
            rows = txt.split("\n")
            for j, r in enumerate(rows):
                d.text((bx + 30, yb + 160 + j * int(osz * 1.12)), r, font=R.F(R.ANTON, osz), fill=(255, 255, 255, 255))
        mid = x0 + bw + gap // 2
        d.ellipse([mid - 46, yb - 46, mid + 46, yb + 46], fill=(255, 255, 255, 255))
        d.text((mid, yb), "OR", font=R.F(R.ANTON, 44), fill=(12, 14, 18, 255), anchor="mm")
    elif spec.get("sub"):
        R.sub_text(cv, spec["sub"], y + 10, size=44, maxw=x1 - x0, x=x0)
    f = R.F(R.INTER_XB, 30)
    d.text((x0, PH - 64), spec.get("footer", "BROKE HOCKEY DAD"), font=f, fill=(255, 255, 255, 200), anchor="lm")
    img.alpha_composite(cv)
    img.convert("RGB").save(out, quality=93)


if __name__ == "__main__":
    render(json.load(open(sys.argv[1])), sys.argv[2])
