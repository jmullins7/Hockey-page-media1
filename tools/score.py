"""Original score engine (added 2026-12-13): MIDI composed in code, rendered through a real
sampled General MIDI soundfont with FluidSynth, then mixed with real recorded rink SFX.

Replaces lib.make_music's raw-oscillator beeps (the user said the old audio was generic).

The Page's sonic logo is a 3-note rink-organ tag (5 - 6 - 8 of the key, short-short-long, with
a held major chord under the last note). It is original: it is NOT the "Charge!" arpeggio
(5-1-3-5) or any arena tune. It plays on the cover and right before the follow line.

Series palettes (General MIDI programs, 0-indexed):
  debate  : rock organ stabs (18) call / brass section (61) response, finger bass (33),
            standard kit, timpani (47) + crash on side reveals, low brass+organ buzzer sting
            on the final question, a chromatic organ climb into it.
  ledger  : pizzicato strings (45) ostinato, acoustic upright bass (32) walking line,
            brush kit (drum prog 40), clarinet (71) answers; a "ka-ching" on the total from
            real instruments (wood block + glockenspiel 9 + tubular bell 14).
  guide   : mock nature documentary: string ensemble (48), flute (73) / oboe (68) melody,
            marimba (12) pulse, pizz bass, soft timpani rolls.
  fouram  : lo-fi early morning: Rhodes (4) chords, fingered bass, soft kick + rim, claves
            clock tick, warm pad (89); tape warmth (low-pass, gentle wow) added in the mix.

Every reel passes its own key / bpm / seed / progression; motif library below (MOTIFS) is
shared so the Page sounds like itself while no two reels sound the same.
"""
import json, os, random, subprocess, tempfile
import numpy as np
import pretty_midi as pm

SF2 = os.environ.get("SF2", "/usr/share/sounds/sf2/FluidR3_GM.sf2")
SR = 48000
NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6,
        "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
MAJ = [0, 2, 4, 5, 7, 9, 11]
MIN = [0, 2, 3, 5, 7, 8, 10]

# Motif library: scale-degree cells (0-based degrees, may exceed 6 for next octave).
MOTIFS = {
    "logo": [4, 5, 7],                       # 5-6-8, short-short-long
    "call_a": [0, 2, 4, 2], "call_b": [4, 3, 2, 0], "call_c": [0, 4, 5, 4],
    "pizz_a": [0, 4, 2, 4, 0, 4, 2, 5], "pizz_b": [0, 2, 4, 7, 4, 2, 0, 1],
    "doc_a": [4, 5, 4, 2, 0, 1, 2], "doc_b": [2, 4, 7, 6, 4, 5],
    "dawn_a": [4, 2, 1, 0], "dawn_b": [7, 6, 4, 2, 4],
}
PROGS = {  # chord roots as scale degrees, one per bar
    "I_vi_IV_V": [0, 5, 3, 4], "I_V_vi_IV": [0, 4, 5, 3], "vi_IV_I_V": [5, 3, 0, 4],
    "I_IV_ii_V": [0, 3, 1, 4], "i_VI_III_VII": [0, 5, 2, 6], "i_iv_VII_III": [0, 3, 6, 2],
    "I_iii_IV_V": [0, 2, 3, 4], "IV_I_V_vi": [3, 0, 4, 5], "ii_V_I_vi": [1, 4, 0, 5],
}


class Key:
    def __init__(self, name, mode="major", octave=4):
        self.root = 12 * (octave + 1) + NOTE[name]
        self.scale = MAJ if mode == "major" else MIN

    def deg(self, d, octv=0):
        o, i = divmod(d, 7)
        return self.root + 12 * (o + octv) + self.scale[i]

    def triad(self, d, octv=0, seventh=False):
        out = [self.deg(d, octv), self.deg(d + 2, octv), self.deg(d + 4, octv)]
        if seventh:
            out.append(self.deg(d + 6, octv))
        return out


def _n(inst, pitch, t0, dur, vel):
    inst.notes.append(pm.Note(velocity=int(max(1, min(127, vel))), pitch=int(pitch), start=max(0, t0), end=max(t0 + 0.02, t0 + dur)))


