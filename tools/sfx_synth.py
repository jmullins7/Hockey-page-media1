"""Original synthesized SFX for the reels (no third-party audio). Added Dec 30, 2026.

  skate_stop_spray - a hockey stop: blade bites (short low scrape transient), then a grainy
                     broadband ice-spray hiss (band-passed noise with crackle grains, band sweeping
                     down as the skater slows) over ~0.55 s, tail of settling ice crystals.
  paper_tear_page  - (Dec 31) a page torn off a page-a-day desk calendar: stick-slip "rrrip" (paper-fibre
                     crackle grains whose rate accelerates 70 -> 190 Hz along the perforation, band-passed
                     1.2-7.5 kHz, slightly brighter as the tear speeds up), ending in a clean snap as the page
                     comes free plus a soft low paper "flap" thump, ~0.45 s.
  envelope_flap    - (Jan 1, 2027) a gummed envelope flap peeled open: a short sticky crackle (dense fibre grains,
                     band 900-4.5 kHz, ~0.14 s, rate falling as the glue lets go), then the flap swinging up (a
                     soft low-mid air "fwup" swell 150-1.2 kHz) and a dry paper tap as it folds back, ~0.42 s.
  cash_flick       - (Jan 1, 2027) a thumb flicking through a short stack of bills: 9 crisp paper flicks
                     accelerating (each a 2-6 kHz snap + 400 Hz body), slight pitch/level jitter, ~0.6 s.
  turn_signal      - (Jan 2, 2027) a car's turn-signal relay: 4 tick-tock pairs at ~85 per minute, each a 2-3 ms
                     click (band 1.5-6 kHz) + a small 700 Hz plastic body, the "tock" a touch lower and softer, ~1.5 s.
  nav_chime        - (Jan 2, 2027) an original two-note navigation "reroute" prompt: a soft bell-ish tone (sine + 2.76x and
                     5.4x inharmonic partials, fast decay) on a falling major sixth, second note longer, ~0.9 s. Not any
                     real app's sound.
  tire_screech_short - (Jan 2, 2027) a short U-turn chirp: a squealing band (1.4-2.6 kHz noise with a wavering 1.9 kHz
                     resonance, pitch sagging as the car slows) under a gravel grain, ~0.6 s.
  reverse_swell    - (Jan 2, 2027) a reverse-cymbal riser: a crash-like decaying metallic noise (band-passed 3-12 kHz
                     with ringing partials) time-reversed so it swells for 1.2 s and cuts off dead on the downbeat.
  skate_stride     - one glide stride: a soft "shhk" swish (noise band sweeping 3.4 -> 1.6 kHz) with a
                     faint blade-ring partial, ~0.3 s. Use 2-3 in a row for skating past.

Usage: python3 tools/sfx_synth.py            (writes assets/audio/sfx/<name>.ogg)
"""
import os, subprocess, sys, tempfile, wave

import numpy as np

SR = 48000
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "audio", "sfx")


