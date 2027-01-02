"""Rink reels v3 (Dec 13, 2026): REAL rink footage/photos in motion + huge animated type +
real-instrument music and real SFX (tools/music.py). This is the default reel renderer.

Usage:  python3 tools/rinkreel.py spec.json out.mp4
Writes out.mp4, out.srt, out-cover.jpg (frame 0 = finished thumbnail) and prints a JSON line
with the music info (key, tempo, instruments) for tools/series_log.json.

Spec:
{
  "series": "Debate Night",            # picks the music style + default SFX
  "accent": [226, 54, 66],             # optional brand accent (red default)
  "shots": [                           # background sequence; ids from assets/library.json
    {"id": "net-crease-lowangle", "dur": 3.4},             # photo: slow push-in (Ken Burns)
    {"id": "hockey-skater-dark-rink", "dur": 4.0, "start": 1.5, "move": "out"},
    ...],                              # shots loop if shorter than the beats
  "beats": [                           # t0 of beat 0 MUST be 0 (frame 0 is Facebook's thumbnail)
    {"t0": 0, "t1": 3.2, "kind": "hook", "tag": "DEBATE NIGHT", "lines": ["LACE THEIR SKATES", "OR LET THEM *STRUGGLE?*"]},
    {"t0": 3.2, "t1": 8.0, "kind": "side", "side": "A", "label": "LACE THEM", "lines": ["We're late. It's 5:40.", "Nobody learns at 5:40."]},
    {"t0": 8.0, "t1": 12.6, "kind": "side", "side": "B", "label": "LET THEM", "lines": ["..."]},
    {"t0": 12.6, "t1": 16.0, "kind": "lines", "lines": ["BIG TEXT", "*ACCENT* WORDS"]},
    {"t0": 16.0, "t1": 20.5, "kind": "end", "lines": ["WHICH SIDE", "ARE YOU ON?"], "choices": ["A  LACE THEM", "B  LET THEM"]}],
  "follow": "Follow for more from the rink.",
  "music": {"seed": 41}                # optional: "style" to override, "sfx": [[name, t, dB]], "bed": [name, dB]
}
Printing receipt (added Dec 15): a receipt panel with "reveal": {"start", "step", "count_from"} slides in
empty, prints one line item per step (register-beep SFX each), stamps the TOTAL, then counts SEASON TO DATE
up from count_from to the running figure with a red "+$X" stamp. Holiday music: "music": {"style": "holiday"}.
Timeline (added Dec 16): {"kind": "timeline", "rows": [["4:44", "Alarm."], ...], "start", "step", "lines"}
stacks timestamps one at a time (newest lit with glow + accent bar, older rows dimmed), clock tick on each.
Meter (added Dec 17): {"kind": "meter", "lines", "left", "right", "at": 0..1, "start", "slide", "pin", "sub"} -
a pick-a-side slider; a puck slides from centre along a red-to-blue track and settles where the dad lands.
Checklist (added Dec 18): {"kind": "checklist", "title": "FIELD MARKS", "rows": ["Text", ...], "checked": [true, false, ...],
"start": 0.4, "step": 0.85, "lines": [...]} - field-notebook rows appear one at a time; checked rows get a red
hand-drawn check that draws itself in (pencil-tick SFX each), unchecked rows dim. Optional big "lines" land after.
Camera flash (added Dec 18): any beat with "flash": true opens on a white camera-flash that decays in 0.3 s, with a
shutter click (Field Guide: "specimen photographed").
Scoreboard (added Dec 19): {"kind": "scoreboard", "home": "SIDE A", "away": "SIDE B", "score": [1, 1], "period": 3,
"clock_from": 5, "start": 0.6, "final": "YOU BREAK THE TIE", "lines": [...]} - an arena LED scoreboard (seven-segment
digits with ghost segments) whose clock counts down to 0:00 with bleeps, then the rink horn; music climbs into it.
Chat (added Dec 20): {"kind": "chat", "title": "TEAM CHAT", "msgs": [["Coach", "Optional skate Tues."], ["me", "We'll be there."]],
"start": 0.3, "step": 1.2, "lines": [...]} - group-chat bubbles (typing dots first, then a pop) stack down the screen; "me" is
accent-red on the right, others light on the left with a role label (no real names). Music: stop-time break into the end card
for every non-debate style (music.make stops=), "music": {"no_stop": true} to opt out.
Gift tag (added Dec 21): {"kind": "tag", "to": "TO: GRANDMA", "rows": [["FLEX", "50"], ["CURVE", "P92"]], "note": "...",
"start": 0.3, "lines": [...]} - a kraft-paper gift tag taped at the top drops in on a red string and swings to rest
(damped pendulum, pre-rotated frames), rows typeset in JetBrains Mono with dot leaders; paper-crinkle SFX on the drop,
page-turn tick on the settle; optional big "lines" above it.
Whiteboard (added Dec 22): {"kind": "board", "title": "THE HOUSE VOTE", "cols": ["CLAP", "DON'T"],
"votes": [["ME", 0], ["THE KID", 1], ...], "result": "2-2. YOU BREAK IT.", "start": 0.4, "step": 0.8, "lines": [...]} -
a coach's dry-erase board (aluminium frame, ghosted old X/O plays, faint rink diagram) where each voter's mark is
drawn in by marker (red X in column A, blue O in column B), one at a time with a board-writing squeak, then
the result is written under a marker line. Permanent Marker handwriting, roles only (no names).
Payment request (added Dec 23): {"kind": "request", "from": "TEAM PARENT", "amount": "$25.00", "memo": "...",
"paid": [5, 11], "of": 14, "bar_note": "...", "buttons": ["PAY", "DECLINE"], "start", "step", "lines"} - an original
payment-request card (role initials avatar, huge Anton amount, memo, notched PAID-so-far bar that ticks up family by
family, then PAY / DECLINE buttons as the two sides); bell-notification SFX in, soft pop per family, ding on buttons.
Beat kinds: hook | lines | odometer | request | chat | tag | board | scoreboard | timeline | meter | checklist | side | versus (true split screen: {"a": {"shot", "label", "line"}, "b": {...},
"b_delay": 1.6}; A top half, B bottom half, diagonal seam + VS badge, added Dec 14) | clock ("time": "4:47 AM", plus lines) | panel (receipt / fieldcard,
same "panel" dict as footage.py) | end (big question, optional "choices", follow line).
Snow (added Dec 24): top-level "snow": true or {"density", "wind"} lays a seeded three-layer parallax snowfall
(far / mid / defocused near flakes, each on its own sideways sway) over the footage and under the type; a beat with
"snow": false clears it for that beat. Holiday fireside: "music": {"style": "holiday", "fireside": true} (see music.py).
Tear (added Dec 25): any beat with "tear": true (or {"paper": "red"|"green"|"kraft", "seed"}) opens with an original
gift-wrap sheet dropping over the old beat (0.18 s) and ripping open down a jagged seeded line (0.52 s), halves flying
apart with white torn cores and a shadow on the revealed picture; paper-slide + crumple + whoosh SFX.
Door hanger (added Dec 26): {"kind": "hanger", "a": {"top": "PLEASE", "big": ["LET THEM", "PLAY"], "sub": "..."},
"b": {...}, "flip_at": 3.0, "start": 0.3, "lines": [...]} - an original hotel door hanger (knob through the hole, no hotel
name or logo) drops onto the knob and swings to rest on side A (accent red); a three-rap door knock lands and the card
flips over edge-on to side B (blue), then settles. Pick-a-side for tournament-hotel dilemmas. Arena choir: "music":
{"choir": true} (music.py choir) - debate/topical styles get it automatically ~70% of seeds.
Odometer (added Dec 27): {"kind": "odometer", "label": "SEASON TO DATE", "from": 9855.10, "to": 10174.62, "start": 0.5,
"roll": 2.4, "milestone": 10000, "stamp": "FIVE DIGITS.", "lines": [...], "sub": "..."} - mechanical rolling-digit drums
(cents drum spins with motion blur, higher drums turn only on the carry, dim leading zeros light up when reached);
synthesized odometer clicks on every ten-dollar turn; crossing "milestone" pops the stamp, sounds the horn and fires the
music's brass fanfare (music.py fanfare_at). Total-milestone episodes of The Season Ledger.
Replay (added Dec 28): {"kind": "replay", "shot": "<id>", "opts": {"start": 2}, "title": "TOURNEY STREAM", "period": "P2",
"clock": "08:41", "count_from": 7, "rewinds": 3, "start": 0.6, "play": 1.0, "rw": 0.5, "lines": [...], "sub": "..."} - an
original stream-player card with REAL footage playing in its window: plays the moment, rewinds it at speed (rewind glyph,
VHS tracking streaks, tape-rewind SFX, WATCHED xN counter +1), plays it again, then freezes on pause while the music does a
real tape stop (pitch + speed ramp to zero, music.py tapestop) and comes back in on the next beat. Room behind is blurred.
Report card (added Dec 29): {"kind": "report", "title": "MID-SEASON REPORT", "sub": "STUDENT: DAD", "rows": [["Being on time", "A-"], ...],
"ring": 2, "comment": "Talks too much in class.", "start": 0.35, "step": 0.8, "lines": [...]} - an original paper report card drops in,
subjects land a row at a time and each grade is stamped in red marker (pop + pencil scribble + soft thump), the "ring" row gets a
hand-drawn red ring, a handwritten blue-pen teacher comment lands last. Up to 5 rows; raises if it would cross the safe zone.
Strike (added Dec 30): {"kind": "strike", "title": "2026 RESOLUTIONS", "rows": [...], "struck": [0, 2], "notes": ["JAN 4", "", "JAN 2"],
"kept": 1, "start": 0.4, "step": 0.75, "lines": [...]} - an original yellow legal pad (binding strip, blue rules, red margin) with
rows handwritten in marker; each struck row gets a red marker strike-through that draws itself in (scribble SFX) and a red
handwritten margin note; the "kept" row gets a red check. Resolutions, house rules, promises made in October.
Flip calendar (added Dec 31): {"kind": "flipcal", "from": {"month", "day", "weekday", "year"}, "to": {...}, "start": 0.2,
"flip_at": 1.4, "lines": [...]} - an original page-a-day desk calendar (accent header band, huge Anton day, stacked page
edges, binding bar) slides in; the top page tugs at the corner while a synthesized paper tear rips along the perforation
(sfx_synth paper_tear_page), then tears free and spins away down-left, revealing the next day. Dec 31 -> Jan 1.
Envelope (added Jan 1, 2027): {"kind": "envelope", "label": "HOCKEY", "card_label": "Season to date", "amount": "$10,413.96",
"card_sub": "...", "start": 0.2, "open_at": 1.5, "lines_top": [...], "lines": [...]} - an original kraft cash envelope slides in
sealed, the flap folds up, and a card rises out of the pocket with the amount in huge Anton (envelope_flap SFX, thud on the land).
The music holds a heartbeat (music.py heartbeat) from the slide-in until the card lands; "music": {"heartbeat": false} opts out.
Route (added Jan 2, 2027): {"kind": "route", "eta": 22, "final": 34, "to": "RINK", "home": "HOME", "turn_at_frac": 0.55,
"reason": "SKATES: STILL IN THE GARAGE", "late": "LATE FOR WARM-UP", "start": 0.2, "drive": 1.6, "uturn_at": 2.2, "back_dur": 1.1,
"lines": [...]} - an original in-car navigation card (dark street grid, lake, no map-app branding): the planned route to the RINK
pin lies dashed, the car (a chevron) drives it laying a solid red line with a turn-signal tick; at uturn_at a U-turn glyph pops
with the "reason" banner, a blue line retraces the drive back to HOME while the header ETA counts up to "final" minutes
(default eta + "back") and turns red with the "late" chip. Music: half-time "reroute" groove (music.py halftime) from the U-turn to the beat's
end with a synthesized reverse-cymbal swell (sfx_synth reverse_swell) into the next beat. Forgot-something / turn-around debates.
Auld (added Dec 31): "music": {"auld": true} = rink-organ "Auld Lang Syne" quote (trad., public domain) into the end card.
Countdown (added Dec 29): "music": {"countdown": true} = music.py countdown_to into the end card (see music.py).
Key-change lift (added Dec 25): "music": {"lift": true} moves the music up a whole step into the end card (music.py lift).
*asterisks* = word on a red highlight bar. Text stays inside Facebook's safe zone.
Clips resolve from $STOCK_DIR (default ~/stock); missing clips are downloaded from the library URL.
"""
import json, math, os, random, subprocess, sys, tempfile

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import music  # noqa: E402

W, H, FPS = 1080, 1920, 30
SAFE_TOP, SAFE_BOTTOM, SIDE = 250, 1480, 64     # clear of FB top bar, bottom caption/buttons, right rail
TEXT_W = W - SIDE - 150                          # keep off the right-hand button column
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
INTER_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
INTER_XB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
RED = (226, 54, 66)
BLUE = (38, 112, 235)
AMBER = (214, 140, 20)
WHITE = (255, 255, 255)
STOCK = os.environ.get("STOCK_DIR", os.path.expanduser("~/stock"))

_fc = {}


def F(path, size):
    k = (path, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]


def tw(f, s):
    b = f.getbbox(s)
    return b[2] - b[0]


# ------------------------------------------------------------------ library / sources
def library():
    return json.load(open(os.path.join(REPO, "assets", "library.json")))


def resolve(shot, lib):
    for p in lib["photos"]:
        if p["id"] == shot["id"]:
            if p.get("do_not_use"):   # (Dec 17) flagged assets (logos, business names, faces) never render
                raise ValueError(f"shot {p['id']} is flagged do_not_use: {p['do_not_use']}")
            return "photo", os.path.join(REPO, p["file"])
    for c in lib["clips"]:
        if c["id"] == shot["id"]:
            os.makedirs(STOCK, exist_ok=True)
            vid = c["url"].rsplit("/", 1)[1]
            cands = [os.path.join(STOCK, vid), os.path.join(STOCK, "mk" + vid.split("-")[0] + ".mp4")]
            for cand in cands:
                if os.path.exists(cand) and os.path.getsize(cand) > 100_000:
                    return "clip", cand
            subprocess.run(["curl", "-s", "-m", "240", "-o", cands[0], c["url"]], check=True)
            return "clip", cands[0]
    raise KeyError(f"unknown shot id {shot['id']}")


class Source:
    """Yields 1080x1920 frames for a shot with motion: push-in / pull-out / pan."""

    def __init__(self, shot, lib, dur, rnd):
        self.kind, self.path = resolve(shot, lib)
        self.dur = dur
        self.move = shot.get("move") or rnd.choice(["in", "in", "out", "pan"])
        self.pan_dir = rnd.choice([-1, 1])
        if self.kind == "photo":
            im = cv2.imread(self.path)
            self.still = im
            self.sw, self.sh = im.shape[1], im.shape[0]
        else:
            self.cap = cv2.VideoCapture(self.path)
            self.cap.set(cv2.CAP_PROP_POS_MSEC, float(shot.get("start", 0)) * 1000)
            self.src_fps = self.cap.get(cv2.CAP_PROP_FPS) or 30
            self.sw = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            self.sh = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            self.last = None
            self.read_n = 0
        self.fx = shot.get("focus_x", 0.5)  # horizontal focus point (0..1) for the 9:16 crop

    def frame(self, t):
        if self.kind == "photo":
            src = self.still
        else:
            want = int(t * self.src_fps)
            while self.read_n <= want:
                ok, fr = self.cap.read()
                if not ok:
                    self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    ok, fr = self.cap.read()
                self.last = fr
                self.read_n += 1
            src = self.last
        u = min(1.0, t / max(0.1, self.dur))
        e = u * u * (3 - 2 * u) * 0.6 + u * 0.4
        if self.move == "in":
            z = 1.0 + 0.10 * e
        elif self.move == "out":
            z = 1.10 - 0.10 * e
        else:
            z = 1.06
        cover = max(W / self.sw, H / self.sh) * z
        vis_w = W / cover
        slack = max(0.0, self.sw - vis_w)
        cx = self.fx * self.sw
        if self.move == "pan":
            cx = self.sw / 2 + self.pan_dir * (e - 0.5) * slack * 0.8
        cx = min(max(cx, vis_w / 2), self.sw - vis_w / 2)
        cy = self.sh / 2
        M = np.float32([[cover, 0, W / 2 - cover * cx], [0, cover, H / 2 - cover * cy]])
        return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


