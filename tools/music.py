"""Original music for reels, played on REAL sampled instruments (FluidSynth + a General MIDI
soundfont), plus a real-SFX mix bus and broadcast loudness.

Replaces lib.make_music (raw sine oscillators). Every reel gets a different key, tempo,
progression, groove and instrument palette from the seed, inside a per-series sound:

  debate     - rink-organ game show: drawbar organ stabs + call/response riff, brass answers,
               stomp-clap kit, pick bass. Accents = crash + brass/orchestra hit.
  ledger     - dry and plucky: pizzicato strings, walking upright bass, brushed kit,
               vibraphone "ding" on the total.
  fieldguide - mock nature documentary: string pad, pizzicato, flute/clarinet/bassoon
               melody, marimba, harp glisses on accents.
  4am        - quiet lo-fi: Rhodes 7th/9th chords, soft swung kick/rim, finger bass,
               tape-warm filter; pair with clock-tick SFX.
  topical    - rink-organ rock: rock organ, overdrive guitar chug, power kit.
  stops      - (Dec 20) any style: music.make(..., stops=[t]) = stop-time break, the band drops out
               for two beats before t (side-stick + clap pickup in the hole) and slams back on t.
               rinkreel uses it into the end card for every non-debate style. Topical palette +
               clavinet lead / distortion-guitar answer.
  stars      - (Dec 21) 4am: a seeded "starlight" layer - sparse celesta / music-box droplets two
               octaves up on chord tones (2-3 per bar, never on the downbeat, soft, panned right
               and drenched in reverb), thinning out as the "first light" swell arrives; music-box
               answer option.
  climb      - (Dec 19) any style: music.make(..., climb_to=[t]) adds an accelerating chromatic
               arena-organ run + snare roll that resolves on t (debate does this automatically into
               the end card / scoreboard horn). Palettes: ledger banjo lead, 4am felt-grand lead and
               kalimba answer.
  holiday    - (Dec 15) rink shuffle: celesta/music-box/glock lead, muted trumpet or clarinet
               answers, swung two-feel upright bass, brushes + tambourine jingle, tubular-bell
               chimes on accents; pair with the sleigh-bell SFX. Original tune, never a carol.
  fireside   - (Dec 24) holiday option (music.make(..., fireside=True); rinkreel spec
               "music": {"style": "holiday", "fireside": true}): Christmas-Eve living room instead of the
               rink - a Travis-picked nylon guitar (alternating root/fifth thumb, swung offbeat pinches,
               humanised timing) replaces the organ stabs, French horn / clarinet answers, a quiet brush
               swirl replaces the tambourine, and rinkreel lays a real fireplace-crackle bed under it.
  pond       - (Dec 22) outdoor-rink folk stomp: strummed steel-string acoustic (down/up 8ths,
               each chord rolled low-to-high on downs, high-to-low on ups), fiddle / harmonica /
               accordion / banjo lead, banjo / ocarina / whistle answers, boom-chick acoustic bass or
               tuba, foot-stomp + hand-clap kit with a shaker, glockenspiel "ice sparkle" accents.
  harmony    - (Dec 23) any style: the lead is doubled in diatonic thirds above (or sixths below,
               seeded) over the two bars into the end card, on its own track panned opposite.
  lift       - (Dec 25) any style: music.make(..., lift_to=[t]) = key change up a whole step at t
               (every pitched note after t, incl. the logo + stop stab), led in by a V7 pivot of the
               new key on the accent voice in the beat before, crash on arrival. rinkreel spec
               "music": {"lift": true} lifts into the end card.
  choir      - (Dec 26) arena choir swell: real sampled Choir Aahs / Voice Oohs / Synth Voice holding the
               chord tones over the 2 bars into the end card, re-struck every beat with rising velocity
               (crescendo), top voice doubled on the last bar, landing on the tonic with the end card.
               Automatic for debate/topical on ~70% of seeds; music.make(..., choir=True/False) forces it.
  fanfare    - (Dec 27) any style: music.make(..., fanfare_at=[t]) = original milestone brass call
               (triplet pickup, 1-3-5 climb, held octave tonic on t; trumpet + brass section an octave
               under, timpani roll and hits, crash), band ducked under it. rinkreel's odometer beat
               fires it when the running total crosses its "milestone".
  garage     - (Dec 14) surf/garage: tremolo-picked clean guitar, baritone/tenor sax answers,
               palm-muted chugs, floor-tom surf beat, spring-reverb slap. Pick with music.style.
  tapestop   - (Dec 28) any style: music.make(..., tapestop=[(stop_at, resume_at)]) = a real tape stop on the
               rendered band (rate ramps 1 -> 0 over 0.5 s, pitch and speed fall together, level sags), silence,
               then the band drops back in on its own timeline. rinkreel's replay beat fires it on the pause.
  countdown  - (Dec 29) any style: music.make(..., countdown_to=[t]) = midnight countdown into t: band thins for 4 beats,
               tubular bell + glockenspiel strike a falling 5-4-3-2 line with claves 8ths and a rising floor tom, then
               bells hit the tonic in octaves with a crash. rinkreel spec "music": {"countdown": true} (adds clock_gong SFX).
  auld       - (Dec 31) any style: music.make(..., auld_to=[t]) = the rink organist quotes the opening phrase of
               "Auld Lang Syne" (traditional Scottish air, public domain; our own arrangement) on drawbar organ in
               octaves with block-chord stabs (V pickup, I bar, V bar) on a percussive organ, ending so the band
               and the sonic logo land on the tonic at t. Band drops out under it (bass + kit soft). Minor keys
               get the minor-mode version. rinkreel spec "music": {"auld": true} for New Year's Eve reels.
  heartbeat  - (Jan 1, 2027) any style: music.make(..., heartbeat=[(t0, t1)]) = the band drops to a tempo-locked
               lub-dub (kick + low timpani, lighter kick on the dub) under a swelling tremolo-strings drone on
               tonic + fifth, high harmonic on the last beat, then crash + full band back on t1. rinkreel's
               envelope beat holds it from the slide-in until the card lands (the money reveal).
  halftime   - (Jan 2, 2027) any style: music.make(..., halftime=[(t0, t1)]) = a half-time "reroute" feel: the kit
               drops its own groove inside the window for a half-time one (kick on 1 + a soft kick on the "and" of 2,
               snare + clap on 3, closed hat quarters, open hat on the last 8th), bass keeps only beat-1/beat-3
               notes held for two beats, lead/answer/pads pulled back ~30%, a tom pickup into t1 and crash + kick on t1.
               rinkreel's route beat holds it from the U-turn to the beat's end, with sfx_synth reverse_swell into t1.
  fieldguide (Dec 28) palette: + harp (46) / celesta (8) answer and English horn (69) lead options.
All styles (Dec 14): call/response instruments panned left/right (mirrored per seed), pads
and chugs off-centre, per-style reverb sends (CC91), so the mix has width and depth.

Signature: a 3-stab rink-organ sonic logo ("da-da-DAAH": root, root, fifth-up) at t=0 and
before the follow line. Original, not "Charge!" or any arena tune.

Usage from python:
    import music
    music.make(out_wav, seconds=21.5, style="debate", seed=12,
               accents=[1.4, 5.2, 9.0], logo_at=[0.0, 18.6],
               sfx=[("whoosh_fast", 1.3, -8), ...], bed=("crowd_ambient_sports", -26))
CLI quick test:  python3 music.py debate 20 7 /tmp/x.wav

Soundfont: $SOUNDFONT, else assets/audio/MuseScore_General.sf3 (MIT; downloaded on first
use from ftp.osuosl.org, not committed), else /usr/share/sounds/sf2/FluidR3_GM.sf2 (MIT).
Needs: apt-get install fluidsynth; pip install pretty_midi.
"""
import json, math, os, random, shutil, subprocess, sys, tempfile

import pretty_midi as pm
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SFX_DIR = os.path.join(REPO, "assets", "audio", "sfx")
SF_URL = "https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/MuseScore_General.sf3"
SR = 48000