def bandpass(x, lo, hi):
    """Zero-phase FFT band-pass (soft 8-bin skirts); lo/hi may be arrays (time-varying via STFT)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    m = np.clip((f - lo) / 300 + 1, 0, 1) * np.clip((hi - f) / 600 + 1, 0, 1)
    return np.fft.irfft(X * m, len(x))


def sweep_band(x, lo0, lo1, hi0, hi1, win=1024):
    """Time-varying band-pass by overlap-add STFT."""
    hop = win // 4
    w = np.hanning(win)
    out = np.zeros(len(x) + win)
    norm = np.zeros(len(x) + win)
    f = np.fft.rfftfreq(win, 1 / SR)
    n = max(1, (len(x) - win) // hop + 1)
    for i in range(n):
        s = i * hop
        u = i / max(1, n - 1)
        lo, hi = lo0 + (lo1 - lo0) * u, hi0 + (hi1 - hi0) * u
        m = np.clip((f - lo) / 400 + 1, 0, 1) * np.clip((hi - f) / 900 + 1, 0, 1)
        seg = np.fft.irfft(np.fft.rfft(x[s:s + win] * w) * m, win)
        out[s:s + win] += seg * w
        norm[s:s + win] += w * w
    return (out / np.maximum(norm, 1e-3))[:len(x)]


def skate_stop_spray(seed=7):
    r = np.random.default_rng(seed)
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    noise = r.standard_normal(n)
    # crackle grains: sparse ice-crystal ticks, denser at the start of the spray
    grains = np.zeros(n)
    dens = np.interp(t, [0, 0.05, 0.45, 0.9], [0, 1400, 500, 40])
    hits = r.random(n) < dens / SR
    grains[hits] = r.choice([-1, 1], hits.sum()) * r.uniform(0.4, 1.0, hits.sum())
    grains = np.convolve(grains, np.exp(-np.arange(60) / 9.0), mode="same")
    spray = sweep_band(noise * 0.8 + grains * 2.2, 2600, 1500, 9000, 5200)
    env = np.interp(t, [0, 0.035, 0.12, 0.48, 0.9], [0, 1.0, 0.85, 0.30, 0.0]) ** 1.3
    spray *= env
    # blade bite: a short low scrape (filtered noise + 140 Hz body) in the first 80 ms
    bite_env = np.exp(-t / 0.03) * (t < 0.12)
    bite = bandpass(r.standard_normal(n), 250, 1800) * bite_env * 0.9
    bite += np.sin(2 * np.pi * 140 * t) * bite_env * 0.25
    # faint pitched blade "sing" falling as the skater slows
    sing = np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, 0.5], [2950, 2400])) / SR) * np.interp(t, [0, 0.05, 0.4, 0.6], [0, 0.05, 0.02, 0])
    y = spray + bite + sing
    return y / np.max(np.abs(y)) * 0.89


def skate_stride(seed=3):
    r = np.random.default_rng(seed)
    n = int(0.34 * SR)
    t = np.arange(n) / SR
    sw = sweep_band(r.standard_normal(n), 3400, 1600, 8200, 4200, win=512)
    env = np.interp(t, [0, 0.06, 0.16, 0.34], [0, 1.0, 0.6, 0.0]) ** 1.5
    ring = np.sin(2 * np.pi * 3150 * t) * np.interp(t, [0, 0.05, 0.3], [0, 0.035, 0])
    y = sw * env + ring
    return y / np.max(np.abs(y)) * 0.8


def paper_tear_page(seed=11):
    r = np.random.default_rng(seed)
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    tear_end = 0.36
    # stick-slip: a grain train whose rate accelerates along the perforation
    rate = np.interp(t, [0, tear_end], [70, 190])
    phase = np.cumsum(rate) / SR
    ticks = np.zeros(n)
    idx = np.where(np.diff(np.floor(phase)) > 0)[0]
    idx = idx[t[idx] < tear_end]
    ticks[idx] = r.uniform(0.5, 1.0, len(idx)) * r.choice([-1, 1], len(idx))
    # each slip = a short burst of fibre crackle
    burst = np.convolve(ticks, r.standard_normal(220) * np.exp(-np.arange(220) / 45.0), mode="same")
    fibre = r.standard_normal(n) * 0.25 * (t < tear_end) * np.interp(t, [0, 0.04, tear_end], [0, 1, 0.8])
    rip = sweep_band(burst * 1.6 + fibre, 1200, 1700, 6200, 7500, win=512)
    rip *= np.interp(t, [0, 0.03, 0.3, tear_end, tear_end + 0.02], [0, 0.8, 1.0, 0.9, 0])
    # snap as the page comes free
    snap_env = np.exp(-np.clip(t - tear_end, 0, None) / 0.008) * (t >= tear_end)
    snap = bandpass(r.standard_normal(n), 1500, 9000) * snap_env * 1.4
    # soft flap: low paper thump a moment later
    fl0 = tear_end + 0.05
    flap_env = np.exp(-np.clip(t - fl0, 0, None) / 0.035) * (t >= fl0)
    flap = bandpass(r.standard_normal(n), 120, 900) * flap_env * 0.6
    y = rip + snap + flap
    return y / np.max(np.abs(y)) * 0.89


def envelope_flap(seed=21):
    r = np.random.default_rng(seed)
    n = int(SR * 0.42)
    t = np.arange(n) / SR
    peel_end = 0.14
    ticks = np.zeros(n)
    rate = np.interp(t, [0, peel_end], [900, 250])
    cum = np.cumsum(rate / SR)
    idx = np.nonzero(np.diff(np.floor(cum)) > 0)[0]
    idx = idx[t[idx] < peel_end]
    ticks[idx] = r.uniform(0.4, 1.0, len(idx)) * r.choice([-1, 1], len(idx))
    grains = np.convolve(ticks, r.standard_normal(96) * np.exp(-np.arange(96) / 18.0), mode="same")
    peel = bandpass(grains, 900, 4500) * np.interp(t, [0, 0.01, peel_end, peel_end + 0.02], [0, 1, 0.7, 0])
    sw0 = 0.12
    swell = bandpass(r.standard_normal(n), 150, 1200) * np.interp(t, [0, sw0, sw0 + 0.12, sw0 + 0.24, 0.42], [0, 0, 0.55, 0, 0])
    tap0 = 0.33
    tap = bandpass(r.standard_normal(n), 300, 3000) * np.exp(-np.clip(t - tap0, 0, None) / 0.012) * (t >= tap0) * 0.9
    y = peel * 1.3 + swell + tap
    return y / np.max(np.abs(y)) * 0.89


def cash_flick(seed=5):
    r = np.random.default_rng(seed)
    n = int(SR * 0.62)
    t = np.arange(n) / SR
    y = np.zeros(n)
    times = np.cumsum(np.interp(np.arange(9), [0, 8], [0.085, 0.045]))
    times = times - times[0] + 0.02
    for k, t0 in enumerate(times):
        env = np.exp(-np.clip(t - t0, 0, None) / r.uniform(0.007, 0.011)) * (t >= t0)
        snap = bandpass(r.standard_normal(n), 2000 * r.uniform(0.85, 1.15), 6000) * env
        body = bandpass(r.standard_normal(n), 250, 700) * np.exp(-np.clip(t - t0, 0, None) / 0.02) * (t >= t0) * 0.5
        y += (snap + body) * r.uniform(0.7, 1.0) * (0.8 + 0.2 * k / 8)
    return y / np.max(np.abs(y)) * 0.89


def turn_signal(seed=9):
    r = np.random.default_rng(seed)
    n = int(SR * 1.5)
    t = np.arange(n) / SR
    y = np.zeros(n)
    per = 60 / 85
    for k in range(4):
        for j, (off, g, lo) in enumerate(((0.0, 1.0, 1500), (per / 2, 0.7, 1200))):
            t0 = 0.02 + k * per + off
            if t0 >= 1.48:
                continue
            env = np.exp(-np.clip(t - t0, 0, None) / 0.0025) * (t >= t0)
            click = bandpass(r.standard_normal(n), lo, 6000) * env
            body = np.sin(2 * np.pi * (700 - 120 * j) * (t - t0)) * np.exp(-np.clip(t - t0, 0, None) / 0.012) * (t >= t0) * 0.35
            y += (click + body) * g
    return y / np.max(np.abs(y)) * 0.89


def nav_chime(seed=1):
    n = int(SR * 0.95)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for t0, f0, dur, g in ((0.0, 1318.5, 0.35, 0.8), (0.18, 784.0, 0.75, 1.0)):
        tt = np.clip(t - t0, 0, None)
        env = (t >= t0) * np.minimum(1, tt / 0.004) * np.exp(-tt / (dur * 0.35))
        tone = np.sin(2 * np.pi * f0 * tt) + 0.22 * np.sin(2 * np.pi * f0 * 2.76 * tt) * np.exp(-tt / 0.05) \
            + 0.08 * np.sin(2 * np.pi * f0 * 5.4 * tt) * np.exp(-tt / 0.02)
        y += tone * env * g
    return y / np.max(np.abs(y)) * 0.8


def tire_screech_short(seed=13):
    r = np.random.default_rng(seed)
    n = int(SR * 0.62)
    t = np.arange(n) / SR
    f = 1900 * (1 - 0.18 * t / t[-1]) + 60 * np.sin(2 * np.pi * 11 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    squeal = (np.sin(ph) + 0.4 * np.sin(2 * ph)) * (0.6 + 0.4 * bandpass(r.standard_normal(n), 20, 60) / 0.02).clip(0.2, 1.4)
    noise = bandpass(r.standard_normal(n), 1400, 2600) * 1.6
    grit = bandpass(r.standard_normal(n), 200, 900) * 0.5
    env = np.interp(t, [0, 0.04, 0.4, 0.62], [0, 1, 0.75, 0])
    y = (squeal * 0.5 + noise + grit) * env
    return y / np.max(np.abs(y)) * 0.85


def reverse_swell(seed=17):
    r = np.random.default_rng(seed)
    n = int(SR * 1.2)
    t = np.arange(n) / SR
    crash = bandpass(r.standard_normal(n), 3000, 12000) * np.exp(-t / 0.42)
    for fr in (3150, 4420, 5870, 7310):
        crash += 0.12 * np.sin(2 * np.pi * fr * t + r.uniform(0, 6)) * np.exp(-t / 0.3)
    y = crash[::-1] * np.minimum(1, t[::-1] / 0.004 + 0.0)[::-1] ** 0
    y[-int(SR * 0.004):] *= np.linspace(1, 0, int(SR * 0.004))
    return y / np.max(np.abs(y)) * 0.85


def write(name, y):
    os.makedirs(OUT, exist_ok=True)
    tmp = tempfile.mktemp(suffix=".wav")
    with wave.open(tmp, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    out = os.path.join(OUT, name + ".ogg")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp, "-c:a", "libvorbis", "-q:a", "6", out], check=True)
    os.remove(tmp)
    return out


if __name__ == "__main__":
    print(write("skate_stop_spray", skate_stop_spray()))
    print(write("skate_stride", skate_stride()))
    print(write("paper_tear_page", paper_tear_page()))
    print(write("envelope_flap", envelope_flap()))
    print(write("cash_flick", cash_flick()))
    print(write("turn_signal", turn_signal()))
    print(write("nav_chime", nav_chime()))
    print(write("tire_screech_short", tire_screech_short()))
    print(write("reverse_swell", reverse_swell()))
