"""Original synthesized SFX for the reels (no third-party audio). Added Dec 30, 2026.

  skate_stop_spray - a hockey stop: blade bites (short low scrape transient), then a grainy
                     broadband ice-spray hiss (band-passed noise with crackle grains, band sweeping
                     down as the skater slows) over ~0.55 s, tail of settling ice crystals.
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