def logo(midi, key, t0, beat, organ_prog=18, vel=104):
    """Signature rink-organ tag: 5-6-8, short-short-long, chord under the long note."""
    org = pm.Instrument(program=organ_prog, name="logo")
    a, b, c = (key.deg(d, 1) for d in MOTIFS["logo"])
    _n(org, a, t0, beat * 0.42, vel)
    _n(org, b, t0 + beat * 0.5, beat * 0.42, vel)
    _n(org, c, t0 + beat, beat * 1.6, vel + 6)
    for p in key.triad(0, 0):
        _n(org, p, t0 + beat, beat * 1.6, vel - 22)
    midi.instruments.append(org)


def drums(midi, prog=0):
    d = pm.Instrument(program=prog, is_drum=True, name="drums")
    midi.instruments.append(d)
    return d


def compose(series, dur, bpm, key, mode, seed, prog, events, logo_times=(), loop=True):
    """events: list of {"t": sec, "kind": cut|pop|reveal|line|total|final|tick}.
    Returns PrettyMIDI. Music is built on a bar grid; accents land exactly on event times."""
    rnd = random.Random(seed)
    midi = pm.PrettyMIDI(initial_tempo=bpm)
    K = Key(key, mode, 4 if series != "fouram" else 3)
    beat = 60.0 / bpm
    bar = 4 * beat
    nbars = int(dur / bar) + 2
    chords = PROGS[prog]
    lead_motifs = {"debate": ["call_a", "call_b", "call_c"], "ledger": ["pizz_a", "pizz_b"],
                   "guide": ["doc_a", "doc_b"], "fouram": ["dawn_a", "dawn_b"]}[series]
    swing = 0.0
    if series == "debate":
        organ = pm.Instrument(program=rnd.choice([16, 17, 18]), name="organ")
        brass = pm.Instrument(program=rnd.choice([61, 62, 56]), name="brass")
        bass = pm.Instrument(program=33, name="bass")
        kit = drums(midi, rnd.choice([0, 16, 8]))  # standard / power / room kits
        for i in range(nbars):
            t = i * bar
            if t > dur + 0.1:
                break
            c = chords[i % len(chords)]
            tri = K.triad(c, 0)
            # organ call: offbeat stabs; brass answers in the 2nd half of every 2nd bar
            for k in range(4):
                if rnd.random() < 0.85:
                    for p in tri:
                        _n(organ, p, t + k * beat + beat * 0.5, beat * 0.3, 78)
            if i % 2 == 1:
                m = MOTIFS[rnd.choice(lead_motifs)]
                for j, d in enumerate(m):
                    _n(brass, K.deg(c + d, 0), t + 2 * beat + j * beat * 0.5, beat * 0.4, 84)
            else:
                m = MOTIFS[rnd.choice(lead_motifs)]
                for j, d in enumerate(m):
                    _n(organ, K.deg(c + d, 1), t + j * beat * 0.5, beat * 0.42, 88)
            # bass: root-fifth bounce
            for k in range(4):
                p = K.deg(c, -2) if k % 2 == 0 else K.deg(c + 4, -2)
                _n(bass, p, t + k * beat, beat * 0.8, 96)
            for k in range(4):
                _n(kit, 36 if k in (0, 2) else 38, t + k * beat, 0.1, 100 if k in (0, 2) else 92)
                _n(kit, 42, t + k * beat + beat * 0.5, 0.05, 60)
                if k in (1, 3):
                    _n(kit, 39, t + k * beat, 0.05, 70)
        midi.instruments += [organ, brass, bass]
        timp = pm.Instrument(program=47, name="timpani")
        hits = pm.Instrument(program=55, name="orch hit")
        for e in events:
            if e["kind"] == "reveal":
                _n(timp, K.deg(0, -2), e["t"], 0.6, 112)
                _n(kit, 49, e["t"], 0.5, 96)
                _n(kit, 36, e["t"], 0.1, 120)
            elif e["kind"] == "pop":
                _n(kit, 45 + rnd.choice([0, 2, 3]), e["t"], 0.1, 90)
            elif e["kind"] == "cut":
                _n(kit, 49 if rnd.random() < 0.3 else 55, e["t"], 0.3, 80)
            elif e["kind"] == "final":
                # chromatic organ climb into a two-note low "buzzer" (brass + organ minor 2nd)
                t1 = e["t"]
                climb = [0, 1, 2, 3, 4, 5, 6, 7]
                step = beat * 0.25
                for j, s in enumerate(climb):
                    tt = t1 - step * (len(climb) - j)
                    _n(organ, K.deg(4, 0) + s, tt, step * 0.8, 84 + 4 * j)
                    _n(kit, 38, tt, 0.05, 60 + 7 * j)
                for p in (K.deg(0, -1), K.deg(0, -1) + 1, K.deg(0, -2)):
                    _n(brass, p, t1, 0.55, 118)
                _n(hits, K.deg(0, 0), t1, 0.4, 100)
                _n(timp, K.deg(0, -2), t1, 0.8, 120)
                _n(kit, 49, t1, 0.8, 110)
        midi.instruments += [timp, hits]
    elif series == "ledger":
        pizz = pm.Instrument(program=45, name="pizz")
        ubass = pm.Instrument(program=32, name="upright")
        clar = pm.Instrument(program=rnd.choice([71, 70, 68]), name="reed")
        kit = drums(midi, 40)  # brush kit
        swing = 0.12
        for i in range(nbars):
            t = i * bar
            if t > dur + 0.1:
                break
            c = chords[i % len(chords)]
            m = MOTIFS[lead_motifs[i % 2]]
            for j, d in enumerate(m):
                sw = swing * beat if j % 2 else 0
                _n(pizz, K.deg(c + d, 0), t + j * beat * 0.5 + sw, beat * 0.3, 82 if j % 2 else 92)
            walk = [K.deg(c, -2), K.deg(c + 2, -2), K.deg(c + 4, -2), K.deg(c + 5, -2) - (1 if rnd.random() < 0.5 else 0)]
            for k, p in enumerate(walk):
                _n(ubass, p, t + k * beat, beat * 0.85, 98)
            for k in range(4):
                _n(kit, 38, t + k * beat, 0.08, 52 if k % 2 == 0 else 70)
                _n(kit, 42, t + k * beat + beat * (0.5 + swing), 0.05, 40)
                if k == 0:
                    _n(kit, 36, t, 0.1, 70)
            if i % 4 == 3:
                for j, d in enumerate([4, 3, 2]):
                    _n(clar, K.deg(c + d, 0), t + 2 * beat + j * beat * 0.66, beat * 0.6, 74)
        midi.instruments += [pizz, ubass, clar]
        wood = pm.Instrument(program=115, name="woodblock")
        glock = pm.Instrument(program=9, name="glock")
        bell = pm.Instrument(program=14, name="bell")
        for e in events:
            if e["kind"] == "line":
                _n(wood, K.deg(4, 1), e["t"], 0.06, 74)
            elif e["kind"] == "pop":
                _n(kit, 39, e["t"], 0.05, 60)
            elif e["kind"] == "total":
                # ka-ching from real instruments: wood block "ka" + glock/tubular-bell "ching"
                _n(wood, K.deg(0, 1), e["t"] - 0.09, 0.05, 110)
                for p in (K.deg(7, 1), K.deg(9, 1), K.deg(11, 1)):
                    _n(glock, p, e["t"], 0.8, 118)
                _n(bell, K.deg(7, 1), e["t"], 1.2, 96)
                _n(kit, 49, e["t"], 0.6, 70)
        midi.instruments += [wood, glock, bell]
    elif series == "guide":
        strings = pm.Instrument(program=48, name="strings")
        flute = pm.Instrument(program=rnd.choice([73, 68, 71]), name="wind")
        mar = pm.Instrument(program=12, name="marimba")
        pb = pm.Instrument(program=45, name="pizz bass")
        timp = pm.Instrument(program=47, name="timpani")
        for i in range(nbars):
            t = i * bar
            if t > dur + 0.1:
                break
            c = chords[i % len(chords)]
            for p in K.triad(c, 0):
                _n(strings, p, t, bar * 0.98, 62)
            for k in range(8):
                d = [0, 2, 4, 2][k % 4]
                _n(mar, K.deg(c + d, 1), t + k * beat * 0.5, beat * 0.4, 70 if k % 2 == 0 else 56)
            _n(pb, K.deg(c, -2), t, beat, 90)
            _n(pb, K.deg(c + 4, -2), t + 2 * beat, beat, 80)
            if i % 2 == 0:
                m = MOTIFS[rnd.choice(lead_motifs)]
                for j, d in enumerate(m):
                    _n(flute, K.deg(c + d, 1), t + j * beat * 0.75, beat * 0.7, 80)
        for e in events:
            if e["kind"] in ("reveal", "cut"):
                for j in range(6):
                    _n(timp, K.deg(0, -2), e["t"] - 0.3 + j * 0.05, 0.06, 40 + j * 10)
            elif e["kind"] == "pop":
                _n(mar, K.deg(4, 2), e["t"], 0.2, 80)
        midi.instruments += [strings, flute, mar, pb, timp]
    elif series == "fouram":
        ep = pm.Instrument(program=rnd.choice([4, 5]), name="rhodes")
        pad = pm.Instrument(program=rnd.choice([89, 88, 94]), name="pad")
        bass = pm.Instrument(program=33, name="bass")
        kit = drums(midi, 0)
        for i in range(nbars):
            t = i * bar
            if t > dur + 0.1:
                break
            c = chords[i % len(chords)]
            ch = K.triad(c, 1, seventh=True)
            for j, p in enumerate(ch):  # lazy rolled chord
                _n(ep, p, t + j * 0.035, bar * 0.55, 66)
            for j, p in enumerate(ch[1:]):
                _n(ep, p, t + 2.5 * beat + j * 0.03, beat * 1.2, 52)
            for p in K.triad(c, 0):
                _n(pad, p, t, bar, 40)
            _n(bass, K.deg(c, -1), t, beat * 1.5, 84)
            _n(bass, K.deg(c, -1), t + 2.5 * beat, beat, 70)
            for k in range(4):
                if k in (0, 2):
                    _n(kit, 36, t + k * beat + (0.25 * beat if k == 2 and i % 2 else 0), 0.1, 74)
                else:
                    _n(kit, 37, t + k * beat, 0.05, 58)
                _n(kit, 42, t + k * beat + beat * 0.5, 0.04, 30)
            if i % 2 == 1:
                m = MOTIFS[rnd.choice(lead_motifs)]
                for j, d in enumerate(m):
                    _n(ep, K.deg(c + d, 2), t + j * beat * 0.5, beat * 0.45, 60)
        # the clock: claves on every beat, quiet, a touch ahead/behind like a real wall clock
        for b in range(int(dur / beat) + 1):
            _n(kit, 75, b * beat + rnd.uniform(-0.004, 0.004), 0.03, 46 if b % 2 else 38)
        for e in events:
            if e["kind"] in ("pop", "tick"):
                _n(kit, 76, e["t"], 0.04, 70)
            elif e["kind"] == "cut":
                _n(kit, 36, e["t"], 0.1, 80)
        midi.instruments += [ep, pad, bass]
    organ_prog = {"debate": 18, "ledger": 16, "guide": 19, "fouram": 16}[series]
    for t in logo_times:
        logo(midi, K, t, beat, organ_prog, vel=100 if series != "fouram" else 82)
    return midi