# ----------------------------------------------------------------- harmony
MAJOR = [0, 2, 4, 5, 7, 9, 11]
MINOR = [0, 2, 3, 5, 7, 8, 10]
PROGS = {
    "major": [["I", "V", "vi", "IV"], ["I", "IV", "vi", "V"], ["vi", "IV", "I", "V"],
              ["I", "vi", "IV", "V"], ["IV", "I", "V", "vi"], ["I", "iii", "IV", "V"],
              ["I", "V", "IV", "IV"], ["ii", "V", "I", "vi"]],
    "minor": [["i", "VI", "III", "VII"], ["i", "iv", "VII", "III"], ["i", "VII", "VI", "VII"],
              ["i", "iv", "v", "i"], ["VI", "VII", "i", "i"], ["i", "III", "VII", "iv"]],
}
DEG = {"i": 0, "ii": 1, "iii": 2, "iv": 3, "v": 4, "vi": 5, "vii": 6}


def chord(tonic, mode, numeral, sevenths=False, octave=4):
    scale = MAJOR if mode == "major" else MINOR
    d = DEG[numeral.lower()]
    root = 12 * (octave + 1) + tonic + scale[d]
    third = scale[(d + 2) % 7] + (12 if (d + 2) >= 7 else 0)
    fifth = scale[(d + 4) % 7] + (12 if (d + 4) >= 7 else 0)
    base = 12 * (octave + 1) + tonic
    notes = [root, base + third, base + fifth]
    # force quality from the numeral case (borrowed chords like VII in minor)
    want_major = numeral.isupper()
    if want_major and notes[1] - notes[0] == 3:
        notes[1] += 1
    if not want_major and notes[1] - notes[0] == 4:
        notes[1] -= 1
    if notes[2] - notes[0] != 7:
        notes[2] = notes[0] + 7
    if sevenths:
        sev = scale[(d + 6) % 7] + (12 if (d + 6) >= 7 else 0)
        notes.append(base + sev)
    return notes


def scale_notes(tonic, mode, lo, hi):
    sc = MAJOR if mode == "major" else MINOR
    return [n for n in range(lo, hi + 1) if (n - tonic) % 12 in sc]


# ----------------------------------------------------------------- styles
STYLES = {
    # Dec 17: + arena pipe organ (19) lead and trombone section (57) answers
    "debate": dict(bpm=(118, 134), modes=["minor", "major", "minor"], swing=0.0,
                   lead=[16, 17, 18, 19], answer=[61, 56, 62, 57], bass=[34, 33, 32], kit=[0, 16, 8]),
    "ledger": dict(bpm=(96, 110), modes=["major", "minor"], swing=0.58,
                   lead=[45, 6, 46, 105], answer=[11, 9, 13, 70], bass=[32], kit=[40]),  # Dec 17: harpsichord / harp leads, bassoon answer; Dec 19: banjo lead
    # 4am (Dec 16): vibraphone lead / nylon-guitar answer options, plus a seeded nylon-guitar
    # 8th-note arpeggio layer and a "first light" string swell over the last two bars.
    # fieldguide (Dec 18): + piccolo lead option and a seeded "tiptoe" layer: staccato
    # pizzicato/col-legno steps creeping up chromatically, the nature-doc "sneaking up on the
    # specimen" figure, under bars 1..n-2; timpani roll into the end card.
    "fieldguide": dict(bpm=(84, 100), modes=["major", "minor"], swing=0.0,
                       lead=[73, 71, 68, 72, 69], answer=[12, 45, 70, 46, 8], bass=[45], kit=[48]),  # Dec 28: + English horn lead, harp / celesta answers
    "4am": dict(bpm=(70, 82), modes=["major", "minor"], swing=0.6,
                lead=[4, 5, 11, 0], answer=[11, 4, 24, 108, 10], bass=[33, 32], kit=[0, 32]),  # Dec 21: + music-box answer  # Dec 19: felt grand lead, kalimba answer
    # Dec 20: + clavinet lead (7) and distortion-guitar answer (30) options
    "topical": dict(bpm=(120, 140), modes=["major", "minor"], swing=0.0,
                    lead=[18, 16, 7], answer=[29, 61, 30], bass=[34], kit=[16, 0]),
    # added 2026-12-14: garage/surf - tremolo-picked clean guitar lead, baritone/tenor sax
    # answers, palm-muted guitar chugs, driving floor-tom surf beat, spring-ish reverb.
    "garage": dict(bpm=(138, 156), modes=["minor", "major"], swing=0.0,
                   lead=[27, 26], answer=[67, 66], bass=[33, 34], kit=[0, 8]),
    # added 2026-12-15: holiday rink shuffle - celesta / music box / glockenspiel lead, muted
    # trumpet or clarinet answers, swung walking upright bass, brushes + 8th tambourine "jingle",
    # string pad with organ doubling, tubular-bell chimes on accents. Original tune, no carols.
    "holiday": dict(bpm=(104, 120), modes=["major", "major", "minor"], swing=0.64,
                    lead=[8, 10, 9], answer=[59, 71, 11], bass=[32], kit=[40, 32]),
    # added 2026-12-22: "pond" - outdoor-rink folk stomp (see docstring). For outdoor-rink,
    # pond-hockey and backyard-rink reels: daylight, cold air, everybody out on the ice.
    "pond": dict(bpm=(100, 116), modes=["major", "major", "minor"], swing=0.0,
                 lead=[40, 22, 21, 105], answer=[105, 79, 78, 22], bass=[32, 58], kit=[0]),
}
# stereo placement (CC10 pan, 0..127) and reverb send (CC91) per track, added 2026-12-14 so the
# mix has width and depth instead of every instrument stacked in the centre.
PAN = {"countdown": 92, "countdown-glock": 36, "lead": 46, "answer": 84, "pad": 74, "bass": 64, "kit": 64, "accent": 54, "logo": 64,
       "logo-kit": 64, "harm": 82, "bassoon": 88, "chug": 34, "arp": 30, "swell": 64, "tiptoe": 28, "timp": 70, "stars": 100,
       "auld": 60, "auld-chords": 76, "fanfare": 58, "fanfare-low": 72, "fanfare-timp": 66}
VERB = {"debate": 38, "ledger": 34, "fieldguide": 84, "4am": 72, "topical": 30, "garage": 62,
        "holiday": 78, "pond": 56}
SERIES_TO_STYLE = {"debate night": "debate", "the season ledger": "ledger", "season ledger": "ledger",
                   "rink field guide": "fieldguide", "4 am club": "4am", "you told us": "topical",
                   "holiday": "holiday", "outdoor rink": "pond", "pond hockey": "pond"}


class Song:
    def __init__(self, bpm, swing=0.0):
        self.m = pm.PrettyMIDI(initial_tempo=bpm)
        self.beat = 60.0 / bpm
        self.swing = swing
        self.inst = {}

    def track(self, name, program, drum=False):
        key = (name, program, drum)
        if key not in self.inst:
            i = pm.Instrument(program=program, is_drum=drum, name=name)
            self.inst[key] = i
            self.m.instruments.append(i)
        return self.inst[key]

    def t(self, beat_pos):
        """beat position -> seconds, with 8th-note swing."""
        whole = math.floor(beat_pos)
        frac = beat_pos - whole
        if self.swing and abs(frac - 0.5) < 1e-6:
            frac = self.swing
        return (whole + frac) * self.beat

    def note(self, tr, pitch, b0, dur_beats, vel):
        s = self.t(b0)
        e = s + max(0.05, dur_beats * self.beat * 0.98)
        tr.notes.append(pm.Note(int(max(1, min(127, vel))), int(pitch), s, e))

    def at(self, tr, pitch, sec, dur, vel):
        tr.notes.append(pm.Note(int(max(1, min(127, vel))), int(pitch), max(0, sec), max(0, sec) + dur))


def _logo(song, tonic, at_sec, prog=16, vel=112):
    """Rink-organ sonic logo: root, root, fifth-up (held) with full-chord stabs."""
    org = song.track("logo", prog)
    r = 12 * 6 + tonic  # C5 region
    if r > 79:
        r -= 12
    e = 0.11
    for k, (p, dt, d) in enumerate([(r, 0.0, e), (r, 0.16, e), (r + 7, 0.34, 0.55)]):
        for v in ([0, -5, -8] if k < 2 else [0, -3, -7, -12]):
            song.at(org, p + v, at_sec + dt, d, vel - (6 if v else 0))
    kit = song.track("logo-kit", 0, drum=True)
    song.at(kit, 49, at_sec + 0.34, 0.5, 100)
    song.at(kit, 36, at_sec + 0.34, 0.2, 110)


