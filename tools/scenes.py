"""Series-specific reel scenes (added 2026-11-25).

Each series gets its own look instead of the shared navy page:
  receipt   -> The Season Ledger: thermal receipt printing line by line on paper, running
               SEASON TO DATE counter that carries across episodes.
  dashboard -> 4 AM Club: night windshield + road, glowing dashboard clock that ticks to
               each timestamp, log of the morning stacking above.
  split     -> Debate Night: two-column split (red vs blue), points land alternately.
  fieldguide-> Rink Field Guide: cream naturalist card on topo-green, drawn icon, entries + FIELD NOTE stamp (2026-11-26).
               spec "icon": toque | whistle (2026-11-27).
  hotel     -> 4 AM Club, tournament-hotel edition: dark room, curtain light sliver, nightstand
               seven-segment alarm clock ticking to each timestamp (2026-11-27).
  groupchat -> topical: the team parents' group chat at night on a drawn phone, role-labelled
               senders, typing dots, bubbles pop in and the thread scrolls (2026-11-28).
  forecast  -> topical: local-TV-weather parody, five-day forecast tiles with drawn weather glyphs,
               FUNK INDEX readings, yellow ADVISORY payoff, crawling ticker (2026-11-29).
               fieldguide icon "notebook" added the same day.
  calendar  -> topical: drawn fridge wall-calendar (binder clip, weekday bar, weekend shading, practice
               ticks), marker bands wipe across event days, caption panel, red-marker circle payoff (2026-11-30).
  corkboard -> topical: the rink LOST & FOUND corkboard. Cork texture in a wood frame, a taped paper
               sign, index cards drop in with pushpins at slight angles, caption panel, red CLAIMED
               stamp slams onto the payoff card (2026-12-01). fieldguide icon "tape" added the same day.
  signwall  -> topical: laminated rink-rules sign taped to a painted cinderblock wall, printed rules type on,
               red-marker notes write themselves on under each, marker circle on the payoff rule (2026-12-02).
               fieldguide icon "thermos" added the same day.
  letter    -> topical: torn-out spiral notebook page on a lamp-lit walnut kitchen table; lines write on in
               ballpoint-blue handwriting, one item crossed out and corrected, red P.S., original margin
               doodle (stick + puck + star) (2026-12-03). dashboard gains optional "snow" flurries.
  chalkboard-> topical: the rink snack-bar menu chalkboard in a wood frame on painted paneling; chalk-textured
               handwriting writes on item by item, chalk cup doodle, taped CASH ONLY sign, chalk box payoff (2026-12-04).
               fieldguide icon "phone" (phone clamped to the glass, recording) and split "meter" option added the same day.
  gifttags  -> topical: team holiday-party gift exchange. Original wrapping paper (green, drawn pucks + snowflakes),
               satin ribbon + drawn bow, kraft gift tags on twine swing in and settle (damped pendulum about the
               punched hole), marker-written gift names, red stamp payoff on one tag (2026-12-05).
  whiteboard-> Debate Night variant: locker-room dry-erase board (aluminum frame, ghosted old marker, faint printed
               rink diagram), question written on in marker, red vs blue columns with tally marks per side,
               points write on, yellow sticky-note payoff, marker tray (2026-12-06). fieldguide icon "cowbell" and
               optional fieldguide "hook" (a stance line under the kicker, by ~1 s) added the same day.
  scoresheet-> Debate Night variant: the official game report on the scorekeeper's clipboard (hardboard, steel clip,
               printed HOME/VISITOR/PER. boxes filled in by hand, red-Sharpie question, red/blue printed table, ballpoint
               points with check marks, running COUNT row, rubber-stamp payoff) (2026-12-07). dashboard gains "frost"
               [t_start, t_end] (windshield frost cleared by the defroster) and an optional "hook" stance line.
  lockers   -> Debate Night variant: two open wooden locker-room stalls on painted cinderblock; side labels on
               nameplate tape, points slapped on as torn white hockey-tape strips in marker, a puck drops onto that
               stall's bench per point (physical tally) + count badge, stance question on the wall, YOUR CALL stamp
               (2026-12-08). fieldguide icon "mitten" and receipt "hook" (stance line above the printer) added the same day.
  hoteldoors-> Debate Night variant: tournament-hotel hallway (striped wallpaper, sconce glow, patterned carpet), two
               numbered room doors as the sides; points are pen-written hotel-notepad sheets taped to that door, the
               door's key-card LED blinks green per point, engraved kick-plate VOTES count, swinging DO NOT DISTURB
               hanger, YOUR CALL stamp (2026-12-09).
  backyard  -> Debate Night variant: night backyard rink (stars, moon, snowy yard, homemade board-and-liner rink in
               perspective, mini net, hose + shovel in the snowbanks); sides are hand-painted plywood signs on 2x4 stakes,
               a string of patio lights sags between them and lights one bulb per point on that side, painted tally
               circles, points are kraft-cardboard tags zip-tied to an orange snow fence that swing in, falling snow,
               YOUR CALL stamp (2026-12-11). signwall bottom panel now auto-fits its headline.
  centerice -> Debate Night variant: top-down center ice (scratched, glare-lit ice, red line splitting the two sides,
               faceoff circle), side banners on the dasher boards with counts, each point is a puck shot from the dot that
               leaves a spray trail and lands its card, pucks line up per side as the tally, a two-color A/B coin spins on
               the dot the whole reel and never lands, YOUR CALL stamp (2026-12-12). hotel gains an optional "hook".
  scoreboard-> topical/parents' scoreboard: rink rafters + scoreboard, amber seven-segment
               stat rows that light up one by one (2026-11-27).

Usage: python3 scenes.py spec.json outdir
Everything is drawn programmatically (PIL); music is original (lib.make_music).
"""
import os, sys, json, math, random, subprocess, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from lib import *

W, H, FPS = 1080, 1920, 30
X = 96
COVER_SECS = 0.4
INK = (34, 30, 28)
PAPER = (246, 242, 232)
BLUE = (58, 120, 214)
TEAL = (110, 236, 214)


# ---------------------------------------------------------------- helpers
def vgrad(w, h, top, bot):
    y = np.linspace(0, 1, h)[:, None, None]
    a = np.array(top, float)[None, None, :]
    b = np.array(bot, float)[None, None, :]
    arr = (a + (b - a) * y) * np.ones((1, w, 1))
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8), "RGB")


def noise_overlay(img, amount=10, seed=0):
    rnd = np.random.default_rng(seed)
    arr = np.asarray(img).astype(np.int16)
    n = rnd.normal(0, amount, arr.shape[:2])[..., None]
    return Image.fromarray((arr + n).clip(0, 255).astype(np.uint8), "RGB")


def fit_size(fpath, lines, maxw, start, minimum):
    size = start
    while size > minimum and max(font(fpath, size).getlength(s) for s in lines) > maxw:
        size -= 4
    return size