def render_midi(midi, wav, gain=0.5):
    with tempfile.TemporaryDirectory() as td:
        mid = os.path.join(td, "s.mid")
        midi.write(mid)
        subprocess.run(["fluidsynth", "-ni", "-q", "-g", str(gain), "-r", str(SR), "-F", wav, SF2, mid],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def load(path):
    import soundfile as sf
    x, sr = sf.read(path, always_2d=True, dtype="float32")
    if sr != SR:
        from scipy.signal import resample_poly
        from math import gcd
        g = gcd(SR, sr)
        x = resample_poly(x, SR // g, sr // g, axis=0).astype(np.float32)
    if x.shape[1] == 1:
        x = np.repeat(x, 2, 1)
    return x[:, :2]


def env_fade(x, fi=0.01, fo=0.05):
    n = len(x)
    a, b = int(fi * SR), int(fo * SR)
    e = np.ones(n, np.float32)
    if a:
        e[:a] = np.linspace(0, 1, a)
    if b:
        e[-b:] = np.minimum(e[-b:], np.linspace(1, 0, b))
    return x * e[:, None]


def mix(music_wav, dur, sfx, out_wav, tape=False, loop_xfade=0.35):
    """sfx: list of {"file", "t", "gain" (dB), "dur" (opt), "start" (opt), "duck" (dB, opt),
    "bed": bool (loops under whole reel)}. Music ducks under accent SFX. Ends loop-matched:
    the tail is cross-faded into the head so the audio loops with the video."""
    from scipy.signal import butter, sosfilt
    n = int(dur * SR)
    m = load(music_wav)
    total = np.zeros((n + int(loop_xfade * SR), 2), np.float32)
    total[:min(len(total), len(m))] += m[:len(total)]
    duck = np.ones(len(total), np.float32)
    fx = np.zeros_like(total)
    for s in sfx:
        x = load(s["file"])
        st = int(s.get("start", 0) * SR)
        x = x[st:]
        if s.get("bed"):
            reps = int(np.ceil(len(total) / len(x))) + 1
            x = np.concatenate([env_fade(x, 0.3, 0.3)] * reps)[:len(total)]
            fx += x * 10 ** (s.get("gain", -20) / 20)
            continue
        if s.get("dur"):
            x = x[:int(s["dur"] * SR)]
        x = env_fade(x, 0.004, min(0.25, len(x) / SR / 3))
        i0 = int(s["t"] * SR)
        if i0 >= len(total):
            continue
        k = min(len(x), len(total) - i0)
        fx[i0:i0 + k] += x[:k] * 10 ** (s.get("gain", -6) / 20)
        dd = s.get("duck", 0)
        if dd:
            g = 10 ** (dd / 20)
            a, r = int(0.02 * SR), int(0.35 * SR)
            seg = np.full(k, g, np.float32)
            seg[:a] = np.linspace(1, g, a)[:len(seg[:a])]
            duck[i0:i0 + k] = np.minimum(duck[i0:i0 + k], seg)
            rel_end = min(len(duck), i0 + k + r)
            duck[i0 + k:rel_end] = np.minimum(duck[i0 + k:rel_end], np.linspace(g, 1, rel_end - i0 - k))
    total = total * duck[:, None] + fx
    if tape:
        sos = butter(2, 7800, "low", fs=SR, output="sos")
        total = sosfilt(sos, total, axis=0).astype(np.float32)
        total = np.tanh(total * 1.4) / 1.4
    # loop: cross-fade the overflow tail into the head
    xf = int(loop_xfade * SR)
    head = total[:xf].copy()
    tail = total[n:n + xf]
    ramp = np.linspace(0, 1, xf)[:, None]
    total[:xf] = head * ramp + tail * (1 - ramp)
    total = total[:n]
    peak = np.abs(total).max()
    if peak > 0.98:
        total *= 0.98 / peak
    import soundfile as sf
    sf.write(out_wav, total, SR, subtype="FLOAT")


def loudnorm(in_wav, out_wav, target=-14.0, tp=-1.0):
    """Two-pass ffmpeg loudnorm to target LUFS / true peak; returns measured output stats."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", in_wav, "-af",
                        f"loudnorm=I={target}:TP={tp}:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    js = r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1]
    m = json.loads(js)
    af = (f"loudnorm=I={target}:TP={tp}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", in_wav, "-af", af, "-ar", str(SR), "-ac", "2", out_wav], check=True)
    return measure(out_wav)


def measure(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    js = r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1]
    m = json.loads(js)
    return {"lufs": float(m["input_i"]), "tp": float(m["input_tp"]), "lra": float(m["input_lra"])}