def compose(style, seconds, seed, accents=(), logo_at=(0.0,), end_sting=True, climb_to=(), stops=(), fireside=False, lift_to=(), choir=None,
            fanfare_at=(), countdown_to=(), auld_to=(), heartbeat=(), halftime=()):
    rnd = random.Random(seed)
    st = STYLES[style]
    bpm = rnd.randint(*st["bpm"])
    mode = rnd.choice(st["modes"])
    tonic = rnd.randrange(12)
    prog = rnd.choice(PROGS[mode])
    song = Song(bpm, st["swing"])
    bars = max(2, int(math.ceil(seconds / (song.beat * 4))))
    lead_p, ans_p, bass_p, kit_p = (rnd.choice(st[k]) for k in ("lead", "answer", "bass", "kit"))
    if ans_p == lead_p:   # (Dec 25) call and response on the SAME patch is no conversation: re-pick the answer
        alt = [p_ for p_ in st["answer"] if p_ != lead_p]       # (own RNG, so every other seeded choice is unchanged)
        if alt:
            ans_p = random.Random(seed * 7919 + 3).choice(alt)
    sev = style in ("4am", "ledger", "holiday")
    use_arp = style == "4am" and rnd.random() < 0.75
    use_tiptoe = style == "fieldguide" and rnd.random() < 0.8
    tiptoe_prog = rnd.choice([45, 45, 115]) if use_tiptoe else 45   # pizzicato strings, or woodblock for a dry col-legno feel
    arp_up = rnd.random() < 0.5
    use_stars = style == "4am" and rnd.random() < 0.85          # (Dec 21) starlight droplets
    stars_prog = rnd.choice([8, 10, 8]) if use_stars else 8
    info = dict(style=style, seed=seed, bpm=bpm, key=pm.note_number_to_name(60 + tonic)[:-1] + (" minor" if mode == "minor" else " major"),
                progression="-".join(prog), lead=pm.program_to_instrument_name(lead_p),
                answer=pm.program_to_instrument_name(ans_p), bass=pm.program_to_instrument_name(bass_p), kit=kit_p)
    fireside = fireside and style == "holiday"
    if fireside:   # (Dec 24) living-room palette: French horn / clarinet answers instead of muted trumpet
        ans_p = rnd.choice([60, 71, 60])
        info["answer"] = pm.program_to_instrument_name(ans_p)
        info["fireside"] = "fingerpicked nylon guitar (Travis pattern), horn/clarinet answers, no tambourine, fireplace bed"

    lead = song.track("lead", lead_p)
    ans = song.track("answer", ans_p)
    bass = song.track("bass", bass_p)
    kit = song.track("kit", kit_p, drum=True)
    pad = song.track("pad", {"debate": 16, "ledger": 48, "fieldguide": 49, "4am": 4, "topical": 18,
                             "garage": 16, "holiday": 48, "pond": 25}[style])

    # a one-bar motif (rhythm + scale-step contour) that gets re-voiced per chord
    rh_choices = {"debate": [[0, 0.5, 1.5, 2, 3], [0, 0.75, 1.5, 2.5, 3], [0, 1, 1.5, 2.5, 3.5]],
                  "ledger": [[0, 1, 1.5, 3], [0, 0.5, 2, 2.5, 3.5], [0.5, 1, 2, 3]],
                  "fieldguide": [[0, 0.5, 1, 2, 3], [0, 1.5, 2, 2.5], [0, 0.5, 1.5, 3]],
                  "4am": [[0, 1.5, 2.5], [0.5, 2, 3], [0, 2.5, 3.5]],
                  "topical": [[0, 0.5, 1, 1.5, 2.5, 3], [0, 1, 2, 2.5, 3.5]],
                  "garage": [[0, 1, 1.5, 2, 3], [0, 0.5, 1.5, 2.5, 3], [0, 1.5, 2, 3, 3.5]],
                  "holiday": [[0, 0.5, 1, 2, 3], [0, 1, 1.5, 2.5], [0.5, 1, 1.5, 2, 3]],
                  "pond": [[0, 0.5, 1, 2, 2.5, 3], [0, 1, 1.5, 2, 3], [0, 0.5, 1.5, 2, 3, 3.5]]}[style]
    rhythm = rnd.choice(rh_choices)
    contour = [rnd.choice([-2, -1, 0, 1, 2, 3]) for _ in rhythm]
    scl = scale_notes(tonic, mode, 55, 88)

    for b in range(bars):
        num = prog[b % len(prog)]
        if b == bars - 1:
            num = "I" if mode == "major" else "i"  # resolve so the loop lands home
        ch = chord(tonic, mode, num, sevenths=sev)
        b0 = b * 4
        root = ch[0] - 12 * (1 if ch[0] >= 60 else 0)
        bass_root = root - 24 if root - 24 >= 28 else root - 12
        sect = b % 4

        # ---- pads / comping
        if style == "debate":
            for q in (0.5, 1.5, 2.5, 3.5):           # offbeat organ stabs
                for n in ch:
                    song.note(pad, n, b0 + q, 0.3, 82 + (8 if q == 3.5 else 0))
        elif style == "ledger":
            for q in (1, 3):
                for n in ch:
                    song.note(pad, n, b0 + q, 0.4, 70)
        elif style == "fieldguide":
            for n in ch:
                song.note(pad, n - 12, b0, 4, 54)
            if use_tiptoe and 1 <= b <= bars - 2:   # (Dec 18) sneaking-up staccato steps
                tip = song.track("tiptoe", tiptoe_prog)
                base = ch[0] - 12 if tiptoe_prog == 45 else 76
                steps = [0, 1, 2, 3, 4, 3, 4, 5] if b % 2 else [0, 2, 1, 3, 2, 4, 3, 5]
                for q, st_ in enumerate(steps):
                    vel_t = 50 + q * 4 + (12 if q == 7 else 0)
                    song.note(tip, base + (st_ if tiptoe_prog == 45 else (st_ % 2) * 5), b0 + q * 0.5, 0.12, vel_t)
            if b == bars - 2:   # (Dec 18) timpani roll that swells into the final bar
                timp = song.track("timp", 47)
                for r_ in range(16):
                    song.note(timp, bass_root + 12 if bass_root + 12 <= 55 else bass_root, b0 + r_ * 0.25, 0.2, 40 + r_ * 4)
        elif style == "4am":
            vo = [ch[0], ch[1], ch[2]] + ([ch[3]] if len(ch) > 3 else []) + [ch[1] + 12]
            hit = [0, 2.5] if b % 2 == 0 else [0, 1.5, 3]
            for q in hit:
                for k, n in enumerate(vo):
                    song.note(pad, n - 12, b0 + q + k * 0.02, 1.2, 58 + rnd.randint(-5, 5))
            if use_arp and b >= 1:  # (Dec 16) nylon guitar broken-chord 8ths, up then down
                arp = song.track("arp", 24)
                shape = [0, 1, 2, len(ch) - 1, 2, 1, 2, 0] if arp_up else [len(ch) - 1, 2, 1, 0, 1, 2, 1, 2]
                for q, idx in enumerate(shape):
                    song.note(arp, ch[min(idx, len(ch) - 1)] - 12, b0 + q * 0.5, 0.45, 60 if q % 2 == 0 else 50)
            if use_stars and 0 < b < bars - 1:   # (Dec 21) sparse high droplets, thinning at first light
                stars = song.track("stars", stars_prog)
                k_n = 1 if b >= bars - 3 else rnd.choice([2, 2, 3])
                slots = rnd.sample([0.5, 1, 1.5, 2, 2.5, 3, 3.5], k_n)
                for q in sorted(slots):
                    n = rnd.choice(ch[:3]) + 24
                    while n > 100:
                        n -= 12
                    song.note(stars, n, b0 + q, 1.6, rnd.randint(36, 52))
            if b >= bars - 2:       # (Dec 16) "first light" string swell into the end card
                sw = song.track("swell", 49)
                for n in ch[:3]:
                    tr_n = pm.Note(int(44 + 22 * (b - bars + 2)), int(n), song.t(b0), song.t(b0 + 4))
                    sw.notes.append(tr_n)
        elif style == "garage":  # organ swells on 1 and the and-of-2, muted guitar 8th chugs
            for q, ln in ((0, 1.4), (2.5, 1.3)):
                for n in ch:
                    song.note(pad, n, b0 + q, ln, 58)
            chug = song.track("chug", 28)
            for q in range(8):
                for n in (root - 12, root - 5):
                    song.note(chug, n, b0 + q * 0.5, 0.22, 88 if q % 2 == 0 else 70)
        elif style == "holiday":  # held strings + soft organ "and" stabs on the shuffle
            for n in ch[:3]:
                song.note(pad, n - 12, b0, 4, 52)
            if fireside:
                # (Dec 24) Travis-picked nylon guitar: the thumb alternates root / fifth on every
                # beat (low, steady, a touch of palm mute), the fingers pinch the top chord tones on
                # the offbeats - swung by the song - with a melody note that walks up the chord
                # across the bar. Humanised timing and velocity so it sounds played, not sequenced.
                gtr = song.track("arp", 24)
                thumb = [root - 12, root - 5, root - 12, root - 5] if root - 12 >= 40 else [root, root + 7, root, root + 7]
                top = sorted(ch[:3])
                for q in range(4):
                    jit = rnd.uniform(-0.012, 0.012)
                    song.at(gtr, thumb[q], song.t(b0 + q) + jit, song.beat * 0.55, 70 + (6 if q == 0 else 0) + rnd.randint(-4, 4))
                    hi = top[(q + b) % 3] + (12 if q == 3 else 0)
                    song.at(gtr, hi, song.t(b0 + q + 0.5) + jit, song.beat * 0.45, 56 + rnd.randint(-5, 5))
                    if q in (1, 3):   # pinch: a second finger under the melody note
                        song.at(gtr, top[(q + b + 1) % 3], song.t(b0 + q + 0.5) + jit + 0.008, song.beat * 0.4, 48)
            else:
                horg = song.track("chug", 16)
                for q in (1.5, 3.5):
                    for n in ch:
                        song.note(horg, n, b0 + q, 0.35, 58)
        elif style == "pond":  # (Dec 22) strummed acoustic: D D-U -U D-U, rolled like a real strum
            voicing = [ch[0] - 12, ch[0] - 5 if ch[0] - 5 > ch[0] - 12 else ch[0], ch[0], ch[1], ch[2], ch[0] + 12]
            pattern = [(0, "d", 84), (1, "d", 72), (1.5, "u", 58), (2.5, "u", 60), (3, "d", 74), (3.5, "u", 56)]
            for q, dirn, v in pattern:
                notes = voicing if dirn == "d" else voicing[::-1][:4]
                for k, n in enumerate(notes):
                    song.at(pad, n, song.t(b0 + q) + k * 0.014, song.beat * 0.48, v - k * 2)
        else:  # topical rock organ: held chord + guitar chug
            for n in ch:
                song.note(pad, n, b0, 4, 70)

        # ---- bass
        if style == "debate" or style == "topical":
            for q in range(8):
                song.note(bass, bass_root + (12 if q % 2 else 0), b0 + q * 0.5, 0.45, 96)
        elif style == "garage":  # root-fifth-octave eighths
            for q, n in enumerate([0, 0, 7, 7, 12, 12, 7, 5]):
                song.note(bass, bass_root + n, b0 + q * 0.5, 0.4, 92 if q % 2 == 0 else 78)
        elif style == "holiday":  # swung two-feel: root on 1, fifth on 3, pickup into the next bar
            song.note(bass, bass_root, b0, 1.6, 90)
            song.note(bass, bass_root + 7, b0 + 2, 1.2, 82)
            song.note(bass, bass_root + 11 if mode == "major" else bass_root + 10, b0 + 3.5, 0.4, 70)
        elif style == "pond":  # boom-chick: root on 1, fifth on 3, passing tone on 4
            song.note(bass, bass_root, b0, 0.9, 92)
            song.note(bass, bass_root + 7, b0 + 2, 0.9, 84)
            song.note(bass, bass_root + (4 if mode == "major" else 3), b0 + 3, 0.5, 70)
        elif style == "ledger":  # walking quarters
            nxt = chord(tonic, mode, prog[(b + 1) % len(prog)])[0] - 24
            walk = [bass_root, bass_root + 4 if mode == "major" else bass_root + 3, bass_root + 7, nxt - 1]
            for q, n in enumerate(walk):
                song.note(bass, n, b0 + q, 0.9, 92)
        elif style == "fieldguide":
            for q, n in enumerate([bass_root + 12, bass_root + 19, bass_root + 24, bass_root + 19]):
                song.note(bass, n, b0 + q, 0.5, 74)
        else:  # 4am
            song.note(bass, bass_root, b0, 1.4, 84)
            song.note(bass, bass_root + 7, b0 + 2.5, 0.8, 70)
            if b % 2:
                song.note(bass, bass_root + 10, b0 + 3.5, 0.4, 64)

        # ---- melody: call (lead) on even bars, answer on odd bars; rest at bar 0 for the hook text
        if b >= 1:
            voice, vel = (lead, 92) if b % 2 else (ans, 86)
            anchor = min(scl, key=lambda n: abs(n - (ch[0] + 12)))
            idx = scl.index(anchor)
            vary = rnd.random() < 0.35
            for k, (q, c) in enumerate(zip(rhythm, contour)):
                step = c + (rnd.choice([-1, 1]) if vary and k == len(rhythm) - 1 else 0)
                n = scl[max(0, min(len(scl) - 1, idx + step))]
                dur = (rhythm[k + 1] - q) if k + 1 < len(rhythm) else 4 - q
                if style == "garage" and voice is lead:  # surf tremolo picking (16ths)
                    reps = max(1, int(round(min(dur, 1.0) * 4)))
                    for r in range(reps):
                        song.note(voice, n, b0 + q + r * 0.25, 0.22, vel - (0 if r == 0 else 14))
                else:
                    song.note(voice, n, b0 + q, min(dur, 1.0) * (0.6 if style == "debate" else 0.9), vel)
            if style == "fieldguide" and b % 4 == 3:  # comic bassoon low answer
                bsn = song.track("bassoon", 70)
                for k, q in enumerate([2, 2.5, 3]):
                    song.note(bsn, ch[0] - 12 - k * 2, b0 + q, 0.4, 80)

        # ---- drums
        if style == "debate":
            for q in (0, 1.5, 2):
                song.note(kit, 36, b0 + q, 0.2, 108)
            for q in (1, 3):
                song.note(kit, 39, b0 + q, 0.2, 100)
                song.note(kit, 38, b0 + q, 0.2, 80)
            for q in range(8):
                song.note(kit, 42, b0 + q * 0.5, 0.1, 70 if q % 2 else 84)
            if sect == 3:
                for q in (3, 3.25, 3.5, 3.75):
                    song.note(kit, 38, b0 + q, 0.1, 70 + int((q - 3) * 80))
        elif style == "topical":
            for q in (0, 2, 2.5):
                song.note(kit, 36, b0 + q, 0.2, 110)
            for q in (1, 3):
                song.note(kit, 38, b0 + q, 0.2, 110)
            for q in range(4):
                song.note(kit, 51, b0 + q, 0.2, 80)
        elif style == "garage":  # surf beat: floor-tom eighths, snare 2 & 4, crash at phrase starts
            for q in range(8):
                song.note(kit, 43 if q % 2 == 0 else 41, b0 + q * 0.5, 0.15, 84 if q % 2 == 0 else 66)
            for q in (1, 3):
                song.note(kit, 38, b0 + q, 0.2, 106)
            song.note(kit, 36, b0, 0.2, 104)
            song.note(kit, 36, b0 + 2.5, 0.2, 90)
            if sect == 0:
                song.note(kit, 49, b0, 0.8, 88)
            if sect == 3:
                for k, q in enumerate((3, 3.25, 3.5, 3.75)):
                    song.note(kit, (50, 48, 45, 43)[k], b0 + q, 0.15, 84 + k * 6)
        elif style == "ledger":
            for q in range(4):
                song.note(kit, 51, b0 + q, 0.2, 66)
                song.note(kit, 51, b0 + q + 0.5, 0.1, 48)
            for q in (1, 3):
                song.note(kit, 38, b0 + q, 0.2, 56)
            song.note(kit, 36, b0, 0.2, 60)
        elif style == "fieldguide":
            if sect in (1, 3):
                song.note(kit, 81, b0, 0.5, 50)  # triangle
        elif style == "pond":  # foot stomp on 1 & 3, hand claps on 2 & 4, shaker 8ths
            for q in (0, 2):
                song.note(kit, 36, b0 + q, 0.2, 104)
            if sect == 3:
                song.note(kit, 36, b0 + 3.5, 0.2, 86)
            for q in (1, 3):
                song.note(kit, 39, b0 + q, 0.2, 96)
                song.note(kit, 39, b0 + q + 0.02, 0.2, 70)   # doubled clap = a few people clapping
            for q in range(8):
                song.note(kit, 70, b0 + q * 0.5, 0.1, 62 if q % 2 == 0 else 46)
        elif style == "holiday":  # brushes, 2 & 4, swung tambourine 8ths as the "jingle"
            song.note(kit, 36, b0, 0.2, 62)
            song.note(kit, 36, b0 + 2.5, 0.2, 50)
            for q in (1, 3):
                song.note(kit, 38, b0 + q, 0.2, 60)
            for q in range(8):
                if fireside:   # (Dec 24) soft brush swirl (closed hat, quiet) instead of the tambourine
                    song.note(kit, 42, b0 + q * 0.5, 0.1, 34 if q % 2 == 0 else 26)
                else:
                    song.note(kit, 54, b0 + q * 0.5, 0.1, 58 if q % 2 == 0 else 42)
        else:  # 4am lo-fi
            song.note(kit, 36, b0, 0.2, 76)
            song.note(kit, 36, b0 + 2.5, 0.2, 64)
            for q in (1, 3):
                song.note(kit, 37, b0 + q, 0.2, 62)
            for q in range(8):
                song.note(kit, 42, b0 + q * 0.5, 0.1, 40 + (8 if q % 2 == 0 else 0))

    # (Dec 23) harmony lift: over the two bars leading into the end card, the lead line is doubled
    # in diatonic thirds above (or sixths below, seeded) on its own track, panned opposite the lead
    # and a touch softer, so the tune visibly "opens up" into the question instead of just looping.
    # Real arranging move (parallel thirds / sixths), stays in key because it walks the scale.
    end_t = max(logo_at) if logo_at else 0.0
    if end_t > 6.0 and rnd.random() < 0.9:
        span = 8 * song.beat
        up = rnd.random() < 0.62
        sc_all = scale_notes(tonic, mode, 24, 108)
        n_h = 0
        for src_tr, prog_h in ((lead, lead_p), (ans, ans_p)):   # call and response both get the lift
            hm = song.track("harm", prog_h)
            for nt in list(src_tr.notes):
                if end_t - span <= nt.start < end_t - 0.05 and nt.pitch in sc_all:
                    j = sc_all.index(nt.pitch)
                    k = j + 2 if up else j - 5
                    if 0 <= k < len(sc_all):
                        hm.notes.append(pm.Note(max(1, nt.velocity - 14), sc_all[k], nt.start, nt.end))
                        n_h += 1
        if n_h:
            info["harmony"] = f"lead doubled in diatonic {'thirds above' if up else 'sixths below'} for the last 2 bars before {end_t:.1f}s ({n_h} notes)"

    # ---- accents synced to the edit (cuts and text pops)
    acc_inst = {"debate": 61, "ledger": 11, "fieldguide": 46, "4am": 11, "topical": 61, "garage": 67,
                "holiday": 14, "pond": 9}[style]
    acc = song.track("accent", acc_inst)
    tonal = chord(tonic, mode, "I" if mode == "major" else "i", octave=5)
    for a in accents:
        if style in ("debate", "topical", "garage"):
            song.at(kit, 49, a, 0.6, 96)
            song.at(kit, 36, a, 0.2, 112)
            for n in tonal:
                song.at(acc, n - 12, a, 0.22, 104)
        elif style == "fieldguide":  # harp gliss up into the accent
            for k, n in enumerate(scale_notes(tonic, mode, 60, 84)[::2]):
                song.at(acc, n, a - 0.25 + k * 0.03, 0.6, 70)
        else:
            for n in tonal:
                song.at(acc, n + 12, a, 0.8, 84)
            song.at(kit, 81 if style == "ledger" else 53, a, 0.5, 70)

    # (Dec 26) arena choir swell: over the last two bars before the end card a real sampled choir
    # (Choir Aahs, or Voice Oohs / Synth Voice by seed) holds the chord tones in close voicing, with a
    # crescendo via per-note velocity steps and the top voice stepping up to the 3rd on the final bar -
    # the "whole rink leaning in" feeling under the question. Own RNG so other seeded picks don't move.
    crnd = random.Random(seed * 104729 + 11)
    use_choir = choir if choir is not None else (style in ("debate", "topical") and crnd.random() < 0.7)
    if use_choir and end_t > 6.0:
        c_prog = crnd.choice([52, 52, 53, 54])
        ct = song.track("choir", c_prog)
        span_b = 8
        b_start = max(0, int(round(end_t / song.beat)) - span_b)
        for bb in range(2):
            bar_i = (b_start // 4 + bb)
            num = prog[bar_i % len(prog)]
            chd = chord(tonic, mode, num)
            voices = sorted({(n - 60) % 12 + 60 for n in chd[:3]})
            if bb == 1:
                voices = voices + [voices[0] + 12]
            for q in range(4):          # re-strike each beat with rising velocity = crescendo
                beat_i = b_start + bb * 4 + q
                t0c, t1c = song.t(beat_i), song.t(beat_i + 1)
                if t1c > end_t:
                    t1c = end_t
                if t0c >= end_t - 0.02:
                    break
                vel = int(46 + (bb * 4 + q) * 6)
                for v in voices:
                    ct.notes.append(pm.Note(min(110, vel), int(v), t0c, t1c))
        for v in sorted({(n - 60) % 12 + 60 for n in tonal[:3]}):   # choir lands with the end card
            ct.notes.append(pm.Note(96, int(v), end_t, end_t + 1.4))
        info["choir"] = f"{pm.program_to_instrument_name(c_prog)} swell (crescendo) into {end_t:.1f}s, lands on the tonic"

    # (Dec 19) arena-organ climb: a chromatic run that accelerates up an octave and a half over
    # ~1.7 s, doubled an octave up, over a crescendo snare roll, resolving on the climb_to time
    # (scoreboard 0:00 or the end card). Generic rink build-up, not any real arena cue.
    for ct in climb_to:
        if ct < 2.0:
            continue
        cl = song.track("climb", 19 if style == "debate" else 16)
        start_n = 48 + tonic
        n_steps, span = 18, 1.7
        times = [ct - span * (1 - (k / n_steps) ** 0.8) for k in range(n_steps)]
        for k, tt in enumerate(times):
            nxt = times[k + 1] if k + 1 < n_steps else ct
            for o in (0, 12):
                song.at(cl, start_n + k + o, tt, max(0.06, nxt - tt), 70 + k * 2)
            song.at(kit, 38, tt, 0.08, 52 + k * 3)
        for n in tonal:   # land on the tonic chord
            song.at(cl, n, ct, 0.9, 108)
        info["climb"] = "arena-organ chromatic climb + snare roll into " + ", ".join(f"{c:.1f}s" for c in climb_to)

    for at in logo_at:
        _logo(song, tonic, at, prog=16 if style != "topical" else 18)
    if end_sting and style in ("debate", "topical", "garage"):
        info["end_sting"] = True
    # (Dec 20) stop-time break: the whole band cuts out for the last two beats before each stop
    # time (only the sonic logo and the climb keep sounding), a lone rimshot/clap answers on the
    # half-beat, then everything slams back in on the stop with kick + crash + a full-chord stab.
    # The silence is what makes the end-card question land; the SFX bed and the pop/whoosh keep
    # the track from reading as a dropout (silencedetect stays clean).
    for stp in stops:
        gap = 2 * song.beat
        a, b = stp - gap, stp
        if a < 1.0:
            continue
        for ins in song.m.instruments:
            if ins.name in ("logo", "logo-kit", "climb"):
                continue
            keep = []
            for n in ins.notes:
                if a <= n.start < b:
                    continue
                if n.start < a < n.end:
                    n.end = max(n.start + 0.05, a)
                keep.append(n)
            ins.notes = keep
        song.at(kit, 37, a + song.beat, 0.1, 96)           # side-stick in the hole
        song.at(kit, 39, a + song.beat * 1.5, 0.1, 90)     # hand clap pickup
        song.at(kit, 36, b, 0.25, 124)
        song.at(kit, 49, b, 1.2, 112)
        stab = song.track("accent", {"debate": 61, "fieldguide": 48, "4am": 4, "ledger": 45}.get(style, 61))
        for n in tonal:
            song.at(stab, n, b, 0.45, 104)
        info["stop_time"] = "band stops 2 beats before " + ", ".join(f"{t:.1f}s" for t in stops) + ", slams back on kick+crash+stab"
    # (Dec 25) key-change lift ("truck-driver" modulation): from each lift time on, every pitched
    # note (band, logo, stop-time stab) moves up a whole step; notes ringing across the line are cut
    # there so nothing smears between keys. In the beat before, a pivot chord - the V7 of the NEW key,
    # voiced on the accent track (brass / organ per style) - leads the ear up, so the end-card
    # question arrives on a brighter, higher home key instead of the same loop again. Drums untouched.
    for lt in lift_to:
        if lt < 2.0:
            continue
        for ins in song.m.instruments:
            if ins.is_drum:
                continue
            for n in ins.notes:
                if n.start >= lt - 0.01:
                    n.pitch = min(127, n.pitch + 2)
                elif n.end > lt:
                    n.end = max(n.start + 0.05, lt)
        piv = song.track("pivot", {"debate": 61, "fieldguide": 60, "4am": 4, "ledger": 45, "holiday": 60,
                                   "pond": 21}.get(style, 61))
        root = 12 * 5 + (tonic + 2 + 7) % 12          # V of the new key
        for iv in (0, 4, 7, 10):                       # dominant seventh
            song.at(piv, root - 12 + iv if iv else root - 12, lt - song.beat, song.beat * 0.92, 92)
        song.at(kit, 49, lt, 1.4, 104)                 # crash on the arrival
        info["lift"] = "key change up a whole step at " + ", ".join(f"{t:.1f}s" for t in lift_to) + \
                       f" (pivot {pm.note_number_to_name(60 + (tonic + 9) % 12)[:-1]}7 -> {pm.note_number_to_name(60 + (tonic + 2) % 12)[:-1]})"
    # (Dec 27) milestone fanfare: an original brass call that lands ON the milestone time t - a
    # triplet pickup (5-5-5 below), then 1-3-5 climbing to a held octave tonic, trumpet on top and a
    # brass section an octave under, timpani roll into t and two timpani hits, crash on arrival. The
    # band under it ducks by 30 velocity for 1.5 s so the call reads clearly. Seeded voicing: open
    # (octave-doubled) or close (triad) final chord. Used by rinkreel's odometer beat when the season
    # total crosses a round number ($10,000) - never an existing fanfare or arena tune.
    for ft in fanfare_at:
        if ft < 1.0:
            continue
        third = 3 if mode == "minor" else 4
        r5 = 12 * 5 + tonic
        if r5 > 70:
            r5 -= 12
        tpt = song.track("fanfare", 56)
        sec = song.track("fanfare-low", 61)
        timp = song.track("fanfare-timp", 47)
        trip = song.beat / 3
        pick = [(r5 - 5, ft - song.beat * 2 + k * trip, trip * 0.8) for k in range(3)]
        climb = [(r5, ft - song.beat, trip * 0.9), (r5 + third, ft - song.beat + trip, trip * 0.9),
                 (r5 + 7, ft - song.beat + 2 * trip, trip * 0.9)]
        for p_, t_, d_ in pick + climb:
            song.at(tpt, p_, t_, d_, 100)
            song.at(sec, p_ - 12, t_, d_, 88)
        hold = song.beat * 3
        final = [r5 + 12, r5 + 7, r5 + third] if rnd.random() < 0.5 else [r5 + 12, r5 + 12 - 12]
        for p_ in final:
            song.at(tpt, p_, ft, hold, 112)
            song.at(sec, p_ - 12, ft, hold, 100)
        for k in range(8):                                    # timpani roll into the hit
            song.at(timp, 12 * 3 + tonic + 7, ft - song.beat + k * song.beat / 8, song.beat / 8, 60 + k * 6)
        song.at(timp, 12 * 3 + tonic, ft, 0.6, 118)
        song.at(timp, 12 * 3 + tonic, ft + song.beat * 1.5, 0.6, 104)
        song.at(kit, 49, ft, 1.6, 112)
        song.at(kit, 57, ft + song.beat * 1.5, 1.2, 96)
        for ins in song.m.instruments:                        # make room under the call
            if ins.is_drum or ins.name.startswith("fanfare") or ins.name.startswith("logo"):
                continue
            for n in ins.notes:
                if ft - song.beat * 2 <= n.start < ft + 1.5:
                    n.velocity = max(20, n.velocity - 30)
        info["fanfare"] = f"milestone brass fanfare (trumpet + brass section, timpani roll) landing at {ft:.1f}s, " + \
                          ("open triad" if len(final) == 3 else "octave") + " finish"
    # (Dec 29) midnight countdown: over the four beats before t the band thins out (velocity -35, pads and
    # chugs muted) while a tubular bell + glockenspiel count down four strikes on a falling scale line
    # (5-4-3-2 of the key), a claves tick on every 8th, and a floor tom that gets louder each beat; on t
    # the bells strike the tonic in octaves with a crash and a full-band hit. Pairs with the clock_gong
    # SFX (rinkreel adds it). Own RNG: picks bell register and tom pattern without moving other choices.
    for ct in countdown_to:
        if ct < 3.0:
            continue
        crnd2 = random.Random(seed * 31337 + 29)
        sc = scale_notes(tonic, mode, 60, 96)
        base = 72 + tonic if crnd2.random() < 0.6 else 60 + tonic
        if base > 84:
            base -= 12
        idx0 = min(range(len(sc)), key=lambda i: abs(sc[i] - base))
        line = [sc[min(len(sc) - 1, idx0 + d)] for d in (4, 3, 2, 1)]
        bell = song.track("countdown", 14)
        glock = song.track("countdown-glock", 9)
        for q, pch in enumerate(line):
            tt = ct - (4 - q) * song.beat
            if tt < 0.5:
                continue
            song.at(bell, pch, tt, song.beat * 0.95, 82 + q * 8)
            song.at(glock, pch + 12, tt, 0.35, 58 + q * 6)
            song.at(kit, 41 if q < 2 else 43, tt, 0.2, 70 + q * 12)
            for h in (0.5,):
                song.at(kit, 75, tt + h * song.beat, 0.05, 64 + q * 6)
        for o in (0, 12):
            song.at(bell, sc[idx0] + o, ct, 1.8, 112)
        song.at(glock, sc[idx0] + 24, ct, 0.8, 90)
        song.at(kit, 49, ct, 1.6, 116)
        song.at(kit, 57, ct + 0.02, 1.4, 100)
        song.at(kit, 36, ct, 0.25, 118)
        a0 = ct - 4 * song.beat
        for ins in song.m.instruments:
            if ins.is_drum or ins.name.startswith(("countdown", "logo", "choir")):
                continue
            for n in ins.notes:
                if a0 <= n.start < ct - 0.02:
                    n.velocity = max(1, n.velocity - 35) if ins.name in ("lead", "answer", "bass") else 1
        info["countdown"] = f"midnight countdown: tubular bell + glockenspiel 4-strike falling line, claves 8ths, rising floor tom, band thinned, tonic bell octave + crash at {ct:.1f}s"
    # (Dec 31) "Auld Lang Syne" quote into t: pickup + two bars ("Should auld acquaintance be forgot"),
    # 9 beats total, its last note ending on t. Melody on drawbar organ (16) doubled an octave up at lower
    # velocity, block-chord stabs on percussive organ (17) on every beat (V for the pickup, I bar 1, V bar 2),
    # pedal root on the bass track. Everything else melodic drops out; kit and bass play on, softer.
    for at in auld_to:
        b = song.beat
        a0 = at - 9 * b
        if a0 < 2.0:
            continue
        third = 3 if mode == "minor" else 4
        r = 12 * 5 + tonic + 12
        if r > 79:
            r -= 12
        mel = [(-5, 1.0), (0, 1.5), (0, 0.5), (0, 1.0), (third, 1.0), (2, 1.5), (0, 0.5), (2, 1.0), (third, 1.0)]
        org = song.track("auld", 16)
        stab = song.track("auld-chords", 17)
        pos = a0
        for iv, dur in mel:
            song.at(org, r + iv, pos, dur * b * 0.94, 104)
            song.at(org, r + iv + 12, pos, dur * b * 0.94, 70)
            pos += dur * b
        cI = [r - 12, r - 12 + third, r - 12 + 7]
        cV = [r - 12 + 7 - 12, r - 12 + 11 - 12, r - 12 + 14 - 12]
        for q in range(9):
            ch_ = cV if (q == 0 or q >= 5) else cI
            for p_ in ch_:
                song.at(stab, p_, a0 + q * b, b * 0.42, 62 if q % 2 else 74)
        for ins in song.m.instruments:
            if ins.name.startswith(("auld", "logo", "countdown", "choir", "fanfare")):
                continue
            for n in ins.notes:
                if a0 - 0.02 <= n.start < at - 0.02:
                    if ins.is_drum:
                        n.velocity = max(1, n.velocity - 28)
                    elif ins.name == "bass":
                        n.velocity = max(1, n.velocity - 18)
                    else:
                        n.velocity = 1
        song.at(kit, 49, at, 1.4, 110)
        info["auld"] = f"rink-organ 'Auld Lang Syne' quote (trad., public domain; drawbar organ in octaves + percussive-organ V-I-V stabs) {a0:.1f}-{at:.1f}s, band out under it"
    # (Jan 1, 2027) heartbeat tension window(s) (t0, t1): the band drops away to a lub-dub - soft kick + low
    # timpani on the "lub", lighter kick on the "dub" a 16th-ish later, once per beat, tempo-locked - under a
    # tremolo-strings drone on tonic + fifth that swells (re-struck each bar, rising velocity); a high harmonic
    # on the last beat; crash + kick + the full band back on t1. Lead/answer/pads muted inside, bass held soft.
    for h0, h1 in heartbeat:
        if h1 - h0 < 0.8:
            continue
        b = song.beat
        hk = song.track("heart", 0, drum=True)
        timp = song.track("heart-timp", 47)
        trem = song.track("heart-trem", 44)
        tl = 40 + ((tonic - 4) % 12)
        tt, q = h0, 0
        while tt < h1 - 0.15:
            song.at(hk, 36, tt, 0.15, 96)
            song.at(timp, tl, tt, 0.35, 62 + min(30, q * 4))
            if tt + 0.24 * b < h1 - 0.1:
                song.at(hk, 36, tt + 0.24 * b, 0.12, 70)
            tt += b
            q += 1
        r = 48 + tonic
        nbars = max(1, int(math.ceil((h1 - h0) / (4 * b))))
        for k in range(nbars):
            s0 = h0 + k * 4 * b
            if s0 >= h1:
                break
            for p_ in (r, r + 7, r + 12):
                song.at(trem, p_, s0, min(4 * b, h1 - s0), 48 + int(36 * (k + 1) / nbars))
        song.at(trem, r + 19, max(h0, h1 - b), b * 0.98, 70)
        for ins in song.m.instruments:
            if ins.name.startswith(("heart", "logo")):
                continue
            for n in ins.notes:
                if h0 + 0.05 <= n.start < h1 - 0.02:
                    if ins.name == "bass":
                        n.velocity = max(1, n.velocity - 30)
                    else:
                        n.velocity = 1
        song.at(kit, 49, h1, 1.4, 112)
        song.at(kit, 36, h1, 0.2, 116)
        info.setdefault("heartbeat", []).append(f"{h0:.1f}-{h1:.1f}s lub-dub kick + timpani, tremolo-strings drone swell, band back on a crash")
    if "heartbeat" in info:
        info["heartbeat"] = "; ".join(info["heartbeat"])
    # (Jan 2, 2027) half-time "reroute" window(s) (t0, t1) - see the docstring
    for h0, h1 in halftime:
        if h1 - h0 < 1.0:
            continue
        b = song.beat
        skip = ("logo", "heart", "fanfare", "countdown", "auld", "choir", "ht-")
        for ins in song.m.instruments:
            if ins.name.startswith(skip):
                continue
            for n in ins.notes:
                if not (h0 + 0.03 <= n.start < h1 - 0.03):
                    continue
                if ins.is_drum:
                    n.velocity = 1
                elif ins.name == "bass":
                    ph = (n.start / b) % 2
                    if min(ph, 2 - ph) < 0.08:
                        n.end = min(h1, n.start + 1.9 * b)
                    else:
                        n.velocity = 1
                else:
                    n.velocity = max(1, int(n.velocity * 0.7))
        ht = song.track("ht-kit", 0, drum=True)
        g0 = math.ceil((h0 - 0.02) / b)                       # first whole beat inside the window
        bt = g0
        while bt * b < h1 - 0.05:
            t_ = bt * b
            ph = (bt - g0) % 4
            if ph == 0:
                song.at(ht, 36, t_, 0.2, 104)
            if ph == 1:
                song.at(ht, 36, t_ + 0.5 * b, 0.15, 70)
            if ph == 2:
                song.at(ht, 38, t_, 0.2, 100)
                song.at(ht, 39, t_, 0.2, 80)
            song.at(ht, 42, t_, 0.1, 58)
            bt += 1
        song.at(ht, 46, max(h0, h1 - 0.5 * b), 0.4, 62)
        for j, p_ in enumerate((50, 47, 45)):                 # tom pickup into the return
            song.at(ht, p_, h1 - (3 - j) * b / 3, 0.15, 84 + 8 * j)
        song.at(kit, 49, h1, 1.4, 112)
        song.at(kit, 36, h1, 0.2, 114)
        info.setdefault("halftime", []).append(f"{h0:.1f}-{h1:.1f}s half-time reroute groove (kick 1, snare+clap 3, bass on 1/3), tom pickup, crash on return")
    if "halftime" in info:
        info["halftime"] = "; ".join(info["halftime"])
    # stereo field + reverb depth
    for ins in song.m.instruments:
        pan = PAN.get(ins.name, 64)
        if ins.name in ("lead", "answer") and rnd.random() < 0.5:
            pan = 128 - pan  # mirror the call/response sides per reel for variety
        ins.control_changes.append(pm.ControlChange(10, int(pan), 0.0))
        verb = 112 if ins.name == "stars" else int(VERB.get(style, 40) * (0.5 if ins.is_drum or ins.name == "bass" else 1))
        ins.control_changes.append(pm.ControlChange(91, verb, 0.0))
    info["mix"] = "panned call/response, per-style reverb sends"
    if use_arp:
        info["arp"] = "nylon guitar arpeggio" + (" (up)" if arp_up else " (down)")
    if use_stars:
        info["stars"] = ("celesta" if stars_prog == 8 else "music box") + " starlight droplets, 2 octaves up"
    if style == "4am":
        info["swell"] = "first-light string swell, last 2 bars"
    if use_tiptoe:
        info["tiptoe"] = ("pizzicato" if tiptoe_prog == 45 else "woodblock") + " tiptoe steps + timpani roll"
    elif style == "fieldguide":
        info["tiptoe"] = "timpani roll"
    return song.m, info


# ----------------------------------------------------------------- render + mix
def soundfont():
    p = os.environ.get("SOUNDFONT")
    if p and os.path.exists(p):
        return p
    local = os.path.join(REPO, "assets", "audio", "MuseScore_General.sf3")
    if not os.path.exists(local):
        os.makedirs(os.path.dirname(local), exist_ok=True)
        subprocess.run(["curl", "-s", "-m", "300", "-o", local, SF_URL])
        if os.path.getsize(local) < 10_000_000:
            os.remove(local)
    if os.path.exists(local):
        return local
    return "/usr/share/sounds/sf2/FluidR3_GM.sf2"


def render(midi_obj, wav):
    with tempfile.TemporaryDirectory() as d:
        mid = os.path.join(d, "s.mid")
        midi_obj.write(mid)
        subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.5", "-R", "1", "-C", "1", "-r", str(SR),
                        "-F", wav, soundfont(), mid], check=True, capture_output=True)