def cover_card(bg, kicker, lines, sub=None, color=WHITE, kcolor=RED, scolor=SLATE, panel=None):
    """Frame-0 title card (Facebook thumbnail). Optional dark panel for busy backgrounds."""
    img = bg.copy().convert("RGBA")
    size = fit_size(ANTON, lines, W - 2 * X, 190, 110)
    hf = font(ANTON, size)
    lh = int(size * 1.03)
    block = len(lines) * lh
    y0 = (H - block) // 2 - 60
    if panel:
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle([50, y0 - 160, W - 50, y0 + block + 190], 36, fill=panel)
        img.alpha_composite(ov)
    d = ImageDraw.Draw(img)
    d.text((W // 2, y0 - 90), kicker, font=font(INTER_B, 44), fill=kcolor, anchor="ma")
    for i, s in enumerate(lines):
        d.text((W // 2, y0 + i * lh), s, font=hf, fill=color, anchor="ma")
    if sub:
        sf = font(INTER_SB, 48)
        y = y0 + block + 50
        for ln in wrap(sf, sub, W - 2 * X):
            d.text((W // 2, y), ln, font=sf, fill=scolor, anchor="ma")
            y += 62
    return img.convert("RGB")


def typed(s, t, start, cps=38):
    """Typewriter reveal of s from time start."""
    n = int(max(0, t - start) * cps)
    return s[:n]


# ---------------------------------------------------------------- RECEIPT (Season Ledger)
def receipt_bg(seed):
    bg = vgrad(W, H, (52, 40, 34), (22, 18, 16))
    # faint counter-top grain
    d = ImageDraw.Draw(bg, "RGBA")
    rnd = random.Random(seed)
    for _ in range(120):
        y = rnd.uniform(0, H)
        d.line([(0, y), (W, y + rnd.uniform(-30, 30))], fill=(255, 220, 180, rnd.randint(3, 9)), width=rnd.randint(1, 3))
    return noise_overlay(bg, 5, seed)


PX0, PX1 = 70, W - 70  # paper edges


def paper_layer(top, bottom, seed):
    """Paper strip with zigzag torn bottom edge and soft shadow."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pts = [(PX0, top), (PX1, top)]
    x = PX1
    zig = 18
    up = True
    while x > PX0:
        x2 = max(PX0, x - zig)
        pts.append((x2, bottom + (0 if up else 14)))
        up = not up
        x = x2
    ImageDraw.Draw(sh).polygon([(px + 10, py + 16) for px, py in pts], fill=(0, 0, 0, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    ImageDraw.Draw(lay).polygon(pts, fill=PAPER + (255,))
    lay = Image.alpha_composite(sh, lay)
    return lay


def render_receipt(spec, t, bg, paper_cache):
    img = bg.copy().convert("RGBA")
    items = spec["items"]
    t0, step = spec["first"], spec["step"]
    n = len(items)
    # timeline
    sub_t = t0 + n * step                 # subtotal prints
    std_t = sub_t + 1.0                    # season-to-date box
    end_t = std_t + spec.get("hold", 2.6)  # footer
    top = 170
    row = 88
    y_items = top + 290
    y_sub = y_items + n * row + 40
    y_std = y_sub + 120
    full_bottom = y_std + 240
    # paper grows as lines print (feeds out of the printer slot at top)
    # paper feeds out one line at a time, always ahead of the ink
    events = [(t0 - 10, y_items - 10)]
    for i in range(n):
        events.append((t0 + i * step, y_items + (i + 1) * row + 6))
    events.append((sub_t, y_sub + 96))
    events.append((std_t, full_bottom))
    prev, bottom = events[0][1], events[0][1]
    for et, eb in events[1:]:
        if t >= et:
            k = ease((t - et) / 0.25)
            bottom = int(prev + (eb - prev) * k)
            prev = eb
    key = bottom // 6
    if key not in paper_cache:
        paper_cache[key] = paper_layer(top - 40, bottom, spec.get("seed", 1))
    img.alpha_composite(paper_cache[key])
    d = ImageDraw.Draw(img)
    # optional stance hook above the printer (2026-12-08): lands by ~1 s so the first line is a take
    if spec.get("hook"):
        ah = ease((t - COVER_SECS - 0.2) / 0.4)
        draw_text_alpha(img, (W // 2, 10), spec["hook"], font(ANTON, 58), (255, 214, 120), ah, dy=int(10 * (1 - ah)), anchor="ma")
        d = ImageDraw.Draw(img)
    # printer slot
    d.rounded_rectangle([PX0 - 40, top - 70, PX1 + 40, top - 30], 14, fill=(18, 16, 15))
    d.rectangle([PX0 - 10, top - 44, PX1 + 10, top - 36], fill=(5, 5, 5))
    cx = W // 2
    # header on paper
    d.text((cx, top + 6), "THE SEASON LEDGER", font=font(ANTON, 100), fill=INK, anchor="ma")
    d.text((cx, top + 132), spec["episode"], font=font(MONO_M, 36), fill=(110, 100, 92), anchor="ma")
    d.text((cx, top + 196), "-" * 34, font=font(MONO, 36), fill=(150, 140, 130), anchor="ma")
    total = 0.0
    lx, rx = PX0 + 44, PX1 - 44
    for i, it in enumerate(items):
        ti = t0 + i * step
        if t < ti:
            continue
        yy = y_items + i * row
        lab = typed(it["label"], t, ti, cps=60)
        d.text((lx, yy), lab, font=font(MONO_M, 42), fill=INK)
        if t > ti + 0.35:
            d.text((rx, yy), it["price"], font=font(MONO_M, 42), fill=INK, anchor="ra")
            total += it["amt"]
    if t >= sub_t:
        d.text((cx, y_sub - 40), "-" * 34, font=font(MONO, 36), fill=(150, 140, 130), anchor="ma")
        d.text((lx, y_sub + 8), spec["sub_label"], font=font(MONO_M, 44), fill=INK)
        d.text((rx, y_sub), f"${spec['today_total']:,.2f}", font=font(ANTON, 68), fill=INK, anchor="ra")
    if t >= std_t:
        a = ease((t - std_t) / 0.4)
        k = ease((t - std_t - 0.3) / 1.4)
        val = spec["prev_std"] + (spec["new_std"] - spec["prev_std"]) * k
        box = [lx - 10, y_std, rx + 10, y_std + 200]
        d.rectangle(box, outline=RED, width=5)
        d.text((cx, y_std + 18), "SEASON TO DATE", font=font(INTER_B, 38), fill=RED, anchor="ma")
        d.text((cx, y_std + 66), f"${val:,.2f}", font=font(ANTON, 100), fill=RED, anchor="ma")
    # footer (on the counter, below paper)
    if t >= end_t:
        a = ease((t - end_t) / 0.6)
        f = font(INTER_SB, 46)
        y = max(full_bottom + 60, 1500)
        for ln in wrap(f, spec["end"], W - 2 * X):
            draw_text_alpha(img, (X, y), ln, f, WHITE, a, dy=int(16 * (1 - a)))
            y += 60
        a2 = ease((t - end_t - 1.2) / 0.6)
        draw_text_alpha(img, (X, y + 30), spec["follow"], font(INTER_B, 38), RED, a2)
    return img


def receipt_cues(spec):
    items = spec["items"]; t0, step = spec["first"], spec["step"]; n = len(items)
    sub_t = t0 + n * step; std_t = sub_t + 1.0; end_t = std_t + spec.get("hold", 2.6)
    cues = [(0.3, t0 - 0.05, spec["kicker"].title() + ". " + " ".join(spec["head"]).capitalize())]
    for i, it in enumerate(items):
        cues.append((t0 + i * step, t0 + (i + 1) * step, it["cap"]))
    cues.append((sub_t, std_t, f"Today: ${spec['today_total']:,.2f}"))
    cues.append((std_t, end_t, f"Season to date: ${spec['new_std']:,.2f}"))
    cues.append((end_t, spec["duration"] - 0.1, spec["end"]))
    return cues, end_t


# ---------------------------------------------------------------- DASHBOARD (4 AM Club)
def dash_bg(seed):
    img = vgrad(W, H, (6, 9, 20), (20, 26, 48))
    d = ImageDraw.Draw(img, "RGBA")
    rnd = random.Random(seed)
    for _ in range(90):
        x, y = rnd.uniform(0, W), rnd.uniform(0, 900)
        r = rnd.choice([1, 1, 1.5, 2])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(220, 230, 255, rnd.randint(60, 180)))
    # horizon glow
    hz = 1010
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([-200, hz - 120, W + 200, hz + 120], fill=(255, 150, 90, 38))
    img = Image.alpha_composite(img.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(40)))
    d = ImageDraw.Draw(img)
    # ground + road
    d.rectangle([0, hz, W, H], fill=(10, 12, 18))
    d.polygon([(W // 2 - 14, hz), (W // 2 + 14, hz), (W + 260, 1420), (-260, 1420)], fill=(30, 32, 40))
    # tree line silhouette
    rnd2 = random.Random(seed + 1)
    x = 0
    pts = [(0, hz)]
    while x < W:
        x += rnd2.uniform(18, 40)
        pts.append((x, hz - rnd2.uniform(8, 46)))
    pts.append((W, hz))
    d.polygon(pts, fill=(8, 10, 16))
    return img.convert("RGB")


def dash_layer():
    """Dashboard panel with clock housing and two gauges (static)."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.ellipse([-300, 1330, W + 300, 2500], fill=(16, 16, 20, 255))
    d.rectangle([0, 1520, W, H], fill=(16, 16, 20, 255))
    d.arc([-300, 1330, W + 300, 2500], 190, 350, fill=(48, 48, 56, 255), width=4)
    # clock housing
    d.rounded_rectangle([W // 2 - 250, 1450, W // 2 + 250, 1640], 26, fill=(4, 8, 10, 255), outline=(60, 62, 70, 255), width=3)
    # gauges
    for gx, label in ((170, "OUTSIDE"), (W - 170, "FUEL")):
        d.ellipse([gx - 95, 1470, gx + 95, 1660], outline=(70, 72, 82, 255), width=4)
        d.text((gx, 1625), label, font=font(INTER_B, 20), fill=(120, 124, 138, 255), anchor="ma")
    # fuel needle near E
    cx, cy = W - 170, 1565
    ang = math.radians(215)
    d.line([(cx, cy), (cx + 70 * math.cos(ang), cy - 70 * math.sin(ang))], fill=(236, 90, 60, 255), width=5)
    d.text((cx - 70, 1520), "E", font=font(INTER_B, 24), fill=(236, 90, 60, 255), anchor="ma")
    d.text((cx + 70, 1520), "F", font=font(INTER_B, 24), fill=(140, 140, 150, 255), anchor="ma")
    return lay


# Windshield frost + defroster (added 2026-12-07): fern-like frost crystals cover the glass at
# first light; the defroster clears a soft-edged oval growing from the dash, corners stay frosted.
_FROST = {}


def frost_layer(seed):
    if seed in _FROST:
        return _FROST[seed]
    rng = random.Random(seed)
    h = 1460
    a = np.zeros((h, W), np.float32)
    # fractal noise base
    nrng = np.random.default_rng(seed)
    for sc, amp in ((8, 0.5), (24, 0.3), (72, 0.2)):
        small = nrng.random((h // sc + 2, W // sc + 2)).astype(np.float32)
        big = np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize((W + sc * 2, h + sc * 2), Image.BICUBIC), np.float32)[:h, :W] / 255
        a += amp * big
    a = 0.35 + 0.45 * a
    im = Image.fromarray((a.clip(0, 1) * 150).astype(np.uint8))
    # ice fern branches
    fern = Image.new("L", (W, h), 0)
    fd = ImageDraw.Draw(fern)
    def branch(x, y, ang, ln, depth):
        if depth == 0 or ln < 8:
            return
        x2, y2 = x + ln * math.cos(ang), y + ln * math.sin(ang)
        fd.line([(x, y), (x2, y2)], fill=rng.randint(90, 170), width=max(1, depth))
        n = rng.randint(2, 4)
        for k in range(n):
            q = (k + 1) / (n + 1)
            bx, by = x + (x2 - x) * q, y + (y2 - y) * q
            for sgn in (-1, 1):
                branch(bx, by, ang + sgn * rng.uniform(0.6, 1.0), ln * rng.uniform(0.3, 0.5), depth - 1)
    for _ in range(26):
        branch(rng.uniform(0, W), rng.uniform(0, h), rng.uniform(0, 6.28), rng.uniform(90, 220), 3)
    fern = fern.filter(ImageFilter.GaussianBlur(0.7))
    alpha = Image.fromarray(np.clip(np.asarray(im, np.float32) + np.asarray(fern, np.float32) * 0.8, 0, 230).astype(np.uint8))
    col = Image.new("RGBA", (W, h), (206, 222, 238, 0))
    col.putalpha(alpha)
    yy, xx = np.mgrid[0:h, 0:W].astype(np.float32)
    edge = np.asarray(Image.fromarray((nrng.random((h // 40 + 2, W // 40 + 2)) * 255).astype(np.uint8)).resize((W + 80, h + 80), Image.BICUBIC), np.float32)[:h, :W] / 255
    r = np.sqrt(((xx - W / 2) / (W * 0.64)) ** 2 + ((yy - 920) / 1000) ** 2) + (edge - 0.5) * 0.12
    _FROST[seed] = (col, r)
    return _FROST[seed]


def frost_apply(img, t, spec):
    t_a, t_b = spec["frost"]
    col, r = frost_layer(spec.get("seed", 1))
    p = ease((t - t_a) / (t_b - t_a)) if t > t_a else 0.0
    rad = p * 1.0          # cleared radius in normalized units; 1.0 leaves the corners frosted
    m = np.clip((r - rad) / 0.10 + 0.5, 0, 1) if p > 0 else np.ones_like(r)
    fa = (np.asarray(col.getchannel("A"), np.float32) * m).astype(np.uint8)
    f2 = col.copy()
    f2.putalpha(Image.fromarray(fa))
    img.alpha_composite(f2, (0, 0))
    return img


def glow_text(img, xy, s, fnt, color, anchor="ma", radius=10):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).text(xy, s, font=fnt, fill=color + (200,), anchor=anchor)
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(radius)))
    ImageDraw.Draw(img).text(xy, s, font=fnt, fill=color, anchor=anchor)


def render_dash(spec, t, bg, dash):
    img = bg.copy().convert("RGBA")
    d = ImageDraw.Draw(img)
    # moving road dashes
    hz, bot = 1010, 1420
    speed = 0.9
    for k in range(8):
        p = ((k / 8) + t * speed / 4) % 1.0
        p2 = p + 0.045
        def pt(q):
            q3 = q ** 2.2
            return hz + (bot - hz) * q3, 3 + 18 * q3
        y1, w1 = pt(p); y2, w2 = pt(min(p2, 1))
        d.polygon([(W // 2 - w1, y1), (W // 2 + w1, y1), (W // 2 + w2, y2), (W // 2 - w2, y2)], fill=(210, 190, 120))
    if spec.get("snow"):
        # flurries drifting toward the windshield (2026-12-03): deterministic per flake, speed by depth
        rnd = random.Random(spec.get("seed", 1) * 7)
        sd = ImageDraw.Draw(img, "RGBA")
        for _ in range(55):
            x0f, y0f, z = rnd.uniform(0, W), rnd.uniform(0, 1500), rnd.uniform(0.3, 1.0)
            ph = rnd.uniform(0, 6.28)
            yy = (y0f + t * 150 * z) % 1500
            xx = (x0f + 28 * math.sin(t * 1.3 + ph) + t * 22 * z) % W
            r = 1.2 + 2.6 * z
            sd.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(236, 240, 250, int(50 + 110 * z)))
    if spec.get("frost"):
        img = frost_apply(img, t, spec)
    img.alpha_composite(dash)
    items = spec["items"]
    t0, step = spec["first"], spec["step"]
    n = len(items)
    end_t = t0 + n * step
    cur = None
    for i, it in enumerate(items):
        if t >= t0 + i * step:
            cur = i
    clock = items[cur]["time"] if cur is not None else spec["start_clock"]
    if t >= end_t and spec.get("end_clock"):
        clock = spec["end_clock"]
    blink = (t % 1.0) < 0.5
    ck = clock if blink else clock.replace(":", " ")
    glow_text(img, (W // 2, 1478), ck, font(MONO_M, 128), TEAL, radius=12)
    d = ImageDraw.Draw(img)
    d.text((170, 1540), spec.get("temp", "18°F"), font=font(MONO_M, 40), fill=TEAL, anchor="ma")
    # header
    a = ease((t - COVER_SECS) / 0.5)
    draw_text_alpha(img, (X, 120), spec["kicker"], font(INTER_B, 36), RED, a)
    draw_text_alpha(img, (X, 172), spec["title_small"], font(ANTON, 88), WHITE, a)
    y = 330
    if spec.get("hook"):
        # stance line under the title (2026-12-07), lands by ~0.9 s
        ah = ease((t - COVER_SECS - 0.25) / 0.4)
        draw_text_alpha(img, (X, 280), spec["hook"], font(INTER_B, 46), (255, 196, 120), ah, dy=int(10 * (1 - ah)))
        y = 380
    # log
    for i, it in enumerate(items):
        ti = t0 + i * step
        if t < ti:
            continue
        aa = ease((t - ti) / 0.4)
        latest = (i == cur) and t < end_t
        dim = 1.0 if latest else 0.55
        if t >= end_t:
            dim = 0.35
        draw_text_alpha(img, (X, y + 4), it["time"], font(MONO_M, 46), TEAL if latest else (150, 170, 190), aa * dim, dy=int(14 * (1 - aa)))
        draw_text_alpha(img, (X + 160, y), it["label"], font(INTER_B, 50), WHITE, aa * dim, dy=int(14 * (1 - aa)))
        if it.get("sub"):
            draw_text_alpha(img, (X + 160, y + 62), it["sub"], font(INTER_M, 38), SLATE, aa * dim, dy=int(14 * (1 - aa)))
        y += 118
    if t >= end_t:
        a = ease((t - end_t) / 0.6)
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle([60, y + 6, W - 60, y + 206], 28, fill=(8, 10, 18, int(215 * a)))
        img.alpha_composite(ov)
        f = font(INTER_B, 50)
        yy = y + 40
        for ln in wrap(f, spec["end"], W - 2 * X - 20):
            draw_text_alpha(img, (X, yy), ln, f, WHITE, a, dy=int(16 * (1 - a)))
            yy += 64
        a2 = ease((t - end_t - 1.2) / 0.6)
        draw_text_alpha(img, (W // 2, 1690), spec["follow"], font(INTER_B, 36), RED, a2, anchor="ma")
    return img


def dash_cues(spec):
    items = spec["items"]; t0, step = spec["first"], spec["step"]; n = len(items)
    end_t = t0 + n * step
    cues = [(0.3, t0 - 0.05, spec["kicker"].title() + ". " + " ".join(spec["head"]).capitalize())]
    for i, it in enumerate(items):
        cues.append((t0 + i * step, t0 + (i + 1) * step, it["time"] + ". " + it["cap"]))
    cues.append((end_t, spec["duration"] - 0.1, spec["end"]))
    return cues, end_t


# ---------------------------------------------------------------- SPLIT (Debate Night)
def split_bg(seed):
    left = vgrad(W // 2, H, (70, 18, 24), (28, 8, 12))
    right = vgrad(W - W // 2, H, (16, 34, 74), (8, 14, 32))
    img = Image.new("RGB", (W, H))
    img.paste(left, (0, 0)); img.paste(right, (W // 2, 0))
    img = noise_overlay(img, 4, seed)
    d = ImageDraw.Draw(img)
    d.rectangle([W // 2 - 3, 0, W // 2 + 3, H], fill=(235, 235, 240))
    return img


def render_split(spec, t, bg):
    img = bg.copy().convert("RGBA")
    a = ease((t - COVER_SECS) / 0.5)
    # header band
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rectangle([0, 90, W, 470], fill=(8, 8, 12, 230))
    img.alpha_composite(ov)
    draw_text_alpha(img, (W // 2, 120), spec["kicker"], font(INTER_B, 36), RED, a, anchor="ma")
    size = fit_size(ANTON, spec["question"], W - 2 * 70, 96, 60)
    for i, s in enumerate(spec["question"]):
        draw_text_alpha(img, (W // 2, 180 + i * int(size * 1.05)), s, font(ANTON, size), WHITE, a, anchor="ma")
    colw = W // 2 - 90
    lxs = [60, W // 2 + 30]
    for side, x in enumerate(lxs):
        draw_text_alpha(img, (x + colw // 2, 520), spec["sides"][side], font(ANTON, 72), (255, 255, 255), a, anchor="ma")
    # VS medallion
    d = ImageDraw.Draw(img)
    d.ellipse([W // 2 - 56, 512, W // 2 + 56, 624], fill=(240, 240, 244))
    d.text((W // 2, 538), "VS", font=font(ANTON, 50), fill=(20, 20, 24), anchor="ma")
    t0, step = spec["first"], spec["step"]
    pts = spec["points"]  # list of [side, text]
    ys = [690, 690]
    if spec.get("meter"):  # tug-of-war meter (2026-12-04): needle swings toward each side as its point lands
        ys = [730, 730]
        pos = 0.0
        for i, (side, _) in enumerate(pts):
            ti = t0 + i * step
            if t >= ti:
                k = ease((t - ti) / 0.6)
                target = -0.55 if side == 0 else 0.55
                pos = pos + (target - pos) * k if i < len(pts) else pos
        if t >= t0 + len(pts) * step:
            pos = pos * (1 - ease((t - t0 - len(pts) * step) / 0.8))
        mx0, mx1, my = 120, W - 120, 664
        md = ImageDraw.Draw(img)
        md.rounded_rectangle([mx0, my - 7, mx1, my + 7], 7, fill=(18, 18, 24))
        md.rounded_rectangle([mx0, my - 7, W // 2, my + 7], 7, fill=(160, 40, 50))
        md.rounded_rectangle([W // 2, my - 7, mx1, my + 7], 7, fill=(50, 90, 170))
        md.line([(W // 2, my - 16), (W // 2, my + 16)], fill=(235, 235, 240), width=3)
        nx = int(W // 2 + pos * (mx1 - mx0) / 2)
        md.ellipse([nx - 20, my - 20, nx + 20, my + 20], fill=(250, 250, 252), outline=(20, 20, 24), width=4)
    end_t = t0 + len(pts) * step
    for i, (side, txt) in enumerate(pts):
        ti = t0 + i * step
        if t < ti:
            continue
        aa = ease((t - ti) / 0.45)
        x = lxs[side]
        f = font(INTER_B, 44)
        lines = wrap(f, txt, colw - 10)
        hh = len(lines) * 57 + 40
        card = Image.new("RGBA", img.size, (0, 0, 0, 0))
        col = (255, 255, 255, int(28 * aa))
        ImageDraw.Draw(card).rounded_rectangle([x - 14, ys[side] - 16 + int(20 * (1 - aa)), x + colw + 14, ys[side] + hh - 40 + int(20 * (1 - aa))], 20, fill=col)
        img.alpha_composite(card)
        yy = ys[side]
        for ln in lines:
            draw_text_alpha(img, (x, yy), ln, f, WHITE, aa, dy=int(20 * (1 - aa)))
            yy += 57
        ys[side] += hh + 22
    if t >= end_t:
        a = ease((t - end_t) / 0.6)
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(ov).rectangle([0, 1440, W, 1800], fill=(8, 8, 12, int(235 * a)))
        img.alpha_composite(ov)
        f = font(INTER_SB, 48)
        y = 1490
        for ln in wrap(f, spec["end"], W - 2 * X):
            draw_text_alpha(img, (W // 2, y), ln, f, WHITE, a, dy=int(16 * (1 - a)), anchor="ma")
            y += 62
        a2 = ease((t - end_t - 1.2) / 0.6)
        draw_text_alpha(img, (W // 2, y + 30), spec["follow"], font(INTER_B, 38), RED, a2, anchor="ma")
    return img


def split_cues(spec):
    t0, step = spec["first"], spec["step"]; pts = spec["points"]
    end_t = t0 + len(pts) * step
    cues = [(0.3, t0 - 0.05, spec["kicker"].title() + ". " + " ".join(spec["question"]).capitalize())]
    for i, (side, txt) in enumerate(pts):
        cues.append((t0 + i * step, t0 + (i + 1) * step, spec["sides"][side].title() + ": " + txt))
    cues.append((end_t, spec["duration"] - 0.1, spec["end"]))
    return cues, end_t



# ---------------------------------------------------------------- FIELD GUIDE (Rink Field Guide) — added 2026-11-26
FOREST_T, FOREST_B = (22, 44, 36), (8, 20, 16)
CREAM = (243, 236, 216)
MOSS = (74, 104, 78)
INTER_I = "/usr/share/fonts/opentype/inter/Inter-Italic.otf"


def field_bg(seed):
    """Deep forest green with faint original topo contour lines."""
    img = vgrad(W, H, FOREST_T, FOREST_B).convert("RGBA")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    rnd = random.Random(seed)
    for c in range(3):
        cx, cy = rnd.uniform(100, W - 100), rnd.uniform(200, H - 200)
        for r in range(60, 1400, 46):
            pts = []
            ph = rnd.uniform(0, 6.28)
            for k in range(73):
                a = k / 72 * 2 * math.pi
                rr = r * (1 + 0.12 * math.sin(3 * a + ph) + 0.05 * math.sin(7 * a + ph * 2))
                pts.append((cx + rr * math.cos(a), cy + rr * 0.8 * math.sin(a)))
            d.line(pts, fill=(160, 200, 170, 14), width=2)
    img.alpha_composite(lay)
    return noise_overlay(img.convert("RGB"), 4, seed)


CARD = (54, 120, W - 54, 1800)


def card_layer(seed):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x0, y0, x1, y1 = CARD
    ImageDraw.Draw(sh).rounded_rectangle([x0 + 8, y0 + 18, x1 + 8, y1 + 18], 30, fill=(0, 0, 0, 140))
    sh = sh.filter(ImageFilter.GaussianBlur(16))
    paper = noise_overlay(vgrad(x1 - x0, y1 - y0, CREAM, (232, 222, 196)), 6, seed)
    mask = Image.new("L", paper.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, paper.size[0] - 1, paper.size[1] - 1], 30, fill=255)
    lay.paste(paper, (x0, y0), mask)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([x0 + 22, y0 + 22, x1 - 22, y1 - 22], 20, outline=MOSS, width=3)
    d.rounded_rectangle([x0 + 32, y0 + 32, x1 - 32, y1 - 32], 16, outline=MOSS + (90,), width=1)
    return Image.alpha_composite(sh, lay)


def draw_toque(size=300, main=(196, 44, 52), band=(240, 232, 214), stripe=(28, 44, 78)):
    """Original illustration: knit winter hat with pom-pom (drawn 3x then downsampled)."""
    S = size * 3
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = S // 2
    # dome
    d.chord([S * 0.16, S * 0.26, S * 0.84, S * 1.02], 180, 360, fill=main)
    # knit ribs on dome
    for k in range(-4, 5):
        x = cx + k * S * 0.07
        d.line([(x, S * 0.64), (cx + k * S * 0.03, S * 0.33)], fill=tuple(int(c * 0.82) for c in main), width=int(S * 0.012))
    # stripe across dome
    d.rectangle([S * 0.17, S * 0.52, S * 0.83, S * 0.58], fill=stripe)
    # cuff
    d.rounded_rectangle([S * 0.12, S * 0.62, S * 0.88, S * 0.80], int(S * 0.04), fill=band)
    for k in range(17):
        x = S * 0.15 + k * S * 0.043
        d.line([(x, S * 0.64), (x, S * 0.78)], fill=(205, 194, 170), width=int(S * 0.01))
    # pom-pom with fuzz
    rnd = random.Random(4)
    pr = S * 0.13
    py = S * 0.22
    d.ellipse([cx - pr, py - pr, cx + pr, py + pr], fill=band)
    for _ in range(140):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(pr * 0.6, pr * 1.08); rr = S * 0.012
        x, y = cx + r * math.cos(a), py + r * math.sin(a)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=rnd.choice([band, (225, 214, 190), (250, 246, 236)]))
    return im.resize((size, size), Image.LANCZOS)


def render_field(spec, t, bg, card, icon):
    img = bg.copy().convert("RGBA")
    img.alpha_composite(card)
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = CARD
    cx = W // 2
    a = ease((t - COVER_SECS) / 0.5)
    draw_text_alpha(img, (cx, y0 + 62), spec["kicker"], font(INTER_B, 34), RED, a, anchor="ma")
    # optional stance hook under the kicker (2026-12-06): lands by ~1 s so the first line is a take
    hk = 0
    if spec.get("hook"):
        hk = 92
        ah = ease((t - COVER_SECS - 0.25) / 0.4)
        draw_text_alpha(img, (cx, y0 + 112), spec["hook"], font(ANTON, 58), RED, ah, dy=int(10 * (1 - ah)), anchor="ma")
    # icon plate
    py = y0 + 270 + hk
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.ellipse([cx - 150, py - 150, cx + 150, py + 150], fill=(214, 224, 200, int(255 * a)), outline=MOSS + (int(255 * a),), width=4)
    for k in range(48):
        ang = k / 48 * 2 * math.pi
        rx, ry = cx + 166 * math.cos(ang), py + 166 * math.sin(ang)
        od.ellipse([rx - 3, ry - 3, rx + 3, ry + 3], fill=MOSS + (int(200 * a),))
    img.alpha_composite(ov)
    bob = int(6 * math.sin(t * 2.2))
    ic = icon.copy()
    if a < 1:
        ic.putalpha(ic.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(ic, (cx - icon.size[0] // 2, py - icon.size[1] // 2 + 10 + bob))
    # name
    names = spec["head"]
    size = fit_size(ANTON, names, x1 - x0 - 140, 104, 70)
    y = py + 190
    for s_ in names:
        draw_text_alpha(img, (cx, y), s_, font(ANTON, size), INK, a, anchor="ma")
        y += int(size * 1.02)
    draw_text_alpha(img, (cx, y + 24), spec["latin"], font(INTER_I, 38), MOSS, a, anchor="ma")
    y += 96
    d = ImageDraw.Draw(img)
    d.line([(x0 + 90, y), (x1 - 90, y)], fill=MOSS, width=2)
    y += 34
    # entries
    t0, step = spec["first"], spec["step"]
    ents = spec["entries"]
    end_t = t0 + len(ents) * step
    fade = 1.0 if t < end_t else 1 - ease((t - end_t) / 0.5)  # entries clear for the FIELD NOTE
    tf = font(INTER_SB, 42)
    for i, e in enumerate(ents):
        ti = t0 + i * step
        if t < ti:
            continue
        aa = ease((t - ti) / 0.45) * fade
        draw_text_alpha(img, (x0 + 90, y), e["label"], font(INTER_B, 28), RED, aa, dy=int(12 * (1 - aa)))
        yy = y + 42
        for ln in wrap(tf, e["text"], x1 - x0 - 180):
            draw_text_alpha(img, (x0 + 90, yy), ln, tf, INK, aa, dy=int(12 * (1 - aa)))
            yy += 54
        y = yy + 22
    # field note stamp
    if t >= end_t:
        a2 = ease((t - end_t) / 0.5)
        box_top = 1180
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.rounded_rectangle([x0 + 60, box_top, x1 - 60, box_top + 330], 22, fill=(30, 52, 42, int(240 * a2)), outline=RED + (int(255 * a2),), width=5)
        img.alpha_composite(ov)
        draw_text_alpha(img, (x0 + 100, box_top + 36), "FIELD NOTE", font(INTER_B, 32), (255, 120, 110), a2)
        f = font(INTER_B, 48)
        yy = box_top + 90
        for ln in wrap(f, spec["end"], x1 - x0 - 200):
            draw_text_alpha(img, (x0 + 100, yy), ln, f, WHITE, a2, dy=int(12 * (1 - a2)))
            yy += 62
        a3 = ease((t - end_t - 1.2) / 0.6)
        draw_text_alpha(img, (cx, y1 - 110), spec["follow"], font(INTER_B, 38), RED, a3, anchor="ma")
    return img


def field_cues(spec):
    t0, step = spec["first"], spec["step"]; ents = spec["entries"]
    end_t = t0 + len(ents) * step
    cues = [(0.3, t0 - 0.05, "Rink Field Guide. " + " ".join(spec["head"]).title() + ".")]
    for i, e in enumerate(ents):
        cues.append((t0 + i * step, t0 + (i + 1) * step, e["label"].title() + ": " + e["text"]))
    cues.append((end_t, spec["duration"] - 0.1, "Field note: " + spec["end"]))
    return cues, end_t


# ---------------------------------------------------------------- SEVEN-SEGMENT digits (added 2026-11-27)
# Shared primitive for the hotel alarm clock (4 AM Club, hotel edition) and the rink scoreboard.
SEG = {  # segments a b c d e f g
    "0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd",
    "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg", "-": "g", " ": "",
}


def seg_digit(d, x, y, w, h, ch, on, off=None, th=None):
    """Draw one seven-segment digit with beveled hexagon segments; unlit segments drawn faintly."""
    th = th or max(4, int(w * 0.2))
    g = th * 0.5
    lit = SEG.get(ch, "")
    def hseg(cx0, cx1, cy):
        return [(cx0 + g, cy), (cx0 + th, cy - g), (cx1 - th, cy - g), (cx1 - g, cy), (cx1 - th, cy + g), (cx0 + th, cy + g)]
    def vseg(cx, cy0, cy1):
        return [(cx, cy0 + g), (cx + g, cy0 + th), (cx + g, cy1 - th), (cx, cy1 - g), (cx - g, cy1 - th), (cx - g, cy0 + th)]
    mid = y + h / 2
    shapes = {
        "a": hseg(x, x + w, y + g), "g": hseg(x, x + w, mid), "d": hseg(x, x + w, y + h - g),
        "f": vseg(x + g, y + g, mid), "b": vseg(x + w - g, y + g, mid),
        "e": vseg(x + g, mid, y + h - g), "c": vseg(x + w - g, mid, y + h - g),
    }
    for k, poly in shapes.items():
        if k in lit:
            d.polygon(poly, fill=on)
        elif off:
            d.polygon(poly, fill=off)


def seg_text(img, x, y, s, h, on, off=None, glow=10, colon_on=True, anchor="l"):
    """Draw a string of digits/colon in seven-segment style with glow. Returns width."""
    w = int(h * 0.5); gap = int(h * 0.16); cw = int(h * 0.22)
    total = sum(cw if c == ":" else w + gap for c in s) - gap
    if anchor == "m":
        x = x - total // 2
    elif anchor == "r":
        x = x - total
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    offl = Image.new("RGBA", img.size, (0, 0, 0, 0))
    do = ImageDraw.Draw(offl)
    cx = x
    for c in s:
        if c == ":":
            r = max(3, int(h * 0.05))
            for yy in (y + h * 0.3, y + h * 0.7):
                (d if colon_on else do).ellipse([cx + cw / 2 - r, yy - r, cx + cw / 2 + r, yy + r], fill=on if colon_on else (off or (0, 0, 0, 0)))
            cx += cw
            continue
        seg_digit(d, cx, y, w, h, c, on)
        if off:
            seg_digit(do, cx, y, w, h, "8", off)
        cx += w + gap
    if off:
        img.alpha_composite(offl)
    if glow:
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(glow)))
    img.alpha_composite(lay)
    return total


# ---------------------------------------------------------------- HOTEL (4 AM Club, tournament-hotel edition) — added 2026-11-27
def hotel_bg(seed):
    """Dark hotel room: blackout curtain with a sliver of parking-lot light, headboard, nightstand."""
    img = vgrad(W, H, (14, 14, 22), (6, 6, 10)).convert("RGBA")
    d = ImageDraw.Draw(img)
    # curtain folds
    for k in range(14):
        x = k * (W / 13)
        shade = 18 + int(8 * math.sin(k * 1.7))
        d.rectangle([x, 0, x + W / 13, 1060], fill=(shade, shade + 2, shade + 10))
    # light sliver between curtains (parking-lot sodium lamp)
    sl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sl).polygon([(770, 0), (800, 0), (840, 1060), (790, 1060)], fill=(255, 176, 90, 120))
    img.alpha_composite(sl.filter(ImageFilter.GaussianBlur(14)))
    # floor spill of that light
    sp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sp).polygon([(790, 1060), (840, 1060), (1080, 1500), (900, 1500)], fill=(255, 170, 90, 26))
    img.alpha_composite(sp.filter(ImageFilter.GaussianBlur(30)))
    # headboard + bed edge on left
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([-80, 980, 520, 1260], 30, fill=(30, 24, 26))
    d.rectangle([-80, 1240, 560, H], fill=(54, 54, 64))
    d.rectangle([-80, 1240, 560, 1262], fill=(78, 78, 90))
    # nightstand
    d.rectangle([560, 1360, W, H], fill=(44, 32, 26))
    d.rectangle([560, 1360, W, 1384], fill=(64, 48, 38))
    d.line([(600, 1560), (W, 1560)], fill=(30, 22, 18), width=4)
    d.ellipse([800, 1620, 840, 1660], fill=(90, 72, 52))
    # gear bag silhouette on floor bottom-left
    d.rounded_rectangle([-40, 1600, 470, 1880], 60, fill=(20, 22, 30))
    d.line([(40, 1640), (400, 1640)], fill=(36, 40, 54), width=6)
    return noise_overlay(img.convert("RGB"), 5, seed)


CLOCK_BOX = (600, 1180, 1040, 1370)


def hotel_layer():
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = CLOCK_BOX
    d.rounded_rectangle([x0, y0, x1, y1], 34, fill=(22, 22, 26, 255), outline=(52, 52, 60, 255), width=3)
    d.rounded_rectangle([x0 + 30, y0 + 28, x1 - 30, y1 - 44], 14, fill=(8, 3, 4, 255))
    d.text(((x0 + x1) // 2, y1 - 38), "AM  ·  ALARM  ·  SNOOZE", font=font(INTER_B, 18), fill=(110, 110, 120, 255), anchor="ma")
    return lay


CLOCK_RED = (255, 52, 40, 255)


def render_hotel(spec, t, bg, lay):
    img = bg.copy().convert("RGBA")
    img.alpha_composite(lay)
    items = spec["items"]; t0, step = spec["first"], spec["step"]; n = len(items)
    end_t = t0 + n * step
    cur = None
    for i in range(n):
        if t >= t0 + i * step:
            cur = i
    clock = items[cur]["time"] if cur is not None else spec["start_clock"]
    if t >= end_t and spec.get("end_clock"):
        clock = spec["end_clock"]
    clock = clock.rjust(5)
    x0, y0, x1, y1 = CLOCK_BOX
    seg_text(img, (x0 + x1) // 2, y0 + 50, clock, 92, CLOCK_RED, off=(60, 10, 10, 255), glow=12,
             colon_on=(t % 1.0) < 0.5, anchor="m")
    # red clock glow spilling onto the wall
    gl = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(gl).ellipse([x0 - 60, y0 - 160, x1 + 60, y0 + 60], fill=(255, 40, 30, 22))
    img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(50)))
    a = ease((t - COVER_SECS) / 0.5)
    draw_text_alpha(img, (X, 110), spec["kicker"], font(INTER_B, 36), (255, 110, 100), a)
    draw_text_alpha(img, (X, 160), spec["title_small"], font(ANTON, 88), WHITE, a)
    # optional stance hook (2026-12-12): lands by ~1 s so the first line is a take, not scene-setting
    y = 330
    if spec.get("hook"):
        ah = ease((t - COVER_SECS - 0.2) / 0.35)
        hf = font(ANTON, 54)
        hy = 276
        for ln in wrap(hf, spec["hook"], W - 2 * X):
            draw_text_alpha(img, (X, hy), ln, hf, (255, 196, 120), ah, dy=int(10 * (1 - ah)))
            hy += 62
        y = hy + 40
    # log on a dark translucent panel
    for i, it in enumerate(items):
        ti = t0 + i * step
        if t < ti:
            continue
        aa = ease((t - ti) / 0.4)
        latest = (i == cur) and t < end_t
        dim = 1.0 if latest else 0.55
        if t >= end_t:
            dim = 0.3
        draw_text_alpha(img, (X, y + 4), it["time"], font(MONO_M, 44), (255, 90, 80) if latest else (170, 150, 150), aa * dim, dy=int(14 * (1 - aa)))
        draw_text_alpha(img, (X + 160, y), it["label"], font(INTER_B, 48), WHITE, aa * dim, dy=int(14 * (1 - aa)))
        if it.get("sub"):
            draw_text_alpha(img, (X + 160, y + 60), it["sub"], font(INTER_M, 36), (190, 186, 196), aa * dim, dy=int(14 * (1 - aa)))
        y += 112
    if t >= end_t:
        a = ease((t - end_t) / 0.6)
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        top = 1420  # below the nightstand clock so the final time stays visible
        ImageDraw.Draw(ov).rounded_rectangle([60, top, W - 60, top + 230], 28, fill=(10, 6, 8, int(230 * a)), outline=(255, 52, 40, int(200 * a)), width=3)
        img.alpha_composite(ov)
        f = font(INTER_B, 50)
        yy = top + 36
        for ln in wrap(f, spec["end"], W - 2 * X - 30):
            draw_text_alpha(img, (X, yy), ln, f, WHITE, a, dy=int(16 * (1 - a)))
            yy += 64
        a2 = ease((t - end_t - 1.2) / 0.6)
        draw_text_alpha(img, (W // 2, 1700), spec["follow"], font(INTER_B, 38), (255, 120, 110), a2, anchor="ma")
    return img


# ---------------------------------------------------------------- SCOREBOARD (topical / parents' scoreboard) — added 2026-11-27
AMBER = (255, 178, 40, 255)


def board_bg(seed):
    """Rink rafters at night: dark steel truss lines, hanging lights."""
    img = vgrad(W, H, (12, 16, 24), (24, 30, 40)).convert("RGBA")
    d = ImageDraw.Draw(img)
    for k in range(-2, 12):
        x = k * 110
        d.line([(x, 0), (x + 220, 260)], fill=(34, 40, 52), width=6)
        d.line([(x + 220, 0), (x, 260)], fill=(34, 40, 52), width=6)
    d.line([(0, 4), (W, 4)], fill=(40, 46, 58), width=10)
    d.line([(0, 258), (W, 258)], fill=(40, 46, 58), width=10)
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gl)
    for lx in (140, 940):
        gd.ellipse([lx - 70, 230, lx + 70, 300], fill=(255, 250, 230, 150))
    img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(26)))
    d = ImageDraw.Draw(img)
    for lx in (140, 940):
        d.line([(lx, 258), (lx, 262)], fill=(60, 60, 70), width=4)
        d.rounded_rectangle([lx - 36, 258, lx + 36, 276], 6, fill=(240, 240, 230))
    # glass + boards at the bottom
    d.rectangle([0, 1700, W, H], fill=(230, 232, 236))
    d.rectangle([0, 1700, W, 1722], fill=(250, 210, 40))
    d.rectangle([0, 1880, W, H], fill=(226, 54, 66))
    return noise_overlay(img.convert("RGB"), 4, seed)


BOARD = (50, 330, W - 50, 1660)


def board_layer(spec):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = BOARD
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0 + 10, y0 + 20, x1 + 10, y1 + 20], 26, fill=(0, 0, 0, 160))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([x0, y0, x1, y1], 26, fill=(18, 18, 20, 255), outline=(70, 70, 78, 255), width=6)
    d.rounded_rectangle([x0 + 18, y0 + 18, x1 - 18, y1 - 18], 18, outline=(46, 46, 52, 255), width=2)
    # top band: HOME  PERIOD  GUEST
    d.text((x0 + 160, y0 + 44), "HOME", font=font(INTER_B, 40), fill=(240, 240, 240, 255), anchor="ma")
    d.text((x1 - 160, y0 + 44), "GUEST", font=font(INTER_B, 40), fill=(240, 240, 240, 255), anchor="ma")
    d.text((W // 2, y0 + 44), "PERIOD", font=font(INTER_B, 30), fill=(180, 180, 186, 255), anchor="ma")
    d.line([(x0 + 40, y0 + 270), (x1 - 40, y0 + 270)], fill=(60, 60, 66, 255), width=3)
    return lay


def render_board(spec, t, bg, lay):
    img = bg.copy().convert("RGBA")
    img.alpha_composite(lay)
    x0, y0, x1, y1 = BOARD
    a = ease((t - COVER_SECS) / 0.5)
    draw_text_alpha(img, (W // 2, 120), spec["kicker"], font(INTER_B, 36), (255, 190, 80), a, anchor="ma")
    draw_text_alpha(img, (W // 2, 170), spec["title_small"], font(ANTON, 96), WHITE, a, anchor="ma")
    hs, gs, per = spec["score"]
    off = (44, 30, 8, 255)
    seg_text(img, x0 + 160, y0 + 110, hs, 130, (255, 60, 50, 255), off=off, glow=10, anchor="m")
    seg_text(img, x1 - 160, y0 + 110, gs, 130, (255, 60, 50, 255), off=off, glow=10, anchor="m")
    seg_text(img, W // 2, y0 + 110, per, 100, AMBER, off=off, glow=8, anchor="m")
    t0, step = spec["first"], spec["step"]
    rows = spec["rows"]
    end_t = t0 + len(rows) * step
    y = y0 + 320
    for i, r in enumerate(rows):
        ti = t0 + i * step
        lit = t >= ti
        aa = ease((t - ti) / 0.35) if lit else 0
        # label always printed on the board (like painted lettering), brighter once lit
        lf = font(INTER_B, 42)
        lines = wrap(lf, r["label"], 600)
        ly = y + (110 - len(lines) * 50) // 2
        for ln in lines:
            ImageDraw.Draw(img).text((x0 + 60, ly), ln, font=lf, fill=(110, 110, 118) if not lit else (236, 236, 240))
            ly += 50
        if lit:
            # flicker on: digits pop in with a brief overshoot of brightness
            col = AMBER if aa >= 1 else (255, 220, 120, 255)
            seg_text(img, x1 - 70, y + 4, r["value"], 104, col, off=off, glow=8, anchor="r")
        else:
            seg_text(img, x1 - 70, y + 4, " " * len(r["value"]), 104, AMBER, off=off, glow=0, anchor="r")
        y += 196
    if t >= end_t:
        a2 = ease((t - end_t) / 0.6)
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        top = y0 + 300
        ImageDraw.Draw(ov).rounded_rectangle([x0 + 30, top, x1 - 30, y1 - 30], 20, fill=(10, 10, 12, int(250 * a2)))
        img.alpha_composite(ov)
        f = font(INTER_B, 54)
        lines = wrap(f, spec["end"], x1 - x0 - 140)
        yy = (top + y1 - 30) // 2 - (len(lines) * 70 + 100) // 2
        for ln in lines:
            draw_text_alpha(img, (W // 2, yy), ln, f, WHITE, a2, dy=int(16 * (1 - a2)), anchor="ma")
            yy += 70
        a3 = ease((t - end_t - 1.2) / 0.6)
        draw_text_alpha(img, (W // 2, yy + 60), spec["follow"], font(INTER_B, 38), (255, 190, 80), a3, anchor="ma")
    return img


def board_cues(spec):
    t0, step = spec["first"], spec["step"]; rows = spec["rows"]
    end_t = t0 + len(rows) * step
    cues = [(0.3, t0 - 0.05, " ".join(spec["head"]).capitalize())]
    for i, r in enumerate(rows):
        cues.append((t0 + i * step, t0 + (i + 1) * step, r["label"].capitalize() + ": " + r["value"].strip()))
    cues.append((end_t, spec["duration"] - 0.1, spec["end"]))
    return cues, end_t


# ---------------------------------------------------------------- extra field-guide icon (added 2026-11-27)
def draw_whistle(size=260, body=(200, 206, 214), dark=(70, 76, 88), cord=(196, 44, 52)):
    """Original illustration: coach's whistle on a lanyard (drawn 3x, downsampled)."""
    S = size * 3
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # barrel
    cx, cy, r = S * 0.42, S * 0.64, S * 0.24
    # lanyard loop hanging up from the ring (ring sits at the bottom of the loop)
    rx, ry = cx - r * 0.9, cy - r * 0.85
    d.ellipse([rx - S * 0.15, S * 0.04, rx + S * 0.15, ry], outline=cord, width=int(S * 0.032))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=body, outline=dark, width=int(S * 0.018))
    # mouthpiece
    d.rounded_rectangle([cx + r * 0.2, cy - r, S * 0.95, cy - r * 0.15], int(S * 0.03), fill=body, outline=dark, width=int(S * 0.018))
    d.rectangle([cx + r * 0.25, cy - r * 0.95, cx + r * 0.9, cy - r * 0.2], fill=body)
    # sound hole
    d.rectangle([cx + r * 0.35, cy - r * 0.95, cx + r * 0.7, cy - r * 0.7], fill=dark)
    # ring
    d.ellipse([cx - r * 1.15, cy - r * 1.1, cx - r * 0.65, cy - r * 0.6], outline=dark, width=int(S * 0.02))
    # highlight
    d.arc([cx - r * 0.7, cy - r * 0.7, cx + r * 0.7, cy + r * 0.7], 200, 260, fill=(250, 252, 255), width=int(S * 0.02))
    return im.resize((size, size), Image.LANCZOS)


ICONS = {"toque": draw_toque, "whistle": draw_whistle}



# ---------------------------------------------------------------- GROUP CHAT (added 2026-11-28)
# The team parents' group chat at night: phone on a dark hotel-room backdrop, header with a
# drawn puck avatar, role-labelled senders (never names), typing dots before each bubble,
# bubbles pop up and the thread scrolls once it fills the screen.
PHONE = (74, 300, W - 74, 1800)
SCREEN = (PHONE[0] + 22, PHONE[1] + 22, PHONE[2] - 22, PHONE[3] - 22)
CHAT_TOP = SCREEN[1] + 220
CHAT_BOT = SCREEN[3] - 130
ROLE_COLORS = [(110, 200, 255), (255, 170, 90), (150, 230, 140), (230, 140, 230), (255, 220, 110)]
ME_BUBBLE = (214, 48, 60)
THEM_BUBBLE = (44, 46, 54)


def chat_bg(seed):
    """Dark hotel room, lamp glow from one side, soft bokeh."""
    img = vgrad(W, H, (34, 24, 20), (10, 9, 12)).convert("RGBA")
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gl)
    gd.ellipse([-260, 80, 420, 760], fill=(255, 170, 90, 120))
    rnd = random.Random(seed)
    for _ in range(14):
        x, y, r = rnd.randint(0, W), rnd.randint(0, H), rnd.randint(20, 70)
        gd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 200, 150, rnd.randint(14, 40)))
    img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(40)))
    return noise_overlay(img.convert("RGB"), 4, seed)


def draw_puck(size=96):
    S = size * 3
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([0, 0, S - 1, S - 1], fill=(226, 54, 66))
    cx, cy = S // 2, S // 2
    w, h = int(S * 0.56), int(S * 0.2)
    d.ellipse([cx - w // 2, cy - h // 2 + int(S * 0.08), cx + w // 2, cy + h // 2 + int(S * 0.08)], fill=(12, 12, 14))
    d.rectangle([cx - w // 2, cy - int(S * 0.02), cx + w // 2, cy + int(S * 0.08)], fill=(12, 12, 14))
    d.ellipse([cx - w // 2, cy - h // 2 - int(S * 0.02), cx + w // 2, cy + h // 2 - int(S * 0.02)], fill=(46, 46, 52))
    return im.resize((size, size), Image.LANCZOS)


def chat_layer(spec):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([PHONE[0] + 8, PHONE[1] + 24, PHONE[2] + 8, PHONE[3] + 24], 90, fill=(0, 0, 0, 170))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24)))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle(PHONE, 90, fill=(20, 20, 24, 255), outline=(70, 70, 78, 255), width=4)
    d.rounded_rectangle(SCREEN, 72, fill=(12, 13, 16, 255))
    x0, y0, x1, y1 = SCREEN
    # status bar
    d.text((x0 + 70, y0 + 34), spec.get("clock", "10:47"), font=font(INTER_SB, 34), fill=(235, 235, 240, 255))
    d.rounded_rectangle([W // 2 - 90, y0 + 26, W // 2 + 90, y0 + 74], 24, fill=(0, 0, 0, 255))
    bx = x1 - 120
    d.rounded_rectangle([bx, y0 + 38, bx + 56, y0 + 64], 6, outline=(235, 235, 240, 255), width=3)
    d.rectangle([bx + 4, y0 + 42, bx + 4 + int(48 * spec.get("battery", 0.18)), y0 + 60], fill=(255, 80, 70, 255))
    # header
    hy = y0 + 104
    d.text((x0 + 44, hy + 18), "<", font=font(INTER_B, 56), fill=(110, 170, 255, 255))
    lay.alpha_composite(draw_puck(92), (x0 + 100, hy))
    d.text((x0 + 214, hy + 6), spec["group"], font=font(INTER_B, 40), fill=(240, 240, 244, 255))
    d.text((x0 + 214, hy + 56), spec.get("members", "14 members"), font=font(INTER_M, 30), fill=(140, 144, 156, 255))
    d.line([(x0, y0 + 216), (x1, y0 + 216)], fill=(40, 42, 48, 255), width=2)
    # input bar
    d.line([(x0, y1 - 120), (x1, y1 - 120)], fill=(40, 42, 48, 255), width=2)
    d.rounded_rectangle([x0 + 40, y1 - 98, x1 - 130, y1 - 30], 34, outline=(70, 72, 80, 255), width=3)
    d.text((x0 + 76, y1 - 84), "Message", font=font(INTER_M, 34), fill=(110, 112, 122, 255))
    d.ellipse([x1 - 112, y1 - 100, x1 - 40, y1 - 28], fill=(110, 170, 255, 255))
    d.polygon([(x1 - 92, y1 - 64), (x1 - 58, y1 - 80), (x1 - 70, y1 - 48)], fill=(12, 13, 16, 255))
    return lay


MSG_F = None


def _msg_geom(spec):
    """Precompute each bubble's lines, size and y offset in the thread."""
    mf = font(INTER_M, 44)
    roles = {}
    out, y = [], 0
    for m in spec["messages"]:
        me = m["from"] == "Me"
        if not me and m["from"] not in roles:
            roles[m["from"]] = ROLE_COLORS[len(roles) % len(ROLE_COLORS)]
        lines = wrap(mf, m["text"], 600)
        bw = max(mf.getlength(l) for l in lines) + 60
        bh = len(lines) * 56 + 36
        lab = 0 if me else 42
        out.append(dict(m=m, me=me, lines=lines, bw=int(bw), bh=bh, lab=lab, y=y, color=roles.get(m["from"])))
        y += lab + bh + 26
    return out


def render_chat(spec, t, bg, lay, geom, header=True):
    img = bg.copy().convert("RGBA")
    a = ease((t - COVER_SECS) / 0.5) if header else 0
    draw_text_alpha(img, (W // 2, 70), spec["kicker"], font(INTER_B, 36), (255, 150, 140), a, anchor="ma")
    draw_text_alpha(img, (W // 2, 120), spec["title_small"], font(ANTON, 110), WHITE, a, anchor="ma")
    img.alpha_composite(lay)
    x0, y0, x1, y1 = SCREEN
    t0, step = spec["first"], spec["step"]
    n = len(geom)
    end_t = t0 + n * step
    # how many shown, and the scroll needed so the newest bubble sits above the input bar
    shown = [i for i in range(n) if t >= t0 + i * step]
    content_h = 0
    if shown:
        g = geom[shown[-1]]
        content_h = g["y"] + g["lab"] + g["bh"]
    typing = None
    if len(shown) < n:
        nxt = len(shown)
        tn = t0 + nxt * step
        if tn - 0.75 <= t < tn and geom[nxt]["m"].get("typing", True):
            typing = geom[nxt]
    need = content_h + (110 if typing else 0)
    avail = CHAT_BOT - (CHAT_TOP + 80) - 24
    # smooth scroll target
    def scroll_at(tt):
        sh = [i for i in range(n) if tt >= t0 + i * step]
        ch = 0
        if sh:
            gg = geom[sh[-1]]; ch = gg["y"] + gg["lab"] + gg["bh"]
        return max(0, ch - avail)
    s_prev = scroll_at(t - 0.3)
    s_now = scroll_at(t)
    last_t = t0 + (len(shown) - 1) * step if shown else 0
    k = ease((t - last_t) / 0.3) if shown else 1
    scroll = s_prev + (s_now - s_prev) * k
    if typing:
        scroll = max(scroll, need - avail)
    chat = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(chat)
    # day chip
    cy = CHAT_TOP + 10 - scroll
    chip = spec.get("chip", "Today 10:47 PM")
    cf = font(INTER_SB, 28)
    cw = cf.getlength(chip) + 40
    d.rounded_rectangle([W // 2 - cw / 2, cy, W // 2 + cw / 2, cy + 44], 22, fill=(34, 36, 42, 255))
    d.text((W // 2, cy + 8), chip, font=cf, fill=(150, 154, 166, 255), anchor="ma")
    base_y = CHAT_TOP + 80 - scroll
    mf = font(INTER_M, 44)
    for i in shown:
        g = geom[i]
        ti = t0 + i * step
        p = ease((t - ti) / 0.28)
        y = base_y + g["y"] + int(30 * (1 - p))
        if g["me"]:
            bx1 = x1 - 40; bx0 = bx1 - g["bw"]
            fill = ME_BUBBLE
        else:
            bx0 = x0 + 40; bx1 = bx0 + g["bw"]
            fill = THEM_BUBBLE
            d.text((bx0 + 18, y), g["m"]["from"], font=font(INTER_B, 30), fill=g["color"] + (int(255 * p),))
        by = y + g["lab"]
        d.rounded_rectangle([bx0, by, bx1, by + g["bh"]], 34, fill=fill + (int(255 * p),))
        ly = by + 16
        for ln in g["lines"]:
            d.text((bx0 + 30, ly), ln, font=mf, fill=(245, 245, 248, int(255 * p)))
            ly += 56
        if g["m"].get("react") and t >= ti + 0.9:
            rp = ease((t - ti - 0.9) / 0.25)
            rx = bx1 - 20 if not g["me"] else bx0 + 20
            ry = by + g["bh"] - 14
            d.rounded_rectangle([rx - 44, ry, rx + 44, ry + 48], 24, fill=(60, 62, 70, int(255 * rp)), outline=(12, 13, 16, int(255 * rp)), width=4)
            d.text((rx, ry + 8), g["m"]["react"], font=font(INTER_B, 28), fill=(255, 255, 255, int(255 * rp)), anchor="ma")
    if typing:
        y = base_y + typing["y"]
        bx0 = x0 + 40 if not typing["me"] else x1 - 40 - 150
        if not typing["me"]:
            d.text((bx0 + 18, y), typing["m"]["from"] + " is typing", font=font(INTER_M, 28), fill=(140, 144, 156, 255))
            y += 42
        d.rounded_rectangle([bx0, y, bx0 + 150, y + 76], 38, fill=(THEM_BUBBLE if not typing["me"] else ME_BUBBLE) + (255,))
        for j in range(3):
            ph = (t * 3.2 - j * 0.33) % 1.0
            r = 10 + 4 * math.sin(ph * math.pi) if ph < 1 else 10
            cx = bx0 + 42 + j * 33
            d.ellipse([cx - r, y + 38 - r, cx + r, y + 38 + r], fill=(200, 200, 208, 255))
    # clip thread to the chat area
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rectangle([x0, CHAT_TOP, x1, CHAT_BOT], fill=255)
    clipped = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    clipped.paste(chat, (0, 0), Image.composite(chat.split()[3], Image.new("L", (W, H), 0), mask))
    img.alpha_composite(clipped)
    if t >= end_t:
        a2 = ease((t - end_t) / 0.6)
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle([x0, y0, x1, y1], 72, fill=(6, 6, 8, int(250 * a2)))
        img.alpha_composite(ov)
        f = font(INTER_B, 56)
        lines = wrap(f, spec["end"], x1 - x0 - 140)
        yy = (y0 + y1) // 2 - (len(lines) * 74 + 110) // 2
        for ln in lines:
            draw_text_alpha(img, (W // 2, yy), ln, f, WHITE, a2, dy=int(16 * (1 - a2)), anchor="ma")
            yy += 74
        a3 = ease((t - end_t - 1.2) / 0.6)
        draw_text_alpha(img, (W // 2, yy + 60), spec["follow"], font(INTER_B, 38), (255, 150, 140), a3, anchor="ma")
    return img


def chat_cues(spec):
    t0, step = spec["first"], spec["step"]; ms = spec["messages"]
    end_t = t0 + len(ms) * step
    cues = [(0.3, t0 - 0.05, " ".join(spec["head"]).capitalize())]
    for i, m in enumerate(ms):
        who = "Me" if m["from"] == "Me" else m["from"]
        cues.append((t0 + i * step, t0 + (i + 1) * step, who + ": " + m["text"]))
    cues.append((end_t, spec["duration"] - 0.1, spec["end"]))
    return cues, end_t


def draw_notebook(size=260, cover=(214, 182, 96), page=(250, 247, 238), ink=(34, 30, 28), red=(196, 44, 52)):
    """Original illustration (2026-11-29): spiral pocket notebook with tally marks and a pencil."""
    S = size * 3
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = S * 0.20, S * 0.14, S * 0.74, S * 0.88
    d.rounded_rectangle([x0 + S * 0.03, y0 + S * 0.03, x1 + S * 0.03, y1 + S * 0.03], int(S * 0.03), fill=cover)
    d.rounded_rectangle([x0, y0, x1, y1], int(S * 0.03), fill=page, outline=(120, 110, 96), width=int(S * 0.008))
    for k in range(6):  # ruled lines
        y = y0 + S * 0.16 + k * S * 0.09
        d.line([(x0 + S * 0.04, y), (x1 - S * 0.04, y)], fill=(170, 196, 220), width=int(S * 0.006))
    d.line([(x0 + S * 0.11, y0 + S * 0.08), (x0 + S * 0.11, y1 - S * 0.03)], fill=(230, 150, 150), width=int(S * 0.006))
    for k in range(7):  # spiral
        x = x0 + S * 0.06 + k * S * 0.07
        d.ellipse([x - S * 0.018, y0 - S * 0.05, x + S * 0.018, y0 + S * 0.03], outline=(90, 94, 104), width=int(S * 0.012))
    tw = int(S * 0.011)
    for row in range(3):  # tally marks: 5, 5, 3
        y = y0 + S * 0.19 + row * S * 0.18
        n = 3 if row == 2 else 5
        for g in range(1 if row else 2):
            bx = x0 + S * 0.16 + g * S * 0.22
            for k in range(min(n, 4)):
                xx = bx + k * S * 0.035
                d.line([(xx, y), (xx + S * 0.006, y + S * 0.1)], fill=ink, width=tw)
            if n == 5:
                d.line([(bx - S * 0.02, y + S * 0.08), (bx + S * 0.13, y + S * 0.02)], fill=red, width=tw)
    # pencil, diagonal over the bottom-right corner
    px, py, L, wdt = S * 0.56, S * 0.92, S * 0.42, S * 0.055
    ang = -math.radians(55)
    ux, uy = math.cos(ang), math.sin(ang)
    nx, ny = -uy, ux
    def P(a, b):
        return (px + ux * a + nx * b, py + uy * a + ny * b)
    d.polygon([P(0, 0), P(S * 0.06, -wdt / 2), P(S * 0.06, wdt / 2)], fill=(232, 200, 150))
    d.polygon([P(0, 0), P(S * 0.022, -wdt * 0.18), P(S * 0.022, wdt * 0.18)], fill=ink)
    d.polygon([P(S * 0.06, -wdt / 2), P(L, -wdt / 2), P(L, wdt / 2), P(S * 0.06, wdt / 2)], fill=(244, 190, 40))
    d.line([P(S * 0.06, 0), P(L, 0)], fill=(214, 160, 30), width=int(S * 0.008))
    d.polygon([P(L, -wdt / 2), P(L + S * 0.03, -wdt / 2), P(L + S * 0.03, wdt / 2), P(L, wdt / 2)], fill=(170, 172, 180))
    d.polygon([P(L + S * 0.03, -wdt / 2), P(L + S * 0.075, -wdt / 2), P(L + S * 0.075, wdt / 2), P(L + S * 0.03, wdt / 2)], fill=(236, 140, 150))
    return im.resize((size, size), Image.LANCZOS)


ICONS["notebook"] = draw_notebook


# ---------------------------------------------------------------- FORECAST (added 2026-11-29)
# Local-TV-weather parody: a five-day forecast for something hockey (the gear bag left in the
# trunk, the car, the bank account). Drawn weather icons, a "FUNK INDEX" reading per day,
# tiles slide in one by one, a red ADVISORY banner pays it off, ticker crawls along the bottom.
WX_TOP, WX_BOT = (14, 46, 104), (6, 18, 44)
SUNC, CLOUDC, CLOUDD, RAINC, STINK = (255, 200, 60), (236, 240, 246), (160, 170, 186), (110, 180, 255), (150, 210, 90)


def wx_bg(seed):
    img = vgrad(W, H, WX_TOP, WX_BOT).convert("RGBA")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    # faint isobar curves (weather-map texture), original
    rnd = random.Random(seed)
    for k in range(9):
        cy = rnd.uniform(-200, H + 200); amp = rnd.uniform(60, 160); ph = rnd.uniform(0, 6.28)
        pts = [(x, cy + amp * math.sin(x / 260 + ph) + k * 8) for x in range(-20, W + 40, 20)]
        d.line(pts, fill=(140, 190, 255, 22), width=3)
    # diagonal studio light sweep
    sw = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sw).polygon([(W * 0.55, 0), (W * 0.95, 0), (W * 0.35, H), (-W * 0.05, H)], fill=(120, 170, 255, 26))
    lay.alpha_composite(sw.filter(ImageFilter.GaussianBlur(60)))
    img.alpha_composite(lay)
    return noise_overlay(img.convert("RGB"), 3, seed)


def _cloud(d, cx, cy, s, fill):
    for dx, dy, r in ((-0.32, 0.06, 0.24), (0.0, -0.1, 0.32), (0.3, 0.04, 0.25)):
        d.ellipse([cx + (dx - r) * s, cy + (dy - r) * s, cx + (dx + r) * s, cy + (dy + r) * s], fill=fill)
    d.rounded_rectangle([cx - 0.56 * s, cy, cx + 0.55 * s, cy + 0.3 * s], int(0.15 * s), fill=fill)


def draw_wx(kind, size=180, t=0.0):
    """Original weather glyphs: sun, partly, fog, rain, stink, storm. t animates rain/stink."""
    S = size * 2
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S / 2
    if kind in ("sun", "partly"):
        sx, sy, r = (c, c, S * 0.2) if kind == "sun" else (c + S * 0.14, c - S * 0.14, S * 0.15)
        for k in range(10):
            a = k / 10 * 2 * math.pi + t * 0.6
            d.line([(sx + r * 1.35 * math.cos(a), sy + r * 1.35 * math.sin(a)), (sx + r * 1.8 * math.cos(a), sy + r * 1.8 * math.sin(a))], fill=SUNC, width=int(S * 0.03))
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=SUNC)
        if kind == "partly":
            _cloud(d, c - S * 0.06, c + S * 0.06, S * 0.62, CLOUDC)
    elif kind == "fog":
        _cloud(d, c, c - S * 0.12, S * 0.6, CLOUDD)
        for k in range(3):
            y = c + S * 0.16 + k * S * 0.1; off = S * 0.06 * math.sin(t * 1.5 + k)
            d.rounded_rectangle([S * 0.18 + off, y, S * 0.82 + off, y + S * 0.045], int(S * 0.02), fill=(200, 208, 220))
    elif kind in ("rain", "storm"):
        _cloud(d, c, c - S * 0.12, S * 0.62, CLOUDD if kind == "rain" else (110, 116, 132))
        for k in range(5):
            x = S * 0.26 + k * S * 0.12
            ph = ((t * 1.6 + k * 0.37) % 1.0)
            y = c + S * 0.12 + ph * S * 0.26
            d.line([(x, y), (x - S * 0.03, y + S * 0.08)], fill=RAINC, width=int(S * 0.028))
        if kind == "storm":
            bx, by = c - S * 0.02, c + S * 0.06
            d.polygon([(bx, by), (bx + S * 0.12, by), (bx + S * 0.03, by + S * 0.14), (bx + S * 0.11, by + S * 0.14),
                       (bx - S * 0.05, by + S * 0.38), (bx + S * 0.0, by + S * 0.2), (bx - S * 0.08, by + S * 0.2)], fill=SUNC)
    elif kind == "stink":
        # a little gear bag with rising wavy fumes
        d.rounded_rectangle([S * 0.2, S * 0.56, S * 0.8, S * 0.84], int(S * 0.06), fill=(40, 44, 54), outline=(120, 128, 140), width=int(S * 0.012))
        d.rounded_rectangle([S * 0.2, S * 0.62, S * 0.8, S * 0.66], 4, fill=(196, 44, 52))
        d.arc([S * 0.38, S * 0.46, S * 0.62, S * 0.66], 180, 360, fill=(120, 128, 140), width=int(S * 0.02))
        for k in range(3):
            x0 = S * 0.32 + k * S * 0.18
            pts = []
            for j in range(16):
                yy = S * 0.5 - j * S * 0.025
                pts.append((x0 + S * 0.035 * math.sin(j * 0.8 + t * 4 + k), yy))
            d.line(pts, fill=STINK, width=int(S * 0.026), joint="curve")
    return im.resize((size, size), Image.LANCZOS)


TILE_X0, TILE_X1 = 60, W - 60
TILE_TOP, TILE_H, TILE_GAP = 440, 182, 14


def render_forecast(spec, t, bg):
    img = bg.copy().convert("RGBA")
    a = ease((t - COVER_SECS) / 0.5)
    # header bar
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rectangle([0, 120, W, 330], fill=(255, 255, 255, int(235 * a)))
    od.rectangle([0, 330, W, 346], fill=RED + (int(255 * a),))
    img.alpha_composite(ov)
    draw_text_alpha(img, (X - 30, 140), spec["kicker"], font(INTER_B, 34), RED, a)
    hsize = fit_size(ANTON, [spec["title"]], W - 2 * X - 140, 110, 70)
    draw_text_alpha(img, (X - 30, 186), spec["title"], font(ANTON, hsize), (12, 26, 60), a)
    # LIVE dot
    if int(t * 1.6) % 2 == 0:
        draw_text_alpha(img, (W - 70, 146), "● LIVE", font(INTER_B, 30), RED, a, anchor="ra")
    draw_text_alpha(img, (X - 30, 380), spec["location"], font(INTER_SB, 36), (190, 214, 255), a)
    draw_text_alpha(img, (W - X + 30, 380), "FUNK INDEX", font(INTER_B, 30), (255, 214, 120), a, anchor="ra")
    # tiles
    t0, step = spec["first"], spec["step"]
    days = spec["items"]
    end_t = t0 + len(days) * step
    for i, dday in enumerate(days):
        ti = t0 + i * step
        if t < ti:
            continue
        k = ease((t - ti) / 0.4)
        y = TILE_TOP + i * (TILE_H + TILE_GAP)
        dx = int((1 - k) * 700)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        hot = i == len(days) - 1
        od.rounded_rectangle([TILE_X0 + dx, y, TILE_X1 + dx, y + TILE_H], 26,
                             fill=((120, 24, 34, int(230 * k)) if hot else (255, 255, 255, int(34 * k))),
                             outline=((255, 120, 110, int(255 * k)) if hot else (190, 214, 255, int(90 * k))), width=3)
        img.alpha_composite(ov)
        draw_text_alpha(img, (TILE_X0 + 34 + dx, y + 30), dday["day"], font(ANTON, 76), WHITE, k)
        ic = draw_wx(dday["icon"], 150, t)
        if k < 1:
            ic.putalpha(ic.getchannel("A").point(lambda v: int(v * k)))
        img.alpha_composite(ic, (TILE_X0 + 170 + dx, y + 22))
        draw_text_alpha(img, (TILE_X0 + 350 + dx, y + 36), dday["label"], font(INTER_B, 44), WHITE, k)
        sf = font(INTER_M, 34)
        yy = y + 92
        for ln in wrap(sf, dday["sub"], 380)[:2]:
            draw_text_alpha(img, (TILE_X0 + 350 + dx, yy), ln, sf, (200, 214, 236), k)
            yy += 42
        draw_text_alpha(img, (TILE_X1 - 30 + dx, y + 46), dday["temp"], font(ANTON, 96), (255, 214, 120) if not hot else (255, 150, 130), k, anchor="ra")
    # advisory payoff
    if t >= end_t:
        a2 = ease((t - end_t) / 0.45)
        tiles_bottom = TILE_TOP + len(days) * (TILE_H + TILE_GAP)
        by = tiles_bottom + 10
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.rounded_rectangle([TILE_X0, by, TILE_X1, by + 236], 24, fill=(250, 206, 60, int(250 * a2)))
        img.alpha_composite(ov)
        draw_text_alpha(img, (TILE_X0 + 40, by + 26), spec.get("advisory_label", "ADVISORY"), font(INTER_B, 32), (120, 20, 28), a2)
        f = font(INTER_B, 46)
        yy = by + 76
        for ln in wrap(f, spec["end"], TILE_X1 - TILE_X0 - 80)[:3]:
            draw_text_alpha(img, (TILE_X0 + 40, yy), ln, f, (20, 20, 24), a2, dy=int(10 * (1 - a2)))
            yy += 56
        a3 = ease((t - end_t - 1.2) / 0.6)
        draw_text_alpha(img, (W // 2, by + 266), spec["follow"], font(INTER_B, 38), WHITE, a3, anchor="ma")
    # ticker crawl
    ty = H - 150
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rectangle([0, ty, W, ty + 72], fill=(8, 10, 20, int(235 * a)))
    od.rectangle([0, ty, 230, ty + 72], fill=RED + (int(255 * a),))
    img.alpha_composite(ov)
    tf = font(INTER_SB, 34)
    msg = "   ·   ".join(spec["ticker"]) + "   ·   "
    span = tf.getlength(msg)
    off = (t * 150) % span
    layer = Image.new("RGBA", (W - 230, 72), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    x = -off
    while x < W:
        ld.text((x, 16), msg, font=tf, fill=(235, 240, 250, int(255 * a)))
        x += span
    img.alpha_composite(layer, (230, ty))
    draw_text_alpha(img, (115, ty + 18), "TICKER", font(INTER_B, 30), WHITE, a, anchor="ma")
    return img


def forecast_cues(spec):
    t0, step = spec["first"], spec["step"]; days = spec["items"]
    end_t = t0 + len(days) * step
    cues = [(0.3, t0 - 0.05, spec["kicker"].title() + ". " + " ".join(spec["head"]).capitalize())]
    for i, dd in enumerate(days):
        cues.append((t0 + i * step, t0 + (i + 1) * step, dd["cap"]))
    cues.append((end_t, spec["duration"] - 0.1, spec.get("advisory_label", "Advisory").capitalize() + ": " + spec["end"]))
    return cues, end_t


# ---------------------------------------------------------------- CALENDAR (topical) — added 2026-11-30
# A drawn fridge wall-calendar for the month. Marker bands wipe across the days one event at a time,
# a caption panel explains each, and the payoff circles one square in red marker.
CAL_X0, CAL_X1, CAL_Y0 = 54, W - 54, 362
CAL_HEAD_H, CAL_WK_H, CAL_ROW_H = 150, 56, 160
CAL_CW = (CAL_X1 - CAL_X0 - 40) / 7
MARKERS = {"red": (214, 52, 62), "blue": (52, 108, 204), "green": (46, 140, 92), "orange": (230, 130, 40), "purple": (124, 76, 178)}


def cal_bg(seed):
    img = vgrad(W, H, (52, 60, 58), (22, 26, 26))
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(0, H, 96):  # faint kitchen-tile grout
        d.line([(0, y), (W, y)], fill=(255, 255, 255, 10), width=2)
    for x in range(0, W, 96):
        d.line([(x, 0), (x, H)], fill=(255, 255, 255, 10), width=2)
    return noise_overlay(img, 5, seed)


def cal_cell(idx):
    r, c = divmod(idx, 7)
    x = CAL_X0 + 20 + c * CAL_CW
    y = CAL_Y0 + CAL_HEAD_H + CAL_WK_H + r * CAL_ROW_H
    return x, y


def cal_layer(spec):
    """Static paper calendar: shadow, paper, binder clip, month header, weekday row, grid, day numbers."""
    rows = math.ceil((spec["offset"] + spec["days"]) / 7)
    y1 = CAL_Y0 + CAL_HEAD_H + CAL_WK_H + rows * CAL_ROW_H + 24
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([CAL_X0 + 10, CAL_Y0 + 16, CAL_X1 + 10, y1 + 16], fill=(0, 0, 0, 120))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    paper = noise_overlay(Image.new("RGB", (CAL_X1 - CAL_X0, y1 - CAL_Y0), PAPER), 4, 5).convert("RGBA")
    lay.alpha_composite(paper, (CAL_X0, CAL_Y0))
    d = ImageDraw.Draw(lay)
    # binder clip
    cx = W // 2
    d.rounded_rectangle([cx - 110, CAL_Y0 - 30, cx + 110, CAL_Y0 + 34], 10, fill=(30, 32, 36))
    d.line([(cx - 70, CAL_Y0 - 30), (cx - 40, CAL_Y0 - 66), (cx + 40, CAL_Y0 - 66), (cx + 70, CAL_Y0 - 30)], fill=(170, 176, 186), width=8, joint="curve")
    # header
    d.text((CAL_X0 + 40, CAL_Y0 + 44), spec["month"], font=font(ANTON, 92), fill=RED)
    d.text((CAL_X1 - 40, CAL_Y0 + 82), spec.get("year", ""), font=font(INTER_B, 44), fill=INK, anchor="ra")
    wy = CAL_Y0 + CAL_HEAD_H
    d.rectangle([CAL_X0 + 20, wy, CAL_X1 - 20, wy + CAL_WK_H], fill=(34, 30, 28))
    for c, nm in enumerate(["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]):
        d.text((CAL_X0 + 20 + c * CAL_CW + CAL_CW / 2, wy + 14), nm, font=font(INTER_B, 26), fill=PAPER if c < 5 else (255, 150, 140), anchor="ma")
    gy0 = wy + CAL_WK_H
    for r in range(rows):
        for c in range(7):
            x, y = CAL_X0 + 20 + c * CAL_CW, gy0 + r * CAL_ROW_H
            if c >= 5:
                d.rectangle([x, y, x + CAL_CW, y + CAL_ROW_H], fill=(236, 228, 212))
            d.rectangle([x, y, x + CAL_CW, y + CAL_ROW_H], outline=(190, 180, 164), width=2)
    nf = font(INTER_SB, 30)
    tick = font(INTER_SB, 19)
    for day in range(1, spec["days"] + 1):
        x, y = cal_cell(spec["offset"] + day - 1)
        d.text((x + 12, y + 8), str(day), font=nf, fill=INK)
        if (spec["offset"] + day - 1) % 7 in spec.get("practice_cols", []):
            d.text((x + CAL_CW - 10, y + CAL_ROW_H - 30), spec.get("practice_tag", "ICE 6AM"), font=tick, fill=(120, 112, 100), anchor="ra")
    return lay


def render_calendar(spec, t, bg, lay):
    img = bg.copy().convert("RGBA")
    a = ease((t - COVER_SECS) / 0.5)
    draw_text_alpha(img, (X, 96), spec["kicker"], font(INTER_B, 36), RED, a)
    hs = fit_size(ANTON, [spec["title"]], W - 2 * X, 104, 70)
    draw_text_alpha(img, (X, 146), spec["title"], font(ANTON, hs), WHITE, a)
    img.alpha_composite(lay)
    t0, step = spec["first"], spec["step"]
    items = spec["items"]
    end_t = t0 + len(items) * step
    cur = None
    for i, it in enumerate(items):
        ti = t0 + i * step
        if t < ti:
            continue
        cur = i
        k = ease((t - ti) / 0.7)  # marker wipe
        s, e = it["days"]
        i0, i1 = spec["offset"] + s - 1, spec["offset"] + e - 1
        x0, y = cal_cell(i0)
        x1, _ = cal_cell(i1)
        x1 += CAL_CW
        by0, by1 = y + 56, y + 106
        col = MARKERS[it.get("color", "red")]
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        xr = x0 + 6 + (x1 - x0 - 12) * k
        od.rounded_rectangle([x0 + 6, by0, max(x0 + 20, xr), by1], 12, fill=col + (215,))
        img.alpha_composite(ov)
        if k > 0.6:
            tf = font(INTER_B, 22 if (e - s) == 0 else 28)
            draw_text_alpha(img, ((x0 + x1) / 2, by0 + 12), it["tag"], tf, (255, 255, 255), ease((k - 0.6) / 0.4), anchor="ma")
    # payoff circle
    if t >= end_t and spec.get("circle"):
        k = ease((t - end_t) / 1.0)
        x, y = cal_cell(spec["offset"] + spec["circle"] - 1)
        box = [x - 6, y - 4, x + CAL_CW + 6, y + CAL_ROW_H + 4]
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        sweep = 400 * k
        od.arc(box, -100, -100 + sweep, fill=RED + (255,), width=9)
        if k > 0.5:
            od.text(((box[0] + box[2]) / 2, y + 66), "?", font=font(ANTON, 70), fill=RED + (int(255 * ease((k - 0.5) / 0.5)),), anchor="ma")
        img.alpha_composite(ov)
    # caption panel
    py0, py1 = 1432, 1672
    if cur is not None or t >= end_t:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle([54, py0, W - 54, py1], 28, fill=(10, 12, 14, 225))
        img.alpha_composite(ov)
    if t >= end_t:
        a2 = ease((t - end_t) / 0.6)
        f = font(INTER_B, 46)
        yy = py0 + 34
        for ln in wrap(f, spec["end"], W - 2 * X - 20)[:3]:
            draw_text_alpha(img, (X, yy), ln, f, WHITE, a2, dy=int(14 * (1 - a2)))
            yy += 60
        a3 = ease((t - end_t - 1.2) / 0.6)
        draw_text_alpha(img, (W // 2, 1726), spec["follow"], font(INTER_B, 38), RED, a3, anchor="ma")
    elif cur is not None:
        it = items[cur]
        k = ease((t - (t0 + cur * step)) / 0.4)
        col = MARKERS[it.get("color", "red")]
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([X, py0 + 40, X + 14, py0 + 96], 6, fill=col)
        draw_text_alpha(img, (X + 40, py0 + 34), it["label"], font(INTER_B, 52), WHITE, k, dy=int(12 * (1 - k)))
        sf = font(INTER_M, 38)
        yy = py0 + 110
        for ln in wrap(sf, it["sub"], W - 2 * X - 60)[:2]:
            draw_text_alpha(img, (X + 40, yy), ln, sf, (190, 200, 214), k, dy=int(12 * (1 - k)))
            yy += 50
    return img


def calendar_cues(spec):
    t0, step = spec["first"], spec["step"]; items = spec["items"]
    end_t = t0 + len(items) * step
    cues = [(0.3, t0 - 0.05, spec["kicker"].title() + ". " + " ".join(spec["head"]).capitalize())]
    for i, it in enumerate(items):
        cues.append((t0 + i * step, t0 + (i + 1) * step, it["cap"]))
    cues.append((end_t, spec["duration"] - 0.1, spec["end"]))
    return cues, end_t


# ---------------------------------------------------------------- TAPE ROLL icon (added 2026-12-01)
def draw_tape(size=260, roll=(30, 30, 34), core=(206, 178, 132), white=(244, 244, 240)):
    """Original illustration: a black hockey-tape roll seen at an angle with a tail, a white roll behind."""
    S = size * 3
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def roll_at(cx, cy, r, h, col, edge):
        # side band (thickness) then top face, then cardboard core
        d.rectangle([cx - r, cy, cx + r, cy + h], fill=edge)
        d.ellipse([cx - r, cy + h - r * 0.45, cx + r, cy + h + r * 0.45], fill=edge)
        d.ellipse([cx - r, cy - r * 0.45, cx + r, cy + r * 0.45], fill=col)
        for k in range(3):  # wound-tape rings
            rr = r * (0.88 - k * 0.1)
            d.ellipse([cx - rr, cy - rr * 0.45, cx + rr, cy + rr * 0.45], outline=tuple(min(255, c + 22) for c in col), width=int(S * 0.005))
        cr = r * 0.52
        d.ellipse([cx - cr, cy - cr * 0.45, cx + cr, cy + cr * 0.45], fill=core)
        hr = r * 0.42
        d.ellipse([cx - hr, cy - hr * 0.45 + S * 0.01, cx + hr, cy + hr * 0.45 + S * 0.01], fill=(120, 100, 76))
        d.ellipse([cx - hr, cy - hr * 0.45, cx + hr, cy + hr * 0.45], fill=(0, 0, 0, 0))

    # white roll behind, offset up-right
    roll_at(S * 0.64, S * 0.30, S * 0.21, S * 0.12, white, (200, 200, 196))
    # black roll in front
    roll_at(S * 0.42, S * 0.48, S * 0.30, S * 0.16, roll, (14, 14, 16))
    # tail of tape peeling off the front roll and curling down-right
    pts = [(S * 0.70, S * 0.56), (S * 0.80, S * 0.66), (S * 0.86, S * 0.80), (S * 0.80, S * 0.92)]
    for k in range(len(pts) - 1):
        d.line([pts[k], pts[k + 1]], fill=roll, width=int(S * 0.075), joint="curve")
    d.polygon([(S * 0.76, S * 0.90), (S * 0.85, S * 0.95), (S * 0.80, S * 0.97), (S * 0.74, S * 0.93)], fill=roll)
    return im.resize((size, size), Image.LANCZOS)


ICONS["tape"] = draw_tape


# ---------------------------------------------------------------- CORKBOARD / LOST & FOUND (added 2026-12-01)
# The rink's lost & found board: cork in a wood frame, a taped paper sign, index cards that drop in
# one by one with pushpins, a caption panel below, and a red CLAIMED stamp on the payoff card.
CORK = (176, 132, 86)
CARD_COLS = [(250, 248, 240), (252, 240, 170), (226, 238, 250), (250, 248, 240), (244, 226, 230), (252, 240, 170)]
CB_X0, CB_Y0, CB_X1, CB_Y1 = 40, 360, W - 40, 1420
CW_, CH_ = 430, 290
CB_POS = [(70 + 6, 410), (W - 70 - CW_ - 6, 400), (70 + 4, 726), (W - 70 - CW_ - 4, 716), (70 + 8, 1042), (W - 70 - CW_ - 8, 1032)]


def cork_bg(seed):
    img = vgrad(W, H, (40, 34, 32), (18, 16, 16))
    d = ImageDraw.Draw(img)
    # wood frame
    d.rectangle([CB_X0 - 26, CB_Y0 - 26, CB_X1 + 26, CB_Y1 + 26], fill=(112, 74, 42))
    d.rectangle([CB_X0 - 26, CB_Y0 - 26, CB_X1 + 26, CB_Y1 + 26], outline=(70, 44, 24), width=4)
    d.rectangle([CB_X0 - 6, CB_Y0 - 6, CB_X1 + 6, CB_Y1 + 6], outline=(84, 54, 30), width=4)
    # cork surface: base + speckle granules
    rnd = np.random.default_rng(seed)
    cw, ch = CB_X1 - CB_X0, CB_Y1 - CB_Y0
    base = np.ones((ch, cw, 3)) * np.array(CORK, float)
    base += rnd.normal(0, 14, (ch, cw, 1))
    sp = rnd.random((ch, cw)) < 0.05
    base[sp] *= rnd.uniform(0.55, 0.8, (sp.sum(), 1))
    sp2 = rnd.random((ch, cw)) < 0.03
    base[sp2] = base[sp2] * 0.5 + np.array([230, 196, 150]) * 0.5
    cork = Image.fromarray(base.clip(0, 255).astype(np.uint8), "RGB").filter(ImageFilter.GaussianBlur(0.8))
    img.paste(cork, (CB_X0, CB_Y0))
    # old pin holes
    d = ImageDraw.Draw(img)
    r2 = random.Random(seed)
    for _ in range(70):
        x, y = r2.uniform(CB_X0 + 10, CB_X1 - 10), r2.uniform(CB_Y0 + 10, CB_Y1 - 10)
        d.ellipse([x - 2.5, y - 2.5, x + 2.5, y + 2.5], fill=(70, 48, 28))
    return noise_overlay(img, 3, seed)


def cork_sign(spec):
    """Paper sign above the board with two strips of masking tape."""
    w, h = 760, 230
    im = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([48, 52, 48 + w, 52 + h], fill=(0, 0, 0, 140))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    paper = noise_overlay(Image.new("RGB", (w, h), (248, 246, 240)), 4, 9).convert("RGBA")
    im.alpha_composite(paper, (40, 40))
    d = ImageDraw.Draw(im)
    d.text((40 + w // 2, 62), spec["sign"], font=font(ANTON, 118), fill=RED, anchor="ma")
    d.text((40 + w // 2, 204), spec["sign_sub"], font=font(MONO_M, 30), fill=INK, anchor="ma")
    for tx in (60, w - 80):  # masking tape
        tape = Image.new("RGBA", (150, 50), (232, 214, 160, 215))
        tape = tape.rotate(-14 if tx < 100 else 14, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(tape, (tx, 14))
    return im.rotate(-1.4, expand=True, resample=Image.BICUBIC)


def index_card(it, i, seed):
    col = CARD_COLS[i % len(CARD_COLS)]
    pad = 30
    im = Image.new("RGBA", (CW_ + 2 * pad, CH_ + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([pad + 8, pad + 12, pad + CW_ + 8, pad + CH_ + 12], fill=(0, 0, 0, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    paper = noise_overlay(Image.new("RGB", (CW_, CH_), col), 3, seed + i).convert("RGBA")
    im.alpha_composite(paper, (pad, pad))
    d = ImageDraw.Draw(im)
    d.line([(pad, pad + 74), (pad + CW_, pad + 74)], fill=(214, 120, 120), width=3)  # index-card red rule
    for k in range(4):
        y = pad + 120 + k * 44
        d.line([(pad + 10, y), (pad + CW_ - 10, y)], fill=(170, 196, 222), width=2)
    d.text((pad + 24, pad + 22), it["found"], font=font(MONO_M, 28), fill=(120, 110, 100))
    lf = font(INTER_B, 44)
    y = pad + 90
    for ln in wrap(lf, it["label"], CW_ - 48)[:3]:
        d.text((pad + 24, y), ln, font=lf, fill=INK)
        y += 54
    ang = [-2.5, 2.0, 1.6, -2.2, -1.2, 2.6][i % 6]
    return im.rotate(ang, expand=True, resample=Image.BICUBIC)


def draw_pin(img, x, y, col=(206, 40, 46)):
    d = ImageDraw.Draw(img)
    d.ellipse([x - 8, y + 10, x + 22, y + 30], fill=(0, 0, 0, 90))
    d.ellipse([x - 18, y - 18, x + 18, y + 18], fill=tuple(int(c * 0.7) for c in col))
    d.ellipse([x - 15, y - 17, x + 15, y + 13], fill=col)
    d.ellipse([x - 8, y - 11, x, y - 3], fill=(255, 210, 210))


def cork_layer(spec):
    return [index_card(it, i, spec.get("seed", 1)) for i, it in enumerate(spec["items"])]


def stamp_img(text):
    f = font(ANTON, 96)
    w = int(f.getlength(text)) + 70
    im = Image.new("RGBA", (w, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, w - 4, 146], 14, outline=RED + (235,), width=9)
    d.text((w // 2, 18), text, font=f, fill=RED + (235,), anchor="ma")
    return im.rotate(12, expand=True, resample=Image.BICUBIC)


def render_cork(spec, t, bg, cards, sign, stamp):
    img = bg.copy().convert("RGBA")
    a = ease((t - COVER_SECS) / 0.5)
    sg = sign.copy()
    if a < 1:
        sg.putalpha(sg.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(sg, ((W - sign.size[0]) // 2, 34 + int(20 * (1 - a))))
    t0, step = spec["first"], spec["step"]
    items = spec["items"]
    end_t = t0 + len(items) * step
    cur = None
    for i, it in enumerate(items):
        ti = t0 + i * step
        if t < ti:
            continue
        cur = i
        k = ease((t - ti) / 0.35)
        c = cards[i]
        if k < 1:
            sc = 1.12 - 0.12 * k
            c = c.resize((int(c.size[0] * sc), int(c.size[1] * sc)), Image.BILINEAR)
            c.putalpha(c.getchannel("A").point(lambda v: int(v * k)))
        x, y = CB_POS[i]
        cx, cy = x + CW_ // 2 + 30, y + CH_ // 2 + 30
        img.alpha_composite(c, (int(cx - c.size[0] / 2), int(cy - c.size[1] / 2)))
        if k >= 1:
            draw_pin(img, x + CW_ - 20, y + 52, col=[(206, 40, 46), (40, 110, 206), (40, 160, 90)][i % 3])
    # payoff stamp
    if t >= end_t:
        k = ease((t - end_t) / 0.3)
        pi = spec.get("stamp_card", 0)
        x, y = CB_POS[pi]
        sc = 1.6 - 0.6 * k
        s_ = stamp.resize((int(stamp.size[0] * sc), int(stamp.size[1] * sc)), Image.BILINEAR)
        s_.putalpha(s_.getchannel("A").point(lambda v: int(v * k)))
        cx, cy = x + CW_ // 2 + 30, y + CH_ // 2 + 60
        img.alpha_composite(s_, (int(cx - s_.size[0] / 2), int(cy - s_.size[1] / 2)))
    # caption panel
    py0, py1 = 1470, 1706
    if cur is not None:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle([54, py0, W - 54, py1], 28, fill=(12, 10, 10, 232))
        img.alpha_composite(ov)
    if t >= end_t:
        a2 = ease((t - end_t - 0.3) / 0.6)
        f = font(INTER_B, 46)
        yy = py0 + 32
        for ln in wrap(f, spec["end"], W - 2 * X - 20)[:3]:
            draw_text_alpha(img, (X, yy), ln, f, WHITE, a2, dy=int(14 * (1 - a2)))
            yy += 60
        a3 = ease((t - end_t - 1.4) / 0.6)
        draw_text_alpha(img, (W // 2, 1752), spec["follow"], font(INTER_B, 38), RED, a3, anchor="ma")
    elif cur is not None:
        it = items[cur]
        k = ease((t - (t0 + cur * step)) / 0.4)
        draw_text_alpha(img, (X, py0 + 32), it["label"], font(INTER_B, 52), WHITE, k, dy=int(12 * (1 - k)))
        sf = font(INTER_M, 40)
        yy = py0 + 108
        for ln in wrap(sf, it["sub"], W - 2 * X - 20)[:2]:
            draw_text_alpha(img, (X, yy), ln, sf, (214, 200, 186), k, dy=int(12 * (1 - k)))
            yy += 52
    return img


def cork_cues(spec):
    t0, step = spec["first"], spec["step"]; items = spec["items"]
    end_t = t0 + len(items) * step
    cues = [(0.3, t0 - 0.05, spec["kicker"].title() + ". " + " ".join(spec["head"]).capitalize())]
    for i, it in enumerate(items):
        cues.append((t0 + i * step, t0 + (i + 1) * step, it["cap"]))
    cues.append((end_t, spec["duration"] - 0.1, spec["end"]))
    return cues, end_t


# ---------------------------------------------------------------- driver
# ---------------------------------------------------------------- THERMOS icon (Field Guide) — added 2026-12-02
def draw_thermos(size=260, steel=(176, 184, 194), cup=(196, 44, 52), dark=(70, 76, 88)):
    """Original illustration: a steel vacuum thermos with a red cup-lid, side handle and a wisp of steam."""
    S = size * 3
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, x1 = S * 0.34, S * 0.66
    # body with horizontal shading (vertical stripes of varying brightness)
    for k in range(int(x1 - x0)):
        f = k / (x1 - x0)
        b = 0.72 + 0.45 * math.exp(-((f - 0.3) ** 2) / 0.02) - 0.25 * f
        col = tuple(int(min(255, c * b)) for c in steel)
        d.line([(x0 + k, S * 0.34), (x0 + k, S * 0.90)], fill=col)
    d.ellipse([x0, S * 0.86, x1, S * 0.94], fill=tuple(int(c * 0.7) for c in steel))
    # grip band
    d.rectangle([x0, S * 0.56, x1, S * 0.68], fill=dark)
    for k in range(9):
        yy = S * 0.57 + k * S * 0.012
        d.line([(x0 + 6, yy), (x1 - 6, yy)], fill=tuple(c + 18 for c in dark), width=int(S * 0.004))
    # handle
    d.rounded_rectangle([x1 - S * 0.01, S * 0.44, x1 + S * 0.09, S * 0.78], int(S * 0.04), outline=dark, width=int(S * 0.03))
    # shoulder + red cup lid
    d.polygon([(x0, S * 0.36), (x1, S * 0.36), (x1 - S * 0.03, S * 0.31), (x0 + S * 0.03, S * 0.31)], fill=tuple(int(c * 0.85) for c in steel))
    d.rounded_rectangle([x0 + S * 0.01, S * 0.17, x1 - S * 0.01, S * 0.32], int(S * 0.02), fill=cup)
    d.rectangle([x0 + S * 0.04, S * 0.19, x0 + S * 0.08, S * 0.30], fill=tuple(min(255, c + 50) for c in cup))
    d.rectangle([x0 + S * 0.01, S * 0.29, x1 - S * 0.01, S * 0.32], fill=tuple(int(c * 0.7) for c in cup))
    # steam wisps
    for j, ox in enumerate([-0.06, 0.04]):
        pts = [(S * (0.5 + ox) + S * 0.03 * math.sin(k * 0.9 + j), S * (0.15 - k * 0.018)) for k in range(7)]
        d.line(pts, fill=(255, 255, 255, 150), width=int(S * 0.014), joint="curve")
    return im.resize((size, size), Image.LANCZOS)


ICONS["thermos"] = draw_thermos


# ---------------------------------------------------------------- SIGN WALL (added 2026-12-02)
# A laminated rink-rules sign taped to a painted cinderblock wall. Printed rules type on one by one;
# a red-marker note writes itself on under each (left-to-right wipe), then a marker circle lands on
# the payoff rule and a caption panel closes it out.
MARKER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "PermanentMarker-Regular.ttf")
SIGN = (84, 150, W - 84, 1500)
SHARPIE = (204, 30, 40)


def block_bg(seed):
    base = (186, 196, 204)
    img = Image.new("RGB", (W, H), base)
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    bw, bh = 300, 150
    for r in range(H // bh + 1):
        off = (bw // 2) * (r % 2)
        for c in range(-1, W // bw + 2):
            x, y = c * bw - off, r * bh
            v = rnd.randint(-8, 8)
            d.rectangle([x + 5, y + 5, x + bw - 5, y + bh - 5], fill=tuple(cc + v for cc in base))
            d.line([(x + 8, y + 8), (x + bw - 8, y + 8)], fill=(204, 212, 220), width=2)
    # mortar stays as the base gaps; darken them slightly
    img = noise_overlay(img, 7, seed)
    # rink-board kick strip at the bottom
    d = ImageDraw.Draw(img)
    d.rectangle([0, H - 150, W, H], fill=(236, 200, 46))
    d.rectangle([0, H - 150, W, H - 138], fill=(196, 160, 30))
    # vignette
    vg = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vg).ellipse([-300, -200, W + 300, H + 200], fill=255)
    vg = vg.filter(ImageFilter.GaussianBlur(180))
    dark = Image.new("RGB", (W, H), (30, 34, 40))
    return Image.composite(img, dark, vg)


def sign_layer(spec):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x0, y0, x1, y1 = SIGN
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([x0 + 10, y0 + 16, x1 + 10, y1 + 16], fill=(0, 0, 0, 120))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    paper = noise_overlay(vgrad(x1 - x0, y1 - y0, (252, 252, 248), (240, 240, 234)), 3, 5)
    lay.paste(paper, (x0, y0))
    d = ImageDraw.Draw(lay)
    d.rectangle([x0, y0, x1, y0 + 150], fill=(22, 36, 70))
    d.rectangle([x0, y0 + 150, x1, y0 + 162], fill=RED)
    d.text(((x0 + x1) // 2, y0 + 24), spec.get("sign_kicker", "PLEASE READ"), font=font(INTER_B, 30), fill=(200, 210, 230), anchor="ma")
    d.text(((x0 + x1) // 2, y0 + 62), spec.get("sign_title", "PARENT CODE OF CONDUCT"), font=font(ANTON, 66), fill=(255, 255, 255), anchor="ma")
    d.text(((x0 + x1) // 2, y1 - 54), spec.get("sign_foot", "Thank you for keeping our rink a place for kids."), font=font(INTER_M, 26), fill=(110, 116, 126), anchor="ma")
    # lamination gloss: a soft diagonal highlight band
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(gl).polygon([(x0 + 420, y0), (x0 + 560, y0), (x0 + 160, y1), (x0 + 20, y1)], fill=(255, 255, 255, 34))
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle([x0, y0, x1, y1], fill=255)
    gl.putalpha(Image.fromarray(np.minimum(np.asarray(gl.getchannel("A")), np.asarray(m))))
    lay.alpha_composite(gl.filter(ImageFilter.GaussianBlur(6)))
    # clear tape on the corners
    for (cx, cy, ang) in [(x0 + 10, y0 + 6, 38), (x1 - 10, y0 + 6, -38), (x0 + 10, y1 - 6, -38), (x1 - 10, y1 - 6, 38)]:
        tp = Image.new("RGBA", (170, 54), (236, 236, 222, 120))
        ImageDraw.Draw(tp).rectangle([0, 0, 169, 53], outline=(255, 255, 255, 90), width=2)
        tp = tp.rotate(ang, expand=True, resample=Image.BICUBIC)
        lay.alpha_composite(tp, (int(cx - tp.size[0] / 2), int(cy - tp.size[1] / 2)))
    return lay


def balanced(fnt, text, maxw):
    """Wrap, then if it takes 2 lines split near the middle so no line is a lone orphan word."""
    lines = wrap(fnt, text, maxw)
    if len(lines) != 2:
        return lines
    words = text.split()
    best = None
    for k in range(1, len(words)):
        a, b = " ".join(words[:k]), " ".join(words[k:])
        wa, wb = fnt.getlength(a), fnt.getlength(b)
        if wa <= maxw and wb <= maxw and (best is None or abs(wa - wb) < best[0]):
            best = (abs(wa - wb), [a, b])
    return best[1] if best else lines


def _sign_geom(spec):
    """Pick the largest rule/note sizes that still fit the sign; returns rows, bottom y, sizes."""
    x0, y0, x1, y1 = SIGN
    for rs in (54, 52, 50, 48, 46, 44):
        ns = rs - 4
        rf = font(INTER_B, rs); nf = font(MARKER, ns)
        lh_r, lh_n = int(rs * 1.25), int(ns * 1.35)
        y = y0 + 206
        out = []
        for i, it in enumerate(spec["items"]):
            rl = wrap(rf, f'{i + 1}.  ' + it["rule"], x1 - x0 - 110)
            nl = balanced(nf, it["note"], x1 - x0 - 150)
            out.append((y, rl, nl))
            y += len(rl) * lh_r + 12 + len(nl) * lh_n + 30
        gap = (y1 - 100 - y) // max(1, len(out))
        if gap >= 0:
            out = [(yy + k * gap, rl, nl) for k, (yy, rl, nl) in enumerate(out)]
            return out, y, (rs, ns, lh_r, lh_n)
    return out, y, (rs, ns, lh_r, lh_n)


def note_img(lines, seed, ns=40, lh=56):
    nf = font(MARKER, ns)
    w = int(max(nf.getlength(s) for s in lines)) + 40
    h = len(lines) * lh + 30
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k, s in enumerate(lines):
        d.text((10, 8 + k * lh), s, font=nf, fill=SHARPIE)
    return im.rotate(random.Random(seed).uniform(-2.2, 0.6), expand=True, resample=Image.BICUBIC)


def render_sign(spec, t, bg, lay, geom, notes):
    img = bg.copy().convert("RGBA")
    img.alpha_composite(lay)
    x0, y0, x1, y1 = SIGN
    t0, step = spec["first"], spec["step"]
    items = spec["items"]
    end_t = t0 + len(items) * step
    rows, _, (rs, ns, lh_r, lh_n) = geom
    rf = font(INTER_B, rs)
    for i, it in enumerate(items):
        ti = t0 + i * step
        if t < ti:
            continue
        y, rl, nl = rows[i]
        # printed rule types on
        full = " ".join(rl)
        shown = typed(full, t, ti, cps=60)
        n = len(shown); yy = y
        for ln in rl:
            part = ln[:max(0, n)]
            n -= len(ln) + 1
            if part:
                draw_text_alpha(img, (x0 + 56, yy), part, rf, INK, 1)
            yy += lh_r
        # marker note wipes on
        tn = ti + 0.55
        if t >= tn:
            p = min(1, (t - tn) / 0.9)
            ni = notes[i]
            cw = int(ni.size[0] * p)
            if cw > 0:
                img.alpha_composite(ni.crop((0, 0, cw, ni.size[1])), (x0 + 80, yy + 4))
    # payoff: marker circle on one rule
    ci = spec.get("circle")
    if ci is not None and t >= end_t:
        p = min(1, (t - end_t) / 0.7)
        y, rl, nl = rows[ci]
        cx0, cy0, cx1, cy1 = x0 + 26, y - 8, x0 + 56 + int(max(rf.getlength(r) for r in rl)) + 40, y + len(rl) * lh_r + 10
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        cx, cy = (cx0 + cx1) / 2, (cy0 + cy1) / 2
        rx, ry = (cx1 - cx0) / 2, (cy1 - cy0) / 2
        pts = []
        steps = int(80 * p) + 2
        for k in range(steps):
            a = -2.6 + k / 80 * 2 * math.pi * 1.08
            wob = 1 + 0.03 * math.sin(a * 3)
            pts.append((cx + rx * wob * math.cos(a), cy + ry * wob * math.sin(a)))
        od.line(pts, fill=SHARPIE + (235,), width=9, joint="curve")
        img.alpha_composite(ov)
    if t >= end_t + 0.4:
        a = ease((t - end_t - 0.4) / 0.6)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle([40, 1530, W - 40, 1880], 28, fill=(14, 18, 26, int(238 * a)))
        img.alpha_composite(ov)
        f = font(INTER_B, 48)
        y = 1572
        for ln in wrap(f, spec["end"], W - 2 * X - 20):
            draw_text_alpha(img, (W // 2, y), ln, f, WHITE, a, dy=int(14 * (1 - a)), anchor="ma")
            y += 62
        a2 = ease((t - end_t - 1.6) / 0.6)
        draw_text_alpha(img, (W // 2, 1806), spec["follow"], font(INTER_B, 38), RED, a2, anchor="ma")
    elif t < end_t + 0.4:
        a = ease((t - COVER_SECS) / 0.5)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle([40, 1560, W - 40, 1740], 28, fill=(14, 18, 26, int(220 * a)))
        img.alpha_composite(ov)
        draw_text_alpha(img, (W // 2, 1586), spec["kicker"], font(INTER_B, 32), RED, a, anchor="ma")
        hl = " ".join(spec["head"])
        draw_text_alpha(img, (W // 2, 1632), hl, font(ANTON, fit_size(ANTON, [hl], W - 140, 70, 44)), WHITE, a, anchor="ma")
    return img


def sign_cues(spec):
    t0, step = spec["first"], spec["step"]; items = spec["items"]
    end_t = t0 + len(items) * step
    cues = [(0.3, t0 - 0.05, spec["kicker"].title() + ". " + " ".join(spec["head"]).capitalize())]
    for i, it in enumerate(items):
        cues.append((t0 + i * step, t0 + (i + 1) * step, f'Rule {i + 1}: {it["rule"]} My note: {it["note"]}'))
    cues.append((end_t + 0.4, spec["duration"] - 0.1, spec["end"]))
    return cues, end_t + 0.4


# ---------------------------------------------------------------- LETTER (topical: notebook-page letter, 2026-12-03)
# A kitchen table at night (walnut planks, lamp pool). A torn-out spiral notebook page with blue rules,
# red margin and punched holes. Lines write themselves on in ballpoint-blue handwriting (left-to-right
# wipe, tiny per-line tilt). An item can be crossed out and corrected; a red P.S. lands last, then a
# caption panel. A small original ink doodle (stick + puck) sits in the margin.
PEN = (34, 56, 138)
LT = (90, 70, 940, 1500)           # page rect
LT_LH = 76                          # rule spacing
LT_FIRST = LT[1] + 250              # first rule (salutation sits on it)


def table_bg(seed):
    img = Image.new("RGB", (W, H), (60, 38, 24))
    d = ImageDraw.Draw(img, "RGBA")
    rnd = random.Random(seed)
    pw = 210
    for k in range(W // pw + 2):
        x = k * pw - 40
        tone = rnd.randint(-10, 10)
        d.rectangle([x, 0, x + pw - 4, H], fill=(74 + tone, 46 + tone, 28 + tone // 2))
        for _ in range(26):  # grain
            gx = x + rnd.uniform(6, pw - 10)
            amp = rnd.uniform(3, 12)
            pts = [(gx + amp * math.sin(yy / rnd.uniform(90, 200) + rnd.uniform(0, 6)), yy) for yy in range(0, H + 40, 40)]
            d.line(pts, fill=(30, 18, 10, rnd.randint(18, 46)), width=rnd.randint(1, 3))
        d.line([(x + pw - 4, 0), (x + pw - 4, H)], fill=(20, 12, 8, 200), width=4)
    img = noise_overlay(img, 6, seed)
    # warm lamp pool from upper left
    vg = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vg).ellipse([-500, -400, W + 200, H - 200], fill=255)
    vg = vg.filter(ImageFilter.GaussianBlur(220))
    dark = Image.new("RGB", (W, H), (14, 9, 6))
    img = Image.composite(img, dark, vg)
    warm = Image.new("RGB", (W, H), (255, 190, 120))
    return Image.blend(img, warm, 0.06)


def draw_doodle(size=220, ink=PEN):
    """Original ballpoint margin doodle: a hockey stick, a puck with speed lines, a lopsided star."""
    s = size * 3
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = ink + (225,)
    w = 9
    d.line([(s * 0.30, s * 0.08), (s * 0.52, s * 0.74)], fill=c, width=w)          # shaft
    d.line([(s * 0.40, s * 0.08), (s * 0.60, s * 0.70)], fill=c, width=w)
    d.line([(s * 0.30, s * 0.08), (s * 0.40, s * 0.08)], fill=c, width=w)
    d.line([(s * 0.52, s * 0.74), (s * 0.84, s * 0.80)], fill=c, width=w)          # blade
    d.line([(s * 0.60, s * 0.70), (s * 0.86, s * 0.73)], fill=c, width=w)
    d.arc([s * 0.80, s * 0.71, s * 0.92, s * 0.82], 270, 90, fill=c, width=w)
    for k in range(3):                                                               # tape wraps
        y = s * (0.56 + k * 0.04)
        d.line([(s * 0.47, y), (s * 0.56, y - s * 0.01)], fill=c, width=6)
    d.ellipse([s * 0.10, s * 0.80, s * 0.30, s * 0.90], outline=c, width=w)       # puck
    d.ellipse([s * 0.10, s * 0.84, s * 0.30, s * 0.94], outline=c, width=w)
    for k in range(3):
        y = s * (0.82 + k * 0.035)
        d.line([(s * 0.34 + k * 8, y), (s * 0.44, y)], fill=c, width=5)
    cx, cy, r = s * 0.78, s * 0.22, s * 0.10                                         # star
    pts = []
    for k in range(11):
        a = -math.pi / 2 + k * 4 * math.pi / 5
        pts.append((cx + r * math.cos(a) * (1 + 0.06 * (k % 2)), cy + r * math.sin(a)))
    d.line(pts, fill=c, width=7, joint="curve")
    return im.resize((size, size), Image.LANCZOS)


def page_layer(seed):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x0, y0, x1, y1 = LT
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([x0 + 14, y0 + 20, x1 + 14, y1 + 22], fill=(0, 0, 0, 150))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    page = noise_overlay(vgrad(x1 - x0, y1 - y0, (250, 249, 243), (240, 238, 228)), 3, seed).convert("RGBA")
    d = ImageDraw.Draw(page)
    pw, ph = page.size
    for y in range(LT_FIRST - y0, ph - 30, LT_LH):
        d.line([(0, y), (pw, y)], fill=(150, 186, 226, 255), width=2)
    d.line([(120, 0), (120, ph)], fill=(226, 120, 130, 255), width=3)
    # torn spiral edge along the top: small ragged bites
    rnd = random.Random(seed)
    for x in range(0, pw, 34):
        d.ellipse([x + 6, -14, x + 26, 10 + rnd.randint(0, 4)], fill=(0, 0, 0, 0))
    m = Image.new("L", page.size, 255)
    md = ImageDraw.Draw(m)
    for x in range(0, pw, 34):
        md.ellipse([x + 6, -14, x + 26, 10 + rnd.randint(0, 4)], fill=0)
    for yy in (ph * 0.18, ph * 0.5, ph * 0.82):            # punched holes
        md.ellipse([34, yy - 18, 70, yy + 18], fill=0)
    page.putalpha(m)
    lay.alpha_composite(page, (x0, y0))
    return lay


def _letter_lines(spec):
    """Every handwritten line in order: (kind, text, item_index). kinds: hello, item, cont, struck, ps, sign."""
    x0, y0, x1, y1 = LT
    maxw = x1 - x0 - 190
    hf = font(MARKER, spec.get("hand_size", 44))
    out = [("hello", spec.get("hello", "Dear Santa,"), -1)]
    for i, it in enumerate(spec["items"]):
        pre = f"{i + 1}. "
        if it.get("struck"):
            out.append(("struck", pre + it["struck"], i))
            for k, ln in enumerate(balanced(hf, it["text"], maxw - 60)):
                out.append(("cont", ln, i))
        else:
            for k, ln in enumerate(balanced(hf, pre + it["text"], maxw)):
                out.append(("item" if k == 0 else "cont", ln, i))
    out.append(("gap", "", -1))
    for ln in balanced(hf, spec["ps"], maxw):
        out.append(("ps", ln, -1))
    return out


def hand_img(s, color, size, seed):
    f = font(MARKER, size)
    w = int(f.getlength(s)) + 30
    im = Image.new("RGBA", (w, int(size * 1.7)), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 4), s, font=f, fill=color + (240,))
    return im.rotate(random.Random(seed).uniform(-0.9, 0.5), expand=True, resample=Image.BICUBIC)


def letter_setup(spec):
    seed = spec.get("seed", 1)
    size = spec.get("hand_size", 44)
    lines = _letter_lines(spec)
    imgs = []
    for k, (kind, s, i) in enumerate(lines):
        col = SHARPIE if kind == "ps" else PEN
        imgs.append(hand_img(s, col, size + (6 if kind == "hello" else 0), seed + k) if s else None)
    # timeline: hello at first-0.9; each item at first + i*step; its lines chain inside the step
    t0, step = spec["first"], spec["step"]
    times = []
    for kind, s, i in lines:
        times.append(None)
    for k, (kind, s, i) in enumerate(lines):
        if kind == "hello":
            times[k] = max(COVER_SECS + 0.1, t0 - 1.0)
        elif i >= 0:
            base = t0 + i * step
            prev = [j for j in range(k) if lines[j][2] == i]
            if not prev:
                times[k] = base
            else:
                j = prev[-1]
                extra = 0.9 if lines[j][0] == "struck" else 0.0   # wait for the strike-through
                times[k] = times[j] + 0.75 + extra
    ps_t = t0 + len(spec["items"]) * step
    pk = 0
    for k, (kind, s, i) in enumerate(lines):
        if kind == "ps":
            times[k] = ps_t + pk * 0.8; pk += 1
    return {"lines": lines, "imgs": imgs, "times": times, "ps_t": ps_t,
            "doodle": draw_doodle(150), "end_t": ps_t + 0.8 * pk + 0.6}


def render_letter(spec, t, bg, lay, st):
    img = bg.copy().convert("RGBA")
    img.alpha_composite(lay)
    x0, y0, x1, y1 = LT
    d = ImageDraw.Draw(img)
    a = ease((t - COVER_SECS) / 0.5)
    draw_text_alpha(img, ((x0 + x1) // 2, y0 + 44), spec["kicker"], font(INTER_B, 32), RED, a, anchor="ma")
    draw_text_alpha(img, ((x0 + x1) // 2, y0 + 86), spec["page_title"], font(ANTON, 64), INK, a, anchor="ma")
    row = 0
    for k, (kind, s, i) in enumerate(st["lines"]):
        y = LT_FIRST + row * LT_LH
        row += 1
        if kind == "gap" or st["times"][k] is None:
            continue
        tk = st["times"][k]
        if t < tk:
            continue
        im = st["imgs"][k]
        p = min(1, (t - tk) / 0.6)
        xo = x0 + 150 + (60 if kind == "cont" and i >= 0 else 0)
        if kind == "hello":
            xo = x0 + 140
        cw = int(im.size[0] * p)
        if cw > 0:
            img.alpha_composite(im.crop((0, 0, cw, im.size[1])), (xo, y - im.size[1] + 22))
        if kind == "struck" and t >= tk + 0.7:
            q = min(1, (t - tk - 0.7) / 0.35)
            hf = font(MARKER, spec.get("hand_size", 44))
            pre = s.split(" ", 1)[0] + " "
            sx = xo + 10 + hf.getlength(pre)
            ex = xo + 10 + hf.getlength(s)
            yy = y - 24
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            od = ImageDraw.Draw(ov)
            mid = sx + (ex - sx) * q
            od.line([(sx - 6, yy + 3), (mid, yy - 2)], fill=PEN + (225,), width=5)
            if q >= 1:
                od.line([(sx - 4, yy + 12), (ex + 6, yy + 6)], fill=PEN + (200,), width=4)
            img.alpha_composite(ov)
    # doodle fades in with the P.S.
    if t >= st["ps_t"]:
        da = ease((t - st["ps_t"]) / 0.6)
        dd = st["doodle"].copy()
        dd.putalpha(Image.fromarray((np.asarray(dd.getchannel("A")) * da).astype(np.uint8)))
        img.alpha_composite(dd, (x1 - 175, LT_FIRST - 150))
    end_t = st["end_t"]
    if t >= end_t:
        a = ease((t - end_t) / 0.6)
        f = font(INTER_B, 48)
        el = wrap(f, spec["end"], W - 2 * X - 20)
        top = 1560
        bot = top + 40 + len(el) * 62 + 90
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle([40, top, W - 40, bot], 28, fill=(14, 10, 8, int(236 * a)))
        img.alpha_composite(ov)
        y = top + 34
        for ln in el:
            draw_text_alpha(img, (W // 2, y), ln, f, WHITE, a, dy=int(14 * (1 - a)), anchor="ma")
            y += 62
        a2 = ease((t - end_t - 1.2) / 0.6)
        draw_text_alpha(img, (W // 2, y + 14), spec["follow"], font(INTER_B, 38), RED, a2, anchor="ma")
    return img


def letter_cues(spec, st):
    t0, step = spec["first"], spec["step"]
    cues = [(0.3, t0 - 0.05, spec["kicker"].title() + ". " + " ".join(spec["head"]).capitalize())]
    for i, it in enumerate(spec["items"]):
        cues.append((t0 + i * step, t0 + (i + 1) * step, it["cap"]))
    cues.append((st["ps_t"], st["end_t"], spec["ps"]))
    cues.append((st["end_t"], spec["duration"] - 0.1, spec["end"]))
    return cues, st["end_t"]



# ---------------------------------------------------------------- CHALKBOARD (added 2026-12-04)
# The rink snack-bar menu board: chalkboard in a wood frame on a concession-wall of painted paneling,
# chalk-textured handwriting writes on left-to-right item by item (name + price + dry sub-line),
# chalk doodle of a steaming cup, taped "CASH ONLY" paper sign, chalk box around the payoff item,
# caption panel at the end.
CHALK_BOARD = (70, 190, W - 70, 1540)
CHALK = (236, 236, 228)
CHALK_Y = (246, 222, 120)
CHALK_B = (168, 206, 232)


def chalk_wall_bg(seed):
    rnd = random.Random(seed)
    img = vgrad(W, H, (196, 72, 58), (128, 40, 34))  # painted concession paneling
    d = ImageDraw.Draw(img)
    for x in range(0, W, 90):
        d.line([(x, 0), (x, H)], fill=(110, 34, 28), width=4)
        d.line([(x + 4, 0), (x + 4, H)], fill=(214, 96, 80), width=1)
    img = noise_overlay(img, 6, seed)
    # wood frame
    x0, y0, x1, y1 = CHALK_BOARD
    fr = 26
    d = ImageDraw.Draw(img)
    d.rectangle([x0 - fr, y0 - fr, x1 + fr, y1 + fr], fill=(118, 80, 46))
    for k in range(0, 2 * fr + (x1 - x0), 7):
        c = 100 + rnd.randint(-12, 12)
        d.line([(x0 - fr + k, y0 - fr), (x0 - fr + k + rnd.randint(-3, 3), y0 - fr + 6)], fill=(c, 66, 36))
    d.rectangle([x0 - fr, y0 - fr, x1 + fr, y1 + fr], outline=(70, 46, 26), width=4)
    # slate
    arr = np.zeros((y1 - y0, x1 - x0, 3), np.float32)
    arr[:] = (36, 48, 44)
    nz = np.random.default_rng(seed).normal(0, 1, (y1 - y0, x1 - x0))
    arr += nz[..., None] * 3
    slate = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    # old eraser smears
    sm = Image.new("L", slate.size, 0)
    sd = ImageDraw.Draw(sm)
    for _ in range(9):
        cx, cy = rnd.randint(0, x1 - x0), rnd.randint(0, y1 - y0)
        w, h = rnd.randint(260, 620), rnd.randint(50, 120)
        sd.ellipse([cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2], fill=rnd.randint(14, 30))
    sm = sm.filter(ImageFilter.GaussianBlur(30))
    slate = Image.composite(Image.new("RGB", slate.size, (150, 160, 152)), slate, sm)
    img.paste(slate, (x0, y0))
    # chalk tray
    d.rectangle([x0 - fr - 6, y1 + fr - 4, x1 + fr + 6, y1 + fr + 22], fill=(92, 60, 32))
    d.rounded_rectangle([x1 - 200, y1 + fr - 14, x1 - 130, y1 + fr - 2], 5, fill=(238, 238, 230))
    d.rounded_rectangle([x1 - 110, y1 + fr - 22, x1 - 10, y1 + fr - 2], 6, fill=(60, 60, 64))
    return img


def chalk_text(s, fnt, color, seed, alpha=1.0):
    """Text rendered with a grainy chalk texture. Returns an RGBA image tight to the text."""
    l, t, r, b = fnt.getbbox(s)
    w, h = r - l + 8, b - t + 8
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).text((4 - l, 4 - t), s, font=fnt, fill=255)
    g = np.random.default_rng(seed).uniform(0.45, 1.0, (h, w))
    g[np.random.default_rng(seed + 1).random((h, w)) < 0.08] = 0.15
    a = (np.asarray(m, np.float32) * g * alpha).astype(np.uint8)
    im = Image.new("RGBA", (w, h), color + (0,))
    im.putalpha(Image.fromarray(a))
    return im, -l + 4, -t + 4


def chalk_line_img(size, pts, width, seed, color=CHALK):
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    ImageDraw.Draw(im).line(pts, fill=color + (255,), width=width, joint="curve")
    a = np.asarray(im.getchannel("A"), np.float32) * np.random.default_rng(seed).uniform(0.4, 1.0, (size[1], size[0]))
    im.putalpha(Image.fromarray(a.astype(np.uint8)))
    return im


def draw_chalk_cup(seed):
    S = 200
    pts_cup = [(50, 80), (62, 170), (138, 170), (150, 80), (50, 80)]
    im = chalk_line_img((S, S), pts_cup, 7, seed)
    hd = chalk_line_img((S, S), [(150, 100), (176, 108), (174, 138), (144, 148)], 6, seed + 1)
    im.alpha_composite(hd)
    for j, ox in enumerate([80, 112]):
        st = chalk_line_img((S, S), [(ox + 8 * math.sin(k * 1.1 + j), 70 - k * 9) for k in range(7)], 5, seed + 2 + j)
        im.alpha_composite(st)
    return im


def chalk_setup(spec):
    seed = spec.get("seed", 3)
    x0, y0, x1, y1 = CHALK_BOARD
    st = {"rows": []}
    st["title"] = chalk_text(spec["board_title"], font(ANTON, 118), CHALK, seed)
    st["subtitle"] = chalk_text(spec["board_sub"], font(MARKER, 44), CHALK_Y, seed + 3)
    items = spec["items"]
    top, bottom = y0 + 330, y1 - 180
    rh = (bottom - top) // len(items)
    for i, it in enumerate(items):
        nm = chalk_text(it["name"], font(MARKER, 52), CHALK, seed + 10 + i)
        pr = chalk_text(it["price"], font(MARKER, 54), CHALK_Y, seed + 30 + i)
        sb = chalk_text(it["sub"], font(MARKER, 34), CHALK_B, seed + 50 + i)
        st["rows"].append((top + i * rh, nm, pr, sb))
    st["rh"] = rh
    st["cup"] = draw_chalk_cup(seed)
    # taped paper sign
    f = font(MARKER, 46)
    sg = Image.new("RGBA", (300, 150), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sg)
    sd.rectangle([10, 14, 290, 140], fill=(248, 246, 236, 255))
    sd.text((150, 78), spec.get("paper_sign", "CASH ONLY"), font=f, fill=SHARPIE, anchor="mm")
    sd.rectangle([110, 0, 190, 30], fill=(226, 220, 180, 200))
    st["sign"] = sg.rotate(-6, expand=True, resample=Image.BICUBIC)
    return st


def _wipe(im, p):
    if p >= 1:
        return im
    w = max(1, int(im.width * p))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(im.crop((0, 0, w, im.height)), (0, 0))
    return out


def render_chalk(spec, t, bg, st):
    img = bg.copy().convert("RGBA")
    x0, y0, x1, y1 = CHALK_BOARD
    a = ease((t - COVER_SECS) / 0.5)
    ti, ox, oy = st["title"]
    img.alpha_composite(_wipe(ti, a), (W // 2 - ti.width // 2, y0 + 40))
    sb, _, _ = st["subtitle"]
    img.alpha_composite(_wipe(sb, ease((t - COVER_SECS - 0.3) / 0.6)), (W // 2 - sb.width // 2, y0 + 200))
    # dotted divider
    p = ease((t - COVER_SECS - 0.4) / 0.6)
    dv = chalk_line_img((x1 - x0, 20), [(60, 10), (60 + int((x1 - x0 - 120) * p), 10)], 4, 7)
    img.alpha_composite(dv, (x0, y0 + 290))
    img.alpha_composite(st["cup"], (x1 - 220, y0 + 30))
    t0, step = spec["first"], spec["step"]
    n = len(st["rows"])
    for i, (y, nm, pr, sbt) in enumerate(st["rows"]):
        tt = t0 + i * step
        if t < tt:
            continue
        p1 = ease((t - tt) / 0.7)
        img.alpha_composite(_wipe(nm[0], p1), (x0 + 60, y))
        p2 = ease((t - tt - 0.5) / 0.4)
        img.alpha_composite(_wipe(pr[0], p2), (x1 - 60 - pr[0].width, y))
        p3 = ease((t - tt - 0.6) / 0.7)
        img.alpha_composite(_wipe(sbt[0], p3), (x0 + 64, y + 76))
    end_t = t0 + n * step
    # payoff: chalk box around last item
    if t >= end_t - 0.4:
        y = st["rows"][-1][0]
        p = ease((t - end_t + 0.4) / 0.8)
        L, T, R, B = x0 + 34, y - 18, x1 - 34, y + 136
        per = [(L, T), (R, T + 4), (R - 4, B), (L + 4, B - 3), (L, T - 6)]
        segs = []
        tot = sum(math.dist(per[k], per[k + 1]) for k in range(4)) * p
        segs.append(per[0])
        for k in range(4):
            dd = math.dist(per[k], per[k + 1])
            if tot >= dd:
                segs.append(per[k + 1]); tot -= dd
            else:
                f = tot / dd
                segs.append((per[k][0] + (per[k + 1][0] - per[k][0]) * f, per[k][1] + (per[k + 1][1] - per[k][1]) * f))
                break
        if len(segs) > 1:
            img.alpha_composite(chalk_line_img((W, H), segs, 6, 11, CHALK_Y))
    # taped sign drops in late
    if t >= end_t + 0.3:
        p = ease((t - end_t - 0.3) / 0.35)
        sg = st["sign"]
        img.alpha_composite(sg, (x1 - sg.width - 40, y1 - sg.height + 10 - int(40 * (1 - p))))
    if t >= end_t + 0.9:
        a = ease((t - end_t - 0.9) / 0.6)
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(ov).rectangle([0, 1590, W, H], fill=(14, 10, 8, int(236 * a)))
        img.alpha_composite(ov)
        f = font(INTER_SB, 44)
        yy = 1625
        for ln in wrap(f, spec["end"], W - 2 * X):
            draw_text_alpha(img, (W // 2, yy), ln, f, WHITE, a, dy=int(16 * (1 - a)), anchor="ma")
            yy += 58
        a2 = ease((t - end_t - 2.1) / 0.6)
        draw_text_alpha(img, (W // 2, yy + 22), spec["follow"], font(INTER_B, 38), RED, a2, anchor="ma")
    return img


def chalk_cues(spec):
    t0, step = spec["first"], spec["step"]; its = spec["items"]
    end_t = t0 + len(its) * step
    cues = [(0.3, t0 - 0.05, spec["board_title"].title() + ". " + spec["board_sub"])]
    for i, it in enumerate(its):
        cues.append((t0 + i * step, t0 + (i + 1) * step, it.get("cap", f"{it['name']}. {it['price']}. {it['sub']}")))
    cues.append((end_t + 0.9, end_t + 1.2 + 3.0, spec["end"]))
    return cues, end_t + 3.0


def draw_phone_clamp(size=260, body=(26, 28, 34), clamp=(150, 156, 166), red=(214, 40, 48)):
    """Original illustration: a phone in a clamp mount on the rink glass, recording (red REC dot), tiny rink on screen."""
    S = size * 3
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # glass edge (pale blue pane + top rail)
    d.rectangle([S * 0.08, S * 0.70, S * 0.92, S * 0.96], fill=(200, 226, 236, 120))
    d.rectangle([S * 0.08, S * 0.68, S * 0.92, S * 0.72], fill=(210, 214, 220))
    # clamp
    # clamp: short neck + two jaws gripping the rail from both sides
    d.rectangle([S * 0.47, S * 0.56, S * 0.53, S * 0.66], fill=clamp)
    d.rectangle([S * 0.40, S * 0.64, S * 0.60, S * 0.67], fill=tuple(c - 40 for c in clamp))
    d.rectangle([S * 0.40, S * 0.64, S * 0.43, S * 0.78], fill=tuple(c - 40 for c in clamp))
    d.rectangle([S * 0.57, S * 0.64, S * 0.60, S * 0.78], fill=tuple(c - 40 for c in clamp))
    d.ellipse([S * 0.585, S * 0.72, S * 0.65, S * 0.76], fill=tuple(c - 60 for c in clamp))
    # phone (landscape, thin)
    px0, py0, px1, py1 = S * 0.10, S * 0.28, S * 0.90, S * 0.56
    d.rounded_rectangle([px0, py0, px1, py1], int(S * 0.05), fill=body)
    sx0, sy0, sx1, sy1 = px0 + S * 0.05, py0 + S * 0.025, px1 - S * 0.05, py1 - S * 0.025
    d.ellipse([px0 + S * 0.015, (py0 + py1) / 2 - S * 0.012, px0 + S * 0.039, (py0 + py1) / 2 + S * 0.012], fill=(70, 74, 86))
    d.rounded_rectangle([sx0, sy0, sx1, sy1], int(S * 0.02), fill=(236, 242, 248))
    cx = (sx0 + sx1) / 2
    d.line([(cx, sy0), (cx, sy1)], fill=(214, 60, 66), width=int(S * 0.008))
    for k in (-0.17, 0.17):
        d.line([(cx + S * k, sy0), (cx + S * k, sy1)], fill=(70, 110, 200), width=int(S * 0.008))
    d.ellipse([cx - S * 0.06, (sy0 + sy1) / 2 - S * 0.06, cx + S * 0.06, (sy0 + sy1) / 2 + S * 0.06], outline=(70, 110, 200), width=int(S * 0.006))
    # little players
    for (fx, fy, c) in [(0.30, 0.55, (196, 44, 52)), (0.42, 0.42, (28, 44, 78)), (0.62, 0.58, (196, 44, 52))]:
        xx, yy = sx0 + (sx1 - sx0) * fx, sy0 + (sy1 - sy0) * fy
        d.ellipse([xx - S * 0.018, yy - S * 0.018, xx + S * 0.018, yy + S * 0.018], fill=c)
    # REC
    d.ellipse([sx0 + S * 0.02, sy0 + S * 0.02, sx0 + S * 0.06, sy0 + S * 0.06], fill=red)
    d.rectangle([sx0 + S * 0.075, sy0 + S * 0.03, sx0 + S * 0.16, sy0 + S * 0.05], fill=red)
    return im.resize((size, size), Image.LANCZOS)


ICONS["phone"] = draw_phone_clamp


# ---------------------------------------------------------------- GIFT TAGS (added 2026-12-05)
# topical: team holiday-party gift exchange. Original wrapping paper (deep green, tiny drawn pucks +
# snowflake asterisks), a red satin ribbon + bow, kraft gift tags on twine that swing in and settle
# (damped pendulum about the punched hole), marker-written gift names, red stamp payoff on one tag.
KRAFT = (206, 168, 116)
TWINE = (232, 222, 200)
TAG_W, TAG_H, TAG_P = 840, 176, 70
TAG_X, TAG_Y0, TAG_GAP = 150, 486, 204
RIB_X = W - 150


def wrap_bg(seed):
    img = vgrad(W, H, (24, 78, 54), (12, 44, 32)).convert("RGBA")
    pat = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(pat)
    rnd = random.Random(seed)
    for gy in range(0, H + 120, 120):
        for gx in range(-60 if (gy // 120) % 2 else 0, W + 120, 120):
            x, y = gx + rnd.uniform(-10, 10), gy + rnd.uniform(-10, 10)
            if (gx // 120 + gy // 120) % 2:
                d.ellipse([x - 20, y - 8, x + 20, y + 8], fill=(8, 22, 16, 150))      # puck, top
                d.rectangle([x - 20, y, x + 20, y + 8], fill=(8, 22, 16, 150))
                d.ellipse([x - 20, y, x + 20, y + 16], fill=(8, 22, 16, 150))        # puck, side
            else:
                for k in range(3):
                    ang = math.pi * k / 3 + 0.3
                    dx, dy = 15 * math.cos(ang), 15 * math.sin(ang)
                    d.line([(x - dx, y - dy), (x + dx, y + dy)], fill=(236, 244, 238, 70), width=3)
    img.alpha_composite(pat)
    img = noise_overlay(img.convert("RGB"), 5, seed).convert("RGBA")
    # satin ribbon, vertical, with a soft sheen
    rib = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rib)
    rd.rectangle([RIB_X - 42, 0, RIB_X + 42, H], fill=(176, 26, 38, 255))
    rd.rectangle([RIB_X - 14, 0, RIB_X + 4, H], fill=(222, 70, 80, 200))
    rd.line([(RIB_X - 42, 0), (RIB_X - 42, H)], fill=(120, 14, 24, 255), width=3)
    rd.line([(RIB_X + 42, 0), (RIB_X + 42, H)], fill=(120, 14, 24, 255), width=3)
    img.alpha_composite(rib)
    return img.convert("RGB")


def draw_bow(size=300):
    S = size * 2
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S / 2
    red, dark, hi = (192, 32, 44, 255), (120, 14, 24, 255), (232, 90, 98, 220)
    # tails
    d.polygon([(c - 20, c), (c - 120, S * 0.95), (c - 70, S * 0.9), (c - 40, S * 0.98), (c + 10, c)], fill=dark)
    d.polygon([(c + 20, c), (c + 130, S * 0.92), (c + 80, S * 0.9), (c + 60, S * 0.99), (c - 10, c)], fill=red)
    # loops
    for sgn in (-1, 1):
        loop = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        ld = ImageDraw.Draw(loop)
        ld.ellipse([c - 130, c - 70, c + 130, c + 70], fill=red, outline=dark, width=8)
        ld.ellipse([c - 70, c - 30, c + 70, c + 30], fill=dark)
        ld.arc([c - 110, c - 56, c + 110, c + 56], 200, 300, fill=hi, width=10)
        loop = loop.rotate(sgn * 28, center=(c, c), resample=Image.BICUBIC)
        im.alpha_composite(loop, (int(sgn * 120), -40))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([c - 46, c - 76, c + 46, c + 30], 24, fill=red, outline=dark, width=6)
    d.line([(c - 20, c - 60), (c - 20, c + 14)], fill=hi, width=8)
    return im.resize((size, size), Image.LANCZOS)


def gift_tag(it, i, seed, stamp_text=None):
    """Kraft tag with clipped left corners, punched reinforced hole, marker gift name, Inter sub."""
    s = 2
    w, h, p = TAG_W * s, TAG_H * s, TAG_P * s
    im = Image.new("RGBA", (w + 2 * p, h + 2 * p), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    poly = [(p + 70 * s, p), (p + w, p), (p + w, p + h), (p + 70 * s, p + h), (p, p + h - 64 * s), (p, p + 64 * s)]
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon([(x + 10 * s, y + 14 * s) for x, y in poly], fill=(0, 0, 0, 110))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10 * s)))
    d = ImageDraw.Draw(im)
    d.polygon(poly, fill=KRAFT + (255,))
    # paper fibres
    rnd = random.Random(seed * 31 + i)
    for _ in range(260):
        x = rnd.uniform(p + 10, p + w - 10); y = rnd.uniform(p + 10, p + h - 10)
        L = rnd.uniform(6, 26) * s
        col = (170, 132, 84, 90) if rnd.random() < 0.6 else (232, 204, 160, 90)
        d.line([(x, y), (x + L, y + rnd.uniform(-3, 3))], fill=col, width=2)
    # inner border (printed)
    d.line([(p + 84 * s, p + 14 * s), (p + w - 14 * s, p + 14 * s), (p + w - 14 * s, p + h - 14 * s), (p + 84 * s, p + h - 14 * s)],
           fill=(150, 108, 60, 200), width=2 * s)
    # hole + reinforcement ring
    hx, hy = p + 40 * s, p + h // 2
    d.ellipse([hx - 24 * s, hy - 24 * s, hx + 24 * s, hy + 24 * s], fill=(236, 226, 206, 255))
    d.ellipse([hx - 12 * s, hy - 12 * s, hx + 12 * s, hy + 12 * s], fill=(0, 0, 0, 0))
    # text
    tx = p + 104 * s
    d.text((tx, p + 26 * s), it.get("tag", f"TO: THE TEAM   ·   GIFT #{i + 1}"), font=font(MONO_M, 24 * s), fill=(110, 76, 40, 255))
    nf = font(MARKER, 50 * s)
    name = it["label"]
    while nf.getlength(name) > (TAG_W - 150) * s and nf.size > 34 * s:
        nf = font(MARKER, nf.size - 2 * s)
    d.text((tx, p + 58 * s), name, font=nf, fill=(28, 26, 30, 255))
    d.text((tx, p + 128 * s), it["sub"], font=font(INTER_M, 32 * s), fill=(84, 58, 32, 255))
    im = im.resize((im.width // s, im.height // s), Image.LANCZOS)
    if stamp_text:
        st = stamp_img(stamp_text)
        st = st.resize((int(st.width * 0.62), int(st.height * 0.62)), Image.LANCZOS)
    else:
        st = None
    return im, st


def gift_setup(spec):
    seed = spec.get("seed", 1)
    si = spec.get("stamp_tag", len(spec["items"]) - 1)
    tags = [gift_tag(it, i, seed, spec.get("stamp") if i == si else None) for i, it in enumerate(spec["items"])]
    return {"tags": tags, "bow": draw_bow(260), "si": si}


def tag_angle(s):
    if s < 0:
        return 0
    return -7 * math.exp(-3.2 * s) * math.cos(8.5 * s)   # negative = right end droops down, never up into the header


def render_gifts(spec, t, bg, st):
    img = bg.copy().convert("RGBA")
    # header panel
    a = ease((t - COVER_SECS) / 0.5)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle([54, 120, W - 54, 420], 30, fill=(8, 20, 14, int(226 * a)))
    img.alpha_composite(ov)
    draw_text_alpha(img, (X, 154), spec["kicker"], font(INTER_B, 36), (255, 150, 140), a)
    hs = fit_size(ANTON, spec["head"], W - 2 * X - 40, 104, 70)
    y = 206
    for ln in spec["head"]:
        draw_text_alpha(img, (X, y), ln, font(ANTON, hs), WHITE, a, dy=int(16 * (1 - a)))
        y += int(hs * 1.04)
    b = st["bow"]
    img.alpha_composite(b, (RIB_X - b.width // 2, 330))
    t0, step = spec["first"], spec["step"]
    items = spec["items"]
    n = len(items)
    end_t = t0 + n * step
    d = ImageDraw.Draw(img)
    for i, (tag, stamp) in enumerate(st["tags"]):
        tt = t0 + i * step
        if t < tt:
            continue
        s = t - tt
        k = ease(s / 0.45)
        ty = TAG_Y0 + i * TAG_GAP
        x = int(TAG_X - (1 - k) * 1000)
        hx, hy = x + 40, ty + TAG_H // 2
        # twine from the ribbon edge-left of the screen to the hole
        sag = 18
        pts = [(0, hy - 46 + i * 3), (hx * 0.5, hy - 46 + sag), (hx, hy)]
        d.line(pts, fill=TWINE, width=4, joint="curve")
        ang = tag_angle(s - 0.3) if s > 0.3 else -7 * (1 - k)
        im = tag
        if abs(ang) > 0.05:
            im = tag.rotate(ang, center=(TAG_P + 40, TAG_P + TAG_H // 2), resample=Image.BICUBIC)
        img.alpha_composite(im, (x - TAG_P, ty - TAG_P))
        d = ImageDraw.Draw(img)
        # twine knot over the hole
        d.ellipse([hx - 7, hy - 7, hx + 7, hy + 7], fill=TWINE)
        if stamp is not None and t >= end_t:
            q = ease((t - end_t) / 0.3)
            sc = 1.5 - 0.5 * q
            s_ = stamp.resize((int(stamp.width * sc), int(stamp.height * sc)), Image.BILINEAR)
            s_.putalpha(s_.getchannel("A").point(lambda v: int(v * q)))
            cx, cy = TAG_X + TAG_W - 130, ty + 66
            img.alpha_composite(s_, (int(cx - s_.width / 2), int(cy - s_.height / 2)))
            d = ImageDraw.Draw(img)
    if t >= end_t + 0.5:
        a2 = ease((t - end_t - 0.5) / 0.6)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle([54, 1520, W - 54, 1800], 28, fill=(8, 18, 12, int(236 * a2)))
        img.alpha_composite(ov)
        f = font(INTER_B, 46)
        yy = 1556
        for ln in wrap(f, spec["end"], W - 2 * X - 20)[:3]:
            draw_text_alpha(img, (X, yy), ln, f, WHITE, a2, dy=int(14 * (1 - a2)))
            yy += 60
        a3 = ease((t - end_t - 1.7) / 0.6)
        draw_text_alpha(img, (W // 2, 1736), spec["follow"], font(INTER_B, 38), (255, 120, 110), a3, anchor="ma")
    return img


def gift_cues(spec):
    t0, step = spec["first"], spec["step"]; items = spec["items"]
    end_t = t0 + n_items(items) * step
    cues = [(0.3, t0 - 0.05, spec["kicker"].title() + ". " + " ".join(spec["head"]).capitalize())]
    for i, it in enumerate(items):
        cues.append((t0 + i * step, t0 + (i + 1) * step, it["cap"]))
    cues.append((end_t + 0.5, spec["duration"] - 0.1, spec["end"]))
    return cues, end_t


# ---------------------------------------------------------------- COWBELL icon (added 2026-12-06, Rink Field Guide)
def draw_cowbell(size=260, metal=(214, 178, 92), dark=(120, 92, 40), strap=(196, 44, 52)):
    s = size / 260
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    P = lambda x, y: (int(x * s), int(y * s))
    # strap loop
    d.rounded_rectangle([*P(104, 14), *P(156, 70)], int(18 * s), outline=strap, width=int(12 * s))
    d.rectangle([*P(96, 58), *P(164, 82)], fill=(70, 76, 88))
    # bell body: trapezoid, flared mouth
    body = [P(92, 78), P(168, 78), P(206, 214), P(54, 214)]
    d.polygon(body, fill=metal)
    # shading: darker right flank, highlight stripe left
    d.polygon([P(140, 78), P(168, 78), P(206, 214), P(160, 214)], fill=tuple(int(c * 0.82) for c in metal))
    d.polygon([P(102, 86), P(114, 86), P(86, 206), P(72, 206)], fill=(246, 226, 170))
    # mouth rim (ellipse) + dark inside
    d.ellipse([*P(50, 198), *P(210, 238)], fill=dark)
    d.ellipse([*P(60, 204), *P(200, 230)], fill=(52, 38, 18))
    # clapper
    d.line([P(130, 214), P(136, 236)], fill=(70, 76, 88), width=int(6 * s))
    d.ellipse([*P(124, 228), *P(146, 250)], fill=(90, 96, 108))
    # motion "clang" lines
    for k, (x0, y0, x1, y1) in enumerate([(26, 120, 6, 108), (22, 150, 0, 150), (26, 180, 6, 192)]):
        d.line([P(x0, y0), P(x1, y1)], fill=strap, width=int(7 * s))
        d.line([P(260 - x0, y0), P(260 - x1, y1)], fill=strap, width=int(7 * s))
    return im


ICONS["cowbell"] = draw_cowbell


# ---------------------------------------------------------------- WHITEBOARD (added 2026-12-06, Debate Night variant)
# The locker-room dry-erase board: brushed aluminum frame on a dark painted wall, glossy board with ghosted
# old marker and a faint printed rink diagram, question written on in black marker, red vs blue columns,
# tally marks that tick for each side as its point lands, points written on line by line (marker wipe),
# a yellow sticky note slaps on for the payoff, marker tray with markers + eraser under the board.
WB = (46, 150, W - 46, 1620)
WB_RED, WB_BLUE, WB_BLACK = (204, 38, 46), (30, 74, 168), (28, 28, 32)


def wb_bg(seed):
    rng = random.Random(seed)
    img = noise_overlay(vgrad(W, H, (52, 58, 70), (22, 24, 30)), 5, seed).convert("RGBA")
    x0, y0, x1, y1 = WB
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([x0 + 10, y0 + 20, x1 + 10, y1 + 26], fill=(0, 0, 0, 150))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(img)
    # aluminum frame (vertical brushed gradient)
    fr = vgrad(x1 - x0, y1 - y0, (214, 218, 224), (150, 156, 166)).convert("RGBA")
    img.alpha_composite(fr, (x0, y0))
    bx0, by0, bx1, by1 = x0 + 18, y0 + 18, x1 - 18, y1 - 18
    board = vgrad(bx1 - bx0, by1 - by0, (250, 251, 249), (238, 240, 238)).convert("RGBA")
    # ghosted old marker smudges
    gh = Image.new("RGBA", board.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(gh)
    for _ in range(14):
        cx, cy = rng.randint(40, board.width - 40), rng.randint(40, board.height - 40)
        pts = [(cx + rng.randint(-160, 160), cy + rng.randint(-40, 40)) for _ in range(4)]
        gd.line(pts, fill=(150, 156, 170, rng.randint(14, 30)), width=rng.randint(6, 16), joint="curve")
    gh = gh.filter(ImageFilter.GaussianBlur(5))
    board.alpha_composite(gh)
    # faint printed rink diagram (lower half), like the pre-printed coaching boards
    rk = Image.new("RGBA", board.size, (0, 0, 0, 0))
    rd = ImageDraw.Draw(rk)
    rc = (120, 170, 220, 46)
    rx0, ry0, rx1, ry1 = 70, 560, board.width - 70, board.height - 60
    rd.rounded_rectangle([rx0, ry0, rx1, ry1], 150, outline=rc, width=4)
    mid = (ry0 + ry1) // 2
    rd.line([(rx0, mid), (rx1, mid)], fill=(220, 90, 90, 40), width=5)
    for yy in (ry0 + (ry1 - ry0) // 3, ry0 + 2 * (ry1 - ry0) // 3):
        rd.line([(rx0, yy), (rx1, yy)], fill=rc, width=5)
    rd.ellipse([board.width // 2 - 90, mid - 90, board.width // 2 + 90, mid + 90], outline=rc, width=4)
    for fx in (rx0 + 170, rx1 - 170):
        for fy in (ry0 + 150, ry1 - 150):
            rd.ellipse([fx - 80, fy - 80, fx + 80, fy + 80], outline=(220, 90, 90, 34), width=3)
    board.alpha_composite(rk)
    # gloss sheen
    gl = Image.new("RGBA", board.size, (0, 0, 0, 0))
    ImageDraw.Draw(gl).polygon([(board.width * 0.55, 0), (board.width * 0.72, 0), (board.width * 0.38, board.height), (board.width * 0.2, board.height)], fill=(255, 255, 255, 34))
    board.alpha_composite(gl.filter(ImageFilter.GaussianBlur(30)))
    img.alpha_composite(board, (bx0, by0))
    # marker tray + markers + eraser
    ty = y1 + 4
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0 + 40, ty, x1 - 40, ty + 34], 8, fill=(168, 174, 184))
    d.rectangle([x0 + 40, ty, x1 - 40, ty + 8], fill=(208, 212, 220))
    mx = x0 + 120
    for col in (WB_BLACK, WB_RED, WB_BLUE):
        d.rounded_rectangle([mx, ty - 30, mx + 160, ty - 2], 12, fill=(240, 240, 242), outline=(150, 154, 162), width=2)
        d.rounded_rectangle([mx + 160, ty - 27, mx + 200, ty - 5], 8, fill=col)
        d.rectangle([mx + 40, ty - 30, mx + 72, ty - 2], fill=col)
        mx += 220
    ex = x1 - 300
    d.rounded_rectangle([ex, ty - 44, ex + 190, ty + 2], 10, fill=(40, 44, 54))
    d.rectangle([ex, ty - 12, ex + 190, ty + 2], fill=(214, 206, 190))
    return img.convert("RGB")


def marker_line(s, color, size, seed):
    f = font(MARKER, size)
    w = int(f.getlength(s)) + 24
    im = Image.new("RGBA", (w, int(size * 1.6)), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((8, 2), s, font=f, fill=color + (255,))
    # dry-erase streak: slight horizontal alpha variation
    rng = np.random.default_rng(seed)
    a = np.asarray(im.getchannel("A"), np.float32)
    streak = 0.82 + 0.18 * rng.random((im.height, 1))
    im.putalpha(Image.fromarray(np.clip(a * streak, 0, 255).astype(np.uint8)))
    return im.rotate(random.Random(seed).uniform(-0.8, 0.6), expand=True, resample=Image.BICUBIC)


def wb_setup(spec):
    seed = spec.get("seed", 3)
    bx0, by0, bx1, by1 = WB[0] + 18, WB[1] + 18, WB[2] - 18, WB[3] - 18
    st = {}
    q = spec["question"]
    qsize = 78
    while qsize > 50 and max(font(MARKER, qsize).getlength(s) for s in q) > bx1 - bx0 - 90:
        qsize -= 4
    st["q"] = [marker_line(s, WB_BLACK, qsize, seed + i) for i, s in enumerate(q)]
    st["qy"] = by0 + 70
    st["qlh"] = int(qsize * 1.25)
    colw = (bx1 - bx0) // 2 - 70
    ssize = 56
    while ssize > 34 and max(font(MARKER, ssize).getlength(s) for s in spec["sides"]) > colw - 10:
        ssize -= 2
    st["sides"] = [marker_line(s, c, ssize, seed + 10 + i) for i, (s, c) in enumerate(zip(spec["sides"], (WB_RED, WB_BLUE)))]
    st["colx"] = [bx0 + 40, (bx0 + bx1) // 2 + 30]
    st["colw"] = colw
    hdr = st["qy"] + len(q) * st["qlh"] + 40
    st["sidey"] = hdr
    st["tallyy"] = hdr + 100
    st["ptsy"] = hdr + 190
    f = font(MARKER, 38)
    pts = []
    ys = [st["ptsy"], st["ptsy"]]
    for i, (side, txt) in enumerate(spec["points"]):
        lines = wrap(f, txt, colw)
        ims = [marker_line(ln, (WB_RED, WB_BLUE)[side], 38, seed + 40 + i * 7 + k) for k, ln in enumerate(lines)]
        pts.append((side, ims, ys[side]))
        ys[side] += len(lines) * 52 + 34
    st["pts"] = pts
    st["ymax"] = max(ys)
    st["divider_bottom"] = max(ys) + 10
    # sticky note for the payoff
    nf = font(INTER_SB, 44)
    lines = wrap(nf, spec["end"], 720)
    nh = 90 + len(lines) * 58 + 40
    note = Image.new("RGBA", (820, nh), (0, 0, 0, 0))
    nd = ImageDraw.Draw(note)
    nd.rectangle([10, 14, 818, nh - 2], fill=(0, 0, 0, 70))
    nd.rectangle([0, 0, 808, nh - 14], fill=(255, 226, 92, 255))
    nd.rectangle([0, 0, 808, 40], fill=(246, 210, 70, 255))
    yy = 70
    for ln in lines:
        nd.text((44, yy), ln, font=nf, fill=(40, 34, 20))
        yy += 58
    st["note"] = note.rotate(-2.5, expand=True, resample=Image.BICUBIC)
    return st


def render_wb(spec, t, bg, st):
    img = bg.copy().convert("RGBA")
    bx0, by0, bx1, by1 = WB[0] + 18, WB[1] + 18, WB[2] - 18, WB[3] - 18
    cx = (bx0 + bx1) // 2
    a = ease((t - COVER_SECS) / 0.3)
    draw_text_alpha(img, (cx, WB[1] - 74), spec["kicker"], font(INTER_B, 38), (255, 120, 110), a, anchor="ma")
    # question writes on line by line (by ~1.4 s)
    for i, im in enumerate(st["q"]):
        p = ease((t - COVER_SECS - i * 0.45) / 0.5)
        if p > 0:
            img.alpha_composite(_wipe(im, p), (cx - im.width // 2, st["qy"] + i * st["qlh"]))
    # underline stroke
    p = ease((t - COVER_SECS - 0.95) / 0.4)
    uy = st["qy"] + len(st["q"]) * st["qlh"] + 6
    if p > 0:
        ImageDraw.Draw(img).line([(bx0 + 120, uy), (bx0 + 120 + int((bx1 - bx0 - 240) * p), uy - 4)], fill=WB_BLACK, width=6)
    # side headers + divider
    p = ease((t - COVER_SECS - 0.9) / 0.5)
    for k, im in enumerate(st["sides"]):
        x = st["colx"][k] + st["colw"] // 2 - im.width // 2
        img.alpha_composite(_wipe(im, p), (x, st["sidey"]))
    d = ImageDraw.Draw(img)
    if p > 0:
        dy0 = st["sidey"] - 6
        dy1 = dy0 + int((st["divider_bottom"] - dy0) * p)
        d.line([(cx, dy0), (cx + 3, dy1)], fill=WB_BLACK, width=6)
    t0, step = spec["first"], spec["step"]
    pts = st["pts"]
    end_t = t0 + len(pts) * step
    # tally marks
    counts = [0, 0]
    for i, (side, _, _) in enumerate(pts):
        ti = t0 + i * step
        if t >= ti:
            counts[side] += 1
            n = counts[side]
            pp = ease((t - ti) / 0.25)
            tx = st["colx"][side] + st["colw"] // 2 - 70 + (n - 1) * 34
            ty = st["tallyy"]
            col = (WB_RED, WB_BLUE)[side]
            d.line([(tx, ty), (tx + 4, ty + int(60 * pp))], fill=col, width=7)
    # points write on
    for i, (side, ims, y) in enumerate(pts):
        ti = t0 + i * step
        if t < ti:
            continue
        for k, im in enumerate(ims):
            p = ease((t - ti - k * 0.35) / 0.45)
            if p > 0:
                img.alpha_composite(_wipe(im, p), (st["colx"][side], y + k * 52))
    if t >= end_t:
        a2 = ease((t - end_t) / 0.35)
        note = st["note"]
        sc = 1.12 - 0.12 * a2
        nw, nh = int(note.width * sc), int(note.height * sc)
        n2 = note.resize((nw, nh), Image.BICUBIC)
        if a2 < 1:
            n2.putalpha(n2.getchannel("A").point(lambda v: int(v * a2)))
        ny = min(by1 - nh - 30, max(st["ymax"] + 10, 1180))
        img.alpha_composite(n2, (cx - nw // 2, ny))
        a3 = ease((t - end_t - 1.2) / 0.6)
        draw_text_alpha(img, (cx, WB[3] + 96), spec["follow"], font(INTER_B, 40), (255, 120, 110), a3, anchor="ma")
    return img


# ---------------------------------------------------------------- SCORESHEET (Debate Night, added 2026-12-07)
# The official game report on the scorekeeper's clipboard: hardboard clipboard with a steel clip, printed
# form (header, HOME / VISITOR / PER. boxes filled in by hand), the debate question in red Sharpie, a printed
# two-column table (red side A / blue side B header cells), ballpoint points write into rows with a check in
# each row's box, a running COUNT row per side, and a red rubber stamp slamming onto the sheet as the payoff.
SS_CB = (56, 150, W - 56, 1560)
SS_P = (92, 214, W - 92, 1530)
SS_RED, SS_BLUE = (200, 40, 48), (36, 80, 170)


def ss_bg(seed):
    img = noise_overlay(vgrad(W, H, (34, 38, 48), (10, 12, 16)), 5, seed).convert("RGBA")
    # rink lights out of focus behind the table
    rng = random.Random(seed)
    bok = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bok)
    for _ in range(16):
        x, y, r = rng.uniform(0, W), rng.uniform(0, 260), rng.uniform(20, 60)
        bd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 236, 200, rng.randint(18, 46)))
    img.alpha_composite(bok.filter(ImageFilter.GaussianBlur(10)))
    x0, y0, x1, y1 = SS_CB
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0 + 14, y0 + 24, x1 + 14, y1 + 30], 34, fill=(0, 0, 0, 170))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)))
    # hardboard with fibre grain
    hb = noise_overlay(vgrad(x1 - x0, y1 - y0, (150, 108, 66), (120, 84, 50)), 9, seed + 1)
    hb = hb.filter(ImageFilter.GaussianBlur(0.6)).convert("RGBA")
    m = Image.new("L", hb.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, hb.width - 1, hb.height - 1], 34, fill=255)
    img.paste(hb, (x0, y0), m)
    # paper with soft shadow, faint blue rules and a red margin
    px0, py0, px1, py1 = SS_P
    psh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(psh).rectangle([px0 + 4, py0 + 8, px1 + 6, py1 + 10], fill=(0, 0, 0, 90))
    img.alpha_composite(psh.filter(ImageFilter.GaussianBlur(6)))
    paper = noise_overlay(vgrad(px1 - px0, py1 - py0, (250, 249, 243), (240, 238, 228)), 3, seed + 2).convert("RGBA")
    pd = ImageDraw.Draw(paper)
    for yy in range(330, paper.height - 20, 64):
        pd.line([(20, yy), (paper.width - 20, yy)], fill=(150, 186, 220, 110), width=2)
    img.alpha_composite(paper, (px0, py0))
    d = ImageDraw.Draw(img)
    # printed form header
    d.text((W // 2, py0 + 104), "OFFICIAL GAME REPORT", font=font(INTER_B, 30), fill=INK, anchor="ma")
    d.line([(px0 + 40, py0 + 148), (px1 - 40, py0 + 148)], fill=INK, width=3)
    # steel clip with rivets
    cx = W // 2
    clip = vgrad(360, 120, (226, 230, 236), (140, 146, 156)).convert("RGBA")
    cm = Image.new("L", clip.size, 0)
    ImageDraw.Draw(cm).rounded_rectangle([0, 0, 359, 119], 22, fill=255)
    csh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(csh).rounded_rectangle([cx - 176, y0 + 8, cx + 188, y0 + 140], 24, fill=(0, 0, 0, 120))
    img.alpha_composite(csh.filter(ImageFilter.GaussianBlur(8)))
    img.paste(clip, (cx - 180, y0 - 10), cm)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([cx - 110, y0 - 40, cx + 110, y0 + 6], 18, outline=(120, 126, 136), width=10)
    for rx in (cx - 130, cx + 130):
        d.ellipse([rx - 13, y0 + 36, rx + 13, y0 + 62], fill=(110, 114, 124), outline=(230, 232, 236), width=2)
    return img


def ss_setup(spec):
    seed = spec.get("seed", 3)
    px0, py0, px1, py1 = SS_P
    st = {}
    # score boxes row
    labels = spec.get("box_labels", ["HOME", "VISITOR", "PER."])
    vals = spec.get("score", ["9", "0", "3"])
    st["boxes"] = []
    bw, gap = 220, 30
    total = len(labels) * bw + (len(labels) - 1) * gap
    bx = W // 2 - total // 2
    for k, (lb, v) in enumerate(zip(labels, vals)):
        st["boxes"].append((bx + k * (bw + gap), py0 + 178, bw, lb, hand_img(v, PEN, 64, seed + k)))
    # question in red sharpie
    q = spec["question"]
    qs = 62
    while qs > 44 and max(font(MARKER, qs).getlength(x) for x in q) > px1 - px0 - 100:
        qs -= 2
    st["q"] = [marker_line(x, SHARPIE, qs, seed + 20 + i) for i, x in enumerate(q)]
    st["qy"] = py0 + 360
    st["qlh"] = int(qs * 1.32)
    ty = st["qy"] + len(q) * st["qlh"] + 26
    st["ty"] = ty
    colw = (px1 - px0 - 48) // 2
    st["colx"] = [px0 + 24, px0 + 24 + colw]
    st["colw"] = colw
    hf = 42
    pts, ys = [], [ty + 96, ty + 96]
    for i, (side, txt) in enumerate(spec["points"]):
        lines = balanced(font(MARKER, hf - 6), txt, colw - 76)
        ims = [hand_img(ln, PEN, hf - 6, seed + 40 + i * 5 + k) for k, ln in enumerate(lines)]
        pts.append((side, ims, ys[side]))
        ys[side] += len(lines) * 52 + 22
    st["pts"] = pts
    st["rows_bottom"] = max(ys) + 4
    st["count_y"] = max(st["rows_bottom"] + 6, SS_P[3] - 110)
    assert st["rows_bottom"] < SS_P[3] - 80, str(st["rows_bottom"]) + " scoresheet points overflow the page"
    st["stamp"] = stamp_img(spec.get("stamp", "YOUR CALL"))
    return st


def render_ss(spec, t, bg, st):
    img = bg.copy()
    px0, py0, px1, py1 = SS_P
    d = ImageDraw.Draw(img)
    a = ease((t - COVER_SECS) / 0.3)
    draw_text_alpha(img, (W // 2, 46), spec["kicker"], font(INTER_B, 40), (255, 120, 110), a, anchor="ma")
    # score boxes (printed) + handwritten numbers
    for k, (bx, by, bw, lb, im) in enumerate(st["boxes"]):
        d.rectangle([bx, by, bx + bw, by + 120], outline=INK, width=3)
        d.text((bx + 12, by + 8), lb, font=font(INTER_B, 22), fill=(90, 86, 80))
        p = ease((t - COVER_SECS - k * 0.12) / 0.35)
        if p > 0:
            img.alpha_composite(_wipe(im, p), (bx + bw // 2 - im.width // 2, by + 22))
    # question writes on (first line by ~1.0 s)
    for i, im in enumerate(st["q"]):
        p = ease((t - COVER_SECS - 0.15 - i * 0.45) / 0.5)
        if p > 0:
            img.alpha_composite(_wipe(im, p), (W // 2 - im.width // 2, st["qy"] + i * st["qlh"]))
    # printed table: header cells
    ty = st["ty"]
    p = ease((t - COVER_SECS - 0.9) / 0.4)
    d = ImageDraw.Draw(img)
    if p > 0:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        for k, col in enumerate((SS_RED, SS_BLUE)):
            x = st["colx"][k]
            od.rectangle([x, ty, x + st["colw"], ty + 74], fill=col + (int(240 * p),))
            od.text((x + st["colw"] // 2, ty + 37), spec["sides"][k], font=font(INTER_B, 34), fill=(255, 255, 255, int(255 * p)), anchor="mm")
        bot = ty + 74 + int((st["count_y"] + 70 - ty - 74) * p)
        od.line([(W // 2, ty + 74), (W // 2, bot)], fill=INK + (int(220 * p),), width=3)
        od.rectangle([st["colx"][0], ty, st["colx"][1] + st["colw"], bot], outline=INK + (int(220 * p),), width=3)
        img.alpha_composite(ov)
    t0, step = spec["first"], spec["step"]
    pts = st["pts"]
    end_t = t0 + len(pts) * step
    counts = [0, 0]
    d = ImageDraw.Draw(img)
    for i, (side, ims, y) in enumerate(pts):
        ti = t0 + i * step
        x = st["colx"][side]
        if p > 0:   # printed checkbox for each row
            d.rectangle([x + 18, y + 12, x + 52, y + 46], outline=(110, 104, 96), width=3)
        if t < ti:
            continue
        counts[side] += 1
        for k, im in enumerate(ims):
            q = ease((t - ti - k * 0.35) / 0.45)
            if q > 0:
                img.alpha_composite(_wipe(im, q), (x + 58, y + k * 52 - 6))
        c = ease((t - ti) / 0.3)
        col = (SS_RED, SS_BLUE)[side]
        if c > 0:
            mx, my = x + 24 + 10 * c, y + 30 + 10 * c
            d.line([(x + 22, y + 28), (mx, my)], fill=col, width=6)
            if c > 0.5:
                e = (c - 0.5) * 2
                d.line([(x + 34, y + 40), (x + 34 + 26 * e, y + 40 - 40 * e)], fill=col, width=6)
    # COUNT row: running tally per side
    if p > 0:
        cy = st["count_y"]
        d.line([(st["colx"][0], cy), (st["colx"][1] + st["colw"], cy)], fill=INK, width=3)
        for k in range(2):
            x = st["colx"][k]
            d.text((x + 20, cy + 22), "COUNT", font=font(INTER_B, 24), fill=(90, 86, 80))
            n = counts[k]
            if n:
                d.text((x + st["colw"] - 40, cy - 2), str(n), font=font(MARKER, 50), fill=(SS_RED, SS_BLUE)[k], anchor="ra")
    if t >= end_t:
        # stamp slams on
        sa = ease((t - end_t) / 0.22)
        stp = st["stamp"]
        sc = 1.5 - 0.5 * sa
        s2 = stp.resize((int(stp.width * sc), int(stp.height * sc)), Image.BICUBIC)
        if sa < 1:
            s2.putalpha(s2.getchannel("A").point(lambda v: int(v * sa)))
        img.alpha_composite(s2, (W // 2 - s2.width // 2 + 120, py0 + 150 - s2.height // 2 + 40))
        a2 = ease((t - end_t - 0.4) / 0.6)
        f = font(INTER_B, 46)
        el = wrap(f, spec["end"], W - 2 * X - 20)
        top = 1590
        bot = top + 34 + len(el) * 60 + 80
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle([40, top, W - 40, bot], 28, fill=(10, 10, 14, int(236 * a2)))
        img.alpha_composite(ov)
        y = top + 30
        for ln in el:
            draw_text_alpha(img, (W // 2, y), ln, f, WHITE, a2, dy=int(14 * (1 - a2)), anchor="ma")
            y += 60
        a3 = ease((t - end_t - 1.4) / 0.6)
        draw_text_alpha(img, (W // 2, y + 10), spec["follow"], font(INTER_B, 38), (255, 120, 110), a3, anchor="ma")
    return img




# ---------------------------------------------------------------- MITTEN icon (added 2026-12-08, Field Guide)
def draw_mitten(size=260, knit=(196, 44, 52), cuff=(240, 232, 214), stripe=(28, 44, 78)):
    """A knit winter mitten mid-knock, with impact lines (for the Glass Banger)."""
    s = size / 260
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    P = lambda x, y: (int(x * s), int(y * s))
    # cuff (ribbed)
    d.rounded_rectangle([*P(70, 176), *P(170, 236)], int(12 * s), fill=cuff)
    for k in range(7):
        x = 80 + k * 13
        d.line([P(x, 182), P(x, 230)], fill=(214, 204, 184), width=max(1, int(3 * s)))
    d.rectangle([*P(70, 196), *P(170, 208)], fill=stripe)
    # hand body + thumb
    d.rounded_rectangle([*P(66, 54), *P(176, 186)], int(52 * s), fill=knit)
    d.ellipse([*P(150, 96), *P(206, 156)], fill=knit)
    d.ellipse([*P(156, 104), *P(198, 146)], fill=tuple(int(c * 0.88) for c in knit))
    # knit texture: little v stitches
    dk = tuple(int(c * 0.78) for c in knit)
    for row in range(6):
        for col in range(4):
            x, y = 88 + col * 20 + (row % 2) * 10, 74 + row * 18
            d.line([P(x, y), P(x + 5, y + 7), P(x + 10, y)], fill=dk, width=max(1, int(3 * s)))
    # impact lines on the knuckle side (left)
    for (x0, y0, x1, y1) in [(46, 70, 18, 52), (40, 112, 8, 112), (46, 154, 18, 172)]:
        d.line([P(x0, y0), P(x1, y1)], fill=stripe, width=int(8 * s))
    return im


ICONS["mitten"] = draw_mitten


# ---------------------------------------------------------------- LOCKERS (added 2026-12-08, Debate Night variant)
# Two open wooden locker-room stalls side by side on a painted cinderblock wall over rubber floor.
# Each stall's nameplate shows a side. Points land as strips of white hockey tape slapped onto the
# stall's painted back panel, written in marker; every point also drops a puck onto that stall's
# bench (a physical tally). Question is a stance in big type on the wall by ~1 s. YOUR CALL stamp payoff.
LK_TOP, LK_PANEL, LK_BENCH, LK_BOT = 330, 432, 1404, 1540
LK_X = [(40, W // 2 - 14), (W // 2 + 14, W - 40)]
LK_COLS = [(196, 40, 48), (34, 78, 168)]


def _wood(w, h, seed, base=(150, 102, 58)):
    rng = random.Random(seed)
    img = noise_overlay(vgrad(w, h, base, tuple(int(c * 0.86) for c in base)), 6, seed)
    d = ImageDraw.Draw(img)
    for _ in range(max(4, w // 14)):
        x = rng.uniform(0, w)
        col = tuple(int(c * rng.uniform(0.7, 0.92)) for c in base)
        pts = [(x + 3 * math.sin(yy / rng.uniform(40, 90) + rng.uniform(0, 6)), yy) for yy in range(0, h + 20, 20)]
        d.line(pts, fill=col, width=rng.randint(1, 3))
    return img.filter(ImageFilter.GaussianBlur(0.5))


def lk_bg(seed, spec):
    rng = random.Random(seed)
    # painted cinderblock wall
    wall = noise_overlay(vgrad(W, H, (58, 62, 72), (34, 36, 42)), 5, seed).convert("RGBA")
    d = ImageDraw.Draw(wall)
    for r, y in enumerate(range(0, H, 96)):
        d.line([(0, y), (W, y)], fill=(24, 26, 30), width=3)
        off = 0 if r % 2 == 0 else 120
        for x in range(-off, W, 240):
            d.line([(x, y), (x, y + 96)], fill=(24, 26, 30), width=3)
    # team-colour stripe painted across the wall behind the stalls
    d.rectangle([0, 1150, W, 1188], fill=(160, 36, 44, 255))
    d.rectangle([0, 1196, W, 1206], fill=(236, 236, 236, 255))
    # rubber floor
    fl = noise_overlay(vgrad(W, H - LK_BOT, (30, 31, 34), (14, 14, 16)), 7, seed + 1)
    wall.paste(fl, (0, LK_BOT))
    d = ImageDraw.Draw(wall)
    for k in range(10):
        y = LK_BOT + 20 + k * 42
        d.line([(0, y), (W, y)], fill=(40, 41, 45), width=2)
    for k, (x0, x1) in enumerate(LK_X):
        # drop shadow of the stall
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle([x0 + 10, LK_TOP + 14, x1 + 12, LK_BOT + 12], fill=(0, 0, 0, 150))
        wall.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
        w = x1 - x0
        # side posts + header + bench (wood)
        post = _wood(26, LK_BOT - LK_TOP, seed + 10 + k)
        wall.paste(post, (x0, LK_TOP)); wall.paste(post.transpose(Image.FLIP_LEFT_RIGHT), (x1 - 26, LK_TOP))
        head = _wood(w, LK_PANEL - LK_TOP, seed + 20 + k, base=(140, 94, 52))
        wall.paste(head, (x0, LK_TOP))
        # painted back panel (team colour, darker), with vertical slats
        bp = noise_overlay(vgrad(w - 52, LK_BENCH - LK_PANEL, (40, 46, 60), (26, 30, 40)), 4, seed + 30 + k)
        bd = ImageDraw.Draw(bp)
        for sx in range(0, bp.width, 74):
            bd.line([(sx, 0), (sx, bp.height)], fill=(20, 22, 30), width=3)
        # soft top shadow under the header shelf
        sh2 = Image.new("RGBA", bp.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh2).rectangle([0, 0, bp.width, 60], fill=(0, 0, 0, 120))
        bp = bp.convert("RGBA"); bp.alpha_composite(sh2.filter(ImageFilter.GaussianBlur(18)))
        wall.alpha_composite(bp, (x0 + 26, LK_PANEL))
        # coat hooks
        dd = ImageDraw.Draw(wall)
        for hx in (x0 + 90, x1 - 90):
            dd.rounded_rectangle([hx - 8, LK_PANEL + 26, hx + 8, LK_PANEL + 56], 6, fill=(170, 176, 186))
            dd.arc([hx - 4, LK_PANEL + 40, hx + 30, LK_PANEL + 84], 0, 200, fill=(170, 176, 186), width=7)
        # bench seat (front edge) + shadow on floor
        bench = _wood(w, 44, seed + 40 + k, base=(166, 116, 66))
        wall.paste(bench, (x0, LK_BENCH))
        dd.rectangle([x0, LK_BENCH + 44, x1, LK_BENCH + 70], fill=(70, 48, 28))
        dd.rectangle([x0 + 26, LK_BENCH + 70, x1 - 26, LK_BOT], fill=(16, 16, 18))
        # nameplate on the header: printed label tape in the side colour
        col = LK_COLS[k]
        label = spec["sides"][k]
        f = font(ANTON, fit_size(ANTON, [label], w - 110, 64, 36))
        lw = int(f.getlength(label)) + 56
        cx = (x0 + x1) // 2
        dd.rounded_rectangle([cx - lw // 2, LK_TOP + 18, cx + lw // 2, LK_TOP + 88], 8, fill=col)
        dd.text((cx, LK_TOP + 53), label, font=f, fill=(255, 255, 255), anchor="mm")
    return wall


def tape_strip(lines, seed, maxw, fs=34):
    """White hockey tape with torn ends, marker text."""
    rng = random.Random(seed)
    f = font(MARKER, fs)
    tw = max(f.getlength(s) for s in lines)
    w = int(min(maxw, tw + 64)); h = int(len(lines) * fs * 1.28 + 34)
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    m = Image.new("L", im.size, 0)
    md = ImageDraw.Draw(m)
    pts = []
    y = 10
    while y <= h + 10:   # left torn edge
        pts.append((10 + rng.uniform(0, 9), y)); y += 9
    y = h + 10
    while y >= 10:       # right torn edge
        pts.append((w + 10 - rng.uniform(0, 9), y)); y -= 9
    md.polygon(pts, fill=255)
    tape = noise_overlay(vgrad(*im.size, (248, 248, 244), (226, 228, 226)), 4, seed).convert("RGBA")
    # cloth weave lines
    td = ImageDraw.Draw(tape)
    for yy in range(0, im.height, 6):
        td.line([(0, yy), (im.width, yy)], fill=(214, 216, 214, 255), width=1)
    im.paste(tape, (0, 0), m)
    d = ImageDraw.Draw(im)
    for i, s in enumerate(lines):
        d.text((im.width // 2, 24 + i * int(fs * 1.28)), s, font=f, fill=(26, 26, 30), anchor="ma")
    sh = Image.new("RGBA", (im.width + 24, im.height + 24), (0, 0, 0, 0))
    sh.paste((0, 0, 0, 130), (14, 16), m)
    sh = sh.filter(ImageFilter.GaussianBlur(5))
    sh.alpha_composite(im, (0, 0))
    return sh.rotate(rng.uniform(-3.2, 3.2), expand=True, resample=Image.BICUBIC)


def draw_puck_side(w=92, h=34):
    im = Image.new("RGBA", (w, h + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([4, h - 6, w - 4, h + 8], fill=(0, 0, 0, 120))
    d.rounded_rectangle([0, 6, w - 1, h], 6, fill=(18, 18, 20))
    d.ellipse([0, 0, w - 1, 14], fill=(46, 46, 52))
    d.line([(6, 18), (w - 6, 18)], fill=(36, 36, 40), width=2)
    return im


def lk_setup(spec):
    seed = spec.get("seed", 3)
    st = {"bg": lk_bg(seed, spec)}
    q = spec["question"]
    qs = fit_size(ANTON, q, W - 2 * 60, 88, 60)
    st["qf"] = font(ANTON, qs); st["qlh"] = int(qs * 1.06)
    tapes, ys = [], [LK_PANEL + 96, LK_PANEL + 96]
    for i, (side, txt) in enumerate(spec["points"]):
        x0, x1 = LK_X[side]
        maxw = x1 - x0 - 70
        lines = wrap(font(MARKER, 34), txt, maxw - 64)
        if len(lines) == 2:
            lines = balanced(font(MARKER, 34), txt, maxw - 64)
        im = tape_strip(lines, seed + 50 + i, maxw)
        cx = (x0 + x1) // 2 + random.Random(seed + i).randint(-14, 14)
        tapes.append((side, im, cx - im.width // 2, ys[side]))
        ys[side] += im.height + 14
    assert max(ys) < LK_BENCH - 30, f"tape overflow {ys}"
    st["tapes"] = tapes
    st["puck"] = draw_puck_side()
    st["stamp"] = stamp_img(spec.get("stamp", "YOUR CALL"))
    return st


def render_lockers(spec, t, st):
    img = st["bg"].copy()
    a = ease((t - COVER_SECS) / 0.3)
    draw_text_alpha(img, (W // 2, 44), spec["kicker"], font(INTER_B, 40), (255, 120, 110), a, anchor="ma")
    for i, ln in enumerate(spec["question"]):
        qa = ease((t - COVER_SECS - 0.1 - i * 0.35) / 0.35)
        draw_text_alpha(img, (W // 2, 102 + i * st["qlh"]), ln, st["qf"], WHITE if i == 0 else (255, 214, 120), qa,
                        dy=int(18 * (1 - qa)), anchor="ma")
    t0, step = spec["first"], spec["step"]
    end_t = t0 + len(st["tapes"]) * step
    counts = [0, 0]
    for i, (side, im, x, y) in enumerate(st["tapes"]):
        ti = t0 + i * step
        if t < ti:
            continue
        # slap: starts 12% larger and lifted, settles with a tiny overshoot
        p = min(1.0, (t - ti) / 0.22)
        sc = 1.12 - 0.12 * ease(p) + (0.015 * math.sin(min(1, (t - ti - 0.22) / 0.25) * math.pi) if t - ti > 0.22 else 0)
        im2 = im if abs(sc - 1) < 0.003 else im.resize((int(im.width * sc), int(im.height * sc)), Image.BICUBIC)
        if p < 1:
            im2 = im2.copy(); im2.putalpha(im2.getchannel("A").point(lambda v: int(v * min(1, p * 1.6))))
        img.alpha_composite(im2, (x - (im2.width - im.width) // 2, y - (im2.height - im.height) // 2))
        # puck drops on the bench of that stall
        k = counts[side]; counts[side] += 1
        x0, x1 = LK_X[side]
        px = x0 + 50 + k * 104
        dp = (t - ti - 0.15) / 0.35
        if dp > 0:
            fall = 1 - ease(min(1, dp))
            bounce = int(10 * abs(math.sin(min(1, max(0, dp - 1) / 0.4) * math.pi))) if dp > 1 else 0
            py = LK_BENCH - st["puck"].height + 10 - int(260 * fall) - bounce
            img.alpha_composite(st["puck"], (px, py))
    # running tally chalked in the dark gap under each bench
    d = ImageDraw.Draw(img)
    for k in range(2):
        if counts[k]:
            x0, x1 = LK_X[k]
            d.text(((x0 + x1) // 2, LK_BENCH + 104), f"PUCKS: {counts[k]}", font=font(MARKER, 40), fill=(236, 236, 228), anchor="mm")
    if t >= end_t:
        sa = ease((t - end_t) / 0.22)
        stp = st["stamp"]
        sc = 1.5 - 0.5 * sa
        s2 = stp.resize((int(stp.width * sc), int(stp.height * sc)), Image.BICUBIC)
        if sa < 1:
            s2.putalpha(s2.getchannel("A").point(lambda v: int(v * sa)))
        img.alpha_composite(s2, (W // 2 - s2.width // 2, 1262 - s2.height // 2))
        a2 = ease((t - end_t - 0.4) / 0.6)
        f = font(INTER_B, 46)
        el = wrap(f, spec["end"], W - 2 * X - 20)
        top = 1576
        bot = top + 34 + len(el) * 60 + 80
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle([40, top, W - 40, bot], 28, fill=(10, 10, 14, int(236 * a2)))
        img.alpha_composite(ov)
        y = top + 30
        for ln in el:
            draw_text_alpha(img, (W // 2, y), ln, f, WHITE, a2, dy=int(14 * (1 - a2)), anchor="ma")
            y += 60
        a3 = ease((t - end_t - 1.4) / 0.6)
        draw_text_alpha(img, (W // 2, y + 10), spec["follow"], font(INTER_B, 38), (255, 120, 110), a3, anchor="ma")
    return img



# ---------------------------------------------------------------- HOTEL DOORS (Debate Night variant) — added 2026-12-09
# Tournament-hotel hallway: striped wallpaper, warm sconce glow, patterned carpet, two numbered room doors
# (one per side) with brass plates, peephole, key-card reader + lever. Points are hotel-notepad sheets
# written in pen and stuck to that side's door; the door's card-reader LED blinks green per point and an
# engraved kick-plate keeps the VOTES count. A pen-written DO NOT DISTURB hanger swings on one lever.
HD_TOP, HD_BOT = 430, 1470
HD_X = [(70, 500), (580, 1010)]
HD_COLS = [(196, 40, 48), (34, 78, 168)]
HD_NOTE_W = 318
BRASS = (196, 160, 84)


def hd_carpet(w, h, seed):
    img = vgrad(w, h, (92, 26, 34), (40, 10, 16)).convert("RGBA")
    d = ImageDraw.Draw(img)
    gold = (176, 138, 64, 255)
    navy = (28, 30, 60, 255)
    for r, y in enumerate(range(10, h + 60, 64)):
        off = 0 if r % 2 == 0 else 60
        for x in range(-off, w + 120, 120):
            d.polygon([(x, y - 22), (x + 22, y), (x, y + 22), (x - 22, y)], outline=gold, fill=navy)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=gold)
    shade = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for k in range(h):
        sd.line([(0, k), (w, k)], fill=(0, 0, 0, int(40 + 150 * k / h)))
    img.alpha_composite(shade)
    return noise_overlay(img.convert("RGB"), 6, seed)


def hd_bg(seed, spec):
    rng = random.Random(seed)
    # wallpaper: warm beige with thin vertical stripes, darker toward the ceiling
    wall = noise_overlay(vgrad(W, H, (110, 96, 78), (170, 150, 120)), 4, seed).convert("RGBA")
    d = ImageDraw.Draw(wall)
    for x in range(0, W, 54):
        d.line([(x, 0), (x, HD_BOT)], fill=(150, 132, 104, 255), width=3)
        d.line([(x + 27, 0), (x + 27, HD_BOT)], fill=(126, 110, 88, 255), width=1)
    # crown shadow at the ceiling so the stance question stays readable
    top = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(top)
    for k in range(380):
        td.line([(0, k), (W, k)], fill=(14, 10, 8, int(235 * (1 - k / 380) ** 1.3)))
    wall.alpha_composite(top)
    # sconce glow between the doors
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(gl).ellipse([W // 2 - 260, 460, W // 2 + 260, 1100], fill=(255, 214, 150, 120))
    wall.alpha_composite(gl.filter(ImageFilter.GaussianBlur(70)))
    # chair rail
    d = ImageDraw.Draw(wall)
    d.rectangle([0, 1130, W, 1146], fill=(214, 200, 176, 255))
    d.rectangle([0, 1146, W, 1152], fill=(120, 104, 82, 255))
    # baseboard + carpet
    wall.paste(hd_carpet(W, H - HD_BOT, seed + 3), (0, HD_BOT))
    d = ImageDraw.Draw(wall)
    d.rectangle([0, HD_BOT - 34, W, HD_BOT], fill=(226, 214, 192, 255))
    d.line([(0, HD_BOT - 34), (W, HD_BOT - 34)], fill=(150, 136, 112, 255), width=3)
    for k, (x0, x1) in enumerate(HD_X):
        # shadow, casing, door slab
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle([x0 - 8, HD_TOP - 8, x1 + 22, HD_BOT + 6], fill=(0, 0, 0, 140))
        wall.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
        d = ImageDraw.Draw(wall)
        d.rectangle([x0 - 24, HD_TOP - 24, x1 + 24, HD_BOT], fill=(232, 222, 200, 255))
        d.rectangle([x0 - 24, HD_TOP - 24, x1 + 24, HD_TOP - 18], fill=(250, 244, 230, 255))
        slab = _wood(x1 - x0, HD_BOT - HD_TOP, seed + 11 + k, base=(104, 66, 40))
        wall.paste(slab, (x0, HD_TOP))
        d = ImageDraw.Draw(wall)
        # two recessed panels (bevel lines)
        for (py0, py1) in ((HD_TOP + 150, HD_TOP + 560), (HD_TOP + 620, HD_BOT - 120)):
            d.rectangle([x0 + 34, py0, x1 - 34, py1], outline=(70, 42, 24, 255), width=4)
            d.line([(x0 + 38, py1 - 2), (x1 - 38, py1 - 2)], fill=(140, 96, 60, 255), width=2)
            d.line([(x1 - 38, py0 + 2), (x1 - 38, py1 - 2)], fill=(140, 96, 60, 255), width=2)
        cx = (x0 + x1) // 2
        # brass room-number plate
        d.rounded_rectangle([cx - 84, HD_TOP + 26, cx + 84, HD_TOP + 92], 12, fill=BRASS + (255,), outline=(120, 92, 40, 255), width=3)
        d.text((cx, HD_TOP + 59), spec["rooms"][k], font=font(INTER_B, 44), fill=(52, 36, 14), anchor="mm")
        # peephole
        d.ellipse([cx - 11, HD_TOP + 112, cx + 11, HD_TOP + 134], fill=BRASS + (255,))
        d.ellipse([cx - 5, HD_TOP + 118, cx + 5, HD_TOP + 128], fill=(20, 16, 12, 255))
        # kick plate
        d.rectangle([x0 + 10, HD_BOT - 96, x1 - 10, HD_BOT - 14], fill=(206, 172, 96, 255), outline=(140, 108, 50, 255), width=3)
        d.line([(x0 + 14, HD_BOT - 90), (x1 - 14, HD_BOT - 90)], fill=(236, 210, 150, 255), width=2)
        # side label above the door, like a lit wing sign
        label = spec["sides"][k]
        f = font(ANTON, fit_size(ANTON, [label], x1 - x0 - 40, 62, 34))
        lw = int(f.getlength(label)) + 56
        d.rounded_rectangle([cx - lw // 2, HD_TOP - 108, cx + lw // 2, HD_TOP - 36], 10, fill=HD_COLS[k] + (255,))
        d.text((cx, HD_TOP - 72), label, font=f, fill=(255, 255, 255), anchor="mm")
    # sconce fixture
    d = ImageDraw.Draw(wall)
    sx = W // 2
    d.rounded_rectangle([sx - 12, 760, sx + 12, 860], 6, fill=BRASS + (255,))
    d.polygon([(sx - 30, 660), (sx + 30, 660), (sx + 38, 760), (sx - 38, 760)], fill=(252, 236, 200, 255))
    d.line([(sx - 38, 760), (sx + 38, 760)], fill=(200, 170, 110, 255), width=4)
    return wall


def hd_lock(lit):
    """Key-card reader: dark body, card slot, LED (red idle / green when lit)."""
    im = Image.new("RGBA", (64, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, 60, 146], 10, fill=(30, 30, 34), outline=(90, 90, 98), width=3)
    d.rectangle([16, 30, 48, 36], fill=(8, 8, 10))
    col = (70, 230, 120) if lit else (220, 40, 40)
    d.ellipse([24, 56, 40, 72], fill=col)
    if lit:
        g = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([14, 46, 50, 82], fill=col + (150,))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(7)))
    d.rounded_rectangle([12, 104, 52, 126], 8, fill=(176, 180, 188))   # lever hub
    return im


def hd_lever(right_side):
    im = Image.new("RGBA", (130, 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 10, 129, 30], 10, fill=(186, 190, 198), outline=(110, 114, 122), width=2)
    return im if right_side else im.transpose(Image.FLIP_LEFT_RIGHT)


def hd_note(lines, seed):
    """Hotel notepad sheet: cream paper, printed letterhead, ruled, pen handwriting."""
    rng = random.Random(seed)
    fs = 30
    f = font(MARKER, fs)
    w = HD_NOTE_W; lh = int(fs * 1.26)
    h = 58 + len(lines) * lh + 18
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    paper = noise_overlay(vgrad(w, h, (252, 249, 238), (240, 234, 216)), 3, seed).convert("RGBA")
    d = ImageDraw.Draw(paper)
    d.text((w // 2, 12), "THE RINKSIDE INN", font=font(INTER_B, 17), fill=(150, 120, 70), anchor="ma")
    d.line([(20, 38), (w - 20, 38)], fill=(190, 160, 110), width=2)
    for k in range(len(lines)):
        y = 56 + (k + 1) * lh - 2
        d.line([(16, y), (w - 16, y)], fill=(196, 210, 228), width=1)
    for k, s in enumerate(lines):
        d.text((w // 2, 52 + k * lh), s, font=f, fill=PEN + (255,), anchor="ma")
    im.paste(paper, (0, 0))
    sh = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([20, 24, w + 20, h + 24], fill=(0, 0, 0, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(6))
    sh.alpha_composite(im, (10, 10))
    # a strip of blue painter's tape across the top
    tp = Image.new("RGBA", (76, 26), (90, 150, 214, 210)).rotate(-28, expand=True, resample=Image.BICUBIC)
    sh.alpha_composite(tp, (-6, -10))
    sh.alpha_composite(tp.transpose(Image.FLIP_LEFT_RIGHT), (w - tp.width + 16, -10))
    return sh.rotate(rng.uniform(-3.0, 3.0), expand=True, resample=Image.BICUBIC)


def hd_hanger(text_lines, seed):
    im = Image.new("RGBA", (88, 250), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 0, 84, 246], 14, fill=(244, 240, 228), outline=(176, 160, 130), width=2)
    d.ellipse([24, 14, 64, 54], outline=(176, 160, 130), width=2)
    # erase hole
    hole = Image.new("L", im.size, 255)
    ImageDraw.Draw(hole).ellipse([26, 16, 62, 52], fill=0)
    im.putalpha(Image.fromarray(np.minimum(np.asarray(im.getchannel("A")), np.asarray(hole))))
    txt = Image.new("RGBA", (180, 80), (0, 0, 0, 0))
    td = ImageDraw.Draw(txt)
    td.text((90, 6), text_lines[0], font=font(INTER_B, 22), fill=(170, 40, 48), anchor="ma")
    td.text((90, 38), text_lines[1], font=font(MARKER, 26), fill=PEN, anchor="ma")
    txt = txt.rotate(90, expand=True)
    im.alpha_composite(txt, (4, 64))
    return im


def hd_setup(spec):
    seed = spec.get("seed", 3)
    st = {"bg": hd_bg(seed, spec)}
    q = spec["question"]
    qs = fit_size(ANTON, q, W - 2 * 60, 88, 60)
    st["qf"] = font(ANTON, qs); st["qlh"] = int(qs * 1.06)
    nf = font(MARKER, 30)
    notes, ys = [], [HD_TOP + 150, HD_TOP + 150]
    for i, (side, txt) in enumerate(spec["points"]):
        x0, x1 = HD_X[side]
        lines = wrap(nf, txt, HD_NOTE_W - 40)
        if len(lines) == 2:
            lines = balanced(nf, txt, HD_NOTE_W - 40)
        im = hd_note(lines, seed + 60 + i)
        # hinge side gets the note; latch side keeps the reader + lever clear
        nx = x0 + 4 if side == 0 else x1 + 4 - im.width
        notes.append((side, im, nx + random.Random(seed + i).randint(-4, 4), ys[side]))
        ys[side] += im.height + 8
    assert max(ys) < HD_BOT - 110, f"note overflow {ys}"
    st["notes"] = notes
    st["locks"] = [hd_lock(False), hd_lock(True)]
    st["levers"] = [hd_lever(True), hd_lever(False)]
    st["hanger"] = hd_hanger(spec.get("hanger", ["DO NOT DISTURB", "GAME AT 7"]), seed)
    st["stamp"] = stamp_img(spec.get("stamp", "YOUR CALL"))
    return st


def _latch_x(side):
    x0, x1 = HD_X[side]
    return x1 - 82 if side == 0 else x0 + 18


def render_hoteldoors(spec, t, st):
    img = st["bg"].copy()
    a = ease((t - COVER_SECS) / 0.3)
    draw_text_alpha(img, (W // 2, 40), spec["kicker"], font(INTER_B, 40), (255, 120, 110), a, anchor="ma")
    for i, ln in enumerate(spec["question"]):
        qa = ease((t - COVER_SECS - 0.1 - i * 0.35) / 0.35)
        draw_text_alpha(img, (W // 2, 96 + i * st["qlh"]), ln, st["qf"], WHITE if i == 0 else (255, 214, 120), qa,
                        dy=int(18 * (1 - qa)), anchor="ma")
    t0, step = spec["first"], spec["step"]
    end_t = t0 + len(st["notes"]) * step
    counts = [0, 0]; last = [-9, -9]
    for i, (side, im, x, y) in enumerate(st["notes"]):
        ti = t0 + i * step
        if t < ti:
            continue
        counts[side] += 1; last[side] = ti
        p = min(1.0, (t - ti) / 0.24)
        sc = 1.1 - 0.1 * ease(p)
        im2 = im if abs(sc - 1) < 0.003 else im.resize((int(im.width * sc), int(im.height * sc)), Image.BICUBIC)
        if p < 1:
            im2 = im2.copy(); im2.putalpha(im2.getchannel("A").point(lambda v: int(v * min(1, p * 1.6))))
        img.alpha_composite(im2, (x - (im2.width - im.width) // 2, y - (im2.height - im.height) // 2 - int(14 * (1 - ease(p)))))
    for k in range(2):
        lx = _latch_x(k)
        lit = 0 <= t - last[k] - 0.1 < 0.7
        img.alpha_composite(st["locks"][1 if lit else 0], (lx, 930))
        lev = st["levers"][k]
        img.alpha_composite(lev, (lx + 40 - (0 if k == 0 else 106), 1036))
        x0, x1 = HD_X[k]
        ImageDraw.Draw(img).text(((x0 + x1) // 2, HD_BOT - 55), f"VOTES: {counts[k]}", font=font(ANTON, 50),
                                 fill=(70, 50, 18), anchor="mm")
    # do-not-disturb hanger swinging on the right door's lever (damped pendulum)
    hg = st["hanger"]
    ang = 7 * math.exp(-0.5 * t) * math.sin(3.2 * t) + 1.5
    h2 = hg.rotate(ang, center=(44, 34), resample=Image.BICUBIC, expand=False)
    img.alpha_composite(h2, (_latch_x(1) - 26, 1050))
    if t >= end_t:
        sa = ease((t - end_t) / 0.22)
        stp = st["stamp"]
        sc = (1.5 - 0.5 * sa) * 0.72
        s2 = stp.resize((int(stp.width * sc), int(stp.height * sc)), Image.BICUBIC)
        if sa < 1:
            s2.putalpha(s2.getchannel("A").point(lambda v: int(v * sa)))
        img.alpha_composite(s2, (W // 2 - s2.width // 2, 1282 - s2.height // 2))
        a2 = ease((t - end_t - 0.4) / 0.6)
        f = font(INTER_B, 46)
        el = wrap(f, spec["end"], W - 2 * X - 20)
        top = 1560
        bot = top + 34 + len(el) * 60 + 80
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle([40, top, W - 40, bot], 28, fill=(10, 10, 14, int(236 * a2)))
        img.alpha_composite(ov)
        y = top + 30
        for ln in el:
            draw_text_alpha(img, (W // 2, y), ln, f, WHITE, a2, dy=int(14 * (1 - a2)), anchor="ma")
            y += 60
        a3 = ease((t - end_t - 1.4) / 0.6)
        draw_text_alpha(img, (W // 2, y + 10), spec["follow"], font(INTER_B, 38), (255, 120, 110), a3, anchor="ma")
    return img


# ---------------------------------------------------------------- BACKYARD RINK (Debate Night) — added 2026-12-11
# Night backyard: starry sky with a moon, snowy yard, a homemade rink in perspective (2x8 board frame, white
# liner lip, flooded ice with a hose coiled in the snowbank, mini net, shovel). The two sides are hand-painted
# plywood signs on 2x4 stakes. A string of patio lights sags between them; each point lights one more bulb on
# that side (the tally), with the count painted on the sign. Points are kraft-cardboard tags written in marker,
# zip-tied to a snow fence. Light snow falls the whole time. YOUR CALL stamp payoff.
BY_COLS = [(198, 44, 52), (38, 86, 176)]
BY_TAG_W = 452
BY_X = [(64, 64 + BY_TAG_W), (W - 64 - BY_TAG_W, W - 64)]
BY_TOP = 660          # first tag y
BY_RINK_Y = 1330      # far edge of the rink
BY_BULBS = 6          # bulbs per side


def by_bg(seed, spec):
    rng = random.Random(seed)
    img = vgrad(W, H, (6, 10, 30), (34, 44, 82)).convert("RGBA")
    d = ImageDraw.Draw(img)
    for _ in range(170):
        x, y = rng.randrange(W), rng.randrange(0, 1050)
        r = rng.choice([1, 1, 1, 2])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, rng.randint(90, 230)))
    # moon (crescent) with glow
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(gl).ellipse([800, 300, 1000, 500], fill=(220, 228, 255, 90))
    img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(40)))
    d = ImageDraw.Draw(img)
    d.ellipse([850, 350, 950, 450], fill=(240, 240, 226, 255))
    d.ellipse([872, 338, 972, 438], fill=(14, 20, 44, 255))
    # tree line + roof silhouettes along the horizon
    hz = 1110
    pts = [(0, hz)]
    x = 0
    while x < W:
        w = rng.randint(30, 70); h = rng.randint(60, 170)
        pts += [(x + w // 2, hz - h), (x + w, hz)]
        x += w
    pts += [(W, hz), (W, H), (0, H)]
    d.polygon(pts, fill=(10, 16, 30, 255))
    # neighbour's house with a lit window, left
    d.polygon([(40, hz - 40), (210, hz - 150), (380, hz - 40)], fill=(16, 20, 34, 255))
    d.rectangle([70, hz - 40, 350, hz + 20], fill=(16, 20, 34, 255))
    d.rectangle([250, hz - 22, 300, hz + 8], fill=(255, 208, 120, 255))
    # snow field
    snow = vgrad(W, H - hz, (176, 190, 214), (226, 234, 246)).convert("RGBA")
    img.alpha_composite(snow, (0, hz))
    d = ImageDraw.Draw(img)
    # rink in perspective: far edge narrower
    fy, ny = BY_RINK_Y, H + 40
    fl, fr, nl, nr = 230, 850, -140, 1220
    d.polygon([(fl - 22, fy - 26), (fr + 22, fy - 26), (nr + 40, ny), (nl - 40, ny)], fill=(122, 82, 46, 255))   # boards
    d.polygon([(fl - 6, fy - 10), (fr + 6, fy - 10), (nr + 12, ny), (nl - 12, ny)], fill=(250, 252, 255, 255))  # liner lip
    ice = vgrad(W, ny - fy, (150, 186, 220), (204, 226, 244)).convert("RGBA")
    mask = Image.new("L", (W, ny - fy), 0)
    ImageDraw.Draw(mask).polygon([(fl, 0), (fr, 0), (nr, ny - fy), (nl, ny - fy)], fill=255)
    img.paste(ice, (0, fy), mask)
    d = ImageDraw.Draw(img)
    # skate scratches on the ice
    for _ in range(26):
        x = rng.uniform(320, 760); y = rng.uniform(fy + 30, H - 40)
        d.arc([x - 90, y - 18, x + 90, y + 18], rng.uniform(180, 250), rng.uniform(290, 360), fill=(236, 244, 252, 200), width=2)
    # moon reflection streak
    rf = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(rf).ellipse([620, fy + 40, 760, H - 80], fill=(255, 255, 255, 60))
    img.alpha_composite(rf.filter(ImageFilter.GaussianBlur(26)))
    d = ImageDraw.Draw(img)
    # board top highlight
    d.line([(fl - 22, fy - 26), (fr + 22, fy - 26)], fill=(176, 128, 80, 255), width=6)
    # mini net at the far end
    cx = W // 2
    d.rectangle([cx - 70, fy - 70, cx + 70, fy + 4], outline=(214, 40, 48, 255), width=7)
    for k in range(-60, 70, 14):
        d.line([(cx + k, fy - 64), (cx + k, fy)], fill=(230, 230, 236, 150), width=1)
    for k in range(fy - 60, fy, 14):
        d.line([(cx - 64, k), (cx + 64, k)], fill=(230, 230, 236, 150), width=1)
    # snowbanks along both sides
    for side in (0, 1):
        for k in range(9):
            bx = (-40 + k * 20) if side == 0 else (W + 40 - k * 20)
            by = BY_RINK_Y + 40 + k * 70
            r = 70 + k * 10
            d.ellipse([bx - r, by - r // 2, bx + r, by + r // 2], fill=(236, 242, 250, 255))
    # coiled green hose in the left bank, shovel in the right bank
    for k in range(4):
        d.ellipse([20 + k * 6, 1500 + k * 4, 170 - k * 6, 1560 - k * 4], outline=(40, 120, 70, 255), width=8)
    d.line([(1010, 1440), (930, 1640)], fill=(120, 84, 48, 255), width=12)
    d.polygon([(912, 1630), (968, 1650), (946, 1730), (880, 1706)], fill=(40, 40, 46, 255))
    # snow fence across the yard behind the tags (orange plastic lattice)
    fence_top, fence_bot = BY_TOP - 40, BY_RINK_Y - 70
    fen = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fen)
    for x in range(-200, W + 200, 46):
        fd.line([(x, fence_top), (x + 120, fence_bot)], fill=(232, 120, 40, 80), width=4)
        fd.line([(x + 120, fence_top), (x, fence_bot)], fill=(232, 120, 40, 80), width=4)
    img.alpha_composite(fen)
    d = ImageDraw.Draw(img)
    # dark scrim behind the question so it stays readable
    top = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(top)
    for k in range(330):
        td.line([(0, k), (W, k)], fill=(4, 6, 16, int(220 * (1 - k / 330) ** 1.2)))
    img.alpha_composite(top)
    # 2x4 stakes + painted plywood signs
    d = ImageDraw.Draw(img)
    for k in (0, 1):
        x0, x1 = BY_X[k]
        cxk = (x0 + x1) // 2
        d.rectangle([cxk - 12, 400, cxk + 12, fence_bot + 30], fill=(150, 112, 70, 255))
        ply = _wood(x1 - x0, 150, seed + 40 + k, base=(208, 176, 128)).convert("RGBA")
        pd = ImageDraw.Draw(ply)
        pd.rectangle([10, 10, ply.width - 10, ply.height - 10], fill=BY_COLS[k] + (230,))
        label = spec["sides"][k]
        f = font(ANTON, fit_size(ANTON, [label], ply.width - 150, 80, 40))
        pd.text((24 + (ply.width - 150) // 2, ply.height // 2), label, font=f, fill=(250, 246, 236), anchor="mm")
        # brush-edge roughness
        for _ in range(60):
            px = random.Random(seed + k * 99 + _).randint(10, ply.width - 10)
            pd.line([(px, 8), (px + 3, 14)], fill=(208, 176, 128, 255), width=2)
        sh = Image.new("RGBA", (ply.width + 40, ply.height + 40), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle([20, 26, ply.width + 20, ply.height + 26], fill=(0, 0, 0, 140))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)), (x0 - 20, 350))
        img.alpha_composite(ply, (x0, 340))
    return img


def by_wire():
    """One sagging string of patio lights under each sign: [(wire points, bulb points)] per side."""
    out = []
    for k in (0, 1):
        x0, x1 = BY_X[k]
        xa, xb, ya = x0 + 6, x1 - 6, 520
        wire = [(xa + (xb - xa) * u / 40, ya + 46 * (1 - (2 * u / 40 - 1) ** 2)) for u in range(41)]
        bulbs = []
        for j in range(BY_BULBS):
            u = (j + 0.5) / BY_BULBS
            bulbs.append((xa + (xb - xa) * u, ya + 46 * (1 - (2 * u - 1) ** 2)))
        out.append((wire, bulbs))
    return out


def by_tag(lines, seed, color):
    rng = random.Random(seed)
    f = font(MARKER, 36)
    lh = 46
    w = BY_TAG_W; h = 34 + len(lines) * lh + 20
    card = noise_overlay(vgrad(w, h, (196, 160, 112), (178, 142, 96)), 5, seed).convert("RGBA")
    d = ImageDraw.Draw(card)
    # corrugation lines + punched holes for the zip ties
    for x in range(8, w, 12):
        d.line([(x, 0), (x, h)], fill=(170, 134, 90, 120), width=1)
    d.rectangle([0, 0, 10, h], fill=color + (255,))
    for hx in (40, w - 40):
        d.ellipse([hx - 8, 10, hx + 8, 26], fill=(60, 44, 30, 255))
    for k, s in enumerate(lines):
        d.text((w // 2 + 6, 30 + k * lh), s, font=f, fill=(24, 22, 22), anchor="ma")
    out = Image.new("RGBA", (w + 40, h + 50), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([22, 30, w + 22, h + 30], fill=(0, 0, 0, 130))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    out.alpha_composite(card, (14, 18))
    zd = ImageDraw.Draw(out)
    for hx in (54, w - 26):   # black zip ties looping through the holes
        zd.rounded_rectangle([hx - 6, 0, hx + 6, 40], 5, outline=(20, 20, 22, 255), width=4)
    return out.rotate(rng.uniform(-2.5, 2.5), expand=True, resample=Image.BICUBIC)


def by_setup(spec):
    seed = spec.get("seed", 3)
    st = {"bg": by_bg(seed, spec), "wire": by_wire()}
    q = spec["question"]
    qs = fit_size(ANTON, q, W - 2 * 60, 92, 60)
    st["qf"] = font(ANTON, qs); st["qlh"] = int(qs * 1.06)
    nf = font(MARKER, 36)
    tags, ys = [], [BY_TOP, BY_TOP]
    for i, (side, txt) in enumerate(spec["points"]):
        lines = wrap(nf, txt, BY_TAG_W - 50)
        if len(lines) == 2:
            lines = balanced(nf, txt, BY_TAG_W - 50)
        im = by_tag(lines, seed + 70 + i, BY_COLS[side])
        x0, _ = BY_X[side]
        tags.append((side, im, x0 - 14, ys[side]))
        ys[side] += im.height - 2
    assert max(ys) < BY_RINK_Y - 30, f"tag overflow {ys}"
    st["tags"] = tags
    st["stamp"] = stamp_img(spec.get("stamp", "YOUR CALL"))
    rng = random.Random(seed + 5)
    st["flakes"] = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(40, 110), rng.uniform(1.5, 4.5), rng.uniform(0, 6)) for _ in range(140)]
    return st


def by_bulb(img, x, y, col, lit):
    d = ImageDraw.Draw(img)
    d.rectangle([x - 6, y, x + 6, y + 12], fill=(30, 30, 30, 255))
    if lit:
        g = Image.new("RGBA", (120, 140), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([20, 30, 100, 120], fill=col + (170,))
        img.alpha_composite(g.filter(ImageFilter.GaussianBlur(14)), (int(x) - 60, int(y) - 40))
        d = ImageDraw.Draw(img)
        d.ellipse([x - 13, y + 8, x + 13, y + 42], fill=tuple(min(255, c + 70) for c in col) + (255,))
        d.ellipse([x - 5, y + 14, x + 3, y + 24], fill=(255, 255, 255, 220))
    else:
        d.ellipse([x - 13, y + 8, x + 13, y + 42], fill=(70, 74, 86, 255), outline=(120, 124, 136, 255), width=2)


def render_backyard(spec, t, st):
    img = st["bg"].copy()
    a = ease((t - COVER_SECS) / 0.3)
    draw_text_alpha(img, (W // 2, 40), spec["kicker"], font(INTER_B, 40), (255, 120, 110), a, anchor="ma")
    for i, ln in enumerate(spec["question"]):
        qa = ease((t - COVER_SECS - 0.1 - i * 0.35) / 0.35)
        draw_text_alpha(img, (W // 2, 96 + i * st["qlh"]), ln, st["qf"], WHITE if i == 0 else (255, 214, 120), qa,
                        dy=int(18 * (1 - qa)), anchor="ma")
    t0, step = spec["first"], spec["step"]
    end_t = t0 + len(st["tags"]) * step
    counts = [0, 0]
    for i, (side, im, x, y) in enumerate(st["tags"]):
        ti = t0 + i * step
        if t < ti:
            continue
        counts[side] += 1
        p = min(1.0, (t - ti) / 0.3)
        # tag swings in from its zip ties: small damped rotation
        ang = 9 * math.exp(-5 * (t - ti)) * math.cos(14 * (t - ti))
        im2 = im.rotate(ang, center=(im.width // 2, 0), resample=Image.BICUBIC) if abs(ang) > 0.2 else im
        if p < 1:
            im2 = im2.copy(); im2.putalpha(im2.getchannel("A").point(lambda v: int(v * p)))
        img.alpha_composite(im2, (x, y - int(30 * (1 - ease(p)))))
    # string lights: wire, then bulbs (left half side 0, right half side 1)
    cols = [(255, 120, 110), (130, 180, 255)]
    for k, (wire, bulbs) in enumerate(st["wire"]):
        ImageDraw.Draw(img).line(wire, fill=(20, 20, 24, 255), width=4)
        for j, (bx, byy) in enumerate(bulbs):
            by_bulb(img, bx, byy, cols[k], j < counts[k])
    # painted tally on each sign corner
    d = ImageDraw.Draw(img)
    for k in (0, 1):
        x0, x1 = BY_X[k]
        d.ellipse([x1 - 118, 365, x1 - 18, 465], fill=(250, 246, 236, 255))
        d.text((x1 - 68, 415), str(counts[k]), font=font(ANTON, 64), fill=BY_COLS[k], anchor="mm")
    # falling snow
    fl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fl)
    for (fx, fy, sp, r, ph) in st["flakes"]:
        y = (fy + sp * t) % H
        x = fx + 14 * math.sin(t * 0.9 + ph)
        fd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 190))
    img.alpha_composite(fl)
    if t >= end_t:
        sa = ease((t - end_t) / 0.22)
        stp = st["stamp"]
        sc = (1.5 - 0.5 * sa) * 0.72
        s2 = stp.resize((int(stp.width * sc), int(stp.height * sc)), Image.BICUBIC)
        if sa < 1:
            s2.putalpha(s2.getchannel("A").point(lambda v: int(v * sa)))
        img.alpha_composite(s2, (W // 2 - s2.width // 2, 1400 - s2.height // 2))
        a2 = ease((t - end_t - 0.4) / 0.6)
        f = font(INTER_B, 46)
        el = wrap(f, spec["end"], W - 2 * X - 20)
        top = 1560
        bot = top + 34 + len(el) * 60 + 80
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle([40, top, W - 40, bot], 28, fill=(10, 12, 22, int(236 * a2)))
        img.alpha_composite(ov)
        y = top + 30
        for ln in el:
            draw_text_alpha(img, (W // 2, y), ln, f, WHITE, a2, dy=int(14 * (1 - a2)), anchor="ma")
            y += 60
        a3 = ease((t - end_t - 1.4) / 0.6)
        draw_text_alpha(img, (W // 2, y + 10), spec["follow"], font(INTER_B, 38), (255, 120, 110), a3, anchor="ma")
    return img


# ---------------------------------------------------------------- CENTER ICE (Debate Night) — added 2026-12-12
# Top-down center ice with the red line splitting the screen into the two sides. A two-color coin
# spins on the faceoff dot the whole time (it never lands: the viewer decides). Each point is shot
# as a puck from the dot to its side, leaving a skate-spray trail, and the card lands where the puck
# stops; pucks collect along that side's boards as the physical tally.
CI_TOP = 470
CI_DOT = (540, 1330)
CI_COLS = [(214, 46, 58), (46, 104, 206)]
CI_COLW = 466
CI_X = [40, W - 40 - CI_COLW]


def ci_bg(seed):
    rng = random.Random(seed)
    img = vgrad(W, H, (232, 240, 247), (214, 226, 236)).convert("RGBA")
    d = ImageDraw.Draw(img)
    # arena glare spots on the ice
    gl = Image.new("RGBA", (W, H), (255, 255, 255, 0))  # white transparent so the blur doesn't bleed grey
    gd = ImageDraw.Draw(gl)
    for _ in range(5):
        x, y, r = rng.uniform(100, W - 100), rng.uniform(600, 1800), rng.uniform(140, 260)
        gd.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=(255, 255, 255, 70))
    img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(60)))
    # skate scratches: long shallow arcs
    sc = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sc)
    for _ in range(170):
        x0, y0 = rng.uniform(-100, W + 100), rng.uniform(CI_TOP, H)
        ang = rng.uniform(0, math.pi); ln = rng.uniform(120, 520); bend = rng.uniform(-0.6, 0.6)
        pts = []
        for k in range(12):
            u = k / 11
            a2 = ang + bend * u
            pts.append((x0 + math.cos(a2) * ln * u, y0 + math.sin(a2) * ln * u))
        sd.line(pts, fill=(150, 170, 190, rng.randint(25, 70)), width=rng.choice([1, 2, 2, 3]))
    img.alpha_composite(sc)
    d = ImageDraw.Draw(img)
    # painted lines under the ice: faded, slightly soft
    pl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pl)
    pd.rectangle([W // 2 - 13, CI_TOP, W // 2 + 13, H], fill=(206, 40, 52, 210))
    for y in range(CI_TOP + 20, H, 90):  # center-line notches
        pd.rectangle([W // 2 - 4, y, W // 2 + 4, y + 34], fill=(240, 244, 248, 200))
    for x in (22, W - 22):
        pd.rectangle([x - 12, CI_TOP, x + 12, H], fill=(40, 92, 190, 170))  # blue lines at the edges
    cx, cy = CI_DOT
    pd.ellipse([cx - 230, cy - 230, cx + 230, cy + 230], outline=(40, 92, 190, 200), width=9)
    pd.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=(40, 92, 190, 220))
    img.alpha_composite(pl.filter(ImageFilter.GaussianBlur(1.6)))
    img = noise_overlay(img.convert("RGB"), 7, seed).convert("RGBA")
    # dark arena strip at the top (glass + stands) for the kicker and question
    top = vgrad(W, CI_TOP - 120, (10, 12, 20), (24, 28, 40)).convert("RGBA")
    img.alpha_composite(top, (0, 0))
    d = ImageDraw.Draw(img)
    # dasher board with a yellow kick plate along the top of the ice
    d.rectangle([0, CI_TOP - 120, W, CI_TOP - 14], fill=(236, 238, 240, 255))
    d.rectangle([0, CI_TOP - 34, W, CI_TOP - 14], fill=(236, 196, 52, 255))
    d.rectangle([0, CI_TOP - 14, W, CI_TOP], fill=(120, 130, 140, 255))
    return img


def ci_card(lines, side):
    f = font(INTER_B, 40)
    h = 34 + len(lines) * 52 + 26
    im = Image.new("RGBA", (CI_COLW, h + 12), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([6, 10, CI_COLW - 2, h + 8], 18, fill=(0, 20, 40, 70))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, CI_COLW - 8, h], 18, fill=(14, 18, 30, 236))
    bx = 0 if side == 0 else CI_COLW - 8 - 14
    d.rounded_rectangle([bx, 0, bx + 14, h], 7, fill=CI_COLS[side] + (255,))
    y = 30
    for ln in lines:
        d.text((34 if side == 0 else 26, y), ln, font=f, fill=WHITE)
        y += 52
    return im


def draw_puck_top(img, x, y, r=26, a=1.0):
    d = ImageDraw.Draw(img)
    d.ellipse([x - r + 3, y - r + 5, x + r + 3, y + r + 5], fill=(0, 20, 40, int(60 * a)))
    d.ellipse([x - r, y - r, x + r, y + r], fill=(18, 18, 22, int(255 * a)))
    d.ellipse([x - r + 6, y - r + 6, x + r - 6, y + r - 6], outline=(60, 62, 70, int(255 * a)), width=2)


def ci_coin(t, labels=("A", "B"), R=118):
    """The coin spins on the dot: its apparent width follows |cos|, the face shown follows the sign."""
    ph = t * 5.2
    c = math.cos(ph)
    w = max(6, int(abs(c) * R))
    side = 0 if c >= 0 else 1
    im = Image.new("RGBA", (2 * R + 40, 2 * R + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = R + 20, R + 20
    d.ellipse([cx - w + 8, cy - R + 18, cx + w + 8, cy + R + 22], fill=(0, 20, 40, 60))
    rim = (196, 160, 72, 255)
    d.ellipse([cx - w - 6, cy - R, cx + w + 6, cy + R], fill=rim)
    d.ellipse([cx - w, cy - R + 6, cx + w, cy + R - 6], fill=CI_COLS[side] + (255,))
    if w > 60:
        f = font(ANTON, 64)
        lab = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
        ImageDraw.Draw(lab).text((R, R), labels[side], font=f, fill=(250, 246, 236, 255), anchor="mm")
        lab = lab.resize((max(1, int(2 * R * w / R)), 2 * R), Image.BICUBIC)
        im.alpha_composite(lab, (cx - lab.width // 2, cy - R))
    return im


def ci_setup(spec):
    seed = spec.get("seed", 3)
    st = {"bg": ci_bg(seed)}
    q = spec["question"]
    qs = fit_size(ANTON, q, W - 2 * 60, 92, 60)
    st["qf"] = font(ANTON, qs); st["qlh"] = int(qs * 1.06)
    f = font(INTER_B, 40)
    cards, ys = [], [CI_TOP + 28, CI_TOP + 28]
    for i, (side, txt) in enumerate(spec["points"]):
        lines = wrap(f, txt, CI_COLW - 70)
        im = ci_card(lines, side)
        cards.append((side, im, CI_X[side], ys[side]))
        ys[side] += im.height + 6
    assert max(ys) < CI_DOT[1] - 212, f"card overflow {ys}"
    st["cards"] = cards
    st["stamp"] = stamp_img(spec.get("stamp", "YOUR CALL"))
    rng = random.Random(seed + 9)
    st["spray"] = [(rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(2, 6)) for _ in range(26)]
    return st


def render_centerice(spec, t, st):
    img = st["bg"].copy()
    a = ease((t - COVER_SECS) / 0.3)
    draw_text_alpha(img, (W // 2, 34), spec["kicker"], font(INTER_B, 40), (255, 120, 110), a, anchor="ma")
    for i, ln in enumerate(spec["question"]):
        qa = ease((t - COVER_SECS - 0.1 - i * 0.35) / 0.35)
        draw_text_alpha(img, (W // 2, 88 + i * st["qlh"]), ln, st["qf"], WHITE if i == 0 else (255, 214, 120), qa,
                        dy=int(18 * (1 - qa)), anchor="ma")
    t0, step = spec["first"], spec["step"]
    end_t = t0 + len(st["cards"]) * step
    counts = [0, 0]
    pucks = []
    for i, (side, im, x, y) in enumerate(st["cards"]):
        ti = t0 + i * step
        if t < ti:
            continue
        counts[side] += 1
        # puck flight from the dot to the card's landing spot (0.32 s), then the card drops in
        tx = x + (60 if side == 0 else CI_COLW - 60); ty = y + im.height // 2
        u = min(1.0, (t - ti) / 0.32)
        e = 1 - (1 - u) ** 3
        px = CI_DOT[0] + (tx - CI_DOT[0]) * e; py = CI_DOT[1] + (ty - CI_DOT[1]) * e
        if u < 1:
            sp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            sd = ImageDraw.Draw(sp)
            sd.line([CI_DOT, (px, py)], fill=(255, 255, 255, 120), width=10)
            img.alpha_composite(sp.filter(ImageFilter.GaussianBlur(5)))
            draw_puck_top(img, px, py)
        else:
            # ice spray where the puck stopped, fading
            k = t - ti - 0.32
            if k < 0.5:
                d = ImageDraw.Draw(img)
                for (dx, dy, r) in st["spray"]:
                    rr = r * (1 + k * 2)
                    sx, sy = tx + dx * 90 * (0.4 + k * 2), ty + dy * 50 * (0.4 + k * 2)
                    d.ellipse([sx - rr, sy - rr, sx + rr, sy + rr], fill=(255, 255, 255, int(220 * (1 - k / 0.5))))
            p = min(1.0, (t - ti - 0.22) / 0.25)
            if p > 0:
                im2 = im
                if p < 1:
                    im2 = im.copy(); im2.putalpha(im2.getchannel("A").point(lambda v: int(v * p)))
                img.alpha_composite(im2, (x, y + int(16 * (1 - ease(p)))))
            pucks.append(side)
    # side banners on the dasher boards with the running count
    d = ImageDraw.Draw(img)
    for k in (0, 1):
        x0 = CI_X[k]
        d.rounded_rectangle([x0, CI_TOP - 108, x0 + CI_COLW - 8, CI_TOP - 42], 12, fill=CI_COLS[k] + (255,))
        d.text((x0 + 24, CI_TOP - 75), spec["sides"][k], font=font(ANTON, 52), fill=(250, 246, 236), anchor="lm")
        cxn = x0 + CI_COLW - 8 - 44
        d.ellipse([cxn - 30, CI_TOP - 105, cxn + 30, CI_TOP - 45], fill=(250, 246, 236, 255))
        d.text((cxn, CI_TOP - 75), str(counts[k]), font=font(ANTON, 44), fill=CI_COLS[k], anchor="mm")
    # landed pucks line up along each side's edge under the cards (physical tally)
    nk = [0, 0]
    for sdx in pucks:
        n = nk[sdx]; nk[sdx] += 1
        bx = 90 + n * 66 if sdx == 0 else W - 90 - n * 66
        draw_puck_top(img, bx, CI_DOT[1] - 180, r=24)
    # the coin never stops spinning
    coin = ci_coin(t, tuple(spec.get("coin", ["A", "B"])))
    img.alpha_composite(coin, (CI_DOT[0] - coin.width // 2, CI_DOT[1] - 138))
    if t >= end_t:
        sa = ease((t - end_t) / 0.22)
        stp = st["stamp"]
        sc = (1.5 - 0.5 * sa) * 0.7
        s2 = stp.resize((int(stp.width * sc), int(stp.height * sc)), Image.BICUBIC)
        if sa < 1:
            s2.putalpha(s2.getchannel("A").point(lambda v: int(v * sa)))
        img.alpha_composite(s2, (W - 40 - s2.width, CI_DOT[1] + 40 - s2.height // 2))
        a2 = ease((t - end_t - 0.4) / 0.6)
        f = font(INTER_B, 46)
        el = wrap(f, spec["end"], W - 2 * X - 20)
        top = 1600
        bot = top + 34 + len(el) * 60 + 76
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle([40, top, W - 40, bot], 28, fill=(10, 12, 22, int(236 * a2)))
        img.alpha_composite(ov)
        y = top + 30
        for ln in el:
            draw_text_alpha(img, (W // 2, y), ln, f, WHITE, a2, dy=int(14 * (1 - a2)), anchor="ma")
            y += 60
        a3 = ease((t - end_t - 1.4) / 0.6)
        draw_text_alpha(img, (W // 2, y + 8), spec["follow"], font(INTER_B, 38), (255, 120, 110), a3, anchor="ma")
    return img


def n_items(items):
    return len(items)



def build(spec, outdir):
    name = spec["name"]
    kind = spec["layout"]
    seed = spec.get("seed", 3)
    tmp = f"/tmp/frames_{name}"
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    dur = spec["duration"]
    if kind == "receipt":
        bg = receipt_bg(seed); cache = {}
        render = lambda t: render_receipt(spec, t, bg, cache)
        cues, end_t = receipt_cues(spec)
        cov = cover_card(bg, spec["kicker"], spec["head"], spec.get("cover_sub"), kcolor=(255, 120, 110), scolor=(220, 200, 180))
    elif kind == "dashboard":
        bg = dash_bg(seed); dash = dash_layer()
        render = lambda t: render_dash(spec, t, bg, dash)
        cues, end_t = dash_cues(spec)
        base = bg.copy().convert("RGBA")
        if spec.get("frost"):
            base = frost_apply(base, 0, spec)
        base.alpha_composite(dash)
        glow_text(base, (W // 2, 1478), spec["start_clock"], font(MONO_M, 128), TEAL, radius=12)
        cov = cover_card(base.convert("RGB"), spec["kicker"], spec["head"], spec.get("cover_sub"), kcolor=TEAL, panel=(4, 6, 14, 190))
    elif kind == "split":
        bg = split_bg(seed)
        render = lambda t: render_split(spec, t, bg)
        cues, end_t = split_cues(spec)
        cov = cover_card(bg, spec["kicker"], spec["head"], spec.get("cover_sub"), scolor=(225, 225, 235), panel=(6, 6, 10, 200))
    elif kind == "fieldguide":
        bg = field_bg(seed); card = card_layer(seed); icon = ICONS[spec.get("icon", "toque")](250)
        render = lambda t: render_field(spec, t, bg, card, icon)
        cues, end_t = field_cues(spec)
        cov = cover_card(bg, spec["kicker"], spec["head"], spec.get("cover_sub"), kcolor=(255, 120, 110), scolor=(220, 230, 210), panel=(6, 18, 14, 170))
    elif kind == "hotel":
        bg = hotel_bg(seed); lay = hotel_layer()
        render = lambda t: render_hotel(spec, t, bg, lay)
        cues, end_t = dash_cues(spec)
        base = bg.copy().convert("RGBA"); base.alpha_composite(lay)
        x0, y0, x1, y1 = CLOCK_BOX
        seg_text(base, (x0 + x1) // 2, y0 + 50, spec["start_clock"].rjust(5), 92, CLOCK_RED, off=(60, 10, 10, 255), glow=12, anchor="m")
        cov = cover_card(base.convert("RGB"), spec["kicker"], spec["head"], spec.get("cover_sub"), kcolor=(255, 110, 100), panel=(6, 4, 6, 200))
    elif kind == "scoreboard":
        bg = board_bg(seed); lay = board_layer(spec)
        render = lambda t: render_board(spec, t, bg, lay)
        cues, end_t = board_cues(spec)
        cov = cover_card(render_board(spec, COVER_SECS, bg, lay).convert("RGB"), spec["kicker"], spec["head"], spec.get("cover_sub"), kcolor=(255, 190, 80), panel=(8, 8, 10, 215))
    elif kind == "groupchat":
        bg = chat_bg(seed); lay = chat_layer(spec); geom = _msg_geom(spec)
        render = lambda t: render_chat(spec, t, bg, lay, geom)
        cues, end_t = chat_cues(spec)
        frame = render_chat(spec, spec["first"] + 2 * spec["step"] + 0.5, bg, lay, geom, header=False).convert("RGB")
        frame = Image.blend(frame.filter(ImageFilter.GaussianBlur(16)), Image.new("RGB", (W, H), (0, 0, 0)), 0.35)
        cov = cover_card(frame, spec["kicker"], spec["head"], spec.get("cover_sub"), kcolor=(255, 150, 140), panel=(8, 8, 10, 200))
    elif kind == "forecast":
        bg = wx_bg(seed)
        render = lambda t: render_forecast(spec, t, bg)
        cues, end_t = forecast_cues(spec)
        frame = render_forecast(spec, spec["first"] + 2 * spec["step"] + 0.5, bg).convert("RGB")
        frame = Image.blend(frame.filter(ImageFilter.GaussianBlur(14)), Image.new("RGB", (W, H), (0, 0, 0)), 0.3)
        cov = cover_card(frame, spec["kicker"], spec["head"], spec.get("cover_sub"), kcolor=(255, 214, 120), scolor=(214, 226, 246), panel=(4, 10, 28, 205))
    elif kind == "calendar":
        bg = cal_bg(seed); lay = cal_layer(spec)
        render = lambda t: render_calendar(spec, t, bg, lay)
        cues, end_t = calendar_cues(spec)
        frame = render_calendar(spec, spec["first"] + 3 * spec["step"] + 0.8, bg, lay).convert("RGB")
        frame = Image.blend(frame.filter(ImageFilter.GaussianBlur(12)), Image.new("RGB", (W, H), (0, 0, 0)), 0.3)
        cov = cover_card(frame, spec["kicker"], spec["head"], spec.get("cover_sub"), kcolor=(255, 150, 140), panel=(10, 10, 12, 210))
    elif kind == "corkboard":
        bg = cork_bg(seed); cards = cork_layer(spec); sign = cork_sign(spec); stamp = stamp_img(spec.get("stamp", "CLAIMED"))
        render = lambda t: render_cork(spec, t, bg, cards, sign, stamp)
        cues, end_t = cork_cues(spec)
        frame = render_cork(spec, spec["first"] + 4 * spec["step"] + 0.5, bg, cards, sign, stamp).convert("RGB")
        frame = Image.blend(frame.filter(ImageFilter.GaussianBlur(12)), Image.new("RGB", (W, H), (0, 0, 0)), 0.3)
        cov = cover_card(frame, spec["kicker"], spec["head"], spec.get("cover_sub"), kcolor=(255, 150, 140), scolor=(236, 222, 204), panel=(14, 10, 8, 214))
    elif kind == "signwall":
        bg = block_bg(seed); lay = sign_layer(spec); geom = _sign_geom(spec)
        notes = [note_img(r[2], seed + i, geom[2][1], geom[2][3]) for i, r in enumerate(geom[0])]
        render = lambda t: render_sign(spec, t, bg, lay, geom, notes)
        cues, end_t = sign_cues(spec)
        frame = render_sign(spec, spec["first"] + 3 * spec["step"] + 1.2, bg, lay, geom, notes).convert("RGB")
        frame = Image.blend(frame.filter(ImageFilter.GaussianBlur(12)), Image.new("RGB", (W, H), (0, 0, 0)), 0.35)
        cov = cover_card(frame, spec["kicker"], spec["head"], spec.get("cover_sub"), kcolor=(255, 150, 140), scolor=(226, 232, 240), panel=(10, 14, 22, 218))
    elif kind == "letter":
        bg = table_bg(seed); lay = page_layer(seed); st = letter_setup(spec)
        render = lambda t: render_letter(spec, t, bg, lay, st)
        cues, end_t = letter_cues(spec, st)
        frame = render_letter(spec, st["ps_t"] - 0.2, bg, lay, st).convert("RGB")
        frame = Image.blend(frame.filter(ImageFilter.GaussianBlur(12)), Image.new("RGB", (W, H), (0, 0, 0)), 0.35)
        cov = cover_card(frame, spec["kicker"], spec["head"], spec.get("cover_sub"), kcolor=(255, 150, 140), scolor=(236, 222, 204), panel=(16, 10, 8, 218))
    elif kind == "chalkboard":
        bg = chalk_wall_bg(seed); st = chalk_setup(spec)
        render = lambda t: render_chalk(spec, t, bg, st)
        cues, end_t = chalk_cues(spec)
        frame = render_chalk(spec, spec["first"] + 3 * spec["step"] + 0.9, bg, st).convert("RGB")
        frame = Image.blend(frame.filter(ImageFilter.GaussianBlur(12)), Image.new("RGB", (W, H), (0, 0, 0)), 0.35)
        cov = cover_card(frame, spec["kicker"], spec["head"], spec.get("cover_sub"), kcolor=(255, 214, 120), scolor=(236, 226, 210), panel=(16, 12, 10, 220))
    elif kind == "gifttags":
        bg = wrap_bg(seed); st = gift_setup(spec)
        render = lambda t: render_gifts(spec, t, bg, st)
        cues, end_t = gift_cues(spec)
        frame = render_gifts(spec, spec["first"] + len(spec["items"]) * spec["step"] + 0.4, bg, st).convert("RGB")
        frame = Image.blend(frame.filter(ImageFilter.GaussianBlur(12)), Image.new("RGB", (W, H), (0, 0, 0)), 0.35)
        cov = cover_card(frame, spec["kicker"], spec["head"], spec.get("cover_sub"), kcolor=(255, 150, 140), scolor=(222, 236, 226), panel=(6, 18, 12, 220))
    elif kind == "whiteboard":
        bg = wb_bg(seed); st = wb_setup(spec)
        render = lambda t: render_wb(spec, t, bg, st)
        cues, end_t = split_cues(spec)
        frame = render_wb(spec, spec["first"] + len(spec["points"]) * spec["step"] - 0.3, bg, st).convert("RGB")
        frame = Image.blend(frame.filter(ImageFilter.GaussianBlur(12)), Image.new("RGB", (W, H), (0, 0, 0)), 0.4)
        cov = cover_card(frame, spec["kicker"], spec["head"], spec.get("cover_sub"), kcolor=(255, 120, 110), scolor=(230, 232, 238), panel=(10, 12, 18, 222))
    elif kind == "scoresheet":
        bg = ss_bg(seed); st = ss_setup(spec)
        render = lambda t: render_ss(spec, t, bg, st)
        cues, end_t = split_cues(spec)
        frame = render_ss(spec, spec["first"] + len(spec["points"]) * spec["step"] - 0.3, bg, st).convert("RGB")
        frame = Image.blend(frame.filter(ImageFilter.GaussianBlur(12)), Image.new("RGB", (W, H), (0, 0, 0)), 0.4)
        cov = cover_card(frame, spec["kicker"], spec["head"], spec.get("cover_sub"), kcolor=(255, 120, 110), scolor=(236, 228, 214), panel=(12, 10, 10, 222))
    elif kind == "lockers":
        st = lk_setup(spec)
        render = lambda t: render_lockers(spec, t, st)
        cues, end_t = split_cues(spec)
        frame = render_lockers(spec, spec["first"] + len(spec["points"]) * spec["step"] - 0.3, st).convert("RGB")
        frame = Image.blend(frame.filter(ImageFilter.GaussianBlur(12)), Image.new("RGB", (W, H), (0, 0, 0)), 0.4)
        cov = cover_card(frame, spec["kicker"], spec["head"], spec.get("cover_sub"), kcolor=(255, 120, 110), scolor=(230, 232, 238), panel=(10, 12, 18, 222))
    elif kind == "hoteldoors":
        st = hd_setup(spec)
        render = lambda t: render_hoteldoors(spec, t, st)
        cues, end_t = split_cues(spec)
        frame = render_hoteldoors(spec, spec["first"] + len(spec["points"]) * spec["step"] - 0.3, st).convert("RGB")
        frame = Image.blend(frame.filter(ImageFilter.GaussianBlur(12)), Image.new("RGB", (W, H), (0, 0, 0)), 0.4)
        cov = cover_card(frame, spec["kicker"], spec["head"], spec.get("cover_sub"), kcolor=(255, 120, 110), scolor=(236, 226, 210), panel=(16, 10, 8, 222))
    elif kind == "backyard":
        st = by_setup(spec)
        render = lambda t: render_backyard(spec, t, st)
        cues, end_t = split_cues(spec)
        frame = render_backyard(spec, spec["first"] + len(spec["points"]) * spec["step"] - 0.3, st).convert("RGB")
        frame = Image.blend(frame.filter(ImageFilter.GaussianBlur(12)), Image.new("RGB", (W, H), (0, 0, 0)), 0.4)
        cov = cover_card(frame, spec["kicker"], spec["head"], spec.get("cover_sub"), kcolor=(255, 120, 110), scolor=(220, 230, 246), panel=(6, 10, 26, 222))
    elif kind == "centerice":
        st = ci_setup(spec)
        render = lambda t: render_centerice(spec, t, st)
        cues, end_t = split_cues(spec)
        frame = render_centerice(spec, spec["first"] + len(spec["points"]) * spec["step"] - 0.3, st).convert("RGB")
        frame = Image.blend(frame.filter(ImageFilter.GaussianBlur(12)), Image.new("RGB", (W, H), (0, 0, 0)), 0.4)
        cov = cover_card(frame, spec["kicker"], spec["head"], spec.get("cover_sub"), kcolor=(255, 120, 110), scolor=(226, 234, 244), panel=(8, 12, 26, 222))
    else:
        raise SystemExit("unknown layout " + kind)
    cues.append((end_t + 1.2, dur, spec["follow"]))
    write_srt(os.path.join(outdir, name + ".srt"), cues)
    cov.save(os.path.join(outdir, name + "-cover.jpg"), quality=92)
    for fi in range(int(dur * FPS)):
        t = fi / FPS
        if t < COVER_SECS:
            cov.save(f"{tmp}/{fi:05}.png", compress_level=1)
            continue
        render(t).convert("RGB").save(f"{tmp}/{fi:05}.png", compress_level=1)
    wav = f"/tmp/{name}.wav"
    m = spec.get("music", {})
    make_music(wav, dur, bpm=m.get("bpm", 78), seed=m.get("seed", seed), prog=m.get("prog", "am_f_c_g"),
               drums=m.get("drums", True), arp_density=m.get("arp_density", 0.85), lead=m.get("lead", "keys"))
    out = os.path.join(outdir, name + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{tmp}/%05d.png", "-i", wav,
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print(out)


if __name__ == "__main__":
    build(json.load(open(sys.argv[1])), sys.argv[2])