# ------------------------------------------------------------------ grade / texture
def make_grade(seed):
    x = np.arange(256, dtype=np.float32) / 255
    s = x + 0.18 * (x - 0.5) * (1 - np.abs(2 * x - 1))          # gentle S-curve contrast
    b = np.clip(s * 0.92 + 0.05 * (1 - x) + 0.02, 0, 1)         # cool shadows
    g = np.clip(s * 0.96 + 0.015 * (1 - x), 0, 1)
    r = np.clip(s * 0.93, 0, 1)
    lut = np.dstack([(c * 255).astype(np.uint8) for c in (b, g, r)]).reshape(256, 1, 3)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W * 0.72)) ** 2 + ((yy - H * 0.48) / (H * 0.72)) ** 2)
    vig = np.clip(1.0 - 0.55 * d ** 2.2, 0.35, 1.0)
    # readability scrim: darker through the upper/middle text zone, and at the very bottom
    scr = 1.0 - 0.38 * np.exp(-((yy - 760) / 620) ** 2) - 0.35 * np.clip((yy - 1500) / 420, 0, 1)
    mult = (np.clip(vig * scr, 0, 1) * 255).astype(np.uint8)
    mult = cv2.merge([mult, mult, mult])
    rnd = np.random.default_rng(seed)
    grains = []
    for _ in range(6):
        n = rnd.normal(0, 7, (H // 2, W // 2)).astype(np.float32)
        n = cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR)
        pos = np.clip(n, 0, 40).astype(np.uint8)
        neg = np.clip(-n, 0, 40).astype(np.uint8)
        grains.append((cv2.merge([pos] * 3), cv2.merge([neg] * 3)))
    return lut, mult, grains


def grade(fr, G, i):
    lut, mult, grains = G
    fr = cv2.LUT(fr, lut)
    fr = cv2.multiply(fr, mult, scale=1 / 255)
    p, n = grains[i % len(grains)]
    return cv2.subtract(cv2.add(fr, p), n)


# ------------------------------------------------------------------ weather (Dec 24)
class Tear:
    """Wrapping-paper rip transition (added 2026-12-25). A beat with "tear": true (or
    {"paper": "red" | "green" | "kraft", "seed": n}) gets a sheet of original procedurally drawn
    gift wrap that drops over the end of the previous beat (0.18 s, slight overshoot) and is then
    ripped open down a jagged, seeded tear line: the two halves fly apart with a touch of rotation,
    each torn edge showing the white paper core and fibres, with a soft shadow on the revealed
    picture. The whole beat (footage + type) is revealed by the rip. Paper pattern: diagonal
    pinstripes + scattered stars/dots (no brand, no real print). SFX: paper_slide on the drop,
    paper_crumple + whoosh on the rip (audio_plan)."""

    DROP, RIP = 0.18, 0.52
    COLORS = {"red": ((40, 36, 178), (70, 72, 214)), "green": ((52, 96, 30), (78, 132, 52)),
              "kraft": ((96, 148, 190), (120, 170, 210))}   # BGR base, stripe

    def __init__(self, seed, paper="red"):
        r = np.random.default_rng(seed)
        base, stripe = self.COLORS.get(paper, self.COLORS["red"])
        yy, xx = np.mgrid[0:H, 0:W]
        img = np.empty((H, W, 3), np.float32)
        img[:] = base
        band = ((xx + yy) // 26) % 5 == 0                       # diagonal pinstripes
        img[band] = stripe
        pil = Image.fromarray(img.astype(np.uint8)[:, :, ::-1])
        d = ImageDraw.Draw(pil)
        gold, white = (232, 196, 92), (246, 240, 228)
        for _ in range(150):                                    # scattered five-point stars + dots
            cx, cy = r.uniform(0, W), r.uniform(0, H)
            if r.random() < 0.55:
                rr = r.uniform(10, 22)
                pts = [(cx + (rr if k % 2 == 0 else rr * 0.42) * math.cos(-math.pi / 2 + k * math.pi / 5),
                        cy + (rr if k % 2 == 0 else rr * 0.42) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)]
                d.polygon(pts, fill=gold if r.random() < 0.6 else white)
            else:
                rr = r.uniform(3, 6)
                d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=white)
        paperimg = np.asarray(pil)[:, :, ::-1].astype(np.float32)
        # paper sheen: a soft diagonal highlight + gentle crease shading so it reads as a physical sheet
        sheen = 1.0 + 0.10 * np.exp(-(((xx - yy * 0.55) - W * 0.25) / 260.0) ** 2)
        crease = 1.0 - 0.05 * np.abs(np.sin(yy / 180.0 + xx / 900.0))
        self.paper = np.clip(paperimg * (sheen * crease)[..., None], 0, 255).astype(np.uint8)
        # jagged tear line: random walk around the centre, roughened at two scales
        walk = np.cumsum(r.normal(0, 6, H))
        walk -= np.linspace(walk[0], walk[-1], H)
        self.jag = (W * 0.5 + 0.6 * walk + r.normal(0, 3.5, H)).astype(np.float32)
        self.fib = r.uniform(5, 16, H).astype(np.float32)          # white core width per row
        self.X = np.arange(W, dtype=np.float32)[None, :]
        self.rows = np.arange(H)[:, None]

    def apply(self, fr, u_drop, u_rip):
        """u_drop 0..1 = sheet falling in over the old beat; u_rip 0..1 = halves flying apart."""
        if u_rip <= 0:
            e = 1 - (1 - min(1.0, u_drop)) ** 3
            off = int(round((1 - e) * -H + math.sin(min(1.0, u_drop) * math.pi) * 14))
            out = fr.copy()
            if off <= -H:
                return out
            if off >= 0:
                out[off:] = self.paper[:H - off]
            else:
                out[:H + off] = self.paper[-off:]
            return out
        k = u_rip ** 1.7
        dx = k * W * 0.78
        dy = k * 90.0                                   # halves sag as they are pulled away
        jag = self.jag[:, None]
        out = fr.astype(np.float32)
        # soft shadow on the revealed picture next to each torn edge
        dist = np.minimum(np.abs(self.X - (jag - dx)), np.abs(self.X - (jag + dx)))
        out *= (1 - 0.45 * np.exp(-dist / 26.0) * (1 - k))[..., None]
        for sgn in (-1, 1):
            edge = jag + sgn * dx
            src_x = np.clip(self.X - sgn * dx, 0, W - 1).astype(np.int32)
            src_y = np.clip(self.rows - int(dy), 0, H - 1)
            m = (self.X < edge) if sgn < 0 else (self.X > edge)
            m &= (self.rows >= int(dy))
            piece = self.paper[src_y, src_x].astype(np.float32)
            core = (np.abs(self.X - edge) < self.fib[:, None]) & m          # white paper core along the rip
            piece[core] = (piece[core] * 0.25 + np.array([236, 240, 244], np.float32) * 0.75)
            out[m] = piece[m]
        return np.clip(out, 0, 255).astype(np.uint8)


class Snow:
    """Parallax snowfall drawn over the graded footage and UNDER the type (added 2026-12-24).
    Three depth layers: far (tiny, slow, faint), mid, near (big, fast, defocused like a lens
    close-up). Each flake drifts sideways on its own sine sway; the near layer is drawn at half
    resolution and blurred so it reads as out-of-focus foreground, not clip-art dots. Seeded, so
    a re-render is identical. Spec: "snow": true or {"density": 0.6..1.6, "wind": -40..40 px/s};
    per beat "snow": false switches it off for that beat (e.g. indoor panels)."""

    LAYERS = [  # count, radius range, fall speed px/s, alpha, sway px, blur
        (110, (1.2, 2.4), (55, 85), 0.42, 10, 0),
        (55, (2.8, 4.6), (115, 165), 0.62, 22, 0),
        (12, (9.0, 15.0), (250, 330), 0.40, 40, 9),
    ]

    def __init__(self, seed, density=1.0, wind=12.0):
        r = np.random.default_rng(seed)
        self.wind = wind
        self.layers = []
        for n, rad, spd, alpha, sway, blur in self.LAYERS:
            n = max(1, int(n * density))
            self.layers.append(dict(
                x=r.uniform(0, W, n), y=r.uniform(-H * 0.1, H, n), rad=r.uniform(*rad, n),
                spd=r.uniform(*spd, n), ph=r.uniform(0, 2 * math.pi, n), fq=r.uniform(0.25, 0.7, n),
                alpha=alpha, sway=sway, blur=blur))

    def apply(self, fr, t):
        tint = np.array([255, 248, 240], np.float32)   # BGR: a touch cool, matches the grade
        out = fr.astype(np.float32)
        for L in self.layers:
            half = L["blur"] > 0
            sc = 0.5 if half else 1.0
            m = np.zeros((int(H * sc), int(W * sc)), np.float32)
            ys = (L["y"] + L["spd"] * t) % (H * 1.1) - H * 0.05
            xs = (L["x"] + self.wind * t * (L["spd"] / 150) + L["sway"] * np.sin(L["ph"] + 2 * math.pi * L["fq"] * t)) % W
            for x, y, rr in zip(xs, ys, L["rad"]):
                cv2.circle(m, (int(x * sc), int(y * sc)), max(1, int(rr * sc)), 1.0, -1, lineType=cv2.LINE_AA)
            if half:
                m = cv2.GaussianBlur(m, (0, 0), L["blur"] * sc)
                m = m / max(1e-3, m.max()) if m.max() > 0 else m
                m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
            a = (m * L["alpha"])[..., None]
            out = out * (1 - a) + tint * a
        return np.clip(out, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ type layers
def tokens(line):
    out, acc = [], False
    for part in line.split("*"):
        for w in part.split():
            out.append((w, acc))
        acc = not acc
    return out


def fit_size(lines, maxw, hi=176, lo=86, font=ANTON):
    for s in range(hi, lo - 1, -4):
        f = F(font, s)
        if all(tw(f, ln.replace("*", "").upper()) <= maxw for ln in lines):
            return s
    return lo


class El:
    """One animated element: an RGBA patch with a position and an entrance."""

    def __init__(self, img, x, y, delay=0.0, enter="pop", until=None):
        self.img = img
        self.x, self.y = x, y
        self.delay = delay
        self.enter = enter
        self.until = until      # (Dec 15) hide after this many seconds into the beat (state swaps)
        a = np.array(img)
        self.rgb = cv2.cvtColor(a[:, :, :3], cv2.COLOR_RGB2BGR).astype(np.float32)
        self.alpha = a[:, :, 3].astype(np.float32) / 255


def text_row(toks, f, accent, shadow=True, pad=18):
    """Big Anton row: white words; accent words on a solid accent bar."""
    words = [(w, acc) for w, acc in toks]
    sp = tw(f, " ")
    widths = [tw(f, w) for w, _ in words]
    asc, desc = f.getmetrics()
    hgt = asc + desc
    width = sum(widths) + sp * (len(words) - 1) + 2 * pad + 40
    img = Image.new("RGBA", (width + 40, hgt + 2 * pad + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = 20 + pad
    boxes = []
    for (w, acc), ww in zip(words, widths):
        if acc:
            boxes.append((x - 14, 20 + pad - 4 + int(hgt * 0.12), x + ww + 14, 20 + pad + int(hgt * 0.98)))
        x += ww + sp
    if shadow:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        x = 20 + pad
        for (w, acc), ww in zip(words, widths):
            sd.text((x + 5, 20 + pad + 7), w, font=f, fill=(0, 0, 0, 200))
            x += ww + sp
        for b in boxes:
            sd.rectangle([b[0] + 6, b[1] + 8, b[2] + 6, b[3] + 8], fill=(0, 0, 0, 150))
        img = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)), img)
        d = ImageDraw.Draw(img)
    for b in boxes:
        d.rectangle(b, fill=accent + (255,))
    x = 20 + pad
    for (w, acc), ww in zip(words, widths):
        d.text((x, 20 + pad), w, font=f, fill=WHITE)
        x += ww + sp
    return img


def chip(text, color, size=46, font=INTER_XB, fg=WHITE):
    f = F(font, size)
    w = tw(f, text)
    img = Image.new("RGBA", (w + 64, size + 44), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4, 4, w + 56, size + 36], 12, fill=color + (255,))
    d.text((30, (size + 40) // 2), text, font=f, fill=fg, anchor="lm")
    return img


def body_box(lines, size=54, maxw=TEXT_W):
    f = F(INTER_B, size)
    rows = []
    for ln in lines:
        cur = ""
        for w in ln.split():
            t = (cur + " " + w).strip()
            if tw(f, t) > maxw - 70 and cur:
                rows.append(cur)
                cur = w
            else:
                cur = t
        rows.append(cur)
    lh = int(size * 1.3)
    bw = max(tw(f, r) for r in rows) + 70
    img = Image.new("RGBA", (bw + 30, lh * len(rows) + 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, bw, lh * len(rows) + 44], 20, fill=(8, 10, 14, 205))
    y = 22
    for r in rows:
        d.text((35, y), r, font=f, fill=(245, 246, 248))
        y += lh
    return img


def rewrap(lines, maxw, size):
    """Re-break the words so each row fits at `size` (keeps *accent* marks per word).
    (Dec 22) A *highlighted phrase* is wrapped as one unit, so the red bar never splits across
    rows ("YOU / CLAP?"); it only breaks inside if the phrase alone is wider than a row."""
    f = F(ANTON, size)
    units = []
    for ln in lines:
        acc = False
        for part in ln.upper().split("*"):
            ws = part.split()
            if acc and ws:
                units.append([(w, True) for w in ws])
            else:
                units += [[(w, False)] for w in ws]
            acc = not acc
    width = lambda ts: tw(f, " ".join(w for w, _ in ts))
    rows, cur = [], []
    for u in units:
        if width(u) > maxw:                       # phrase too long for any row: fall back to words
            for t in u:
                if cur and width(cur + [t]) > maxw:
                    rows.append(cur)
                    cur = []
                cur = cur + [t]
            continue
        if cur and width(cur + u) > maxw:
            rows.append(cur)
            cur = list(u)
        else:
            cur = cur + u
    rows.append(cur)
    return [" ".join(f"*{w}*" if a else w for w, a in r) for r in rows]


def big_rows(lines, accent, x, y, delay0=0.0, step=0.11, maxw=TEXT_W, hi=176, min_size=None):
    size = fit_size(lines, maxw, hi=hi)
    if min_size and size < min_size:
        lines = rewrap(lines, maxw, min_size)
        size = fit_size(lines, maxw, hi=min_size)
    f = F(ANTON, size)
    els = []
    lh = int(size * 1.08)
    for k, ln in enumerate(lines):
        img = text_row(tokens(ln.upper()), f, accent)
        els.append(El(img, x - 38, y + k * lh - 38, delay0 + k * step, "pop"))
    return els, y + len(lines) * lh


def build_beat(beat, accent, follow, is_last):
    kind = beat.get("kind", "lines")
    els = []
    x, y = SIDE, SAFE_TOP + (150 if kind in ("hook", "end") else 40)
    if beat.get("tag"):
        els.append(El(chip(beat["tag"], accent), x - 4, y, 0.0, "slide"))
        y += 104
    if kind in ("hook", "lines", "end"):
        hi_, min_ = (200 if kind != "lines" else 176), (170 if kind != "lines" else 140)
        rows, y2 = big_rows(beat["lines"], accent, x, y, 0.0 if kind == "hook" else 0.05, hi=hi_, min_size=min_)
        if kind == "end" and beat.get("choices"):
            # (Dec 21) collision guard: the choice chips and the follow line must not touch. Shrink
            # the end headline until the last chip clears the follow line by 24 px.
            need = len(beat["choices"]) * 122 + (110 + 24 if (is_last and follow) else 0)
            while max(y2 + 40, 980) + need > SAFE_BOTTOM and hi_ > 110:
                hi_, min_ = hi_ - 10, min_ - 10
                rows, y2 = big_rows(beat["lines"], accent, x, y, 0.05, hi=hi_, min_size=min_)
        y = y2
        els += rows
        if beat.get("sub"):
            els.append(El(body_box([beat["sub"]], 50), x, y + 24, 0.35, "slide"))
            y += 200
        if kind == "end" and beat.get("choices"):
            yy = max(y + 40, 980)
            if is_last and follow:
                yy = min(yy, SAFE_BOTTOM - 110 - 24 - len(beat["choices"]) * 122 + 18)
            for k, c in enumerate(beat["choices"]):
                col = (RED, BLUE, AMBER)[min(k, 2)]
                els.append(El(chip(c, col, 58), x - 4, yy + k * 122, 0.35 + 0.15 * k, "slide"))
    elif kind == "side":
        col = RED if beat.get("side", "A") == "A" else BLUE
        els.append(El(chip(f"SIDE {beat.get('side', 'A')}", col, 50), x - 4, y, 0.0, "slide"))
        y += 112
        rows, y = big_rows([beat["label"]], col, x, y, 0.08, hi=190)
        els += rows
        els.append(El(body_box(beat["lines"]), x, y + 30, 0.35, "slide"))
    elif kind == "versus":
        # true split screen (added 2026-12-14): SIDE A owns the top half, SIDE B the bottom half,
        # each over its own moving shot, with a VS badge on the diagonal seam. B lands after A.
        bd = beat.get("b_delay", 1.6)
        for k, key in enumerate(("a", "b")):
            side = beat[key]
            col = RED if key == "a" else BLUE
            yy = SAFE_TOP + 10 if key == "a" else VS_SEAM_Y + 120
            d0 = 0.0 if key == "a" else bd
            els.append(El(chip(f"SIDE {key.upper()}", col, 46), x - 4, yy, d0, "slide"))
            yy += 100
            rows, yy = big_rows([side["label"]], col, x, yy, d0 + 0.08, hi=150, maxw=TEXT_W - 40)
            els += rows
            if side.get("line"):
                els.append(El(body_box([side["line"]], 46, maxw=TEXT_W - 40), x, yy + 36, d0 + 0.35, "slide"))
        els.append(El(vs_badge(), W // 2 - 140, VS_SEAM_Y - 95, 0.0, "pop"))
    elif kind == "clock":
        f = F(ANTON, 250)
        t = beat["time"]
        img = Image.new("RGBA", (tw(f, t) + 160, 360), (0, 0, 0, 0))
        glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(glow).text((80, 30), t, font=f, fill=(255, 170, 60, 255))
        img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(22)))
        ImageDraw.Draw(img).text((80, 30), t, font=f, fill=(255, 236, 205))
        els.append(El(img, x - 80, y - 20, 0.0, "pop"))
        y += 340
        if beat.get("lines"):
            rows, y = big_rows(beat["lines"], accent, x, y, 0.25, hi=120)
            els += rows
    elif kind == "timeline":
        els += timeline_rows(beat, accent, x, y)
    elif kind == "meter":
        els += meter_els(beat, accent, x, y)
    elif kind == "checklist":
        els += checklist_els(beat, accent, x, y)
    elif kind == "chat":
        els += chat_els(beat, accent, x, y)
    elif kind == "tag":
        els += tag_els(beat, accent, x, y)
    elif kind == "board":
        els += board_els(beat, accent, x, y)
    elif kind == "request":
        els += request_els(beat, accent, x, y)
    elif kind == "hanger":
        els += hanger_els(beat, accent, x, y)
    elif kind == "scoreboard":
        els += scoreboard_els(beat, accent, x, y)
    elif kind == "odometer":
        els += odometer_els(beat, accent, x, y)
    elif kind == "replay":
        els += replay_els(beat, accent, x, y)
    elif kind == "report":
        els += report_els(beat, accent, x, y)
    elif kind == "strike":
        els += strike_els(beat, accent, x, y)
    elif kind == "flipcal":
        els += flipcal_els(beat, accent, x, y)
    elif kind == "envelope":
        els += envelope_els(beat, accent, x, y)
    elif kind == "route":
        els += route_els(beat, accent, x, y)
    elif kind == "panel":
        import footage  # reuse the typeset receipt / field-card overlays
        pn = beat["panel"]
        if pn.get("style") == "receipt" and pn.get("reveal"):
            els += printing_receipt(beat, accent)
        else:
            canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            footage.render_panel(canvas, beat, tuple(accent))
            bb = canvas.getbbox() or (0, 0, W, H)
            els.append(El(canvas.crop(bb), bb[0], bb[1], 0.0, "slide"))
    if kind == "hook" and beat["t0"] == 0:
        for e in els:  # frame 0 is the thumbnail: everything fully on screen
            e.enter = "none"
            e.delay = 0.0
    if is_last and follow:
        f = F(INTER_B, 44)
        img = Image.new("RGBA", (tw(f, follow) + 70, 96), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([0, 6, tw(f, follow) + 50, 86], 14, fill=(8, 10, 14, 215))
        d.text((25, 46), follow, font=f, fill=(255, 214, 90), anchor="lm")
        els.append(El(img, SIDE, SAFE_BOTTOM - 110, 0.6, "slide"))
    return els


# ------------------------------------------------------------------ scoreboard (Dec 19)
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc",
       "7": "abc", "8": "abcdefg", "9": "abcdfg", " ": ""}


def _seg_polys(x, y, w, h, t):
    """Seven bevelled LED segments for one digit cell (x, y, w, h), stroke thickness t."""
    m = h // 2
    hz = lambda yy: [(x + t * 0.6, yy), (x + t * 1.1, yy - t / 2), (x + w - t * 1.1, yy - t / 2),
                     (x + w - t * 0.6, yy), (x + w - t * 1.1, yy + t / 2), (x + t * 1.1, yy + t / 2)]
    vt = lambda xx, y0, y1: [(xx, y0 + t * 0.6), (xx + t / 2, y0 + t * 1.1), (xx + t / 2, y1 - t * 1.1),
                             (xx, y1 - t * 0.6), (xx - t / 2, y1 - t * 1.1), (xx - t / 2, y0 + t * 1.1)]
    return {"a": hz(y + t / 2), "g": hz(y + m), "d": hz(y + h - t / 2),
            "f": vt(x + t / 2, y, y + m), "b": vt(x + w - t / 2, y, y + m),
            "e": vt(x + t / 2, y + m, y + h), "c": vt(x + w - t / 2, y + m, y + h)}


def led_text(text, h, color, ghost=True):
    """Render a string of digits / ':' as a glowing seven-segment LED readout (RGBA). Unlit
    segments stay faintly visible ('ghost 8s') like a real arena board."""
    w, t, gap = int(h * 0.52), max(6, int(h * 0.13)), int(h * 0.16)
    cells = [(c, w if c != ":" else int(h * 0.22)) for c in text]
    W_ = sum(cw for _, cw in cells) + gap * (len(cells) - 1) + 60
    img = Image.new("RGBA", (W_, h + 60), (0, 0, 0, 0))
    lit = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dg, dl = ImageDraw.Draw(img), ImageDraw.Draw(lit)
    off = tuple(int(c * 0.10) + 7 for c in color) + (255,)
    xx = 30
    for c, cw in cells:
        if c == ":":
            r = t * 0.62
            for yy in (30 + h * 0.3, 30 + h * 0.7):
                dl.ellipse([xx + cw / 2 - r, yy - r, xx + cw / 2 + r, yy + r], fill=color + (255,))
        else:
            polys = _seg_polys(xx, 30, cw, h, t)
            for k, poly in polys.items():
                if k in SEG.get(c, ""):
                    dl.polygon(poly, fill=color + (255,))
                elif ghost:
                    dg.polygon(poly, fill=off)
        xx += cw + gap
    glow = lit.filter(ImageFilter.GaussianBlur(max(4, h // 14)))
    img = Image.alpha_composite(img, glow)
    img = Image.alpha_composite(img, glow)
    core = lit.copy()
    hot = tuple(min(255, int(c + (255 - c) * 0.45)) for c in color)
    ImageDraw.Draw(core)  # brighten the segment cores so they read as light, not paint
    a = np.array(core)
    a[:, :, :3] = np.where(a[:, :, 3:4] > 0, np.array(hot, np.uint8), a[:, :, :3])
    return Image.alpha_composite(img, Image.fromarray(a, "RGBA"))


def _fit_chip(text, color, maxw, hi=50, lo=28):
    for sz in range(hi, lo - 1, -2):
        c = chip(text, color, sz)
        if c.width <= maxw:
            return c
    return chip(text, color, lo)


def scoreboard_board(beat, clock, pw, ph, clock_col):
    home, away = beat["home"].upper(), beat["away"].upper()
    hs, as_ = (str(v) for v in beat.get("score", [0, 0]))
    img = Image.new("RGBA", (pw + 20, ph + 20), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([10, 16, pw + 4, ph + 10], 30, fill=(0, 0, 0, 190))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, pw, ph], 30, fill=(30, 32, 37, 245), outline=(78, 82, 90, 255), width=4)
    d.rounded_rectangle([18, 18, pw - 18, ph - 18], 20, fill=(5, 6, 8, 250))
    for yy in range(26, ph - 22, 6):           # faint LED-matrix scanlines
        d.line([(26, yy), (pw - 26, yy)], fill=(14, 15, 18, 255), width=1)
    clk = led_text(clock, 136, clock_col)
    img.alpha_composite(clk, ((pw - clk.width) // 2, 14))
    f = F(INTER_XB, 30)
    lab = beat.get("period_label", "PERIOD")
    per = led_text(str(beat.get("period", 3)), 54, (255, 176, 64))
    tw_l = tw(f, lab)
    x0 = (pw - tw_l - per.width + 10) // 2
    d = ImageDraw.Draw(img)
    d.text((x0, 222), lab, font=f, fill=(206, 170, 120), anchor="lm")
    img.alpha_composite(per, (x0 + tw_l - 10, 222 - per.height // 2))
    colw = (pw - 36 * 2 - 40) // 2
    for k, (lbl, sc, col) in enumerate(((home, hs, RED), (away, as_, BLUE))):
        cx = 36 + k * (colw + 40)
        c = _fit_chip(lbl, col, colw)
        img.alpha_composite(c, (cx + (colw - c.width) // 2, 268))
        led_c = tuple(min(255, int(v * 0.55 + 255 * 0.45)) for v in col)
        dig = led_text(sc, 200, led_c)
        img.alpha_composite(dig, (cx + (colw - dig.width) // 2, 352))
    return img


def scoreboard_els(beat, accent, x, y):
    """(Dec 19) 'scoreboard' beat: an arena scoreboard (seven-segment LED digits with ghost
    segments, scanlines, bezel) with SIDE A as HOME (red) and SIDE B as AWAY (blue), the score
    the dad is calling, and a game clock that counts down second by second to 0:00. At zero the
    clock flips red, the "final" chip drops under the board. Audio: countdown bleeps on every
    second, rink horn at 0:00 (see audio_plan).
    Spec: {"kind": "scoreboard", "lines": [...], "home": "HOCKEY ONLY", "away": "2ND SPORT",
           "score": [1, 1], "period": 3, "clock_from": 5, "start": 0.6, "final": "YOU BREAK THE TIE",
           "sub": "..."}"""
    els = []
    if beat.get("lines"):
        rows, y = big_rows(beat["lines"], accent, x, y, 0.0, hi=140, min_size=110)
        els += rows
    y += 40
    pw, ph = TEXT_W + 40, 600
    n, s0 = int(beat.get("clock_from", 5)), beat.get("start", 0.6)
    for k in range(n + 1):
        clock = f"0:{n - k:02d}"
        st = 0.1 if k == 0 else s0 + k
        nxt = s0 + k + 1 if k < n else None
        col = (255, 70, 70) if k == n else (255, 176, 64)
        board = scoreboard_board(beat, clock, pw, ph, col)
        els.append(El(board, x - 10, y, st, "slide" if k == 0 else "none", until=nxt))
    zero = s0 + n
    beat["_bleep_at"], beat["_zero_at"] = beat["t0"] + s0 + 1 - 0.02, beat["t0"] + zero
    if beat.get("final"):
        c = chip(beat["final"].upper(), accent, 56)
        els.append(El(c, x - 4, y + ph + 34, zero + 0.08, "pop"))
    if beat.get("sub"):
        els.append(El(body_box([beat["sub"]], 48), x, y + ph + 160, zero + 0.4, "slide"))
    return els


def timeline_row(time, text, lit, accent):
    """One row of a timeline beat: glowing amber Anton timestamp + Inter line on a dark bar.
    lit=False draws the dimmed 'already happened' state."""
    ft, fb = F(ANTON, 112), F(INTER_B, 54)
    tw_t = max(tw(ft, time), tw(ft, "00:00"))
    w = tw_t + tw(fb, text) + 110
    if w > TEXT_W + 60:
        raise ValueError(f"timeline row too wide ({w}px): shorten '{text}'")
    img = Image.new("RGBA", (w + 60, 170), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 14, w, 150], 18, fill=(8, 10, 14, 215 if lit else 150))
    if lit:
        d.rectangle([0, 14, 12, 150], fill=tuple(accent) + (255,))
        glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(glow).text((34, 82), time, font=ft, fill=(255, 170, 60, 255), anchor="lm")
        img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(14)))
        d = ImageDraw.Draw(img)
    d.text((34, 82), time, font=ft, fill=(255, 236, 205) if lit else (150, 140, 128), anchor="lm")
    d.text((34 + tw_t + 40, 84), text, font=fb, fill=WHITE if lit else (150, 154, 160), anchor="lm")
    return img


def _puck(w=118, h=58):
    """Top-down-ish hockey puck: dark rubber disc with a rim highlight and a soft shadow."""
    img = Image.new("RGBA", (w + 40, h + 50), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([22, 30, w + 26, h + 38], fill=(0, 0, 0, 170))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(7)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([20, 22, w + 20, h + 20], h // 2, fill=(18, 18, 20, 255))      # side band
    d.ellipse([20, 10, w + 20, h + 4], fill=(36, 37, 40, 255), outline=(120, 124, 130, 255), width=3)
    d.arc([30, 16, w + 10, h - 4], 200, 330, fill=(190, 194, 200, 200), width=3)        # rim glint
    return img


def meter_els(beat, accent, x, y):
    """(Dec 17) 'meter' beat: a pick-a-side slider. SIDE A label on the left end (red), SIDE B on
    the right end (blue), a red-to-blue ice track with tick marks, and a puck that slides from
    centre, overshoots and settles where the dad lands ("at": 0 = all A, 1 = all B). A pin label
    ("WHERE I LAND" by default) pops under the puck once it settles; optional "sub" box below.
    Audio: glass-plate slide on the release + wood hit on the settle (see audio_plan).
    Spec: {"kind": "meter", "lines": [...], "left": "EQUAL TIME", "right": "SHORTEN IT",
           "at": 0.3, "start": 0.7, "slide": 1.3, "pin": "WHERE I LAND", "sub": "..."}"""
    els = []
    if beat.get("lines"):
        rows, y = big_rows(beat["lines"], accent, x, y, 0.0, hi=150, min_size=120)
        els += rows
    y += 70
    pw = TEXT_W + 40
    base = Image.new("RGBA", (pw + 20, 380), (0, 0, 0, 0))
    d = ImageDraw.Draw(base)
    d.rounded_rectangle([0, 0, pw, 350], 28, fill=(8, 10, 14, 215))
    lt, rt = beat["left"].upper(), beat["right"].upper()
    cl, cr = chip(lt, RED, 50), chip(rt, BLUE, 50)
    base.alpha_composite(cl, (18, 22))
    base.alpha_composite(cr, (pw - cr.width + 2, 22))
    tx0, tx1, ty, th = 80, pw - 80, 245, 46
    ta = np.zeros((th, tx1 - tx0, 4), np.uint8)
    u = np.linspace(0, 1, tx1 - tx0)[None, :, None]
    c0, c1, mid = np.array(RED, np.float32), np.array(BLUE, np.float32), np.array([235, 240, 248], np.float32)
    col = np.where(u < 0.5, c0 + (mid - c0) * (u / 0.5), mid + (c1 - mid) * ((u - 0.5) / 0.5))
    ta[:, :, :3] = np.repeat(col, th, axis=0).astype(np.uint8)
    ta[:, :, 3] = 255
    track = Image.fromarray(ta, "RGBA")
    m = Image.new("L", track.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, track.width - 1, th - 1], th // 2, fill=255)
    track.putalpha(m)
    base.alpha_composite(track, (tx0, ty - th // 2))
    for k in range(5):
        xx = tx0 + int((tx1 - tx0) * k / 4)
        d.rectangle([xx - 4, ty - 58, xx + 4, ty - 32], fill=(220, 224, 230, 230))
    els.append(El(base, x - 10, y, 0.15, "slide"))
    # puck states (El.until swaps), eased out-back from the centre to "at"
    at = max(0.0, min(1.0, float(beat.get("at", 0.5))))
    s0, dur, n = beat.get("start", 0.7), beat.get("slide", 1.3), 16
    pk = _puck(150, 74)
    gx0, gx1, gy = x - 10 + tx0, x - 10 + tx1, y + ty - pk.height // 2 - 8

    def ease(v):
        c1_, c3 = 1.4, 2.4
        return 1 + c3 * (v - 1) ** 3 + c1_ * (v - 1) ** 2

    for k in range(n + 1):
        v = k / n
        p = 0.5 + (at - 0.5) * ease(v)
        px = int(gx0 + (gx1 - gx0) * p) - pk.width // 2
        st = 0.15 if k == 0 else s0 + (k - 1) * dur / n
        nxt = s0 + k * dur / n if k < n else None
        els.append(El(pk, px, gy, st, "pop" if k == 0 else "none", until=nxt))
    settle = s0 + dur
    pin = chip(beat.get("pin", "WHERE I LAND").upper(), accent, 52)
    pcx = int(gx0 + (gx1 - gx0) * at)
    px = max(x - 10, min(x - 10 + pw - pin.width, pcx - pin.width // 2))
    els.append(El(pin, px, y + 300, settle + 0.1, "pop"))
    beat["_slide_at"], beat["_settle_at"] = beat["t0"] + s0, beat["t0"] + settle
    if beat.get("sub"):
        els.append(El(body_box([beat["sub"]], 50), x, y + 440, settle + 0.4, "slide"))
    return els


def _check_mark(size, accent, frac=1.0, seed=0):
    """Hand-drawn check (two strokes, slight wobble) drawn up to `frac` of its length."""
    r = random.Random(seed)
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pts = [(0.10, 0.55), (0.40, 0.86), (0.95, 0.06)]
    pts = [(x * size + r.uniform(-4, 4), y * size + r.uniform(-4, 4)) for x, y in pts]
    segs = [(pts[0], pts[1]), (pts[1], pts[2])]
    lens = [math.dist(a, b) for a, b in segs]
    left = frac * sum(lens)
    for (a, b), ln in zip(segs, lens):
        if left <= 0:
            break
        u = min(1.0, left / ln)
        e = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
        d.line([a, e], fill=tuple(accent) + (255,), width=max(10, size // 7), joint="curve")
        for c in (a, e):
            rr = max(5, size // 14)
            d.ellipse([c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr], fill=tuple(accent) + (255,))
        left -= ln
    return img


def checklist_row(text, state, accent, k):
    """state: 'open' (empty box), 'dim' (stays unchecked, faded), or a 0..1 check-draw fraction."""
    fb = F(INTER_XB, 56)
    box = 92
    w = min(TEXT_W + 40, box + 60 + tw(fb, text) + 50)
    if box + 60 + tw(fb, text) + 50 > TEXT_W + 40:
        raise ValueError(f"checklist row too wide: shorten '{text}'")
    img = Image.new("RGBA", (w + 40, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    dim = state == "dim"
    d.rounded_rectangle([0, 10, w, 140], 18, fill=(246, 241, 228, 120 if dim else 236))   # notebook-paper bar
    d.line([(box + 40, 18), (box + 40, 132)], fill=(226, 54, 66, 90 if dim else 170), width=3)  # margin rule
    d.rounded_rectangle([24, 29, 24 + box, 29 + box], 10, outline=(30, 34, 44, 120 if dim else 255), width=7)
    d.text((box + 64, 75), text, font=fb, fill=(24, 26, 32, 120 if dim else 255), anchor="lm")
    if isinstance(state, float) and state > 0:
        cm = _check_mark(box + 40, accent, state, seed=k)
        img.alpha_composite(cm, (14, 0))
    return img


def checklist_els(beat, accent, x, y):
    """(Dec 18) Field-notebook checklist: rows land one at a time; a checked row's red check
    draws itself in over ~0.25 s (pencil tick SFX, see audio_plan); unchecked rows dim."""
    rows = beat["rows"]
    checked = beat.get("checked", [True] * len(rows))
    t0, step = beat.get("start", 0.4), beat.get("step", 0.85)
    els, ticks = [], []
    if beat.get("title"):
        els.append(El(chip(beat["title"], (30, 34, 44), 46), x - 4, y, 0.0, "slide"))
        y += 104
    gap = 150 if len(rows) <= 5 else 132
    for k, txt in enumerate(rows):
        s = t0 + k * step
        yy = y + k * gap
        if checked[k]:
            frames = [0.0, 0.34, 0.67, 1.0]
            for j, fr_ in enumerate(frames):
                st = s if j == 0 else s + 0.28 + j * 0.07
                nxt = (s + 0.28 + (j + 1) * 0.07) if j + 1 < len(frames) else None
                els.append(El(checklist_row(txt, fr_ if j else "open", accent, k), x - 4, yy, st,
                              "slide" if j == 0 else "none", until=nxt))
            ticks.append(beat["t0"] + s + 0.33)
        else:
            dim_at = t0 + len(rows) * step
            els.append(El(checklist_row(txt, "open", accent, k), x - 4, yy, s, "slide", until=dim_at))
            els.append(El(checklist_row(txt, "dim", accent, k), x - 4, yy, dim_at, "none"))
    beat["_ticks"] = ticks
    if beat.get("lines"):
        yb = y + len(rows) * gap + 30
        rws, _ = big_rows(beat["lines"], accent, x, yb, t0 + len(rows) * step + 0.1, hi=130)
        els += rws
    return els


def timeline_rows(beat, accent, x, y):
    """(Dec 16) 'timeline' beat for the 4 AM Club: timestamps stack down the screen one at a
    time ("rows": [["4:44", "Alarm. Snooze is not an option."], ...]); the newest row is lit
    (glow + accent bar), earlier rows drop to a dimmed state. A clock tick lands on each row
    (see audio_plan). Optional "lines" render as a big caption under the stack.
    Spec: {"kind": "timeline", "rows": [...], "start": 0.2, "step": 1.0, "lines": [...]}"""
    rows = beat["rows"]
    t0, step = beat.get("start", 0.2), beat.get("step", 1.0)
    els, starts = [], []
    gap = 158 if len(rows) <= 5 else 132
    for k, (tm, txt) in enumerate(rows):
        s = t0 + k * step
        starts.append(s)
        nxt = t0 + (k + 1) * step if k + 1 < len(rows) else None
        yy = y + k * gap
        els.append(El(timeline_row(tm, txt, True, accent), x - 4, yy, s, "slide", until=nxt))
        if nxt is not None:
            els.append(El(timeline_row(tm, txt, False, accent), x - 4, yy, nxt, "none"))
    beat["_ticks"] = [beat["t0"] + s for s in starts]
    if beat.get("lines"):
        yb = y + len(rows) * gap + 30
        rws, _ = big_rows(beat["lines"], accent, x, yb, t0 + len(rows) * step, hi=120)
        els += rws
    return els


def printing_receipt(beat, accent):
    """(Dec 15) Animated receipt: the paper slides in empty, line items print one at a time
    (a key-press tick each, see audio_plan), the TOTAL stamps in, then the running SEASON TO DATE
    figure counts up from the previous episode's number to the new one. Spec:
    panel.reveal = {"start": 0.5, "step": 0.75, "count_from": 8514.18, "count_dur": 1.0}.
    Each state is a full panel image shown only until the next one takes over (El.until)."""
    import copy
    import footage
    pn = beat["panel"]
    rv = pn["reveal"]
    n = len(pn["rows"])
    t0, step = rv.get("start", 0.5), rv.get("step", 0.75)
    t_total = t0 + n * step + 0.2
    t_count = t_total + 0.7
    cdur = rv.get("count_dur", 1.0)
    states = []                                     # (start_rel, panel_dict)
    for k in range(n + 1):
        st = copy.deepcopy(pn)
        st.update(upto=k, hide_total=True, hide_running=True)
        states.append((0.0 if k == 0 else t0 + (k - 1) * step + step * 0.5, st))
    st = copy.deepcopy(pn); st.update(hide_running=True); states.append((t_total, st))
    if pn.get("running"):
        lab, final = pn["running"]
        a = float(rv.get("count_from", 0))
        b = float(final.replace("$", "").replace(",", ""))
        steps = 12
        for j in range(steps + 1):
            u = ease_out(j / steps)
            st = copy.deepcopy(pn)
            st["running"] = [lab, final if j == steps else f"${a + (b - a) * u:,.2f}"]
            states.append((t_count + cdur * j / steps, st))
    ticks = [beat["t0"] + s for s, _ in states[1:n + 1]]
    beat["_ticks"] = ticks
    beat["_total_at"] = beat["t0"] + t_total
    beat["_count_at"] = beat["t0"] + t_count
    els = []
    bottom = SAFE_TOP + 400
    for i, (s0, st) in enumerate(states):
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        b2 = dict(beat); b2["panel"] = st
        footage.render_panel(canvas, b2, tuple(accent))
        bb = canvas.getbbox() or (0, 0, W, H)
        nxt = states[i + 1][0] if i + 1 < len(states) else None
        els.append(El(canvas.crop(bb), bb[0], bb[1], s0, "slide" if i == 0 else "none", until=nxt))
        bottom = max(bottom, bb[3])
    if pn.get("running"):   # a red "+$X" stamp pops next to the counter while it rolls
        f = F(ANTON, 96)
        txt = "+" + pn["total"][1]
        img = Image.new("RGBA", (tw(f, txt) + 80, 150), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([10, 10, tw(f, txt) + 60, 140], 16, fill=tuple(accent) + (255,))
        d.text((35, 75), txt, font=f, fill=WHITE, anchor="lm")
        img = img.rotate(-6, expand=True, resample=Image.BICUBIC)
        els.append(El(img, W - SIDE - img.width - 150, min(bottom + 10, SAFE_BOTTOM - img.height), t_count, "pop"))
    return els


# ------------------------------------------------------------------ odometer (Dec 27)
def _odo_strip(cw, ch, f, col):
    """Vertical drum strip 0..9,0 (11 cells) in Anton on a dark drum face with a curved shade."""
    img = Image.new("RGBA", (cw, ch * 11), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for k in range(11):
        d.text((cw // 2, k * ch + ch // 2 + 4), str(k % 10), font=f, fill=col, anchor="mm")
    return img


def _odo_drum_face(cw, ch):
    """Cylinder shading for one drum window: darker at top/bottom, bright band in the middle."""
    a = np.zeros((ch, cw, 4), np.uint8)
    yy = np.linspace(-1, 1, ch)[:, None]
    shade = (np.abs(yy) ** 1.6 * 230).astype(np.uint8)
    a[:, :, 3] = np.repeat(shade, cw, axis=1)
    return Image.fromarray(a, "RGBA")


def odometer_els(beat, accent, x, y):
    """(Dec 27) 'odometer' beat: a mechanical rolling-digit counter (car-odometer drums) for the
    running season total. Each digit is its own drum; the cents drum spins continuously (with
    vertical motion blur when fast) and every higher drum only turns while the drum below it
    rolls 9 -> 0, like the real mechanism. Leading zeros stay dimmed until the value reaches them,
    so crossing a milestone (e.g. $10,000) visibly lights a new drum; at that moment a red stamp
    ("stamp") pops, the music fires its brass fanfare (music.py fanfare_at) and the rink horn
    sounds. A synthesized odometer click ticks every time the tens-of-dollars drum turns.
    Spec: {"kind": "odometer", "label": "SEASON TO DATE", "from": 9855.10, "to": 10174.62,
           "start": 0.5, "roll": 2.4, "milestone": 10000, "stamp": "FIVE DIGITS.", "lines": [...], "sub": "..."}"""
    els = []
    if beat.get("lines"):
        rows, y = big_rows(beat["lines"], accent, x, y, 0.0, hi=150, min_size=118)
        els += rows
    y += 40
    a, b = float(beat["from"]), float(beat["to"])
    nint = len(str(int(max(a, b))))
    exps = list(range(nint + 1, -1, -1))           # exponents in cents: 10^(nint+1) .. 10^0
    cw, ch, gap = 92, 170, 8
    f = F(ANTON, 150)
    groups = []                                    # (kind, exp) left to right incl. comma / dot
    for k, e in enumerate(exps):
        groups.append(("d", e))
        dollars_exp = e - 2
        if dollars_exp == 3:
            groups.append(("sep", ","))
        if e == 2:
            groups.append(("sep", "."))
    sep_w = 46
    dw = sum(cw + gap if g[0] == "d" else sep_w for g in groups)
    pw = dw + 120
    ph = ch + 150
    base = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    d = ImageDraw.Draw(base)
    d.rounded_rectangle([0, 0, pw - 1, ph - 1], 26, fill=(10, 12, 16, 228), outline=(70, 76, 86, 255), width=3)
    lab = beat.get("label", "SEASON TO DATE").upper()
    d.text((34, 40), lab, font=F(INTER_XB, 40), fill=(255, 214, 90), anchor="lm")
    d.text((34, ph - 32), "$", font=F(INTER_XB, 34), fill=(170, 176, 186), anchor="lm")
    gx = 60
    cells = []
    for g in groups:
        if g[0] == "d":
            d.rounded_rectangle([gx, 78, gx + cw, 78 + ch], 10, fill=(236, 232, 222, 255) if g[1] < 2 else (24, 26, 30, 255))
            cells.append((gx, g[1]))
            gx += cw + gap
        else:
            d.text((gx + sep_w // 2 - 4, 78 + ch - 20), g[1], font=F(ANTON, 90), fill=WHITE, anchor="ms")
            gx += sep_w
    if x - 10 + pw > W - SIDE:
        raise ValueError(f"odometer too wide ({pw}px)")
    els.append(El(base, x - 10, y, 0.1, "slide"))
    strip_w = _odo_strip(cw, ch, f, (250, 250, 250, 255))
    strip_dim = _odo_strip(cw, ch, f, (95, 98, 105, 255))
    strip_cents = _odo_strip(cw, ch, f, (20, 20, 24, 255))
    face = _odo_drum_face(cw, ch)
    s0, roll = beat.get("start", 0.5), beat.get("roll", 2.4)
    fps_s = 20

    def ease(u):
        u = min(1.0, max(0.0, u))
        return 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2

    def val(u):
        return a + (b - a) * ease(u)

    def drum_positions(vc):
        """Real odometer cascade: the cents drum turns continuously; drum e turns only while drum
        e-1 is rolling from 9 to 0, i.e. the carry fraction passes up through every drum showing 9."""
        pos, carry = {}, 0.0
        for e in range(0, max(exps) + 1):
            if e == 0:
                p = vc % 10
                pos[0] = p
                carry = max(0.0, p - 9)
                continue
            dgt = math.floor(vc / 10 ** e) % 10
            pos[e] = dgt + carry
            carry = carry if dgt == 9 else 0.0
        return pos

    n = int(roll * fps_s)
    prev = None
    mil = beat.get("milestone")
    t_mil = None
    for j in range(n + 1):
        u = j / n
        v = val(u)
        vc = round(v * 100, 4)
        speed_vc = abs(val(min(1, u + 1 / n)) - v) * 100
        row = Image.new("RGBA", (dw, ch), (0, 0, 0, 0))
        dp = drum_positions(vc)
        for cx, e in cells:
            p = dp[e]
            lead_zero = 10 ** e > vc and e > 2
            strip = strip_cents if e < 2 else (strip_dim if lead_zero else strip_w)
            off = int(round(p * ch)) % (10 * ch)
            cell = strip.crop((0, off, cw, off + ch))
            sp = speed_vc / 10 ** e * ch       # px per state
            if sp > 6 and j < n:
                arr = np.array(cell)
                k_ = int(min(61, sp * 0.5)) | 1
                arr = cv2.blur(arr, (1, k_))
                cell = Image.fromarray(arr, "RGBA")
            cell = Image.alpha_composite(cell, face)
            row.alpha_composite(cell, (cx - 60, 0))
        st = 0.1 if j == 0 else s0 + (j - 1) * roll / n
        nxt = s0 + j * roll / n if j < n else None
        els.append(El(row, x - 10 + 60, y + 78, st, "slide" if j == 0 else "none", until=nxt))
        if mil is not None and t_mil is None and prev is not None and prev < mil <= v:
            t_mil = st
        prev = v
    # click every time the tens-of-dollars drum turns (thinned to >= 45 ms apart, max 26)
    clicks, last = [], -1
    for j in range(1, 401):
        u0, u1 = (j - 1) / 400, j / 400
        if math.floor(val(u1) / 10) != math.floor(val(u0) / 10):
            tt = s0 + u1 * roll
            if tt - last >= 0.045:
                clicks.append(beat["t0"] + tt)
                last = tt
    beat["_odo_clicks"] = clicks[:26]
    beat["_odo_end"] = beat["t0"] + s0 + roll
    stamp_at = t_mil if t_mil is not None else s0 + roll
    if t_mil is not None:
        beat["_odo_mil"] = beat["t0"] + t_mil
    if beat.get("stamp"):
        fS = F(ANTON, 92)
        txt = beat["stamp"].upper()
        img = Image.new("RGBA", (tw(fS, txt) + 90, 160), (0, 0, 0, 0))
        dd = ImageDraw.Draw(img)
        dd.rounded_rectangle([10, 10, tw(fS, txt) + 70, 150], 16, fill=tuple(accent) + (255,), outline=WHITE, width=5)
        dd.text((40, 80), txt, font=fS, fill=WHITE, anchor="lm")
        img = img.rotate(5, expand=True, resample=Image.BICUBIC)
        els.append(El(img, x + 10, y + ph + 26, stamp_at + 0.05, "pop"))
    if beat.get("sub"):
        els.append(El(body_box([beat["sub"]], 48), x, y + ph + 220, s0 + roll + 0.35, "slide"))
    return els


VS_SEAM_Y = 930          # seam height at the centre of the frame (versus beats)
VS_TILT = 120            # seam drops this many px from left to right


def vs_badge():
    """Round 'VS' badge: white ring, dark centre, Anton type."""
    S = 190
    img = Image.new("RGBA", (S + 40, S + 40), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([26, 30, S + 26, S + 30], fill=(0, 0, 0, 170))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(img)
    d.ellipse([20, 20, S + 20, S + 20], fill=(255, 255, 255, 255))
    d.ellipse([32, 32, S + 8, S + 8], fill=(14, 16, 22, 255))
    d.text((20 + S // 2, 20 + S // 2 + 4), "VS", font=F(ANTON, 92), fill=WHITE, anchor="mm")
    return img


_vs_cache = {}


def vs_compose(fa, fb, t_rel):
    """Diagonal split: fa (shifted up) above the seam, fb (shifted down) below. The seam wipes
    in from the side over the first 0.3 s; each half gets a faint team-colour tint."""
    if "mask" not in _vs_cache:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        seam = VS_SEAM_Y - VS_TILT / 2 + VS_TILT * xx / W
        _vs_cache["dist"] = yy - seam                      # <0 above the seam
    dist = _vs_cache["dist"]
    up = np.float32([[1, 0, 0], [0, 1, -H * 0.22]])
    dn = np.float32([[1, 0, 0], [0, 1, H * 0.22]])
    a = cv2.warpAffine(fa, up, (W, H), borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    b = cv2.warpAffine(fb, dn, (W, H), borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    a = a * 0.9 + np.float32([20, 22, 70]) * 0.1           # BGR: warm/red cast on A
    b = b * 0.9 + np.float32([80, 40, 18]) * 0.1           # cool/blue cast on B
    wipe = ease_out(t_rel / 0.3)
    m = np.clip(0.5 - dist / 2.0, 0, 1)[:, :, None]       # 1 above seam (antialiased)
    if wipe < 1:                                           # B slides in from the right
        xx = np.arange(W, dtype=np.float32)[None, :, None]
        m = np.maximum(m, (xx < W * (1 - wipe)).astype(np.float32))
    out = a * m + b * (1 - m)
    # seam: red band above, blue band below, bright white core (drawn before the grade, so strong)
    red_b = np.clip(1 - np.abs(dist + 14) / 10, 0, 1)[:, :, None]
    blu_b = np.clip(1 - np.abs(dist - 14) / 10, 0, 1)[:, :, None]
    core = np.clip(1 - np.abs(dist) / 5, 0, 1)[:, :, None]
    out = out * (1 - red_b) + np.float32(RED[::-1]) * red_b
    out = out * (1 - blu_b) + np.float32(BLUE[::-1]) * blu_b
    out = out * (1 - core) + 255 * core
    return np.clip(out, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ chat (Dec 20)
def _bubble(text, me, accent, sender=None, maxw=700):
    f = F(INTER_B, 60)
    fs = F(INTER_XB, 34)
    rows, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if tw(f, t) > maxw - 80 and cur:
            rows.append(cur)
            cur = w
        else:
            cur = t
    rows.append(cur)
    lh = 76
    bw = max(tw(f, r) for r in rows) + 80
    if sender and not me:
        bw = max(bw, tw(fs, sender.upper()) + 72)
    top = 50 if (sender and not me) else 0
    bh = top + lh * len(rows) + 44
    img = Image.new("RGBA", (bw + 40, bh + 40), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([10, 16, bw + 10, bh + 16], 34, fill=(0, 0, 0, 150))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(img)
    fill = accent + (255,) if me else (238, 240, 244, 250)
    d.rounded_rectangle([4, 4, bw, bh], 34, fill=fill)
    # little tail at the bottom corner
    if me:
        d.polygon([(bw - 30, bh - 6), (bw + 14, bh + 8), (bw - 4, bh - 34)], fill=fill)
    else:
        d.polygon([(30, bh - 6), (-6 + 10, bh + 8), (8, bh - 34)], fill=fill)
    y = 26
    if top:
        d.text((36, y - 2), sender.upper(), font=fs, fill=(150, 30, 40))
        y += top
    for r in rows:
        d.text((36, y), r, font=f, fill=WHITE if me else (18, 20, 26))
        y += lh
    return img


def _typing(me, accent, phase):
    img = Image.new("RGBA", (190, 104), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4, 4, 180, 96], 40, fill=(accent + (235,)) if me else (238, 240, 244, 235))
    for k in range(3):
        lift = 10 if k == phase % 3 else 0
        c = (255, 255, 255, 255) if me else (120, 124, 134, 255)
        d.ellipse([40 + k * 40, 38 - lift, 62 + k * 40, 60 - lift], fill=c)
    return img


def chat_els(beat, accent, x, y):
    """(Dec 20) group-chat beat: a header chip, then message bubbles land one at a time, each
    preceded by a bouncing three-dot typing indicator; "me" bubbles are accent-red on the right,
    everyone else light on the left with the sender's role in small caps (never real names).
    A soft message pop SFX lands on each bubble (audio_plan). Optional big "lines" after.
    Spec: {"kind": "chat", "title": "TEAM CHAT", "msgs": [["Coach", "text"], ["me", "text"]],
           "start": 0.3, "step": 1.2, "lines": [...]}"""
    msgs = beat["msgs"]
    t0, step = beat.get("start", 0.3), beat.get("step", 1.2)
    els, pops = [], []
    if beat.get("title"):
        els.append(El(chip(beat["title"], (30, 34, 44), 44), x - 4, y, 0.0, "slide"))
        y += 110
    right = x + TEXT_W
    for k, (who, text) in enumerate(msgs):
        me = who.lower() == "me"
        s = t0 + k * step
        b = _bubble(text, me, accent, None if me else who, maxw=TEXT_W - 40)
        bx = right - b.width + 20 if me else x - 10
        typing_on = max(0.0, s - 0.5)
        for ph in range(3):
            tx = right - 190 + 20 if me else x - 10
            els.append(El(_typing(me, accent, ph), tx, y, typing_on + ph * 0.16,
                          "pop" if ph == 0 else "none", until=typing_on + (ph + 1) * 0.16 if ph < 2 else s))
        els.append(El(b, bx, y, s, "pop"))
        pops.append(beat["t0"] + s)
        y += b.height - 6
    beat["_pops"] = pops
    if beat.get("lines"):
        rws, _ = big_rows(beat["lines"], accent, x, y + 24, t0 + len(msgs) * step - 0.2, hi=130)
        els += rws
    return els


# ------------------------------------------------------------------ gift tag (Dec 21)
MONO_B = os.path.expanduser("~/fonts/jbm/fonts/ttf/JetBrainsMono-Bold.ttf")


def _gift_tag(beat, accent):
    """Kraft-paper tag with clipped top corners, punched hole, red string up to a tape strip."""
    tw_, th_ = 840, 250 + 112 * len(beat.get("rows", [])) + (96 if beat.get("note") else 24)
    string = 150
    cw, ch_ = 1180, string + th_ + 60
    img = Image.new("RGBA", (cw, ch_), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = cw // 2
    x0, y0 = cx - tw_ // 2, string
    cut = 90
    poly = [(x0 + cut, y0), (x0 + tw_ - cut, y0), (x0 + tw_, y0 + cut), (x0 + tw_, y0 + th_),
            (x0, y0 + th_), (x0, y0 + cut)]
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon([(px + 14, py + 18) for px, py in poly], fill=(0, 0, 0, 150))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d.polygon(poly, fill=(214, 186, 140, 255))
    rnd = random.Random(7)   # paper fibre speckle
    for _ in range(900):
        px, py = rnd.randint(x0 + 10, x0 + tw_ - 10), rnd.randint(y0 + 10, y0 + th_ - 10)
        v = rnd.randint(-26, 18)
        d.point((px, py), fill=(214 + v, 186 + v, 140 + v, 255))
    d.line([(x0 + 26, y0 + th_ - 26), (x0 + tw_ - 26, y0 + th_ - 26)], fill=(180, 150, 104, 255), width=3)
    hy = y0 + 58
    d.ellipse([cx - 22, hy - 22, cx + 22, hy + 22], fill=(150, 120, 80, 255))
    d.ellipse([cx - 15, hy - 15, cx + 15, hy + 15], fill=(0, 0, 0, 0))
    d.line([(cx, 14), (cx - 6, hy - 8)], fill=tuple(accent) + (255,), width=7)
    d.line([(cx - 6, hy - 8), (cx + 10, hy + 16)], fill=tuple(int(c * 0.7) for c in accent) + (255,), width=6)
    tape = Image.new("RGBA", (170, 54), (236, 232, 214, 225))
    tape = tape.rotate(-4, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(tape, (cx - tape.width // 2, 0))
    ink = (34, 28, 22, 255)
    yy = y0 + 104
    f_to = F(ANTON, 100)
    d.text((x0 + 56, yy), beat.get("to", "TO:").upper(), font=f_to, fill=ink)
    yy += 140
    fm, fmb = F(MONO_B, 58), F(MONO_B, 64)
    for lab, val in beat.get("rows", []):
        lab, val = lab.upper(), str(val).upper()
        lw_, vw_ = tw(fm, lab), tw(fmb, val)
        d.text((x0 + 56, yy), lab, font=fm, fill=ink)
        dots_x0, dots_x1 = x0 + 56 + lw_ + 18, x0 + tw_ - 56 - vw_ - 18
        for dx_ in range(dots_x0, max(dots_x0, dots_x1), 22):
            d.ellipse([dx_, yy + 46, dx_ + 7, yy + 53], fill=(120, 96, 66, 255))
        d.text((x0 + tw_ - 56 - vw_, yy - 2), val, font=fmb, fill=tuple(int(c * 0.82) for c in accent) + (255,))
        yy += 112
    if beat.get("note"):
        fn = F(INTER_B, 44)
        d.text((x0 + 56, yy + 8), beat["note"], font=fn, fill=(70, 56, 40, 255))
    return img, (cx, 14)


def tag_els(beat, accent, x, y):
    """(Dec 21) gift-tag beat: drops in from above on its string, swings and settles (damped
    pendulum), then holds. Frames are pre-rotated around the tape strip and swapped with El.until."""
    els = []
    if beat.get("lines"):
        rows, y = big_rows(beat["lines"], accent, x, y, 0.0, hi=140, min_size=110)
        els += rows
        y += 80
    tag, (pvx, pvy) = _gift_tag(beat, accent)
    s0 = beat.get("start", 0.3)
    swing, n, amp = 1.9, 22, 11.0
    cx_screen = x + TEXT_W // 2
    for k in range(n + 1):
        t = k * swing / n
        ang = amp * math.exp(-t / 0.55) * math.cos(2 * math.pi * t / 0.95) if k < n else 0.0
        drop = int(-320 * (1 - ease_out(min(1.0, t / 0.28))))
        fr_ = tag.rotate(ang, center=(pvx, pvy), resample=Image.BICUBIC)
        st = s0 + t
        nxt = s0 + (k + 1) * swing / n if k < n else None
        els.append(El(fr_, cx_screen - pvx, y + drop, st, "none", until=nxt))
    beat["_tag_drop"], beat["_tag_settle"] = beat["t0"] + s0, beat["t0"] + s0 + 0.55
    return els


# ------------------------------------------------------------------ door hanger (Dec 26)
def _hanger_face(side, accent, hw=600, hh=940):
    """One face of an original hotel door hanger: tall card with rounded corners, a knob hole with
    a slit at the top (a brass knob drawn through it), small kicker, huge Anton words, a sub line.
    No hotel name, logo or brand colours - generic 'do not disturb' object, our own type."""
    col = tuple(side.get("color", accent))
    pad = 30
    img = Image.new("RGBA", (hw + 2 * pad, hh + 2 * pad + 20), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([pad + 14, pad + 22, pad + hw + 14, pad + hh + 22], 44, fill=(0, 0, 0, 160))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(img)
    x0, y0 = pad, pad
    d.rounded_rectangle([x0, y0, x0 + hw, y0 + hh], 44, fill=col + (255,))
    # subtle card-stock sheen: lighter top band, darker foot
    sheen = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sheen)
    for k in range(60):
        sd.line([(x0 + 10, y0 + 40 + k * 4), (x0 + hw - 10, y0 + 40 + k * 4)], fill=(255, 255, 255, max(0, 22 - k // 3)))
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([x0, y0, x0 + hw, y0 + hh], 44, fill=255)
    img.paste(Image.alpha_composite(img, sheen), (0, 0), mask)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0 + 22, y0 + 22, x0 + hw - 22, y0 + hh - 22], 30, outline=(255, 255, 255, 120), width=4)
    cx = x0 + hw // 2
    hy, hr = y0 + 120, 66
    # brass knob seen through the hole
    for r_ in range(hr, 0, -2):
        v = int(150 + 90 * (1 - r_ / hr))
        d.ellipse([cx - r_, hy - r_, cx + r_, hy + r_], fill=(v, int(v * 0.78), int(v * 0.36), 255))
    d.ellipse([cx - hr, hy - hr, cx + hr, hy + hr], outline=(40, 30, 20, 255), width=5)
    d.ellipse([cx - 18, hy - 32, cx + 6, hy - 14], fill=(255, 246, 210, 200))
    d.polygon([(cx - 10, hy + hr - 4), (cx + 10, hy + hr - 4), (cx + 4, hy + hr + 64), (cx - 4, hy + hr + 64)], fill=(28, 22, 18, 255))
    yy = hy + hr + 92
    if side.get("top"):
        ft = F(INTER_XB, 46)
        t_ = side["top"].upper()
        d.text((cx - tw(ft, t_) // 2, yy), t_, font=ft, fill=(255, 255, 255, 235))
        yy += 84
    big = [w for w in side.get("big", [])]
    maxw = hw - 90
    size = 150
    while size > 70 and any(tw(F(ANTON, size), w.upper()) > maxw for w in big):
        size -= 4
    fb = F(ANTON, size)
    for w in big:
        w = w.upper()
        d.text((cx - tw(fb, w) // 2 + 4, yy + 5), w, font=fb, fill=(0, 0, 0, 90))
        d.text((cx - tw(fb, w) // 2, yy), w, font=fb, fill=WHITE + (255,))
        yy += int(size * 1.08)
    if side.get("sub"):
        fs = F(INTER_B, 38)
        words, cur, out = side["sub"].split(), "", []
        for w in words:
            t_ = (cur + " " + w).strip()
            if tw(fs, t_) > maxw and cur:
                out.append(cur); cur = w
            else:
                cur = t_
        out.append(cur)
        yy = max(yy + 20, y0 + hh - 60 - 52 * len(out))
        for ln in out:
            d.text((cx - tw(fs, ln) // 2, yy), ln, font=fs, fill=(255, 255, 255, 225))
            yy += 52
    return img, (cx, hy)


def hanger_els(beat, accent, x, y):
    """(Dec 26) door-hanger beat: an original hotel 'do not disturb' style hanger drops onto the
    knob and swings to rest showing side A; at "flip_at" a knock lands and the card flips over
    (horizontal squash through edge-on, card darkening as it turns) to side B, then settles with a
    small swing. Pick-a-side for hotel / tournament dilemmas.
    {"kind": "hanger", "a": {"top", "big": [...], "sub"}, "b": {...}, "flip_at": 3.0, "start": 0.3, "lines": [...]}"""
    els = []
    if beat.get("lines"):
        rows, y = big_rows(beat["lines"], accent, x, y, 0.0, hi=120, min_size=96)
        els += rows
        y += 30
    room = SAFE_BOTTOM + 40 - y
    hh = int(min(940, room - 80))
    hw = int(hh * 0.64)
    A = dict(beat["a"]); B = dict(beat["b"])
    A.setdefault("color", list(accent)); B.setdefault("color", list(BLUE))
    fa, (pvx, pvy) = _hanger_face(A, accent, hw, hh)
    fb, _ = _hanger_face(B, accent, hw, hh)
    cx_screen = x + TEXT_W // 2 + 20
    s0 = beat.get("start", 0.3)
    flip_at = beat.get("flip_at", 3.0)
    dur = beat["t1"] - beat["t0"]
    frames = []   # (t, image)
    swing, n, amp = 1.6, 18, 9.0
    for k in range(n + 1):     # drop + damped swing on side A
        t = k * swing / n
        ang = amp * math.exp(-t / 0.5) * math.cos(2 * math.pi * t / 0.9) if k < n else 0.0
        drop = int(-360 * (1 - ease_out(min(1.0, t / 0.26))))
        frames.append((s0 + t, fa.rotate(ang, center=(pvx, pvy), resample=Image.BICUBIC), drop))
    fl, nf = 0.42, 12          # the flip
    for k in range(nf + 1):
        u = k / nf
        sx = abs(math.cos(math.pi * u))
        face = fa if u < 0.5 else fb
        wq = max(6, int(face.width * sx))
        sq = face.resize((wq, face.height), Image.BICUBIC)
        shade = int(120 * (1 - sx))
        if shade:
            dark = Image.new("RGBA", sq.size, (0, 0, 0, shade))
            sq = Image.composite(Image.alpha_composite(sq, dark), sq, sq.split()[3])
        can = Image.new("RGBA", face.size, (0, 0, 0, 0))
        can.alpha_composite(sq, ((face.width - wq) // 2, 0))
        frames.append((flip_at + u * fl, can, int(-26 * math.sin(math.pi * u))))
    n2 = 10                    # settle on side B
    for k in range(1, n2 + 1):
        t = k * 0.9 / n2
        ang = 5.0 * math.exp(-t / 0.4) * math.sin(2 * math.pi * t / 0.8) if k < n2 else 0.0
        frames.append((flip_at + fl + t, fb.rotate(ang, center=(pvx, pvy), resample=Image.BICUBIC), 0))
    for j, (st, im, dy) in enumerate(frames):
        nxt = frames[j + 1][0] if j + 1 < len(frames) else None
        if st >= dur:
            break
        els.append(El(im, cx_screen - pvx, y + dy, st, "none", until=nxt))
    beat["_hang_drop"] = beat["t0"] + s0 + 0.22
    beat["_hang_knock"] = beat["t0"] + flip_at - 0.62
    beat["_hang_flip"] = beat["t0"] + flip_at
    return els


# ------------------------------------------------------------------ payment request (Dec 23)
def _request_card(beat, accent, paid, show_buttons):
    """Original payment-request card (no real app name, logo or colours): avatar initials, who is
    asking (a role, never a name), a huge amount, the memo, a paid-so-far bar and PAY / DECLINE."""
    cw = TEXT_W + 40
    of = beat.get("of", 14)
    ink, grey = (20, 22, 28), (118, 122, 132)
    ch_ = 700 + (150 if beat.get("buttons") else 0)
    img = Image.new("RGBA", (cw + 40, ch_ + 40), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([12, 20, cw + 12, ch_ + 20], 44, fill=(0, 0, 0, 170))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4, 4, cw, ch_], 44, fill=(246, 247, 250, 252))
    # header: avatar + who
    who = beat.get("from", "TEAM PARENT").upper()
    ini = "".join(w[0] for w in who.split()[:2])
    d.ellipse([44, 40, 140, 136], fill=tuple(accent) + (255,))
    d.text((92, 88), ini, font=F(INTER_XB, 40), fill=WHITE, anchor="mm")
    d.text((166, 46), "PAYMENT REQUEST", font=F(INTER_XB, 30), fill=grey)
    d.text((166, 82), who, font=F(INTER_XB, 44), fill=ink)
    # amount + memo
    fa = F(ANTON, 190)
    d.text((44, 150), beat.get("amount", "$25.00"), font=fa, fill=ink)
    d.text((48, 400), beat.get("memo", ""), font=F(INTER_B, 50), fill=(60, 64, 74))
    # paid-so-far bar
    fm = F(MONO_B, 40)
    lab = f"PAID  {paid} OF {of}"
    d.text((48, 492), lab, font=fm, fill=ink)
    if beat.get("bar_note"):
        d.text((cw - 44, 498), beat["bar_note"].upper(), font=F(INTER_XB, 32), fill=grey, anchor="ra")
    bx0, bx1, by = 48, cw - 44, 568
    d.rounded_rectangle([bx0, by, bx1, by + 44], 22, fill=(218, 221, 228))
    fill_w = int((bx1 - bx0) * paid / max(1, of))
    if fill_w > 44:
        d.rounded_rectangle([bx0, by, bx0 + fill_w, by + 44], 22, fill=tuple(accent) + (255,))
    for k in range(1, of):   # one notch per family
        xx = bx0 + int((bx1 - bx0) * k / of)
        d.line([(xx, by + 8), (xx, by + 36)], fill=(255, 255, 255, 120), width=2)
    if beat.get("buttons"):
        # buttons sit greyed-out while the bar fills (no empty card), then light up as the two sides
        bw = (cw - 44 * 2 - 30) // 2
        yb = 660
        l, r = beat["buttons"][:2]
        ca = tuple(accent) if show_buttons else (214, 200, 202)
        cb = BLUE if show_buttons else (196, 204, 222)
        d.rounded_rectangle([44, yb, 44 + bw, yb + 120], 60, fill=ca + (255,))
        d.text((44 + bw // 2, yb + 60), l.upper(), font=F(ANTON, 72), fill=WHITE, anchor="mm")
        d.rounded_rectangle([74 + bw, yb, 74 + 2 * bw, yb + 120], 60, outline=cb + (255,), width=6, fill=(255, 255, 255, 255))
        d.text((74 + bw + bw // 2, yb + 60), r.upper(), font=F(ANTON, 72), fill=cb, anchor="mm")
    return img


def request_els(beat, accent, x, y):
    """(Dec 23) payment-request beat: big optional lines, then an original request card pops in
    (bell-notification SFX), the PAID bar ticks up family by family from paid[0] to paid[1]
    (a soft pop per family), and the PAY / DECLINE buttons land last as the two sides.
    Spec: {"kind": "request", "from": "TEAM PARENT", "amount": "$25.00", "memo": "Coach's gift. Due Fri.",
           "paid": [5, 11], "of": 14, "bar_note": "3 days left", "buttons": ["PAY", "DECLINE"],
           "start": 0.3, "step": 0.28, "lines": [...]}"""
    els = []
    if beat.get("lines"):
        rows, y = big_rows(beat["lines"], accent, x, y, 0.0, hi=130, min_size=104)
        els += rows
        y += 40
    p0, p1 = beat.get("paid", [0, 0])
    s0, step = beat.get("start", 0.3), beat.get("step", 0.28)
    n = max(0, p1 - p0)
    btn_at = s0 + 0.5 + n * step + 0.25
    ticks = []
    cx = x - 20
    for k in range(n + 1):
        st = s0 if k == 0 else s0 + 0.5 + k * step
        nxt = s0 + 0.5 + (k + 1) * step if k < n else btn_at
        els.append(El(_request_card(beat, accent, p0 + k, False), cx, y, st, "pop" if k == 0 else "none", until=nxt))
        if k:
            ticks.append(beat["t0"] + st)
    els.append(El(_request_card(beat, accent, p1, True), cx, y, btn_at, "none"))   # buttons light up
    beat["_req_at"], beat["_req_ticks"], beat["_req_btn"] = beat["t0"] + s0, ticks, beat["t0"] + btn_at
    return els


MARKER = os.path.join(HERE, "fonts", "PermanentMarker-Regular.ttf")
INK = (30, 34, 44)


def _board_base(beat, accent, bw, bh, colx):
    """(Dec 22) Coach's dry-erase board: aluminium frame, off-white surface with erased-play
    ghosts and a faint rink diagram, marker title and two column headers."""
    img = Image.new("RGBA", (bw + 30, bh + 40), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([14, 22, bw + 14, bh + 22], 22, fill=(0, 0, 0, 170))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, bw, bh], 22, fill=(178, 184, 192, 255))          # aluminium frame
    d.rounded_rectangle([3, 3, bw - 3, bh - 3], 20, outline=(222, 226, 232, 255), width=3)
    d.rounded_rectangle([20, 20, bw - 20, bh - 20], 12, fill=(244, 245, 241, 255))  # board surface
    # ghosts of old plays that were never quite erased + a faint rink diagram
    ghost = Image.new("RGBA", img.size, (0, 0, 0, 0))
    g = ImageDraw.Draw(ghost)
    r = random.Random(beat.get("seed", 22))
    for _ in range(9):
        gx, gy = r.randint(60, bw - 120), r.randint(170, bh - 120)
        if r.random() < 0.5:
            g.line([(gx, gy), (gx + 56, gy + 56)], fill=(90, 96, 110, 34), width=9)
            g.line([(gx + 56, gy), (gx, gy + 56)], fill=(90, 96, 110, 34), width=9)
        else:
            g.ellipse([gx, gy, gx + 60, gy + 60], outline=(90, 96, 110, 30), width=8)
        g.line([(gx + 30, gy + 30), (gx + r.randint(-180, 180), gy + r.randint(-120, 120))], fill=(90, 96, 110, 22), width=6)
    m = 60
    g.rounded_rectangle([m, 140, bw - m, bh - 40], 120, outline=(40, 90, 200, 40), width=6)
    cyy = (140 + bh - 40) // 2
    g.line([(m, cyy), (bw - m, cyy)], fill=(210, 40, 50, 44), width=8)
    for dy in (-(bh // 5), bh // 5):
        g.line([(m, cyy + dy), (bw - m, cyy + dy)], fill=(40, 90, 200, 38), width=8)
    g.ellipse([bw // 2 - 90, cyy - 90, bw // 2 + 90, cyy + 90], outline=(40, 90, 200, 36), width=5)
    img.alpha_composite(ghost.filter(ImageFilter.GaussianBlur(1.6)))
    d = ImageDraw.Draw(img)
    for k in range(6):   # marker tray shadow line at the bottom of the frame
        d.line([(40, bh - 6 + k), (bw - 40, bh - 6 + k)], fill=(150, 156, 164, 255))
    ft = F(MARKER, 74)
    d.text((56, 44), beat.get("title", "THE HOUSE VOTE"), font=ft, fill=INK)
    fh = F(MARKER, 60)
    cols = beat.get("cols", ["A", "B"])
    blue = BLUE
    for k, (cx, col) in enumerate(zip(colx, cols)):
        c = tuple(accent) if k == 0 else blue
        d.text((cx, 196), col, font=fh, fill=c, anchor="mm")
        d.line([(cx - tw(fh, col) // 2 - 6, 236), (cx + tw(fh, col) // 2 + 6, 240)], fill=c, width=5)
    d.line([(colx[0] - 150, 160), (colx[0] - 150, bh - 60)], fill=(30, 34, 44, 150), width=4)
    d.line([((colx[0] + colx[1]) // 2, 160), ((colx[0] + colx[1]) // 2 + 4, bh - 60)], fill=(30, 34, 44, 150), width=4)
    return img


def _marker_mark(kind, color, size, frac, seed):
    """Hand-drawn marker X (two strokes) or O (one loop) drawn up to `frac` of its length."""
    r = random.Random(seed)
    img = Image.new("RGBA", (size + 20, size + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    wdt = max(10, size // 8)
    col = tuple(color) + (255,)
    if kind == 0:
        j = lambda v: v + r.uniform(-5, 5)
        segs = [((j(14), j(14)), (j(size), j(size))), ((j(size), j(16)), (j(16), j(size)))]
        lens = [math.dist(a, b) for a, b in segs]
        left = frac * sum(lens)
        for (a, b), ln in zip(segs, lens):
            if left <= 0:
                break
            u = min(1.0, left / ln)
            e = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
            d.line([a, e], fill=col, width=wdt)
            for c in (a, e):
                d.ellipse([c[0] - wdt / 2, c[1] - wdt / 2, c[0] + wdt / 2, c[1] + wdt / 2], fill=col)
            left -= ln
    else:
        cx = cy = (size + 20) / 2
        rad = size / 2 - 4
        steps = max(2, int(48 * min(1.0, frac * 1.08)))
        start = r.uniform(-120, -60)
        pts = []
        for k in range(steps + 1):
            a = math.radians(start + 370 * min(1.0, frac * 1.08) * k / steps)
            rr = rad * (1 + 0.05 * math.sin(3 * a))
            pts.append((cx + rr * math.cos(a), cy + rr * 0.92 * math.sin(a)))
        d.line(pts, fill=col, width=wdt, joint="curve")
        for c in (pts[0], pts[-1]):
            d.ellipse([c[0] - wdt / 2, c[1] - wdt / 2, c[0] + wdt / 2, c[1] + wdt / 2], fill=col)
    return img


def board_els(beat, accent, x, y):
    """(Dec 22) whiteboard vote beat: rows land one at a time, each voter's mark draws itself in
    (board-writing SFX, see audio_plan), then the result is written under a marker rule."""
    els = []
    if beat.get("lines"):
        rows_, y = big_rows(beat["lines"], accent, x, y, 0.0, hi=128, min_size=100)
        els += rows_
        y += 50
    votes = beat["votes"]
    bw = TEXT_W + 40
    row_h = 118
    bh = 270 + row_h * len(votes) + (150 if beat.get("result") else 40)
    colx = [bw - 330, bw - 130]
    base = _board_base(beat, accent, bw, bh, colx)
    els.append(El(base, x - 10, y, 0.0, "slide"))
    t0, step = beat.get("start", 0.4), beat.get("step", 0.8)
    fl = F(MARKER, 58)
    marks = []
    for k, (who, side) in enumerate(votes):
        s = t0 + k * step
        yy = y + 262 + k * row_h
        lab = Image.new("RGBA", (bw - 420, 100), (0, 0, 0, 0))
        ImageDraw.Draw(lab).text((0, 50), who.upper(), font=fl, fill=INK, anchor="lm")
        els.append(El(lab, x + 46, yy, s, "slide"))
        col = tuple(accent) if side == 0 else BLUE
        size = 84
        fracs = [0.25, 0.5, 0.75, 1.0]
        for j, fr_ in enumerate(fracs):
            st = s + 0.18 + j * 0.07
            nxt = s + 0.18 + (j + 1) * 0.07 if j + 1 < len(fracs) else None
            mk = _marker_mark(side, col, size, fr_, seed=k * 7 + side)
            els.append(El(mk, x - 10 + colx[side] - mk.width // 2, yy + 50 - mk.height // 2, st, "none", until=nxt))
        marks.append(beat["t0"] + s + 0.16)
    beat["_marks"] = marks
    if beat.get("result"):
        rs = t0 + len(votes) * step + 0.15
        yr = y + 262 + row_h * len(votes) + 6
        rule = Image.new("RGBA", (bw - 100, 16), (0, 0, 0, 0))
        ImageDraw.Draw(rule).line([(0, 6), (bw - 110, 10)], fill=INK + (230,), width=6)
        els.append(El(rule, x + 36, yr, rs, "slide"))
        fr = F(MARKER, 66)
        res = Image.new("RGBA", (bw - 80, 110), (0, 0, 0, 0))
        ImageDraw.Draw(res).text((0, 55), beat["result"], font=fr, fill=tuple(int(c * 0.85) for c in accent) + (255,), anchor="lm")
        els.append(El(res, x + 40, yr + 18, rs + 0.25, "pop"))
        beat["_result_at"] = beat["t0"] + rs + 0.25
    return els


# ------------------------------------------------------------------ replay player (Dec 28)
RP_TOP, RP_BOT = 86, 170          # chrome strip heights above / below the video window


def _tri(d, pts, fill):
    d.polygon([tuple(p) for p in pts], fill=fill)


def _rw_glyph(scale=1.0, fwd=False):
    """Big double-triangle rewind (or fast-forward) glyph on a dark pill, drawn as polygons."""
    s = int(150 * scale)
    img = Image.new("RGBA", (s * 2 + 120, s + 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, img.width - 1, img.height - 1], (s + 80) // 2, fill=(8, 10, 14, 170))
    cy = img.height // 2
    for k in range(2):
        x0 = 60 + k * s
        if fwd:
            _tri(d, [(x0, cy - s // 2), (x0, cy + s // 2), (x0 + s, cy)], (255, 255, 255, 245))
        else:
            _tri(d, [(x0 + s, cy - s // 2), (x0 + s, cy + s // 2), (x0, cy)], (255, 255, 255, 245))
    return img


def _pause_glyph():
    img = Image.new("RGBA", (230, 230), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([0, 0, 229, 229], fill=(8, 10, 14, 170))
    d.rounded_rectangle([70, 58, 102, 172], 8, fill=WHITE + (245,))
    d.rounded_rectangle([128, 58, 160, 172], 8, fill=WHITE + (245,))
    return img


def _hms(sec):
    sec = int(max(0, sec))
    return f"{sec // 3600}:{sec // 60 % 60:02d}:{sec % 60:02d}"


def _replay_chrome(beat, accent, pw, ph, ww, wh):
    """Original stream-player bezel (no real app's name, logo or colours) with a transparent hole
    where the footage plays: REPLAY badge + stream title on top, scrub strip drawn per state below."""
    img = Image.new("RGBA", (pw + 40, ph + 44), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([14, 22, pw + 14, ph + 22], 40, fill=(0, 0, 0, 190))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4, 4, pw, ph], 40, fill=(14, 16, 22, 246), outline=(255, 255, 255, 40), width=2)
    # badge + title
    f = F(INTER_XB, 32)
    lab = beat.get("badge", "REPLAY")
    bw_ = tw(f, lab) + 74
    d.rounded_rectangle([30, 22, 30 + bw_, 70], 10, fill=tuple(accent) + (255,))
    d.ellipse([46, 38, 62, 54], fill=WHITE)
    d.text((74, 46), lab, font=f, fill=WHITE, anchor="lm")
    d.text((50 + bw_, 46), beat.get("title", "TOURNEY STREAM").upper(), font=F(INTER_XB, 30), fill=(150, 156, 168), anchor="lm")
    # punch the video window (rounded) out of the bezel
    hole = Image.new("L", img.size, 0)
    ImageDraw.Draw(hole).rounded_rectangle([22, RP_TOP, 22 + ww, RP_TOP + wh], 18, fill=255)
    a = np.array(img)
    a[:, :, 3] = (a[:, :, 3].astype(np.float32) * (1 - np.array(hole, np.float32) / 255)).astype(np.uint8)
    return Image.fromarray(a)


def _replay_strip(beat, accent, pw, p, src_t, count):
    """Scrub bar + stream time + game clock + 'WATCHED xN' counter for one state."""
    img = Image.new("RGBA", (pw - 20, RP_BOT - 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x0, x1, yb = 20, pw - 44, 22
    d.rounded_rectangle([x0, yb, x1, yb + 12], 6, fill=(70, 74, 86, 255))
    d.rounded_rectangle([x0, yb, x0 + int((x1 - x0) * min(1, p + 0.12)), yb + 12], 6, fill=(120, 124, 136, 255))
    px = x0 + int((x1 - x0) * p)
    d.rounded_rectangle([x0, yb, px, yb + 12], 6, fill=tuple(accent) + (255,))
    d.ellipse([px - 17, yb - 11, px + 17, yb + 23], fill=WHITE)
    fm = F(MONO_B, 36)
    tot = beat.get("length", 7440)
    tt_ = _hms(p * tot)
    d.text((x0, yb + 50), tt_, font=fm, fill=(214, 218, 226))
    clk = beat.get("clock")
    if clk:   # game clock after the stream time; sized so it never runs under the counter chip
        mm, ss = (int(v) for v in clk.split(":"))
        left = max(0, mm * 60 + ss - int(src_t))
        d.text((x0 + tw(fm, tt_) + 34, yb + 50), f"{beat.get('period', 'P2')} {left // 60:02d}:{left % 60:02d}", font=fm, fill=(150, 156, 168))
    cl = f"{beat.get('counter', 'WATCHED')} x{count}"
    fc = F(INTER_XB, 34)
    cw_ = tw(fc, cl) + 40
    d.rounded_rectangle([x1 - cw_ + 18, yb + 44, x1 + 18, yb + 98], 12, fill=(255, 255, 255, 236))
    d.text((x1 - cw_ // 2 + 18, yb + 71), cl, font=fc, fill=(20, 22, 28), anchor="mm")
    return img


def replay_schedule(beat):
    """Piecewise map: beat time r -> (footage time, mode). The clip plays in to the moment, plays it,
    rewinds it at speed (tape-rewind SFX), and plays it again - "rewinds" times - then freezes on pause."""
    s0, play, rw, n = beat.get("start", 0.6), beat.get("play", 1.0), beat.get("rw", 0.5), beat.get("rewinds", 3)
    segs = [(0.0, s0, "play", 0.0, s0)]
    c = s0
    for k in range(n):
        segs.append((c, c + play, "play", s0, s0 + play))
        segs.append((c + play, c + play + rw, "rw", s0 + play, s0))
        c += play + rw
    segs.append((c, c + play, "play", s0, s0 + play))
    c += play
    segs.append((c, 1e9, "pause", s0 + play, s0 + play))
    return segs


def replay_at(segs, r):
    for a, b, mode, sa, sb in segs:
        if a <= r < b:
            u = 0.0 if mode == "pause" else (r - a) / (b - a)
            if mode == "rw":
                u = u * u * (3 - 2 * u)
            return sa + (sb - sa) * u, mode
    return segs[-1][3], "pause"


def replay_els(beat, accent, x, y):
    """(Dec 28) replay beat: an original stream-player card (REPLAY badge, title, scrub bar, stream time,
    game clock, WATCHED xN counter) with REAL footage playing inside its window (rinkreel.build pastes it
    per frame). The clip plays the moment, rewinds it at speed (big rewind glyph, VHS tracking streaks,
    tape-rewind SFX, counter +1), plays it again, and finally freezes on a pause glyph while the music
    does a real tape stop (music.make tapestop). Field Guide "rewatches the livestream" / any "we've
    all seen this one 9 times" moment.
    Spec: {"kind": "replay", "shot": "<library id>", "opts": {"start": 2.0}, "title": "TOURNEY STREAM",
           "period": "P2", "clock": "08:41", "count_from": 7, "rewinds": 3, "start": 0.6, "play": 1.0,
           "rw": 0.5, "at": 0.58, "lines": [...], "sub": "..."}"""
    els = []
    if beat.get("lines"):
        rows, y = big_rows(beat["lines"], accent, x, y, 0.0, hi=124, min_size=100)
        els += rows
        y += 30
    pw = TEXT_W + 40
    ww = pw - 44
    wh = int(ww * 9 / 16)
    ph = RP_TOP + wh + RP_BOT
    px, py = x - 20, y
    els.append(El(_replay_chrome(beat, accent, pw, ph, ww, wh), px, py, 0.0, "none"))
    beat["_win"] = (px + 22, py + RP_TOP, ww, wh)
    segs = replay_schedule(beat)
    beat["_rp_segs"] = segs
    end = beat["t1"] - beat["t0"]
    p0, span = beat.get("at", 0.58), segs[-1][3] or 1.0
    count = beat.get("count_from", 7)
    states, step = [], 0.1
    r = 0.0
    rws = [a for a, b, m, sa, sb in segs if m == "rw"]
    while r < end:
        st, mode = replay_at(segs, r)
        cnt = count + sum(1 for a in rws if a + 0.25 <= r)
        states.append((r, st, cnt))
        r += step
    for k, (r, st, cnt) in enumerate(states):
        nxt = states[k + 1][0] if k + 1 < len(states) else None
        els.append(El(_replay_strip(beat, accent, pw, p0 + 0.04 * st / span, st, cnt), px + 10, py + RP_TOP + wh + 10, r, "none", until=nxt))
    g = _rw_glyph(0.6)
    gp = _pause_glyph()
    wx, wy, _, _ = beat["_win"]
    for a, b, m, sa, sb in segs:
        if m == "rw":
            els.append(El(g, wx + ww // 2 - g.width // 2, wy + wh // 2 - g.height // 2, a, "pop", until=b))
        elif m == "pause" and a < end:
            els.append(El(gp, wx + ww // 2 - gp.width // 2, wy + wh // 2 - gp.height // 2, a, "pop"))
            beat["_rp_pause"] = beat["t0"] + a
    beat["_rp_rws"] = [beat["t0"] + a for a in rws]
    if beat.get("sub"):
        els.append(El(body_box([beat["sub"]], 46), x, py + ph + 36, beat.get("sub_at", (segs[-1][0] if segs[-1][0] < end else 0.4)), "slide"))
    return els


class ReplayFeed:
    """Frames for the replay window: a clip read once into a buffer (window-sized, cover-cropped)
    so it can be played backwards; a photo gets a slow push-in keyed to the footage time."""

    def __init__(self, beat, lib):
        shot = {"id": beat["shot"], **beat.get("opts", {})}
        self.kind, self.path = resolve(shot, lib)
        self.ww, self.wh = beat["_win"][2], beat["_win"][3]
        self.fx = shot.get("focus_x", 0.5)
        need = max(s[4] for s in beat["_rp_segs"]) + 0.3
        if self.kind == "photo":
            self.still = cv2.imread(self.path)
            return
        cap = cv2.VideoCapture(self.path)
        cap.set(cv2.CAP_PROP_POS_MSEC, float(shot.get("start", 0)) * 1000)
        self.fps = cap.get(cv2.CAP_PROP_FPS) or 30
        self.buf = []
        while len(self.buf) < int(need * self.fps) + 2:
            ok, fr = cap.read()
            if not ok:
                break
            self.buf.append(self._fit(fr))
        cap.release()

    def _fit(self, fr, z=1.0):
        sh, sw = fr.shape[:2]
        sc = max(self.ww / sw, self.wh / sh) * z
        vw, vh = self.ww / sc, self.wh / sc
        cx = min(max(self.fx * sw, vw / 2), sw - vw / 2)
        M = np.float32([[sc, 0, self.ww / 2 - sc * cx], [0, sc, self.wh / 2 - sc * sh / 2]])
        return cv2.warpAffine(fr, M, (self.ww, self.wh), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)

    def get(self, t):
        if self.kind == "photo":
            return self._fit(self.still, 1.0 + 0.04 * t)
        return self.buf[min(len(self.buf) - 1, max(0, int(t * self.fps)))]


def replay_paste(fr, win, img, mode, r, lut):
    """Paste the window footage into the graded frame (LUT only, so it reads as a screen). Rewind:
    desaturated, brightened, with rolling VHS tracking bands that shear rows sideways + white noise lines."""
    wx, wy, ww, wh = win
    v = cv2.LUT(img, lut)
    if mode == "rw":
        g = cv2.cvtColor(cv2.cvtColor(v, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        v = cv2.addWeighted(v, 0.55, g, 0.45, 12)
        rr = random.Random(int(r * 1000))
        for k in range(3):
            yc = int((r * (900 + 260 * k) + k * wh / 3) % wh)
            hb = rr.randint(14, 40)
            ys, ye = max(0, yc - hb), min(wh, yc + hb)
            v[ys:ye] = np.roll(v[ys:ye], rr.randint(18, 60) * (1 if k % 2 else -1), axis=1)
            v[max(0, yc - 2):min(wh, yc + 2)] = np.clip(v[max(0, yc - 2):min(wh, yc + 2)].astype(np.int16) + 120, 0, 255).astype(np.uint8)
    elif mode == "pause":
        v = cv2.addWeighted(v, 0.78, np.zeros_like(v), 0.22, 0)
    fr[wy:wy + wh, wx:wx + ww] = v
    return fr


def ease_out(u):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


def composite(fr, el, t_rel, t_left):
    """Blend one element into the BGR frame with its entrance / exit animation."""
    u = (t_rel - el.delay) / 0.26
    if t_rel < el.delay or (el.until is not None and t_rel >= el.until):
        return
    a_mul = 1.0
    scale, dy, dx = 1.0, 0, 0
    if el.enter == "pop":
        e = ease_out(u)
        scale = 1.18 - 0.18 * e
        a_mul = min(1.0, u * 2.5)
    elif el.enter == "slide":
        e = ease_out(u)
        dx = int(-70 * (1 - e))
        a_mul = min(1.0, u * 2.0)
    if t_left < 0.12:
        a_mul *= max(0.0, t_left / 0.12)
    if a_mul <= 0:
        return
    rgb, al = el.rgb, el.alpha
    h, w = al.shape
    if abs(scale - 1.0) > 1e-3:
        M = cv2.getRotationMatrix2D((w * 0.15, h / 2), 0, scale)
        rgb = cv2.warpAffine(rgb, M, (w, h))
        al = cv2.warpAffine(al, M, (w, h))
    x0, y0 = el.x + dx, el.y + dy
    xs, ys = max(0, x0), max(0, y0)
    xe, ye = min(W, x0 + w), min(H, y0 + h)
    if xe <= xs or ye <= ys:
        return
    sub_rgb = rgb[ys - y0:ye - y0, xs - x0:xe - x0]
    sub_a = (al[ys - y0:ye - y0, xs - x0:xe - x0] * a_mul)[:, :, None]
    roi = fr[ys:ye, xs:xe].astype(np.float32)
    fr[ys:ye, xs:xe] = (roi * (1 - sub_a) + sub_rgb * sub_a).astype(np.uint8)


# ------------------------------------------------------------------ audio plan
# ------------------------------------------------------------------ report card (Dec 29)
def _report_card(beat, accent, n_rows, cw):
    """(Dec 29) Original paper report card: dark header band (Anton title + Inter sub line), faint
    blue rules and a red margin on cream stock, SUBJECT / GRADE column heads, the first n_rows
    subjects typeset in Inter. Grades are separate elements so they can be stamped in."""
    rows = beat["rows"]
    rh, hh, chh = 118, 172, 56
    ch = hh + chh + len(rows) * rh + (132 if beat.get("comment") else 34)
    img = Image.new("RGBA", (cw + 40, ch + 44), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([16, 24, cw + 10, ch + 18], 16, fill=(0, 0, 0, 175))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, cw, ch], 16, fill=(248, 244, 232, 255))
    for yy in range(hh + chh + rh - 8, ch - 20, rh):          # ruled lines under each row
        d.line([(28, yy), (cw - 28, yy)], fill=(120, 150, 205, 90), width=2)
    d.line([(cw - 210, hh + 8), (cw - 210, ch - 14)], fill=(226, 54, 66, 120), width=3)   # grade column rule
    d.rounded_rectangle([0, 0, cw, hh], 16, fill=INK + (255,))
    d.rectangle([0, hh - 20, cw, hh], fill=INK + (255,))
    d.rectangle([0, hh - 8, cw, hh], fill=tuple(accent) + (255,))
    ft = F(ANTON, 72)
    d.text((40, 10), beat.get("title", "REPORT CARD"), font=ft, fill=WHITE)
    if beat.get("sub"):
        d.text((42, 136), beat["sub"], font=F(INTER_B, 32), fill=(196, 202, 214), anchor="lm")
    fc = F(INTER_XB, 28)
    d.text((40, hh + 30), "SUBJECT", font=fc, fill=(110, 116, 128), anchor="lm")
    d.text((cw - 105, hh + 30), "GRADE", font=fc, fill=(110, 116, 128), anchor="mm")
    fs = F(INTER_XB, 54)
    for k in range(n_rows):
        txt = rows[k][0]
        if tw(fs, txt) > cw - 290:
            raise ValueError(f"report row too wide: shorten '{txt}'")
        d.text((40, hh + chh + k * rh + rh // 2 - 6), txt, font=fs, fill=INK, anchor="lm")
    return img, (hh, chh, rh, ch)


def _grade_img(g, accent, size=116):
    f = F(MARKER, size)
    img = Image.new("RGBA", (tw(f, g) + 60, size + 60), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((30, 22), g, font=f, fill=tuple(accent) + (255,))
    return img.rotate(-6, resample=Image.BICUBIC, expand=False)


def _ring_img(w, h, accent, seed=3):
    """A hand-drawn red-pen ring (slightly open, overlapping ends) around the worst grade."""
    r = random.Random(seed)
    img = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy, rx, ry = (w + 40) / 2, (h + 40) / 2, w / 2, h / 2
    pts = []
    for k in range(64):
        a = -0.6 + k / 63 * (2 * math.pi + 0.9)
        wob = 1 + 0.04 * math.sin(3 * a + r.random())
        pts.append((cx + rx * wob * math.cos(a), cy + ry * wob * math.sin(a)))
    d.line(pts, fill=tuple(accent) + (235,), width=9, joint="curve")
    return img


def report_els(beat, accent, x, y):
    """(Dec 29) 'report' beat: a report card drops in, subjects land one row at a time and each grade
    is stamped in red marker (pop + pencil-scribble SFX); the worst grade ("ring": row index) gets a
    hand-drawn red ring, then a teacher's handwritten comment lands at the bottom (marker squeak).
    Pick-a-side / confession energy for self-graded parent reels (Topical, You Told Us)."""
    els = []
    if beat.get("lines"):
        rws, y = big_rows(beat["lines"], accent, x, y, 0.0, hi=124, min_size=100)
        els += rws
        y += 34
    cw = TEXT_W + 40
    rows = beat["rows"]
    s0, step = beat.get("start", 0.35), beat.get("step", 0.8)
    n = len(rows)
    _, (hh, chh, rh, ch) = _report_card(beat, accent, 0, cw)
    if y + ch > SAFE_BOTTOM + 10:
        raise ValueError(f"report card too tall ({y + ch} > {SAFE_BOTTOM}): fewer rows or no lines")
    stamps = []
    for k in range(n + 1):
        st = s0 if k == 0 else s0 + 0.35 + (k - 1) * step
        nxt = s0 + 0.35 + k * step if k < n else None
        card, _ = _report_card(beat, accent, k, cw)
        els.append(El(card, x - 4, y, st, "slide" if k == 0 else "none", until=nxt))
    for k, (_, g) in enumerate(rows):
        gt = s0 + 0.35 + k * step + 0.38
        gi = _grade_img(g, accent)
        gx = x - 4 + cw - 105 - gi.width // 2
        gy = y + hh + chh + k * rh + rh // 2 - gi.height // 2 - 8
        els.append(El(gi, gx, gy, gt, "pop"))
        stamps.append(beat["t0"] + gt)
        if beat.get("ring") == k:
            ring_at = s0 + 0.35 + n * step + 0.15
            ri = _ring_img(180, 132, accent, seed=k + 5)
            els.append(El(ri, x - 4 + cw - 105 - ri.width // 2, y + hh + chh + k * rh + rh // 2 - ri.height // 2 - 6, ring_at, "pop"))
            beat["_rc_ring"] = beat["t0"] + ring_at
    cm_at = s0 + 0.35 + n * step + 0.55
    if beat.get("comment"):
        txt = beat["comment"]
        fs_ = 50
        while fs_ > 38 and tw(F(MARKER, fs_), txt) > cw - 80:   # shrink the handwriting before giving up
            fs_ -= 2
        f = F(MARKER, fs_)
        if tw(f, txt) > cw - 80:
            raise ValueError(f"report comment too wide: shorten '{txt}'")
        ci = Image.new("RGBA", (tw(f, txt) + 40, 90), (0, 0, 0, 0))
        ImageDraw.Draw(ci).text((20, 12), txt, font=f, fill=(38, 82, 190, 255))
        els.append(El(ci, x + 24, y + ch - 118, cm_at, "slide"))
        beat["_rc_comment"] = beat["t0"] + cm_at
    beat["_rc_stamps"] = stamps
    beat["_rc_drop"] = beat["t0"] + s0
    return els


# ------------------------------------------------------------------ legal-pad strike-through (Dec 30)
PAD_YELLOW = (250, 236, 150)


def _strike_pts(x0, x1, y, seed):
    """A hand-drawn marker strike: slight upward slant, low-frequency wobble, small overshoot."""
    r = random.Random(seed)
    n = 24
    slant = r.uniform(-14, -4)
    ph = r.uniform(0, 6.28)
    pts = []
    for k in range(n + 1):
        u = k / n
        xx = x0 - 10 + (x1 - x0 + 34) * u
        yy = y + slant * u + 5 * math.sin(ph + u * 5.5) + r.uniform(-1.5, 1.5)
        pts.append((xx, yy))
    return pts


def _partial(pts, frac):
    lens = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    left = frac * sum(lens)
    out = [pts[0]]
    for (a, b), ln in zip(zip(pts, pts[1:]), lens):
        if left <= 0:
            break
        u = min(1.0, left / ln)
        out.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
        left -= ln
    return out


def _legal_pad(beat, accent, cw, strikes):
    """(Dec 30) Original yellow legal pad: dark binding strip with staples, blue rules, double red
    margin, resolutions handwritten in dark-blue marker. strikes = {row: 0..1 strike-draw fraction}."""
    rows = beat["rows"]
    rh, top = 116, 132
    ch = top + len(rows) * rh + 40
    img = Image.new("RGBA", (cw + 40, ch + 44), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([16, 24, cw + 10, ch + 18], 10, fill=(0, 0, 0, 180))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, cw, ch], fill=PAD_YELLOW + (255,))
    for yy in range(top + rh - 18, ch - 10, rh):
        d.line([(0, yy), (cw, yy)], fill=(96, 140, 210, 150), width=2)
    for mx in (96, 106):
        d.line([(mx, top - 20), (mx, ch)], fill=(226, 54, 66, 170), width=2)
    d.rectangle([0, 0, cw, 70], fill=(54, 40, 32, 255))            # binding strip
    for sx in (cw // 4, 3 * cw // 4):
        d.rounded_rectangle([sx - 40, 26, sx + 40, 40], 4, fill=(190, 194, 200, 255))
    if beat.get("title"):
        d.text((126, 100), beat["title"], font=F(INTER_XB, 34), fill=(70, 66, 54, 255), anchor="lm")
    fm = F(MARKER, 58)
    ink = (28, 44, 96, 255)
    for k, txt in enumerate(rows):
        nt_ = beat.get("notes", [])
        if tw(fm, txt) > cw - 126 - (210 if (k < len(nt_) and nt_[k]) else 40):   # (Jan 1) margin room only where a note sits
            raise ValueError(f"strike row too wide: shorten '{txt}'")
        yy = top + k * rh + rh // 2 - 14
        d.text((126, yy), txt, font=fm, fill=ink, anchor="lm")
        fr_ = strikes.get(k, 0.0)
        if fr_ > 0:
            pts = _partial(_strike_pts(126, 126 + tw(fm, txt), yy + 2, seed=k * 7 + 3), fr_)
            if len(pts) > 1:
                d.line(pts, fill=tuple(accent) + (245,), width=13, joint="curve")
                for c in (pts[0], pts[-1]):
                    d.ellipse([c[0] - 6, c[1] - 6, c[0] + 6, c[1] + 6], fill=tuple(accent) + (245,))
    return img, (top, rh, ch)


def strike_els(beat, accent, x, y):
    """(Dec 30) 'strike' beat: a legal pad of resolutions (or promises, rules, plans) slides in, then each
    row in "struck" gets a red marker strike-through that draws itself left to right (~0.3 s, marker
    scribble SFX), and its handwritten red note ("notes": e.g. "JAN 4") pops in the right margin.
    Rows not struck stay clean; "kept" = row index that gets a red check instead (the one that survived).
    {"kind": "strike", "title": "2027 RESOLUTIONS", "rows": [...], "struck": [0, 2], "notes": ["JAN 4", "", "JAN 2"],
     "kept": 1, "start": 0.4, "step": 0.75, "lines": [...]}"""
    els = []
    if beat.get("lines_top"):
        rws, y = big_rows(beat["lines_top"], accent, x, y, 0.0, hi=124, min_size=100)
        els += rws
        y += 30
    cw = TEXT_W + 40
    struck = beat.get("struck", list(range(len(beat["rows"]))))
    notes = beat.get("notes", [])
    s0, step = beat.get("start", 0.4), beat.get("step", 0.75)
    _, (top, rh, ch) = _legal_pad(beat, accent, cw, {})
    if y + ch > SAFE_BOTTOM + 10:
        raise ValueError(f"legal pad too tall ({y + ch} > {SAFE_BOTTOM}): fewer rows")
    done, times, tops = {}, [], []
    img, _ = _legal_pad(beat, accent, cw, done)
    first_strike = s0 + 0.55
    els.append(El(img, x - 4, y, s0, "slide", until=first_strike if struck else None))   # (Jan 1) an unstruck list stays up
    fm = F(MARKER, 58)
    for j, k in enumerate(struck):
        st = first_strike + j * step
        times.append(beat["t0"] + st)
        for q, fr_ in enumerate((0.3, 0.6, 1.0)):
            a = st + q * 0.09
            b = (st + (q + 1) * 0.09) if q < 2 else (first_strike + (j + 1) * step if j + 1 < len(struck) else None)
            im, _ = _legal_pad(beat, accent, cw, {**done, k: fr_})
            els.append(El(im, x - 4, y, a, "none", until=b))
        done[k] = 1.0
        if k < len(notes) and notes[k]:
            fn = F(MARKER, 52)
            ni = Image.new("RGBA", (tw(fn, notes[k]) + 40, 90), (0, 0, 0, 0))
            ImageDraw.Draw(ni).text((20, 14), notes[k], font=fn, fill=tuple(accent) + (255,))
            ni = ni.rotate(5, resample=Image.BICUBIC, expand=True)
            tops.append(El(ni, x - 4 + cw - ni.width - 18, y + top + k * rh + rh // 2 - ni.height // 2 - 16, st + 0.3, "pop"))
    els += tops   # margin notes sit above every later pad state (they were hidden by the next strike's pad)
    end_t = first_strike + len(struck) * step
    if beat.get("kept") is not None:
        k = beat["kept"]
        cm = _check_mark(96, accent, 1.0, seed=k + 11)
        els.append(El(cm, x - 4 + 126 + tw(fm, beat["rows"][k]) + 24, y + top + k * rh + rh // 2 - 66, end_t, "pop"))
        beat["_st_kept"] = beat["t0"] + end_t
        end_t += 0.4
    beat["_st_marks"] = times
    beat["_st_drop"] = beat["t0"] + s0
    if beat.get("lines"):
        rws, _ = big_rows(beat["lines"], accent, x, y + ch + 34, end_t + 0.1, hi=124, min_size=96)
        els += rws
    return els


# ------------------------------------------------------------------ flip calendar (Dec 31)
def _cal_page(face, accent, cw, ch):
    """One page of an original page-a-day desk calendar: white paper, accent header band with the
    month in Inter, the day huge in Anton, the weekday under it, optional small year in the band.
    face = {"month": "DEC", "day": "31", "weekday": "THURSDAY", "year": "2026"}."""
    pg = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(pg)
    d.rounded_rectangle([0, 0, cw - 1, ch - 1], 14, fill=(246, 244, 238, 255))
    band = int(ch * 0.2)
    d.rounded_rectangle([0, 0, cw - 1, band], 14, fill=tuple(accent) + (255,))
    d.rectangle([0, band - 16, cw - 1, band], fill=tuple(accent) + (255,))
    for px in range(24, cw - 20, 22):                      # perforation along the top edge
        d.ellipse([px - 3, 10, px + 3, 16], fill=(120, 24, 32, 255))
    d.text((cw // 2, band // 2 + 10), face.get("month", ""), font=F(INTER_XB, int(band * 0.5)), fill=WHITE, anchor="mm")
    if face.get("year"):
        d.text((cw - 26, band // 2 + 12), face["year"], font=F(INTER_B, int(band * 0.22)), fill=(255, 225, 225), anchor="rm")
    fd = F(ANTON, int(ch * 0.5))
    d.text((cw // 2, band + int(ch * 0.36)), face.get("day", ""), font=fd, fill=(24, 26, 32), anchor="mm")
    d.text((cw // 2, ch - int(ch * 0.1)), face.get("weekday", ""), font=F(INTER_B, int(ch * 0.065)),
           fill=(110, 112, 120), anchor="mm")
    return pg


def _cal_block(beat, accent, cw, ch, face):
    """Desk-calendar block: dark base with stacked page edges below, metal binding bar on top,
    the given page face. Returns (image, page_offset)."""
    bw, bh = cw + 60, ch + 120
    img = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([30, 60, bw - 10, bh - 6], 18, fill=(0, 0, 0, 190))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([18, 40, bw - 18, bh - 20], 16, fill=(36, 38, 44, 255))        # base
    for k in range(5, 0, -1):                                                          # stacked page edges
        yy = 40 + ch + k * 9
        d.rounded_rectangle([30, 52, bw - 30, yy], 12, fill=(222 - k * 10, 220 - k * 10, 212 - k * 10, 255))
    if face is not None:
        img.alpha_composite(_cal_page(face, accent, cw, ch), (30, 52))
    d.rounded_rectangle([40, 26, bw - 40, 62], 10, fill=(168, 172, 180, 255))         # binding bar
    d.rectangle([40, 44, bw - 40, 48], fill=(120, 124, 132, 255))
    return img, (30, 52)


def flipcal_els(beat, accent, x, y):
    """(Dec 31) 'flipcal' beat: an original page-a-day desk calendar slides in showing "from"; at flip_at the
    top page is torn off - it tugs at the corner (tilts ~4 deg while the paper-tear SFX rips along the
    perforation), comes free and falls away down-left with a spin and fade, revealing "to" (the new year).
    Big "lines" land under the block after the flip.
    {"kind": "flipcal", "from": {"month": "DEC", "day": "31", "weekday": "THURSDAY", "year": "2026"},
     "to": {"month": "JAN", "day": "1", "weekday": "FRIDAY", "year": "2027"}, "start": 0.2, "flip_at": 1.4,
     "lines_top": [...], "lines": [...]}"""
    els = []
    if beat.get("lines_top"):
        rws, y = big_rows(beat["lines_top"], accent, x, y, 0.0, hi=124, min_size=100)
        els += rws
        y += 20
    cw, ch = beat.get("w", 560), beat.get("h", 600)
    s0, fa = beat.get("start", 0.2), beat.get("flip_at", 1.4)
    blk_from, (ox, oy) = _cal_block(beat, accent, cw, ch, beat["from"])
    blk_to, _ = _cal_block(beat, accent, cw, ch, beat["to"])
    bx = (W - blk_from.width) // 2 - 20
    if y + blk_from.height > SAFE_BOTTOM - 200:
        raise ValueError("flip calendar too tall: lower h")
    lift = 0.3
    els.append(El(blk_from, bx, y, s0, "slide", until=fa - lift))
    els.append(El(blk_to, bx, y, fa - lift, "none"))
    page = _cal_page(beat["from"], accent, cw, ch)
    px, py = bx + ox, y + oy
    n_l, n_f = 5, 14
    for k in range(n_l + n_f):          # pre-rotated frames: corner tug, then the fall
        if k < n_l:
            u = (k + 1) / n_l
            ang, dx, dy, a = -4.0 * u, 0, 0, 1.0
            t_a = fa - lift + k * lift / n_l
            t_b = fa - lift + (k + 1) * lift / n_l
        else:
            u = (k - n_l + 1) / n_f
            ang, dx, dy = -4.0 - 38.0 * u, -160 * u, 900 * u * u + 30 * u
            a = 1.0 if u < 0.6 else max(0.0, 1 - (u - 0.6) / 0.4)
            t_a = fa + (k - n_l) * 0.6 / n_f
            t_b = fa + (k - n_l + 1) * 0.6 / n_f
        im = page.copy()
        if a < 1.0:
            im.putalpha(im.getchannel("A").point(lambda v, a=a: int(v * a)))
        rot = im.rotate(ang, resample=Image.BICUBIC, expand=True)
        # rotate about the top-left corner (the binding end that stays): re-anchor the expanded patch
        cx, cy = cw / 2, ch / 2
        th = math.radians(ang)
        ncx = cx * math.cos(th) + cy * math.sin(th)
        ncy = -cx * math.sin(th) + cy * math.cos(th)
        ox2 = int(px + ncx - rot.width / 2 + dx)
        oy2 = int(py + ncy - rot.height / 2 + dy)
        els.append(El(rot, ox2, oy2, t_a, "none", until=t_b))
    beat["_fc_drop"] = beat["t0"] + s0
    beat["_fc_flip"] = beat["t0"] + fa
    if beat.get("lines"):
        rws, _ = big_rows(beat["lines"], accent, x, y + blk_from.height + 20, fa + 0.35, hi=124, min_size=96)
        els += rws
    return els


KRAFT = (190, 152, 104)


def _env_parts(beat, accent, ew, eh):
    """(Jan 1) pieces of an original kraft cash envelope seen from the back: inside (dark), flap (closed / open),
    front pocket with the V folds and a marker label, and the card inside."""
    fh = int(eh * 0.62)                                           # flap depth (overlaps the pocket's V when sealed)
    inside = Image.new("RGBA", (ew, eh), (0, 0, 0, 0))
    ImageDraw.Draw(inside).rounded_rectangle([0, 0, ew - 1, eh - 1], 14, fill=(122, 92, 58, 255))
    front = Image.new("RGBA", (ew, eh), (0, 0, 0, 0))
    d = ImageDraw.Draw(front)
    d.polygon([(0, 18), (ew // 2, int(eh * 0.58)), (ew, 18), (ew, eh - 14), (ew - 14, eh), (14, eh), (0, eh - 14)], fill=KRAFT + (255,))
    rnd = random.Random(beat.get("seed", 7))
    for _ in range(900):                                          # paper fibre speckle
        x_, y_ = rnd.randrange(ew), rnd.randrange(eh)
        if front.getpixel((x_, y_))[3]:
            c = rnd.choice([-18, -10, 12, 16])
            d.point((x_, y_), fill=(KRAFT[0] + c, KRAFT[1] + c, KRAFT[2] + c, 255))
    d.line([(0, eh - 6), (ew // 2, int(eh * 0.58))], fill=(160, 124, 80, 255), width=3)   # side folds
    d.line([(ew, eh - 6), (ew // 2, int(eh * 0.58))], fill=(160, 124, 80, 255), width=3)
    if beat.get("label"):
        mf = F(MARKER, beat.get("label_size", 62))
        lb = beat["label"]
        lw = tw(mf, lb)
        ImageDraw.Draw(front).text(((ew - lw) // 2, int(eh * 0.66)), lb, font=mf, fill=(34, 30, 38, 255))
    def flap(u):   # u = 0 closed (pointing down over the pocket) .. 1 open (pointing up), drawn from the top edge
        k = 1 - 2 * u
        hh = int(abs(k) * fh)
        im = Image.new("RGBA", (ew, fh + 2), (0, 0, 0, 0))
        dd = ImageDraw.Draw(im)
        col = KRAFT if k >= 0 else (172, 136, 90)                  # inside of the flap is a shade darker
        if hh > 2:
            if k >= 0:
                dd.polygon([(0, 0), (ew, 0), (ew // 2 + 40, hh - 6), (ew // 2, hh), (ew // 2 - 40, hh - 6)], fill=col + (255,))
                dd.line([(0, 0), (ew // 2, hh)], fill=(150, 116, 74, 255), width=2)
                dd.line([(ew, 0), (ew // 2, hh)], fill=(150, 116, 74, 255), width=2)
            else:
                dd.polygon([(0, fh + 1), (ew, fh + 1), (ew // 2 + 40, fh + 1 - hh + 6), (ew // 2, fh + 1 - hh), (ew // 2 - 40, fh + 1 - hh + 6)], fill=col + (255,))
        return im, (k >= 0)
    cw_, ch_ = ew - 90, int(eh * 0.86)
    card = Image.new("RGBA", (cw_, ch_), (0, 0, 0, 0))
    dc = ImageDraw.Draw(card)
    dc.rounded_rectangle([0, 0, cw_ - 1, ch_ - 1], 10, fill=(247, 244, 236, 255))
    dc.rectangle([0, 0, cw_, 14], fill=tuple(accent) + (255,))
    lf = F(INTER_XB, 34)
    if beat.get("card_label"):
        t_ = beat["card_label"].upper()
        dc.text(((cw_ - tw(lf, t_)) // 2, 34), t_, font=lf, fill=(92, 96, 104, 255))
    amt = beat.get("amount", "")
    sz = 150
    af = F(ANTON, sz)
    while tw(af, amt) > cw_ - 60 and sz > 70:
        sz -= 6
        af = F(ANTON, sz)
    dc.text(((cw_ - tw(af, amt)) // 2, 74), amt, font=af, fill=(20, 22, 28, 255))
    if beat.get("card_sub"):
        sf = F(MARKER, 40)
        t_ = beat["card_sub"]
        dc.text(((cw_ - tw(sf, t_)) // 2, 74 + int(sz * 1.25)), t_, font=sf, fill=tuple(accent) + (255,))
    return inside, front, flap, card, fh


def envelope_els(beat, accent, x, y):
    """(Jan 1, 2027) 'envelope' beat: an original kraft cash envelope (marker label on the pocket, V folds, fibre speckle)
    slides in sealed; at open_at the flap folds up over 0.28 s (paper flap + crinkle SFX) and a card rises out of the
    pocket over 0.6 s showing a big Anton amount ("card_label" above it, handwritten red "card_sub" under it), landing
    with a thud. The room behind stays live. Music: "heartbeat" (music.py) holds a lub-dub tension from the slide-in
    until the card lands, then the band returns. For money reveals and "what if we took the money back" debates.
    {"kind": "envelope", "label": "HOCKEY", "card_label": "Season to date", "amount": "$10,413.96", "card_sub": "and it's January",
     "start": 0.2, "open_at": 1.5, "lines_top": [...], "lines": [...]}"""
    els = []
    if beat.get("lines_top"):
        rws, y = big_rows(beat["lines_top"], accent, x, y, 0.0, hi=124, min_size=100)
        els += rws
        y += 10
    ew, eh = beat.get("w", 780), beat.get("h", 470)
    inside, front, flap, card, fh = _env_parts(beat, accent, ew, eh)
    rise = int(card.height * 0.80)
    top = max(fh, rise) + 10                 # canvas headroom above the envelope for the open flap / risen card
    cwid, chei = ew + 40, top + eh + 30
    bx = (W - cwid) // 2 - 10
    if y + chei > SAFE_BOTTOM - (130 if beat.get("lines") else 0):
        raise ValueError("envelope too tall: lower h or drop lines")
    s0, oa = beat.get("start", 0.2), beat.get("open_at", 1.5)
    t_flap, t_rise = 0.28, 0.6

    def frame(u_flap, u_card):
        cv = Image.new("RGBA", (cwid, chei), (0, 0, 0, 0))
        sh = Image.new("RGBA", (cwid, chei), (0, 0, 0, 0))   # soft drop shadow
        ImageDraw.Draw(sh).rounded_rectangle([26, top + 26, 20 + ew + 10, top + eh + 18], 18, fill=(0, 0, 0, 150))
        cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
        cv.alpha_composite(inside, (20, top))
        fl, down = flap(u_flap)
        if not down:                                              # open flap sits behind the card
            cv.alpha_composite(fl, (20, top - fl.height + 1))
        e = 1 - (1 - u_card) ** 3                                 # ease-out rise
        if not down:                                              # sealed: the card stays hidden (no peeking at the folds)
            cv.alpha_composite(card, (20 + (ew - card.width) // 2, top + 30 - int(rise * e)))
        cv.alpha_composite(front, (20, top))
        if down:
            cv.alpha_composite(fl, (20, top))
        return cv

    els.append(El(frame(0, 0), bx, y, s0, "slide", until=oa))
    nf = 5
    for k in range(nf):
        u = (k + 1) / nf
        els.append(El(frame(u, 0), bx, y, oa + k * t_flap / nf, "none", until=oa + (k + 1) * t_flap / nf))
    nr = 12
    r0 = oa + t_flap
    for k in range(nr):
        u = (k + 1) / nr
        last = k == nr - 1
        els.append(El(frame(1, u), bx, y, r0 + k * t_rise / nr, "none", until=None if last else r0 + (k + 1) * t_rise / nr))
    beat["_env_drop"] = beat["t0"] + s0
    beat["_env_open"] = beat["t0"] + oa
    beat["_env_land"] = beat["t0"] + r0 + t_rise
    if beat.get("lines"):
        rws, _ = big_rows(beat["lines"], accent, x, y + chei + 10, r0 + t_rise + 0.2, hi=118, min_size=92)
        els += rws
    return els


# ------------------------------------------------------------------ route / navigation card (Jan 2, 2027)
ROUTE_PTS = [(0.13, 0.84), (0.13, 0.66), (0.44, 0.68), (0.44, 0.44), (0.72, 0.44), (0.72, 0.17), (0.87, 0.17)]


def _route_base(beat, accent, cw, ch, mx, my, mw, mh):
    """Static layers of the nav card: panel, seeded street grid on the route's own roads, a lake, a park, pins."""
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, cw - 1, ch - 1], 34, fill=(18, 22, 30, 240), outline=(70, 78, 92, 255), width=3)
    rnd = random.Random(beat.get("seed", 5))
    P = lambda u, v: (mx + u * mw, my + v * mh)
    # lake + park blocks first (under the roads)
    lx, ly = rnd.uniform(0.55, 0.75), rnd.uniform(0.66, 0.80)
    blob = [P(lx + 0.16 * math.cos(a) * (1 + 0.18 * math.sin(3 * a + lx * 9)), ly + 0.10 * math.sin(a) * (1 + 0.2 * math.cos(2 * a)))
            for a in np.linspace(0, 2 * math.pi, 40)]
    d.polygon(blob, fill=(30, 52, 80, 255))
    px, py = rnd.uniform(0.18, 0.32), rnd.uniform(0.16, 0.32)
    d.rounded_rectangle([*P(px, py), *P(px + 0.14, py + 0.13)], 10, fill=(32, 54, 40, 255))
    xs = sorted({u for u, _ in ROUTE_PTS} | {rnd.uniform(0.02, 0.98) for _ in range(4)})
    ys = sorted({v for _, v in ROUTE_PTS} | {rnd.uniform(0.04, 0.98) for _ in range(4)})
    for u in xs:
        d.line([P(u, 0), P(u, 1)], fill=(50, 57, 70, 255), width=rnd.choice([10, 14]))
    for v in ys:
        d.line([P(0, v), P(1, v)], fill=(50, 57, 70, 255), width=rnd.choice([10, 14]))
    d.line([P(0, 0.98), P(0.98, 0.02)], fill=(62, 70, 84, 255), width=20)          # the highway diagonal
    # pins
    hx, hy = P(*ROUTE_PTS[0])
    d.ellipse([hx - 22, hy - 22, hx + 22, hy + 22], fill=(255, 255, 255, 255))
    d.polygon([(hx - 11, hy + 1), (hx, hy - 11), (hx + 11, hy + 1)], fill=(18, 22, 30, 255))   # tiny house
    d.rectangle([hx - 8, hy, hx + 8, hy + 11], fill=(18, 22, 30, 255))
    rx, ry = P(*ROUTE_PTS[-1])
    d.ellipse([rx - 26, ry - 70, rx + 26, ry - 18], fill=tuple(accent) + (255,))
    d.polygon([(rx - 20, ry - 34), (rx + 20, ry - 34), (rx, ry)], fill=tuple(accent) + (255,))
    d.ellipse([rx - 10, ry - 54, rx + 10, ry - 34], fill=(255, 255, 255, 255))
    lf = F(INTER_XB, 30)
    for (ax, ay), txt, below in (((hx, hy), beat.get("home", "HOME"), True), ((rx, ry), beat.get("to", "RINK"), False)):
        w_ = tw(lf, txt) + 28
        bx_ = int(min(max(ax - w_ / 2, mx), mx + mw - w_))
        by_ = int(ay + 32) if below else int(ay - 122)
        d.rounded_rectangle([bx_, by_, bx_ + w_, by_ + 44], 10, fill=(8, 10, 14, 230))
        d.text((bx_ + 14, by_ + 22), txt, font=lf, fill=(255, 255, 255), anchor="lm")
    return img


def _chevron(ang, col, s=30):
    im = Image.new("RGBA", (4 * s, 4 * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = 2 * s
    d.ellipse([c - s - 8, c - s - 8, c + s + 8, c + s + 8], fill=(255, 255, 255, 70))
    d.polygon([(c + s, c), (c - s * 0.8, c - s * 0.75), (c - s * 0.35, c), (c - s * 0.8, c + s * 0.75)], fill=col + (255,),
              outline=(255, 255, 255, 255))
    return im.rotate(-math.degrees(ang), resample=Image.BICUBIC)


def _dashed(d, pts, col, w, dash=22, gap=16):
    for a, b in zip(pts, pts[1:]):
        ln = math.dist(a, b)
        k = 0.0
        while k < ln:
            e = min(ln, k + dash)
            d.line([(a[0] + (b[0] - a[0]) * k / ln, a[1] + (b[1] - a[1]) * k / ln),
                    (a[0] + (b[0] - a[0]) * e / ln, a[1] + (b[1] - a[1]) * e / ln)], fill=col, width=w)
            k = e + gap


def _uturn_glyph(col, s=120):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([2, 2, s - 3, s - 3], 22, fill=col + (255,), outline=(255, 255, 255, 255), width=5)
    d.arc([30, 26, 90, 86], 180, 360, fill=(255, 255, 255), width=12)
    d.line([(36, 56), (36, 96)], fill=(255, 255, 255), width=12)
    d.line([(84, 56), (84, 78)], fill=(255, 255, 255), width=12)
    d.polygon([(66, 74), (102, 74), (84, 100)], fill=(255, 255, 255))
    return im


def _route_header(beat, accent, cw, minutes, late):
    hd = Image.new("RGBA", (cw, 140), (0, 0, 0, 0))
    d = ImageDraw.Draw(hd)
    col = tuple(accent) if late else (255, 255, 255)
    f1, f2 = F(INTER_XB, 30), F(ANTON, 76)
    d.text((36, 24), (beat.get("to", "RINK") + " IN").upper(), font=f1, fill=(150, 158, 172), anchor="lt")
    d.text((34, 58), f"{minutes} MIN", font=f2, fill=col, anchor="lt")
    if late and beat.get("late"):
        t_ = beat["late"].upper()
        ff = F(INTER_XB, 30)
        w_ = tw(ff, t_) + 30
        d.rounded_rectangle([cw - 34 - w_, 66, cw - 34, 116], 12, fill=tuple(accent) + (255,))
        d.text((cw - 34 - w_ + 15, 91), t_, font=ff, fill=(255, 255, 255), anchor="lm")
    return hd


def route_els(beat, accent, x, y):
    """(Jan 2, 2027) 'route' beat - see the docstring at the top. Frames are pre-rendered and swapped with El.until."""
    els = []
    if beat.get("lines_top"):
        rws, y = big_rows(beat["lines_top"], accent, x, y, 0.0, hi=120, min_size=96)
        els += rws
        y += 6
    cw, ch = beat.get("w", 900), beat.get("h", 700)
    need = (140 if beat.get("lines") else 0) + (80 if beat.get("reason") else 0)
    if y + ch > SAFE_BOTTOM - need:
        ch = SAFE_BOTTOM - need - y
        if ch < 520:
            raise ValueError("route card too tall: drop lines_top or lines")
    mx, my, mw, mh = 30, 150, cw - 60, ch - 190
    base = _route_base(beat, accent, cw, ch, mx, my, mw, mh)
    pts = [(mx + u * mw, my + v * mh) for u, v in ROUTE_PTS]
    turn = beat.get("turn_at_frac", 0.55)
    eta, back = int(beat.get("eta", 18)), int(beat.get("back", 40))
    s0, drive = beat.get("start", 0.2), beat.get("drive", 1.6)
    ua, bd = beat.get("uturn_at", s0 + drive + 0.4), beat.get("back_dur", 1.1)
    blue = BLUE
    bx = (W - cw) // 2 - 10

    def heading(path):
        if len(path) < 2:
            a, b = pts[0], pts[1]
        else:
            a, b = path[-2], path[-1]
        return math.atan2(b[1] - a[1], b[0] - a[0])

    def frame(u_drive, u_back, minutes, late, glyph):
        cv = base.copy()
        d = ImageDraw.Draw(cv)
        _dashed(d, pts, (150, 158, 172, 255), 8)
        driven = _partial(pts, turn * u_drive)
        if len(driven) > 1:
            d.line(driven, fill=tuple(accent) + (255,), width=16, joint="curve")
        car = driven[-1]
        ang = heading(driven)
        if u_back > 0:
            ret = list(reversed(_partial(pts, turn)))   # the drive so far, reversed (back toward HOME)
            rb = _partial(ret, u_back)
            d.line(rb, fill=blue + (255,), width=12, joint="curve")
            car = rb[-1]
            ang = heading(rb) if len(rb) > 1 else ang + math.pi
        ch_img = _chevron(ang, blue if u_back > 0 else tuple(accent))
        cv.alpha_composite(ch_img, (int(car[0] - ch_img.width / 2), int(car[1] - ch_img.height / 2)))
        cv.alpha_composite(_route_header(beat, accent, cw, minutes, late), (0, 0))
        if glyph:
            g = _uturn_glyph(AMBER)
            tp = _partial(pts, turn)[-1]
            gx = int(min(max(tp[0] + 40, mx), mx + mw - g.width))
            gy = int(max(my, tp[1] - g.height - 40))
            cv.alpha_composite(g, (gx, gy))
        return cv

    els.append(El(frame(0, 0, eta, False, False), bx, y, s0, "slide", until=s0 + 0.3))
    nd = 14
    for k in range(nd):
        u = (k + 1) / nd
        t0_ = s0 + 0.3 + k * (drive - 0.3) / nd
        left = eta - int(round(eta * turn * u))
        els.append(El(frame(u, 0, left, False, False), bx, y, t0_, "none", until=s0 + 0.3 + (k + 1) * (drive - 0.3) / nd))
    mid = eta - int(round(eta * turn))
    fin = int(beat.get("final", eta + back))
    els.append(El(frame(1, 0, mid, False, False), bx, y, s0 + drive, "none", until=ua))
    nb = 12
    for k in range(nb):
        u = (k + 1) / nb
        m_ = int(round(mid + (fin - mid) * u))
        last = k == nb - 1
        els.append(El(frame(1, u, m_, last, True), bx, y, ua + k * bd / nb, "none", until=None if last else ua + (k + 1) * bd / nb))
    if beat.get("reason"):
        rs = chip(beat["reason"].upper(), AMBER, size=40, fg=(20, 20, 20))
        els.append(El(rs, (W - rs.width) // 2 - 10, y + ch + 8, ua + 0.05, "pop"))
    beat["_rt_drive"] = [beat["t0"] + s0 + 0.3 + k * 0.42 for k in range(int((drive - 0.3) / 0.42) + 1)]
    beat["_rt_uturn"] = beat["t0"] + ua
    beat["_rt_late"] = beat["t0"] + ua + bd
    if beat.get("lines"):
        rws, _ = big_rows(beat["lines"], accent, x, y + ch + (110 if beat.get("reason") else 34), ua + bd + 0.2, hi=118, min_size=92)
        els += rws
    return els


def audio_plan(spec, total):
    series = spec.get("series", "").lower()
    style = spec.get("music", {}).get("style") or music.SERIES_TO_STYLE.get(series, "topical")
    beats = spec["beats"]
    accents = [b["t0"] for b in beats if b["t0"] > 0.2]
    sfx, bed = [("impact_bass_short", 0.3, -6)], None
    tapestop = []  # (Dec 28) (stop_at, resume_at) pairs for music.make tapestop
    fanfare = []  # (Dec 27) milestone fanfare times (music.make fanfare_at)
    climb = []   # (Dec 19) times the arena-organ climb resolves on (music.compose climb_to)
    heart = []   # (Jan 1) (t0, t1) heartbeat tension windows (music.make heartbeat)
    halftime = []   # (Jan 2, 2027) (t0, t1) half-time "reroute" windows (music.make halftime)
    for k, b in enumerate(beats[1:], 1):
        sfx.append(("whoosh_fast" if k % 2 else "whoosh_small_sweep", max(0, b["t0"] - 0.22), -9))
    last = beats[-1]["t0"]
    if style == "debate":
        bed = ("crowd_ambient_sports", -27)
        sfx.append(("buzz_gameshow_in", last + 0.05, -7))
        for b in beats:
            if b.get("kind") == "side":
                sfx.append(("hit_wood_hard", b["t0"] + 0.05, -6))
    elif style == "ledger":
        bed = ("hum_machine", -34)
        for b in beats:
            if b.get("kind") == "panel" and b.get("_ticks"):   # printing receipt (Dec 15)
                sfx += [("key_press_atm", t, -15) for t in b["_ticks"]]
                sfx.append(("coins_clink", b["_total_at"], -8))
                sfx.append(("money_bag_drop", b["_total_at"] + 0.04, -11))   # (Dec 17) weight under the TOTAL stamp
                sfx.append(("paper_slide", b["t0"] + 0.05, -13))             # (Dec 17) receipt slides in
                sfx.append(("coins", b["_count_at"], -12))
                accents.append(b["_total_at"])
            elif b.get("kind") == "panel":
                sfx.append(("coins_clink", b["t1"] - 1.2, -8))
    elif style == "holiday":
        bed = ("fireplace_crackle", -27) if spec.get("music", {}).get("fireside") else ("crowd_ambient_sports", -31)
        sfx.append(("sleigh_bells", 0.05, -16))
        sfx.append(("bell_hit_magic", last + 0.05, -14))
    elif style == "fieldguide":
        bed = ("crowd_ambient_sports", -31)
        sfx.append(("whistle_ref_short", last + 0.1, -12))
    elif style == "4am":
        bed = ("clock_tick_close", -22)
        if not spec.get("music", {}).get("no_drive_sfx"):   # (Dec 19) opt out on stay-home mornings
            sfx += [("keys_moving", 0.5, -14), ("car_door_slam", 1.6, -11)]
    else:
        bed = ("crowd_ambient_sports", -28)
        sfx.append(("horn_hockey_buzzer", last + 0.1, -14))
    for b in beats:
        if b.get("kind") == "timeline" and b.get("_ticks"):   # (Dec 16) a tick per timestamp
            sfx += [("clock_tick_single", t, -10) for t in b["_ticks"]]
            accents += b["_ticks"][-1:]
        if b.get("kind") == "checklist" and b.get("_ticks"):   # (Dec 18) pencil tick per checked row
            sfx += [("pencil_check", t - 0.05, -13) for t in b["_ticks"]]
            accents += b["_ticks"][-1:]
        if b.get("tear") and b["t0"] > 0.5:                     # (Dec 25) wrapping-paper rip
            sfx.append(("paper_slide", max(0.0, b["t0"] - 0.2), -14))
            sfx.append(("paper_crumple", b["t0"] + 0.01, -8))
            sfx.append(("whoosh_light_pop", b["t0"] + 0.06, -12))
        if b.get("flash"):                                      # (Dec 18) camera flash
            sfx.append(("camera_shutter_click", max(0.0, b["t0"] - 0.02), -8))
        if b.get("kind") == "meter" and b.get("_slide_at"):   # (Dec 17) puck slides, then lands
            sfx.append(("glass_plate_slide", b["_slide_at"], -12))
            sfx.append(("hit_wood_hard", b["_settle_at"], -8))
            accents.append(b["_settle_at"])
        if b.get("kind") == "scoreboard" and b.get("_zero_at"):   # (Dec 19) bleeps each second, horn at 0:00
            sfx.append(("scoreboard_countdown_bleeps", b["_bleep_at"], -13))
            sfx.append(("horn_hockey_buzzer", b["_zero_at"] + 0.03, -9))
            accents.append(b["_zero_at"])
            climb.append(b["_zero_at"])
        if b.get("kind") == "chat" and b.get("_pops"):   # (Dec 20) message pop per bubble
            sfx += [("chat_pop" if j % 2 == 0 else "chat_pop_dry", t, -9) for j, t in enumerate(b["_pops"])]
            accents += b["_pops"][-1:]
        if b.get("kind") == "tag" and b.get("_tag_drop") is not None:   # (Dec 21) paper on the drop
            sfx.append(("paper_crinkle", b["_tag_drop"], -13))
            sfx.append(("page_turn", b["_tag_settle"], -11))
            accents.append(b["_tag_settle"])
        if b.get("kind") == "board" and b.get("_marks"):   # (Dec 22) marker squeak per vote, pop on result
            sfx += [("chalk_write_short", t, -15) for t in b["_marks"]]
            if b.get("_result_at"):
                sfx.append(("chalk_write_short", b["_result_at"] - 0.25, -14))
                accents.append(b["_result_at"])
        if b.get("kind") == "request" and b.get("_req_at") is not None:   # (Dec 23) bell in, pop per family, ding on buttons
            sfx.append(("bell_notification", b["_req_at"], -12))
            sfx += [("chat_pop_dry", t, -17) for t in b["_req_ticks"]]
            sfx.append(("positive_notification", b["_req_btn"], -13))
            accents.append(b["_req_btn"])
        if b.get("kind") == "hanger" and b.get("_hang_flip") is not None:   # (Dec 26) card on the knob, knock, flip
            sfx.append(("paper_slide", max(0.0, b["_hang_drop"] - 0.12), -15))
            sfx.append(("hit_wood_hard", b["_hang_drop"], -16))
            sfx.append(("door_knock_hotel", b["_hang_knock"], -6))
            sfx.append(("whoosh_small_sweep", b["_hang_flip"] - 0.05, -12))
            sfx.append(("page_turn", b["_hang_flip"] + 0.2, -10))
            accents.append(b["_hang_flip"] + 0.21)
        if b.get("kind") == "odometer" and b.get("_odo_clicks") is not None:   # (Dec 27) drum clicks, horn + fanfare on the milestone
            sfx += [("odometer_click", t, -11 - (3 if j % 2 else 0)) for j, t in enumerate(b["_odo_clicks"])]
            sfx.append(("hit_wood_hard", b["_odo_end"], -12))
            if b.get("_odo_mil") is not None:
                sfx.append(("horn_hockey_buzzer", b["_odo_mil"] + 0.02, -13))
                fanfare.append(b["_odo_mil"])
                accents.append(b["_odo_mil"])
        if b.get("kind") == "replay" and b.get("_rp_rws") is not None:   # (Dec 28) tape rewind per rewind, tape stop on pause
            sfx.append(("whoosh_light_pop", b["t0"] + 0.02, -13))
            sfx += [("tape_rewind", t, -11) for t in b["_rp_rws"]]
            sfx += [("chat_pop_dry", t + b.get("rw", 0.5), -18) for t in b["_rp_rws"]]   # counter ticks +1
            if b.get("_rp_pause") is not None:
                sfx.append(("pencil_check", b["_rp_pause"], -16))
                if b.get("tapestop", True):
                    tapestop.append((b["_rp_pause"], b["t1"]))
                accents.append(b["_rp_pause"])
        if b.get("kind") == "report" and b.get("_rc_stamps"):   # (Dec 29) card drop, a stamp + scribble per grade, squeak on the ring
            sfx.append(("paper_slide", max(0.0, b["_rc_drop"] - 0.05), -13))
            sfx += [("pencil_scribble", t - 0.06, -12) for t in b["_rc_stamps"]]
            sfx += [("hit_wood_hard", t, -19) for t in b["_rc_stamps"]]
            if b.get("_rc_ring") is not None:
                sfx.append(("chalk_write_short", b["_rc_ring"] - 0.05, -12))
                accents.append(b["_rc_ring"])
            if b.get("_rc_comment") is not None:
                sfx.append(("pencil_scribble", b["_rc_comment"], -15))
        if b.get("kind") == "strike" and b.get("_st_marks"):   # (Dec 30) pad slides in, marker scribble per strike
            sfx.append(("paper_slide", max(0.0, b["_st_drop"] - 0.05), -13))
            sfx += [("pencil_scribble", t - 0.02, -10) for t in b["_st_marks"]]
            sfx += [("chalk_write_short", t + 0.28, -18) for t in b["_st_marks"]]
            accents += b["_st_marks"][-1:]
            if b.get("_st_kept") is not None:
                sfx.append(("pencil_check", b["_st_kept"], -11))
        if b.get("kind") == "flipcal" and b.get("_fc_flip") is not None:   # (Dec 31) block slides in, page rips off
            sfx.append(("paper_slide", max(0.0, b["_fc_drop"] - 0.05), -14))
            sfx.append(("paper_tear_page", max(0.0, b["_fc_flip"] - 0.32), -7))
            sfx.append(("whoosh_small_sweep", b["_fc_flip"] + 0.05, -15))
            accents.append(b["_fc_flip"])
        if b.get("kind") == "envelope" and b.get("_env_open") is not None:   # (Jan 1) slide in, flap, card rises, thud
            sfx.append(("paper_slide", max(0.0, b["_env_drop"] - 0.05), -13))
            sfx.append(("envelope_flap", b["_env_open"] - 0.02, -8))
            sfx.append(("paper_slide", b["_env_open"] + 0.3, -15))
            sfx.append(("hit_wood_hard", b["_env_land"], -10))
            accents.append(b["_env_land"])
            if spec.get("music", {}).get("heartbeat", True):
                heart.append((b["_env_drop"], b["_env_land"]))
        if b.get("kind") == "route" and b.get("_rt_uturn") is not None:   # (Jan 2, 2027) signal ticks, nav chime, U-turn, half-time
            sfx.append(("whoosh_light_pop", b["t0"] + b.get("start", 0.2), -14))
            sfx += [("turn_signal", t, -15) for t in b["_rt_drive"][:2]]
            sfx.append(("nav_chime", b["_rt_uturn"] - 0.02, -9))
            sfx.append(("tire_screech_short", b["_rt_uturn"] + 0.08, -17))
            sfx.append(("hit_wood_hard", b["_rt_late"], -12))
            accents.append(b["_rt_uturn"])
            if spec.get("music", {}).get("halftime", True) and b["t1"] - b["_rt_uturn"] > 1.2:
                halftime.append((b["_rt_uturn"], b["t1"]))
                sfx.append(("reverse_swell", b["t1"] - 1.2, -11))
        if b.get("kind") == "versus":
            sfx.append(("hit_wood_hard", b["t0"] + 0.05, -7))
            sfx.append(("hit_wood_hard", b["t0"] + b.get("b_delay", 1.6) + 0.05, -7))
            accents.append(b["t0"] + b.get("b_delay", 1.6))
    m = spec.get("music", {})
    if style == "debate" and not climb and len(beats) > 2:   # debate: climb into the end card
        climb.append(beats[-1]["t0"])
    if m.get("auld"):   # (Dec 31) the organ's Auld Lang Syne quote owns the end-card arrival
        climb = [c for c in climb if abs(c - beats[-1]["t0"]) > 0.5]
        sfx.append(("party_horn", beats[-1]["t0"] + 0.45, -15))
    if m.get("countdown"):   # (Dec 29) the bell countdown owns the end-card arrival: no organ climb or stop-time there
        climb = [c for c in climb if abs(c - beats[-1]["t0"]) > 0.5]
        sfx.append(("clock_gong", beats[-1]["t0"] + 0.02, -9))
    spec["_climb"] = climb + list(m.get("climb", []))
    spec["_fanfare"] = fanfare + list(m.get("fanfare", []))
    # (Dec 20) stop-time break into the end card for every style without a climb there
    stops = list(m.get("stops", []))
    if not m.get("no_stop") and not m.get("countdown") and not m.get("auld") and style not in ("debate", "4am") and len(beats) > 2 and beats[-1]["t0"] > 6:
        if not any(abs(c - beats[-1]["t0"]) < 0.5 for c in spec["_climb"]):
            stops.append(beats[-1]["t0"])
    # (Dec 28) a tape stop into the next beat replaces the stop-time break at that same spot
    stops = [t for t in stops if not any(abs(t - r) < 0.3 for _, r in tapestop)]
    spec["_stops"] = stops
    spec["_tapestop"] = tapestop
    spec["_heart"] = heart + [tuple(h) for h in m.get("heart", [])]
    spec["_halftime"] = halftime + [tuple(h) for h in m.get("halftime_at", [])]
    sfx += [tuple(s) for s in m.get("sfx", [])]
    if m.get("bed"):
        bed = tuple(m["bed"])
    return style, accents, sfx, bed


def music_true_peak(path):
    """True peak (dBTP) of a file's audio via ffmpeg ebur128, or None."""
    r = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    vals = [ln.split()[1] for ln in r.stderr.splitlines() if ln.strip().startswith("Peak:")]
    try:
        return float(vals[-1])
    except (IndexError, ValueError):
        return None


# ------------------------------------------------------------------ build
def build(spec, out):
    beats = spec["beats"]
    assert beats[0]["t0"] == 0, "beat 0 must start at 0 (frame 0 is the thumbnail)"
    total = beats[-1]["t1"]
    accent = tuple(spec.get("accent", RED))
    rnd = random.Random(spec.get("music", {}).get("seed", 1))
    lib = library()
    G = make_grade(rnd.randrange(1 << 30))

    # shot timeline (loop the list if needed)
    timeline, t, k = [], 0.0, 0
    shots = spec["shots"]
    while t < total - 1e-6:
        s = shots[k % len(shots)]
        d = min(s["dur"], total - t)
        timeline.append((t, t + d, s))
        t += d
        k += 1
    layers = [build_beat(b, accent, spec.get("follow"), i == len(beats) - 1) for i, b in enumerate(beats)]

    tmp = tempfile.mkdtemp()
    silent = os.path.join(tmp, "v.mp4")
    enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                            "-crf", "19", "-maxrate", "9M", "-bufsize", "18M",
                            "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    n = int(round(total * FPS))
    cur, src = None, None
    vs_src = {}
    rp_feed = {}
    sw_ = spec.get("snow")
    snow = None
    if sw_:
        sw_ = sw_ if isinstance(sw_, dict) else {}
        snow = Snow(rnd.randrange(1 << 30), sw_.get("density", 1.0), sw_.get("wind", 12.0))
    tear_beats = [b for b in beats if b.get("tear") and b["t0"] > 0.5]
    tears = {}
    for tb in tear_beats:
        to_ = tb["tear"] if isinstance(tb["tear"], dict) else {}
        tears[id(tb)] = Tear(to_.get("seed", rnd.randrange(1 << 30)), to_.get("paper", "red"))
    cover_path = out.rsplit(".", 1)[0] + "-cover.jpg"
    for i in range(n):
        tt = i / FPS
        seg = next(sg for sg in timeline if sg[0] <= tt < sg[1] + 1e-9)
        if seg is not cur:
            cur = seg
            src = Source(seg[2], lib, seg[1] - seg[0], rnd)
        local = tt - seg[0]
        fr = src.frame(local)
        vb = next((b for b in beats if b.get("kind") == "versus" and b["t0"] <= tt < b["t1"]), None)
        if vb is not None:
            if vs_src.get("beat") is not vb:
                dur = vb["t1"] - vb["t0"]
                vs_src.update(beat=vb, a=Source({"id": vb["a"]["shot"], "move": "in", **vb["a"].get("opts", {})}, lib, dur, rnd),
                              b=Source({"id": vb["b"]["shot"], "move": "in", **vb["b"].get("opts", {})}, lib, dur, rnd))
            r = tt - vb["t0"]
            fr = vs_compose(vs_src["a"].frame(r), vs_src["b"].frame(r), r)
        elif i > 0 and local < 4 / FPS:  # punch-in on every cut
            z = 1.0 + 0.05 * (1 - local * FPS / 4)
            M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
            fr = cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        rpb = next((b for b in beats if b.get("kind") == "replay" and b["t0"] <= tt < b["t1"]), None)
        if rpb is not None:   # (Dec 28) replay player: soften + dim the room behind the screen
            sm = cv2.resize(fr, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
            fr = cv2.addWeighted(cv2.resize(cv2.GaussianBlur(sm, (0, 0), 2.0), (W, H)), 0.72, np.zeros_like(fr), 0.28, 0)
        fr = grade(fr, G, i)
        if rpb is not None:
            if rp_feed.get("beat") is not rpb:
                rp_feed.update(beat=rpb, feed=ReplayFeed(rpb, lib))
            r_ = tt - rpb["t0"]
            st_, mode_ = replay_at(rpb["_rp_segs"], r_)
            fr = replay_paste(fr, rpb["_win"], rp_feed["feed"].get(st_), mode_, r_, G[0])
        if snow is not None:   # (Dec 24) parallax snowfall under the type
            bnow = next((b for b in beats if b["t0"] <= tt < b["t1"]), beats[-1])
            if bnow.get("snow", True):
                fr = snow.apply(fr, tt)
        fb_ = next((b for b in beats if b.get("flash") and b["t0"] > 0 and b["t0"] <= tt < b["t0"] + 0.32), None)
        if fb_ is not None:   # (Dec 18) camera flash: white bloom decaying over 0.3 s
            u = (tt - fb_["t0"]) / 0.32
            a_ = 0.88 * (1 - u) ** 2
            fr = cv2.addWeighted(fr, 1 - a_, np.full_like(fr, 255), a_, 0)
        for b, els in zip(beats, layers):
            if b["t0"] <= tt < b["t1"]:
                for el in els:
                    composite(fr, el, tt - b["t0"], b["t1"] - tt if b is not beats[-1] else 9)
        for tb in tear_beats:   # (Dec 25) wrapping-paper rip over the beat change
            t0_ = tb["t0"]
            if t0_ - Tear.DROP <= tt < t0_ + Tear.RIP:
                fr = tears[id(tb)].apply(fr, (tt - (t0_ - Tear.DROP)) / Tear.DROP, (tt - t0_) / Tear.RIP)
        if i == 0:
            cv2.imwrite(cover_path, fr, [cv2.IMWRITE_JPEG_QUALITY, 92])
        enc.stdin.write(fr.tobytes())
    enc.stdin.close()
    enc.wait()

    style, accents, sfx, bed = audio_plan(spec, total)
    wav = os.path.join(tmp, "a.wav")
    info = music.make(wav, total, style, spec.get("music", {}).get("seed", 1), accents=accents,
                      logo_at=[0.0, max(0.0, beats[-1]["t0"] + 0.1)], sfx=sfx, bed=bed,
                      climb_to=spec.get("_climb", []), stops=spec.get("_stops", []),
                      fireside=bool(spec.get("music", {}).get("fireside")),
                      lift_to=([beats[-1]["t0"]] if spec.get("music", {}).get("lift") else []),
                      choir=spec.get("music", {}).get("choir"), fanfare_at=spec.get("_fanfare", []),
                      tapestop=spec.get("_tapestop", []),
                      countdown_to=([beats[-1]["t0"]] if spec.get("music", {}).get("countdown") else []),
                      auld_to=([beats[-1]["t0"]] if spec.get("music", {}).get("auld") else []),
                      heartbeat=spec.get("_heart", []), halftime=spec.get("_halftime", []))
    def mux(gain_db=0.0):
        # (Dec 18) 15 ms fade-in: the logo + impact land on sample 0, and that hard onset made AAC
        # overshoot (+1 to +3.5 dBTP on the first frame); a fast -2 dB sample limiter catches transient-only
        # peaks before AAC so the guard below rarely has to turn the whole mix down.
        # (Dec 19) that limiter now runs 4x oversampled (192 kHz), so it catches inter-sample peaks too:
        # the horn + organ-climb Debate reel needed a -1.4 dB whole-mix guard (landing at -15.4 LUFS) before this.
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a",
                        "-af", f"afade=t=in:st=0:d=0.015,aresample=192000,alimiter=limit=0.80:attack=0.5:release=40:level=false,"
                        f"aresample=48000,volume={gain_db:.2f}dB",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest",
                        "-movflags", "+faststart", out], check=True)
    mux()
    # (Dec 18) true-peak guard: AAC encoding can push inter-sample peaks over the -1 dBTP target
    # (a 4am reel measured +1.0 dBTP). Measure the final file and, if needed, re-encode the audio
    # with just enough gain reduction to land at -1.2 dBTP.
    tp = music_true_peak(out)
    if tp is not None and tp > -1.2:
        mux(-1.2 - tp - 0.3)
        info["tp_guard_db"] = round(-1.5 - tp, 2)
    # captions
    def ts(x):
        ms = int(round(x * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    with open(out.rsplit(".", 1)[0] + ".srt", "w") as fh:
        for k, b in enumerate(beats, 1):
            if b.get("kind") == "versus" and not b.get("srt"):
                b["srt"] = f"Side A: {b['a']['label']}. {b['a'].get('line', '')} Side B: {b['b']['label']}. {b['b'].get('line', '')}".replace("*", "")
            if b.get("kind") == "meter" and not b.get("srt"):
                b["srt"] = (" ".join(b.get("lines", [])) + f" {b['left']} or {b['right']}. {b.get('pin', 'Where I land')}: closer to "
                            + (b["left"] if b.get("at", 0.5) < 0.5 else b["right"]) + ". " + b.get("sub", "")).replace("*", "")
            if b.get("kind") == "checklist" and not b.get("srt"):
                ck = b.get("checked", [True] * len(b["rows"]))
                b["srt"] = (b.get("title", "") + ": " + "; ".join(("[x] " if c else "[ ] ") + r for r, c in zip(b["rows"], ck))
                            + ". " + " ".join(b.get("lines", []))).replace("*", "")
            if b.get("kind") == "timeline" and not b.get("srt"):   # (Dec 27) timeline beats had empty captions
                b["srt"] = " ".join(f"{tm} {tx}" for tm, tx in b["rows"]) + (" " + " ".join(b.get("lines", [])) if b.get("lines") else "")
            if b.get("kind") == "odometer" and not b.get("srt"):   # (Dec 27)
                b["srt"] = (" ".join(b.get("lines", [])) + f" ${b['from']:,.2f} rolls to ${b['to']:,.2f}. " + b.get("stamp", "") + " " + b.get("sub", "")).replace("*", "").strip()
            if b.get("kind") == "report" and not b.get("srt"):   # (Dec 29)
                b["srt"] = (" ".join(b.get("lines", [])) + " " + b.get("title", "Report card") + ": " +
                            "; ".join(f"{r} {g}" for r, g in b["rows"]) + (". " + b["comment"] if b.get("comment") else "")).replace("*", "").strip()
            if b.get("kind") == "strike" and not b.get("srt"):   # (Dec 30)
                nt = b.get("notes", [])
                st_ = set(b.get("struck", range(len(b["rows"]))))
                b["srt"] = (" ".join(b.get("lines_top", [])) + " " + b.get("title", "") + ": " + "; ".join(
                    r + (f" (crossed out{', ' + nt[k] if k < len(nt) and nt[k] else ''})" if k in st_ else (" (kept)" if b.get("kept") == k else ""))
                    for k, r in enumerate(b["rows"])) + ". " + " ".join(b.get("lines", []))).replace("*", "").strip()
            if b.get("kind") == "replay" and not b.get("srt"):   # (Dec 28)
                b["srt"] = (" ".join(b.get("lines", [])) + f" Replay. Watched {b.get('count_from', 7) + b.get('rewinds', 3)} times. "
                            + b.get("sub", "")).replace("*", "").strip()
            if b.get("kind") == "envelope" and not b.get("srt"):   # (Jan 1)
                b["srt"] = (" ".join(b.get("lines_top", [])) + f" {b.get('card_label', '')}: {b.get('amount', '')}. {b.get('card_sub', '')} "
                            + " ".join(b.get("lines", []))).replace("*", "").strip()
            if b.get("kind") == "request" and not b.get("srt"):   # (Dec 23)
                b["srt"] = (" ".join(b.get("lines", [])) + f" Payment request from {b.get('from', 'team parent').lower()}: "
                            f"{b.get('amount', '')}. {b.get('memo', '')} Paid {b.get('paid', [0, 0])[1]} of {b.get('of', 14)}. "
                            + " or ".join(b.get("buttons", [])) + "?").replace("*", "").strip()
            txt = b.get("srt") or " ".join(x.replace("*", "") for x in
                                         ([b.get("label", "")] if b.get("label") else []) + b.get("lines", []))
            fh.write(f"{k}\n{ts(b['t0'])} --> {ts(b['t1'])}\n{txt.strip()}\n\n")
    info["sfx"] = sorted({s[0] for s in sfx} | ({bed[0]} if bed else set()))
    return info


if __name__ == "__main__":
    print(json.dumps(build(json.load(open(sys.argv[1])), sys.argv[2])))