def sfx_path(name):
    for ext in (".wav", ".mp3", ".ogg"):
        p = os.path.join(SFX_DIR, name + ext)
        if os.path.exists(p):
            return p
    raise FileNotFoundError(name)


def _loudnorm(inp, out, seconds, extra_af=""):
    # (Dec 16) brickwall limiter after loudnorm at -2.2 dBFS so the AAC encode can't overshoot -1 dBTP
    pre = (extra_af + "," if extra_af else "")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-y", "-i", inp, "-t", f"{seconds:.3f}", "-af",
                        pre + "loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    js = json.loads(r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1])
    # (Dec 29) crest guard: when the mix's peak-to-loudness ratio is too high for linear loudnorm to reach
    # -14 LUFS under -1.5 dBTP (SFX transients - coins, clicks, stamps), a fast peak-taming compressor
    # catches only the spikes and we re-measure, so the reel lands on target instead of ~1 dB quiet.
    if float(js["input_tp"]) - float(js["input_i"]) > 12.0:
        pre = pre + "acompressor=threshold=-9dB:ratio=8:attack=0.5:release=60:knee=4,"
        r = subprocess.run(["ffmpeg", "-hide_banner", "-y", "-i", inp, "-t", f"{seconds:.3f}", "-af",
                            pre + "loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json", "-f", "null", "-"],
                           capture_output=True, text=True)
        js = json.loads(r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
          f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", inp, "-t", f"{seconds:.3f}",
                    "-af", pre + ln + f",aresample={SR},alimiter=limit=0.78:attack=2:release=60:level=false,afade=t=out:st={max(0, seconds - 0.25):.3f}:d=0.25",
                    "-ac", "2", "-ar", str(SR), out], check=True)


def tape_stop(wav, pairs, ramp=0.5):
    """(Dec 28) a REAL tape stop on the rendered band: for each (stop_at, resume_at) the playback rate
    ramps from 1 to 0 over `ramp` seconds ending at stop_at (pitch and speed fall together, like a reel
    losing power - read-head position integrates the rate, linear interpolation), the band is silent until
    resume_at, then comes back in on its own timeline (sample-exact, 6 ms fade-in). In-place, float32."""
    if not pairs:
        return
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", wav, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    n = len(x)
    for stop_at, resume_at in pairs:
        a = int(max(0.0, stop_at - ramp) * SR)
        b = min(n, int(stop_at * SR))
        c = min(n, int(resume_at * SR))
        if b - a < 64:
            continue
        u = np.arange(b - a, dtype=np.float64) / (b - a)
        rate = (1 - u) ** 1.7
        pos = a + np.cumsum(rate)
        i0 = np.clip(pos.astype(np.int64), 0, n - 2)
        fr_ = (pos - i0)[:, None]
        seg = x[i0] * (1 - fr_) + x[i0 + 1] * fr_
        seg *= np.linspace(1.0, 0.0, len(seg))[:, None] ** 0.35   # level sags with the motor
        x[a:b] = seg
        x[b:c] = 0
        f = min(int(0.006 * SR), n - c)
        if f > 0:
            x[c:c + f] *= np.linspace(0, 1, f)[:, None]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", wav],
                   input=x.astype(np.float32).tobytes(), check=True)


def make(out_wav, seconds, style, seed, accents=(), logo_at=(0.0,), sfx=(), bed=None, climb_to=(), stops=(), fireside=False,
         lift_to=(), choir=None, fanfare_at=(), tapestop=(), countdown_to=(), auld_to=(), heartbeat=(), halftime=()):
    """Compose + render music, lay real SFX on top (ducking the music under them), normalize
    to -14 LUFS / -1.5 dBTP. sfx = [(name, t_sec, gain_db)], bed = (name, gain_db) looped.
    Returns the info dict (key, tempo, instruments) for the series log."""
    midi_obj, info = compose(style, seconds + 1.0, seed, accents, logo_at, climb_to=climb_to, stops=stops, fireside=fireside,
                              lift_to=lift_to, choir=choir, fanfare_at=fanfare_at,
                              countdown_to=countdown_to, auld_to=auld_to, heartbeat=heartbeat, halftime=halftime)
    with tempfile.TemporaryDirectory() as d:
        mus = os.path.join(d, "music.wav")
        render(midi_obj, mus)
        if tapestop:
            tape_stop(mus, tapestop)
            info["tapestop"] = "tape stop (speed+pitch ramp to 0 over 0.5 s) at " + ", ".join(f"{a:.1f}s" for a, _ in tapestop) + \
                               ", band back in at " + ", ".join(f"{b_:.1f}s" for _, b_ in tapestop)
        inputs, chains, labels = ["-i", mus], [], []
        k = 1
        if style == "garage":  # a touch of spring-reverb slap + warmth
            chains.append("[0:a]highpass=f=40,aecho=0.8:0.5:95:0.18,acompressor=threshold=-16dB:ratio=2.5:attack=8:release=120[mraw]")
        elif style == "4am":  # tape warmth
            chains.append("[0:a]highpass=f=35,lowpass=f=7800,acompressor=threshold=-18dB:ratio=2[mraw]")
        else:
            chains.append("[0:a]highpass=f=30,acompressor=threshold=-16dB:ratio=2.5:attack=8:release=120[mraw]")
        for name, t, g in sfx:
            inputs += ["-i", sfx_path(name)]
            ms = int(max(0, t) * 1000)
            chains.append(f"[{k}:a]aformat=sample_rates={SR}:channel_layouts=stereo,volume={g}dB,adelay={ms}|{ms}[s{k}]")
            labels.append(f"[s{k}]")
            k += 1
        if bed:
            inputs += ["-stream_loop", "-1", "-i", sfx_path(bed[0])]
            chains.append(f"[{k}:a]aformat=sample_rates={SR}:channel_layouts=stereo,atrim=0:{seconds + 1:.2f},"
                          f"volume={bed[1]}dB,afade=t=in:d=0.6[bed]")
            k += 1
        if labels:
            chains.append(f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0:duration=longest,apad,asplit=2[sx][sc]")
            chains.append("[mraw][sc]sidechaincompress=threshold=0.05:ratio=4:attack=5:release=220[mduck]")
            mix_in = ["[mduck]", "[sx]"]
        else:
            mix_in = ["[mraw]"]
        if bed:
            mix_in.append("[bed]")
        chains.append(f"{''.join(mix_in)}amix=inputs={len(mix_in)}:normalize=0:duration=first[out]")
        pre = os.path.join(d, "pre.wav")
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs, "-filter_complex",
                        ";".join(chains), "-map", "[out]", "-ar", str(SR), "-t", f"{seconds + 0.5:.3f}", pre], check=True)
        _loudnorm(pre, out_wav, seconds)
    return info


def measure(wav):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    tail = r[r.rfind("Summary:"):]
    return " ".join(tail.split())


if __name__ == "__main__":
    style, secs, seed, out = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    info = make(out, secs, style, seed, accents=[1.5, secs / 2], logo_at=[0.0, secs - 2.2])
    print(json.dumps(info))
    print(measure(out))
