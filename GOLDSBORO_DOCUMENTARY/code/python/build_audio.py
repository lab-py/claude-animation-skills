#!/usr/bin/env python3
"""Sound design + original score + mix/master for the Goldsboro documentary.

Builds seven separate layers (all 48 kHz stereo WAV):
  1. narration          audio/narration/narration.wav       (made by make_vo.py)
  2. original score     audio/music/original_score.wav      (synthesised here)
  3. aircraft           audio/ambience/aircraft.wav         (Freesound CC0)
  4. wind + environment audio/ambience/wind_environment.wav (Freesound CC0 + synth room tone)
  5. radio static       audio/sound_effects/radio_static.wav (Freesound CC0)
  6. mechanical         audio/sound_effects/mechanical.wav  (Freesound CC0 + synth creaks)
  7. transitions/impact audio/sound_effects/transitions_impacts.wav (Freesound CC0 + synth)
Then ducks music and beds under narration, imposes a brief near-silence
after "Neither weapon detonated." (S6), and masters the mix to -16 LUFS
integrated with true peak <= -1.5 dBTP.

All music is original, composed and synthesised in code (no samples).
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[3]
DOC = Path(__file__).resolve().parents[2]
FFMPEG = ROOT / ".work" / "bin" / "ffmpeg"
if not FFMPEG.exists():
    import shutil as _shutil
    FFMPEG = Path(_shutil.which("ffmpeg") or "ffmpeg")
AUDIO = DOC / "audio"
PREP = ROOT / ".work" / "goldsboro" / "audio_prep"
SRC = AUDIO / "sound_effects" / "sources"
PUBLIC_AUDIO = DOC / "code" / "remotion" / "public" / "audio"

SR = 48000
DUR = 74.5
N = int(round(DUR * SR))
T = json.loads((AUDIO / "narration" / "narration_timing.json").read_text())
CH = T["chunks"]
MARKS = T["marks"]


# ----------------------------------------------------------------------------
# small utilities
# ----------------------------------------------------------------------------
def db2lin(db: float) -> float:
    return float(10.0 ** (db / 20.0))


def lin2db(x: float) -> float:
    return float(20.0 * np.log10(max(float(x), 1e-12)))


def hz(name: str) -> float:
    semis = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6,
             "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
    if len(name) > 1 and name[1] in "#b":
        n, o = name[:2], int(name[2:])
    else:
        n, o = name[0], int(name[1:])
    return 440.0 * 2 ** ((12 * (o + 1) + semis[n] - 69) / 12.0)


def env_cos(n: int, fi: float, fo: float) -> np.ndarray:
    e = np.ones(n, dtype=np.float64)
    a = min(int(fi * SR), n)
    b = min(int(fo * SR), max(0, n - a))
    if a > 0:
        e[:a] = np.sin(np.linspace(0, np.pi / 2, a, endpoint=False)) ** 2
    if b > 0:
        e[n - b:] = np.minimum(e[n - b:], np.cos(np.linspace(0, np.pi / 2, b, endpoint=False)) ** 2)
    return e


def lowpass_fft(x: np.ndarray, cutoff: float, order: float = 2.0) -> np.ndarray:
    n = x.shape[0]
    f = np.fft.rfftfreq(n, 1.0 / SR)
    H = 1.0 / np.sqrt(1.0 + (f / cutoff) ** (2.0 * order))
    X = np.fft.rfft(x, axis=0)
    if x.ndim == 2:
        H = H[:, None]
    return np.fft.irfft(X * H, n=n, axis=0)


def highpass_fft(x: np.ndarray, cutoff: float, order: float = 2.0) -> np.ndarray:
    n = x.shape[0]
    f = np.fft.rfftfreq(n, 1.0 / SR)
    H = 1.0 - 1.0 / np.sqrt(1.0 + (f / cutoff) ** (2.0 * order))
    X = np.fft.rfft(x, axis=0)
    if x.ndim == 2:
        H = H[:, None]
    return np.fft.irfft(X * H, n=n, axis=0)


def to_stereo(x: np.ndarray) -> np.ndarray:
    if x.ndim == 1:
        return np.stack([x, x], axis=1)
    return x


def place(buf: np.ndarray, sig: np.ndarray, t: float, gain: float = 1.0) -> None:
    sig = to_stereo(sig)
    i0 = int(round(t * SR))
    if i0 < 0:
        sig = sig[-i0:]
        i0 = 0
    n = min(len(sig), len(buf) - i0)
    if n <= 0:
        return
    buf[i0:i0 + n] += sig[:n] * gain


def fit(sig: np.ndarray, dur: float, offset: float = 0.0) -> np.ndarray:
    sig = to_stereo(sig)
    n = int(round(dur * SR))
    off = int(round(offset * SR)) % max(1, len(sig))
    seg = sig[off:]
    if len(seg) < n:
        reps = int(np.ceil((n - len(seg)) / len(sig))) + 1
        seg = np.concatenate([seg] + [sig] * reps, axis=0)
    return np.asarray(seg[:n], dtype=np.float64)


def place_rms(buf, sig, t, dur, rms_db, fi=0.5, fo=0.5, offset=0.0, shape=None):
    seg = fit(sig, dur, offset)
    n = len(seg)
    env = env_cos(n, fi, fo)
    if shape == "rise":
        env = env * (0.35 + 0.65 * np.linspace(0, 1, n) ** 1.5)
    elif shape == "fall":
        env = env * (1.0 - 0.65 * np.linspace(0, 1, n) ** 1.2)
    w = seg * env[:, None]
    rms = float(np.sqrt(np.mean(w ** 2))) + 1e-12
    g = db2lin(rms_db) / rms
    place(buf, seg * env[:, None], t, g)


def place_peak(buf, sig, t, dur=None, peak=0.3, fi=0.005, fo=0.2, offset=0.0):
    if dur is None:
        seg = to_stereo(sig)[int(round(offset * SR)):].astype(np.float64)
        env = env_cos(len(seg), fi, fo)
    else:
        seg = fit(sig, dur, offset)
        env = env_cos(len(seg), fi, fo)
    w = seg * env[:, None]
    pk = float(np.max(np.abs(w))) + 1e-12
    place(buf, w, t, peak / pk)


def active_rms_db(x: np.ndarray, block: float = 0.25, floor_db: float = -55.0) -> float:
    mono = x.mean(axis=1) if x.ndim == 2 else x
    bs = int(block * SR)
    m = len(mono) // bs
    r = np.sqrt((mono[:m * bs].reshape(m, bs) ** 2).mean(axis=1) + 1e-16)
    r = r[r > db2lin(floor_db)]
    return lin2db(np.sqrt(np.mean(r ** 2))) if len(r) else -120.0


def scale_to_rms(x: np.ndarray, target_db: float) -> np.ndarray:
    cur = active_rms_db(x)
    g = db2lin(target_db - cur)
    return x * g, g


def prep(name: str, src: Path, ss: float = 0.0, dur: float = 30.0, af: str = "", loop: bool = False) -> np.ndarray:
    PREP.mkdir(parents=True, exist_ok=True)
    out = PREP / f"{name}.wav"
    cmd = [str(FFMPEG), "-y", "-loglevel", "error"]
    if loop:
        cmd += ["-stream_loop", "-1", "-i", str(src), "-t", str(dur)]
    else:
        cmd += ["-ss", str(ss), "-i", str(src), "-t", str(dur)]
    fl = [f for f in [af, "aresample=48000"] if f]
    cmd += ["-af", ",".join(fl), "-ac", "2", "-ar", "48000", "-c:a", "pcm_s24le", str(out)]
    subprocess.run(cmd, check=True)
    sig, sr = sf.read(out, dtype="float32")
    assert sr == SR
    return sig


def measure_loudness(path: Path) -> dict:
    r = subprocess.run([str(FFMPEG), "-hide_banner", "-nostats", "-i", str(path), "-af", "loudnorm=print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    m = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    if not m:
        raise RuntimeError("loudnorm parse failed: " + r.stderr[-400:])
    return json.loads(m[-1])


def write_wav(path: Path, x: np.ndarray, subtype: str = "PCM_24") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    y = np.clip(x, -0.999, 0.999).astype(np.float32)
    sf.write(str(path), y, SR, subtype=subtype)


# ----------------------------------------------------------------------------
# original score synthesis
# ----------------------------------------------------------------------------
def add_drone(buf, notes, t0, t1, amp, attack=1.2, release=1.5, bright=0.25):
    dur = t1 - t0
    n = int(round(dur * SR))
    t = np.arange(n) / SR
    e = env_cos(n, attack, release)
    i0 = int(round(t0 * SR))
    i1 = min(N, i0 + n)
    if i0 >= N:
        return
    for side, det in enumerate((-0.0022, 0.0022)):
        s = np.zeros(n)
        for j, note in enumerate(notes):
            f = hz(note)
            s += 0.55 * np.sin(2 * np.pi * f * (1 + det) * t + 0.31 * j)
            s += 0.28 * np.sin(2 * np.pi * 2 * f * (1 + det) * t + 0.7 + 0.4 * j) * (0.55 + bright)
            s += 0.14 * np.sin(2 * np.pi * 3 * f * (1 - det) * t + 1.3 + 0.2 * j) * bright
            s += 0.07 * np.sin(2 * np.pi * 4 * f * (1 + det) * t + 2.0) * bright
        lfo = 1.0 + 0.06 * np.sin(2 * np.pi * 0.065 * t + side * 1.3)
        seg = (amp / max(1, len(notes))) * e * lfo * s
        buf[i0:i1, side] += seg[: i1 - i0]


def add_pad(dry, wet, notes, t0, t1, amp, attack=1.6, release=2.2, bright=0.35, wet_gain=0.22):
    dur = t1 - t0
    n = int(round(dur * SR))
    t = np.arange(n) / SR
    e = env_cos(n, attack, release)
    out = np.zeros((n, 2))
    for j, note in enumerate(notes):
        f = hz(note)
        for side, det in enumerate((-0.0032, 0.0032)):
            s = np.zeros(n)
            for k in range(1, 6):
                fk = f * k * (1 + det)
                if fk > 5200:
                    break
                a = 1.0 / (k ** (2.25 - 0.85 * bright))
                s += a * np.sin(2 * np.pi * fk * t + 0.37 * k + 0.06 * np.sin(2 * np.pi * 0.11 * t + j + k * 0.3))
            out[:, side] += s
    out *= (amp / max(1, len(notes))) * e[:, None] * (1.0 + 0.04 * np.sin(2 * np.pi * 0.09 * t))[:, None]
    place(dry, out, t0)
    place(wet, out * wet_gain, t0)


def add_cluster(buf, notes, t0, t1, amp, attack=2.0, release=0.2, vibrato=4.6, shape="rise"):
    dur = t1 - t0
    n = int(round(dur * SR))
    t = np.arange(n) / SR
    e = env_cos(n, attack, release)
    if shape == "rise":
        e *= 0.25 + 0.75 * (t / dur) ** 1.6
    out = np.zeros((n, 2))
    for j, note in enumerate(notes):
        f = hz(note)
        vib = 0.55 * np.sin(2 * np.pi * vibrato * t + j)
        for side, pan in ((0, 0.35), (1, 0.65)):
            ph_jit = 0.8 * j + side
            sig = np.sin(2 * np.pi * f * t + vib + ph_jit) + 0.28 * np.sin(2 * np.pi * 2 * f * t + 2 * vib + 0.3 * j)
            sig += 0.10 * np.sin(2 * np.pi * 3 * f * t + ph_jit)
            sig *= (0.55 + pan * 0.45) * (1.0 - 0.5 * pan if side == 0 else 0.5 + 0.5 * pan)
            out[:, side] += sig
    out *= (amp / max(1, len(notes))) * e[:, None]
    place(buf, out, t0)


def add_braam(dry, wet, t, amp=0.3, dur=3.5, root="D1", attack=0.05, cutoff=520):
    n = int(round(dur * SR))
    tt = np.arange(n) / SR
    notes = [root, "D2", "A2", "D3"]
    out = np.zeros((n, 2))
    for j, note in enumerate(notes):
        f = hz(note)
        for side, det in enumerate((-0.004, 0.004)):
            s = np.zeros(n)
            for k in range(1, 15):
                fk = f * k * (1 + det)
                if fk > 2500:
                    break
                s += (1.0 / k ** 1.05) * np.exp(-tt * (0.85 + 0.14 * k)) * np.sin(2 * np.pi * fk * tt + 0.4 * k + j)
            out[:, side] += s
    out = lowpass_fft(out, cutoff, 1.6)
    e = (1 - np.exp(-tt * 28)) * np.exp(-tt * 0.55)
    out *= (amp / len(notes)) * e[:, None]
    place(dry, out, t)
    place(wet, out * 0.18, t)


def pulse(amp=0.12, dur=0.55, f0=64.0, f1=38.0, decay=7.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 16)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-t * decay)
    s[:96] *= np.linspace(0, 1, 96)
    s[-240:] *= np.linspace(1, 0, 240)
    return np.stack([s, s], axis=1) * amp


def piano_raw(note, dur=5.0, amp=0.25, pan=0.0, seed=0):
    f = hz(note)
    n = int(round(dur * SR))
    t = np.arange(n) / SR
    s = np.zeros(n)
    for k in range(1, 9):
        fk = f * k * (1 + 0.00035 * k * k)
        if fk > 6000:
            break
        a = (1.0 if k == 1 else 0.72) / (k ** 1.5)
        s += a * np.sin(2 * np.pi * fk * t + 0.21 * k * k + 0.02 * seed) * np.exp(-t * (0.85 + 0.42 * k))
    # second string, slight detune for warmth
    s += 0.42 * np.sin(2 * np.pi * f * 1.0018 * t + 0.7) * np.exp(-t * 1.0)
    s *= 1.0 - np.exp(-t * 420)
    rng = np.random.default_rng(1000 + seed)
    hammer = rng.standard_normal(n) * np.exp(-t * 85)
    hammer = lowpass_fft(hammer, 1600, 1.2)
    s = s * amp + hammer * amp * 0.05
    s[-int(0.12 * SR):] *= np.linspace(1, 0, int(0.12 * SR))
    ang = (pan + 1) * np.pi / 4
    return np.stack([s * np.cos(ang), s * np.sin(ang)], axis=1) * 1.25


def add_piano(dry, wet, note, t, amp=0.2, dur=5.2, pan=0.0, wet_gain=0.42, seed=0):
    sig = piano_raw(note, dur=dur, amp=amp, pan=pan, seed=seed)
    place(dry, sig, t)
    place(wet, sig * wet_gain, t)


def make_ir(dur=2.8, tau=0.8, cutoff=3200.0, seed=1961):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    ir = rng.standard_normal((n, 2))
    ir = lowpass_fft(ir, cutoff, 1.2) * np.exp(-t / tau)[:, None]
    pre = int(0.016 * SR)
    ir = np.concatenate([np.zeros((pre, 2)), ir], axis=0)
    ir[: pre + 400] *= np.linspace(0, 1, pre + 400)[:, None] ** 0.5
    ir /= np.sqrt(np.sum(ir ** 2, axis=0, keepdims=True))
    return ir.astype(np.float64)


def convolve_reverb(send: np.ndarray, ir: np.ndarray) -> np.ndarray:
    n_out = len(send) + len(ir) - 1
    nfft = 1 << int(np.ceil(np.log2(n_out)))
    out = np.zeros((N, 2))
    for c in range(2):
        X = np.fft.rfft(send[:, c].astype(np.float64), nfft)
        H = np.fft.rfft(ir[:, c].astype(np.float64), nfft)
        y = np.fft.irfft(X * H, nfft)[:N]
        out[:, c] = y
    return out


def build_music() -> np.ndarray:
    dry = np.zeros((N, 2), dtype=np.float64)
    wet = np.zeros((N, 2), dtype=np.float64)

    # ---- drones (D minor / D pedal) --------------------------------------
    add_drone(dry, ["D1", "D2", "A2"], 0.0, 7.95, 0.155, attack=1.0, release=0.7)
    add_drone(dry, ["D1", "D2", "A2", "D3"], 7.75, 17.95, 0.095, attack=1.2, release=1.2)
    add_drone(dry, ["D1", "D2", "A2"], 17.75, 25.02, 0.14, attack=0.8, release=0.10)
    add_drone(dry, ["D1", "D2", "A2", "D3"], 25.0, 31.4, 0.155, attack=0.28, release=1.1)
    add_drone(dry, ["D2", "A2", "D3"], 31.3, 41.05, 0.075, attack=1.0, release=0.4)
    add_drone(dry, ["D1", "D2", "A2"], 41.0, 48.6, 0.085, attack=1.0, release=0.8)
    add_drone(dry, ["D1", "D2", "A2"], 48.75, 61.1, 0.08, attack=1.0, release=1.0)
    add_drone(dry, ["D1", "D2", "A2", "D3"], 61.0, 74.2, 0.095, attack=1.6, release=2.4)

    # ---- pads -------------------------------------------------------------
    pads = [
        (1.2, 7.4, ["D3", "F3", "A3", "E4"], 0.105, 1.4, 1.6, 0.35, 0.22),
        (7.9, 11.6, ["D3", "F3", "A3"], 0.10, 1.0, 1.0, 0.34, 0.22),
        (11.6, 14.6, ["Bb2", "D3", "F3", "A3"], 0.10, 1.0, 1.0, 0.34, 0.22),
        (14.6, 17.7, ["F2", "C3", "F3", "A3"], 0.10, 1.0, 1.0, 0.34, 0.22),
        (17.85, 21.6, ["D2", "A2", "D3", "F3"], 0.115, 1.2, 1.2, 0.30, 0.2),
        (21.6, 25.0, ["D2", "A2", "E3", "F3"], 0.11, 1.6, 0.12, 0.35, 0.2),
        (25.05, 28.6, ["D2", "A2", "D3", "F3", "A3"], 0.13, 0.25, 0.8, 0.45, 0.22),
        (28.6, 31.2, ["Bb2", "D3", "F3", "A3"], 0.09, 0.8, 1.0, 0.35, 0.22),
        (31.3, MARKS["safeWord"] - 0.02, ["A2", "D3", "F3"], 0.055, 1.2, 1.2, 0.28, 0.25),
        (MARKS["safeWord"] - 0.02, 41.0, ["D3", "A3", "D4", "F4"], 0.085, 0.25, 0.6, 0.4, 0.28),
        (41.2, 45.0, ["D2", "A2", "D3"], 0.065, 1.2, 0.8, 0.28, 0.22),
        (45.0, 48.6, ["D2", "A2", "D3"], 0.075, 0.3, 1.0, 0.28, 0.22),
        (48.85, 51.5, ["D3", "F3", "A3"], 0.075, 0.8, 1.0, 0.30, 0.22),
        (51.5, 54.2, ["Bb2", "D3", "F3", "A3"], 0.075, 0.8, 1.0, 0.30, 0.22),
        (54.2, 57.4, ["F2", "C3", "F3", "A3"], 0.075, 0.8, 1.0, 0.30, 0.22),
        (57.4, 61.1, ["C3", "G3", "C4", "E4"], 0.08, 0.8, 1.2, 0.35, 0.24),
        (61.05, 73.2, ["D2", "A2", "D3", "F3", "A3", "E4"], 0.085, 1.6, 2.8, 0.30, 0.24),
    ]
    for p in pads:
        add_pad(dry, wet, p[2], p[0], p[1], p[3], p[4], p[5], p[6], p[7])

    # ---- tension clusters ------------------------------------------------
    add_cluster(dry, ["A4", "Bb4"], 21.0, 25.0, 0.030, attack=1.6, release=0.10, shape="rise")
    add_cluster(dry, ["D5", "Eb5"], 23.2, 25.0, 0.018, attack=1.2, release=0.10, shape="rise")
    add_cluster(dry, ["A4", "Bb4"], 41.5, MARKS["impact"] - 0.06, 0.015, attack=1.4, release=0.6, shape="none")
    add_cluster(wet, ["F4", "E4"], 66.8, 70.5, 0.03, attack=2.0, release=2.4, vibrato=3.8, shape="none")

    # ---- low brass-like swells ------------------------------------------
    add_braam(dry, wet, 25.02, amp=0.30, dur=3.4, root="D1", attack=0.05, cutoff=520)
    add_braam(dry, wet, 27.06, amp=0.24, dur=3.0, root="D1", attack=0.05, cutoff=480)
    add_braam(dry, wet, 61.06, amp=0.16, dur=4.0, root="D1", attack=0.35, cutoff=420)

    # ---- low pulse / heartbeat ------------------------------------------
    for t in np.arange(8.2, 17.6, 1.0):
        place(dry, pulse(amp=0.10), float(t))
    for i, t in enumerate(np.arange(18.0, 24.9, 1.0)):
        place(dry, pulse(amp=0.11 + 0.004 * i), float(t))
    for t in np.arange(23.4, 24.9, 0.5):
        place(dry, pulse(amp=0.14), float(t))
    for t in np.arange(25.3, 28.9, 0.5):
        place(dry, pulse(amp=0.15), float(t))
    for t in np.arange(29.2, 31.0, 1.0):
        place(dry, pulse(amp=0.10), float(t))
    for t in np.arange(31.6, 39.1, 1.0):
        place(dry, pulse(amp=0.07), float(t))
    for t in np.arange(41.5, 44.6, 1.0):
        place(dry, pulse(amp=0.08), float(t))
    for t in np.arange(48.9, 60.6, 1.0):
        place(dry, pulse(amp=0.06), float(t))

    # ---- piano ------------------------------------------------------------
    soft_notes = [
        (8.3, "D4", .10), (9.6, "A3", .085), (10.9, "F4", .10), (12.6, "E4", .09), (14.0, "D4", .10),
        (15.7, "A3", .085), (16.6, "F4", .085),
        (26.5, "D2", .17), (28.3, "F2", .15), (30.0, "A2", .17),
        (31.6, "D3", .09), (35.0, "A3", .06),
        (41.35, "D2", .22), (43.0, "A2", .09),
        (48.95, "D4", .10), (50.1, "F4", .085), (51.25, "A4", .085), (52.4, "D4", .095), (53.55, "Bb3", .085),
        (54.7, "D4", .085), (55.85, "F4", .08), (56.95, "A4", .085), (58.0, "C4", .08), (59.0, "E4", .08),
        (59.9, "D4", .09),
    ]
    for i, (t, note, amp) in enumerate(soft_notes):
        add_piano(dry, wet, note, t, amp=amp, dur=4.2, pan=(-0.25 if i % 2 else 0.2), wet_gain=0.40, seed=i)
    # S4 opening octave
    add_piano(dry, wet, "D2", 25.08, amp=0.28, dur=4.8, wet_gain=0.38, seed=90)
    add_piano(dry, wet, "D3", 25.12, amp=0.20, dur=4.8, pan=0.2, wet_gain=0.38, seed=91)
    # S5 SAFE reveal chord (rolled)
    for k, (dt, note, amp) in enumerate([(0.00, "D2", .22), (0.015, "D3", .24), (0.045, "A3", .16), (0.075, "D4", .18), (0.105, "F4", .14)]):
        add_piano(dry, wet, note, MARKS["safeWord"] + 0.019 + dt, amp=amp, dur=4.0, pan=(-0.2 + 0.1 * k), wet_gain=0.5, seed=120 + k)
    # S8 reflective theme
    theme = [
        (61.25, "D4", .20), (62.05, "A3", .18), (62.85, "F4", .21), (63.65, "E4", .19), (64.50, "D4", .21),
        (65.25, "A3", .18), (66.00, "C4", .19), (66.75, "F4", .21), (67.50, "E4", .19),
        (68.55, "D4", .20), (69.35, "F4", .22), (70.15, "A4", .23), (70.99, "E4", .20),
        (71.79, "D4", .23), (72.57, "D3", .25), (72.61, "D2", .21), (73.30, "A3", .13),
    ]
    for k, (t, note, amp) in enumerate(theme):
        add_piano(dry, wet, note, t, amp=amp, dur=4.8, pan=(-0.22 if k % 2 else 0.18), wet_gain=0.52, seed=200 + k)

    ir = make_ir()
    wet_conv = convolve_reverb(wet, ir)
    music = dry + wet_conv
    # gentle top-end roll-off for a warm, restrained bed
    music = lowpass_fft(music, 9500, 1.2)
    # fade the very end
    fo = int(2.0 * SR)
    music[-fo:] *= (np.cos(np.linspace(0, np.pi / 2, fo)) ** 2)[:, None]
    before = active_rms_db(music)
    music, g = scale_to_rms(music, -29.0)
    print(f"music: active RMS {before:.2f} dB -> -29.0 dB (gain {lin2db(g):+.2f} dB), peak {lin2db(np.max(np.abs(music))):.2f} dBFS")
    return music


# ----------------------------------------------------------------------------
# effects / transitions synthesis
# ----------------------------------------------------------------------------
def synth_boom(dur=2.6, peak=0.5, f0=80.0, f1=31.0, decay=2.8, seed=0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 10)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-t * decay)
    s *= 1 - np.exp(-t * 180)
    rng = np.random.default_rng(seed + 7)
    noise = rng.standard_normal(n) * np.exp(-t * 9)
    noise = lowpass_fft(noise, 180, 1.2) * 0.5
    s = s + noise
    sig = np.stack([s, np.roll(s, 37)], axis=1)
    sig *= peak / (np.max(np.abs(sig)) + 1e-12)
    return sig


def synth_riser(dur=3.0, peak=0.28, f0=50.0, f1=110.0, noise_cut=2600.0, seed=0):
    n = int(round(dur * SR))
    t = np.arange(n) / SR
    env = (t / dur) ** 2.4
    env[-int(0.02 * SR):] *= np.linspace(1, 0, int(0.02 * SR))
    rng = np.random.default_rng(seed + 3)
    noise = rng.standard_normal((n, 2))
    noise = highpass_fft(lowpass_fft(noise, noise_cut, 1.2), 140, 1.0)
    f = f0 + (f1 - f0) * (t / dur) ** 1.6
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = 0.55 * np.sin(ph) + 0.25 * np.sin(2 * ph + 0.4) + 0.16 * np.sin(3.01 * ph + 0.9)
    sig = (noise * 0.62 + tone[:, None] * 0.55) * env[:, None]
    sig *= peak / (np.max(np.abs(sig)) + 1e-12)
    return sig


def synth_whoosh(dur=0.7, peak=0.1, cut=1400.0, seed=0):
    n = int(round(dur * SR))
    t = np.arange(n) / SR
    env = np.sin(np.pi * t / dur) ** 2
    rng = np.random.default_rng(seed + 11)
    noise = rng.standard_normal((n, 2))
    noise = highpass_fft(lowpass_fft(noise, cut, 1.2), 120, 1.0)
    sig = noise * env[:, None]
    sig *= peak / (np.max(np.abs(sig)) + 1e-12)
    return sig


def synth_debris(dur=1.8, peak=0.26, seed=0):
    n = int(round(dur * SR))
    t = np.arange(n) / SR
    rng = np.random.default_rng(seed + 17)
    noise = rng.standard_normal((n, 2))
    noise = highpass_fft(lowpass_fft(noise, 1200, 1.2), 110, 1.0)
    env = np.exp(-t * 3.0) * (1 - np.exp(-t * 240))
    # sparse granular crackle
    imp = (rng.random((n, 2)) > 0.9975).astype(np.float64)
    crack = lowpass_fft(imp, 2500, 1.0) * np.exp(-t * 2.2)[:, None] * 9.0
    sig = noise * env[:, None] + crack
    sig *= peak / (np.max(np.abs(sig)) + 1e-12)
    return sig


def synth_creak(dur=0.9, peak=0.04, f0=95.0, f1=150.0, seed=0):
    n = int(round(dur * SR))
    t = np.arange(n) / SR
    f = f0 + (f1 - f0) * (t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    wob = 1 + 0.35 * np.sin(2 * np.pi * (6.5 + 0.5 * (seed % 3)) * t + seed) * (1 - 0.6 * t / dur)
    s = np.sin(ph) + 0.45 * np.sin(2.01 * ph + 0.3) + 0.22 * np.sin(3.02 * ph + 0.8)
    env = np.sin(np.pi * t / dur) ** 1.5
    sig = s * wob * env
    sig = lowpass_fft(sig, 900, 1.2)
    sig = np.stack([sig, np.roll(sig, 29)], axis=1)
    sig *= peak / (np.max(np.abs(sig)) + 1e-12)
    return sig


def room_tone_bed(dur, rms_db=-45.0, seed=0):
    n = int(round(dur * SR))
    t = np.arange(n) / SR
    rng = np.random.default_rng(seed + 31)
    noise = rng.standard_normal((n, 2))
    noise = highpass_fft(lowpass_fft(noise, 240, 1.2), 35, 1.0)
    hum = 0.25 * np.sin(2 * np.pi * 60 * t) + 0.10 * np.sin(2 * np.pi * 120 * t + 0.4)
    sig = noise + hum[:, None]
    sig *= db2lin(rms_db) / (np.sqrt(np.mean(sig ** 2)) + 1e-12)
    return sig


# ----------------------------------------------------------------------------
# main build
# ----------------------------------------------------------------------------
def main() -> None:
    PREP.mkdir(parents=True, exist_ok=True)
    PUBLIC_AUDIO.mkdir(parents=True, exist_ok=True)
    safe_ss = MARKS["safeSilenceStart"]
    safe_word = MARKS["safeWord"]
    impact = MARKS["impact"]
    s6_end = CH["s6d"]["end"]

    # ---------------- prepare CC0 sound files -----------------------------
    fs = {
        "476694": SRC / "freesound_476694_RobertMThomas.mp3",
        "552160": SRC / "freesound_552160_quantumriver.mp3",
        "210220": SRC / "freesound_210220_ERR0.mp3",
        "565140": SRC / "freesound_565140_SamsterBirdies.mp3",
        "770200": SRC / "freesound_770200_deep_.mp3",
        "451952": SRC / "freesound_451952_kyles.mp3",
        "392486": SRC / "freesound_392486_gpag1.mp3",
        "383068": SRC / "freesound_383068_Kinoton.mp3",
        "449127": SRC / "freesound_449127_HarpyHarpHarp.mp3",
        "652588": SRC / "freesound_652588_VishwaJay.mp3",
        "189446": SRC / "freesound_189446_qubodup.mp3",
        "534856": SRC / "freesound_534856_m_cel.mp3",
        "728515": SRC / "freesound_728515_doudar41.mp3",
        "740999": SRC / "freesound_740999_Mafon2.mp3",
    }
    s_jet_high = prep("jet_high", fs["451952"], 0, 48, "lowpass=f=1100,highpass=f=35")
    s_jet_engine = prep("jet_engine", fs["534856"], 0, 50, "lowpass=f=900,highpass=f=45", loop=True)
    s_sub_rumble = prep("sub_rumble", fs["392486"], 0, 90, "lowpass=f=150,highpass=f=28", loop=True)
    s_flyby_land = prep("flyby_land", fs["383068"], 30, 18, "lowpass=f=1600,highpass=f=40")
    s_flyby2 = prep("flyby2", fs["189446"], 0, 18, "lowpass=f=1300,highpass=f=35")
    s_wind_roll = prep("wind_roll", fs["210220"], 0, 90, "lowpass=f=1500,highpass=f=45", loop=True)
    s_gusts = prep("wind_gusts", fs["565140"], 0, 90, "lowpass=f=1800,highpass=f=40", loop=True)
    s_wind_strong = prep("wind_strong", fs["740999"], 0, 90, "lowpass=f=1500,highpass=f=35", loop=True)
    s_static = prep("radio_static", fs["476694"], 0, 112, "lowpass=f=2800,highpass=f=180")
    s_tune = prep("radio_tune", fs["552160"], 0, 19, "lowpass=f=3500,highpass=f=220")
    s_paper = prep("paper", fs["449127"], 0, 6.4, "lowpass=f=6000,highpass=f=150")
    s_type = prep("typewriter", fs["652588"], 0, 1.0, "highpass=f=450")
    s_hit = prep("impact_hit", fs["728515"], 0, 1.3, "lowpass=f=1400,highpass=f=25")
    s_boom_riser = prep("boom_riser", fs["770200"], 0, 8.0, "lowpass=f=1500,highpass=f=25")
    s_boom_deep = prep("boom_deep", fs["770200"], 0, 8.0, "lowpass=f=380,highpass=f=22")
    s_room = room_tone_bed(20.0, -45.0, seed=1)

    # ---------------- original score --------------------------------------
    music = build_music()

    # ---------------- aircraft layer --------------------------------------
    aircraft = np.zeros((N, 2), dtype=np.float64)
    # S1 hook
    place_rms(aircraft, s_sub_rumble, 1.4, 5.6, -34.0, fi=2.0, fo=1.2, offset=6.0)
    place_rms(aircraft, s_jet_high, 1.8, 5.1, -33.0, fi=1.6, fo=1.2, offset=1.0)
    # S2 mission
    place_rms(aircraft, s_jet_engine, 7.9, 4.2, -31.0, fi=1.1, fo=1.0)
    place_rms(aircraft, s_sub_rumble, 7.95, 4.05, -34.5, fi=1.3, fo=1.0, offset=0.5)
    place_rms(aircraft, s_jet_high, 13.3, 2.1, -36.0, fi=0.8, fo=0.9, offset=14.0)
    # S3 failure
    place_rms(aircraft, s_jet_engine, 17.8, 7.1, -29.0, fi=0.5, fo=0.08, shape="rise")
    place_rms(aircraft, s_flyby_land, 21.4, 3.35, -29.0, fi=1.2, fo=0.15, offset=7.0)
    place_rms(aircraft, s_sub_rumble, 21.0, 3.9, -32.0, fi=1.6, fo=0.06, offset=5.0, shape="rise")
    # S4 breakup
    place_rms(aircraft, s_jet_engine, 25.0, 2.4, -32.0, fi=0.1, fo=1.0, shape="fall")
    place_rms(aircraft, s_flyby2, 25.0, 3.0, -29.5, fi=0.08, fo=0.9, offset=8.5)
    place_rms(aircraft, s_sub_rumble, 25.0, 4.0, -28.5, fi=0.08, fo=1.4, offset=8.0)
    aircraft = lowpass_fft(aircraft, 5000, 1.2)

    # ---------------- wind + environment layer ----------------------------
    wind = np.zeros((N, 2), dtype=np.float64)
    place_rms(wind, s_wind_roll, 0.4, 6.9, -38.5, fi=1.4, fo=1.0)
    place_rms(wind, s_wind_roll, 7.9, 4.3, -39.5, fi=1.2, fo=1.2, offset=5.0)
    # S3
    place_rms(wind, s_gusts, 17.85, 7.05, -34.5, fi=1.2, fo=0.10, offset=14.0)
    place_rms(wind, s_wind_roll, 17.9, 6.95, -37.0, fi=1.2, fo=0.10, offset=12.0)
    # S4
    place_rms(wind, s_gusts, 25.0, 6.1, -29.0, fi=0.25, fo=1.2, offset=37.5)
    place_rms(wind, s_wind_strong, 25.4, 5.6, -31.0, fi=1.2, fo=1.2, offset=5.0)
    # S5 soft bed
    place_rms(wind, s_wind_roll, 31.3, 9.3, -39.5, fi=1.0, fo=1.0, offset=20.0)
    # S6 wind
    place_rms(wind, s_wind_strong, 41.0, 7.2, -28.0, fi=1.0, fo=0.7, offset=20.0)
    place_rms(wind, s_gusts, 41.0, 7.2, -29.0, fi=1.1, fo=0.7, offset=38.0)
    place_rms(wind, s_wind_roll, 41.2, 6.9, -34.5, fi=1.3, fo=0.9, offset=8.0)
    # S7 + S8 beds and room tone
    place_rms(wind, s_wind_roll, 48.8, 11.8, -41.0, fi=1.0, fo=1.0, offset=3.0)
    place_rms(wind, room_tone_bed(11.8, -47.0, seed=2), 48.8, 11.8, -47.0, fi=0.8, fo=1.0)
    place(wind, room_tone_bed(9.4, -47.0, seed=3), 31.3)
    place_rms(wind, s_wind_roll, 61.0, 12.0, -38.0, fi=1.8, fo=3.0, offset=10.0)
    wind = lowpass_fft(wind, 4800, 1.2)

    # ---------------- radio static layer ----------------------------------
    radio = np.zeros((N, 2), dtype=np.float64)
    place_rms(radio, s_static, 7.9, 4.1, -40.0, fi=1.1, fo=1.0, offset=2.0)
    place_rms(radio, s_tune, 15.35, 1.1, -38.0, fi=0.15, fo=0.4, offset=2.0)
    place_rms(radio, s_static, 17.9, 6.7, -37.0, fi=0.5, fo=0.06, offset=25.0)
    place_rms(radio, s_tune, 18.9, 1.4, -36.0, fi=0.15, fo=0.4, offset=1.8)
    place_rms(radio, s_tune, 23.0, 1.6, -38.0, fi=0.2, fo=0.5, offset=4.2)
    place_rms(radio, s_tune, 36.3, 2.2, -33.5, fi=0.4, fo=0.08, offset=7.5)
    place_rms(radio, s_tune, 43.25, 0.9, -41.0, fi=0.2, fo=0.3, offset=4.0)
    radio = highpass_fft(lowpass_fft(radio, 4200, 1.2), 160, 1.0)

    # ---------------- mechanical layer ------------------------------------
    mech = np.zeros((N, 2), dtype=np.float64)
    # S3 structural stress / creaks
    for i, (t, dur, f0, f1) in enumerate([(19.3, 0.8, 88, 128), (20.6, 0.9, 102, 72), (22.3, 0.8, 76, 120),
                                          (23.5, 1.0, 92, 140), (24.35, 0.8, 118, 84)]):
        place(mech, synth_creak(dur, peak=0.032, f0=f0, f1=f1, seed=i), t)
    # S4 breakup crunch
    place(mech, synth_debris(dur=1.2, peak=0.11, seed=4), 27.08)
    # S5 relay / timer ticks at each safety-sequence stage
    for i, t in enumerate([33.65, 34.11, 34.57, 35.03, 35.49]):
        place_peak(mech, s_type, t, dur=0.16, peak=0.055, fi=0.002, fo=0.06, offset=0.02)
    # light data-reveal ticks on the schematic readouts
    for t in [8.15, 10.70, 13.30, 19.55, 21.70, 25.40, 31.60, 35.98, 37.60, 41.40,
              44.95, 46.75, 49.10, 51.00, 53.80, 61.40, 64.75]:
        place_peak(mech, s_type, t, dur=0.12, peak=0.03, fi=0.002, fo=0.05, offset=0.05)
    # soft switch-panel clicks on the MC-772 reveal and on the SAFE indicator
    place_peak(mech, s_type, 37.60, dur=0.14, peak=0.045, fi=0.002, fo=0.05, offset=0.02)
    place_peak(mech, s_type, MARKS["safeWord"], dur=0.14, peak=0.05, fi=0.002, fo=0.05, offset=0.02)
    # S8 gentle title tick (title card lands with the spoken place name)
    place_peak(mech, s_type, MARKS["finalTitle"], dur=0.14, peak=0.03, fi=0.002, fo=0.05, offset=0.05)
    mech = lowpass_fft(mech, 6500, 1.2)
    mech *= 2.2  # lift ticks/creaks into the audible but subtle range

    # ---------------- transitions + impacts layer -------------------------
    trans = np.zeros((N, 2), dtype=np.float64)
    # S1: subtle opening accent + drone swell into S2
    place_peak(trans, synth_boom(dur=2.2, peak=1.0, f0=72, f1=34, decay=3.4, seed=1), 0.28, dur=2.2, peak=0.20, fi=0.01, fo=1.2)
    place_peak(trans, synth_whoosh(0.8, peak=1.0, cut=900, seed=2), 7.35, dur=0.8, peak=0.08, fi=0.25, fo=0.3)
    # S2 → S3 low hit at 17.75
    place_peak(trans, synth_boom(dur=1.5, peak=1.0, f0=64, f1=36, decay=4.2, seed=3), 17.75, dur=1.5, peak=0.14, fi=0.02, fo=1.0)
    # S3 → S4: Freesound riser-slam, boom lands on 25.0, then added sub drop
    place_peak(trans, s_boom_riser, 19.95, dur=5.2, peak=0.32, fi=0.15, fo=1.8, offset=0.0)
    place_peak(trans, synth_boom(dur=3.0, peak=1.0, f0=88, f1=29, decay=2.2, seed=5), 25.02, dur=3.0, peak=0.30, fi=0.006, fo=1.6)
    # S4: weapon separation hit at 27.06 + debris
    place_peak(trans, s_boom_deep, 27.06, dur=3.2, peak=0.24, fi=0.01, fo=1.4, offset=2.15)
    place_peak(trans, s_hit, 27.06, dur=1.25, peak=0.13, fi=0.004, fo=0.5)
    place(trans, synth_debris(dur=1.6, peak=0.09, seed=8), 27.12)
    # S4 whoosh into map + low swell into S5
    place(trans, synth_whoosh(0.6, peak=0.08, cut=1100, seed=6), 29.20)
    place_peak(trans, synth_boom(dur=2.6, peak=1.0, f0=52, f1=34, decay=2.0, seed=9), 30.8, dur=2.6, peak=0.11, fi=1.2, fo=0.5)
    # S5: tension riser into SAFE, then soft reveal accent on the word
    place_peak(trans, synth_riser(2.1, peak=1.0, f0=55, f1=118, noise_cut=2400, seed=10), safe_ss - 2.186, dur=2.1, peak=0.20, fi=0.4, fo=0.04)
    place_peak(trans, synth_boom(dur=2.0, peak=1.0, f0=76, f1=36, decay=3.0, seed=11), safe_word + 0.004, dur=2.0, peak=0.18, fi=0.008, fo=1.2)
    # S6: falling wind-tone into the ground impact, then thud + debris (no explosion)
    place_peak(trans, synth_riser(1.2, peak=1.0, f0=150, f1=52, noise_cut=1800, seed=12), impact - 1.20, dur=1.2, peak=0.14, fi=0.3, fo=0.02)
    place_peak(trans, s_hit, impact + 0.001, dur=1.28, peak=0.32, fi=0.004, fo=0.6)
    place_peak(trans, s_boom_deep, impact + 0.001, dur=4.0, peak=0.28, fi=0.008, fo=1.6, offset=2.15)
    place(trans, synth_debris(dur=2.2, peak=0.10, seed=13), impact + 0.041)
    # soft swell back into S7 after the brief silence
    place_peak(trans, synth_whoosh(1.2, peak=0.10, cut=800, seed=14), s6_end + 0.36, fi=0.5, fo=0.4)
    # S7 timeline whoosh + S7 → S8 soft cinematic swell
    place_peak(trans, synth_whoosh(0.7, peak=0.07, cut=1200, seed=17), CH["s7b"]["end"] + 0.12)
    place_peak(trans, synth_boom(dur=3.4, peak=1.0, f0=58, f1=32, decay=1.8, seed=15), 60.15, dur=3.4, peak=0.18, fi=1.6, fo=1.2)
    # S8: final title accent (aligned with the title card reveal mark)
    place_peak(trans, synth_boom(dur=2.6, peak=1.0, f0=66, f1=34, decay=3.0, seed=16), MARKS["finalTitle"], dur=2.6, peak=0.18, fi=0.01, fo=1.6)
    trans = lowpass_fft(trans, 4200, 1.2)

    # ---------------- save stems (pre-duck mix levels) --------------------
    stems = {
        "music": (AUDIO / "music" / "original_score.wav", music),
        "aircraft": (AUDIO / "ambience" / "aircraft.wav", aircraft),
        "wind": (AUDIO / "ambience" / "wind_environment.wav", wind),
        "radio": (AUDIO / "sound_effects" / "radio_static.wav", radio),
        "mech": (AUDIO / "sound_effects" / "mechanical.wav", mech),
        "trans": (AUDIO / "sound_effects" / "transitions_impacts.wav", trans),
    }
    for name, (path, buf) in stems.items():
        write_wav(path, buf)
        print(f"stem {name:9s} peak {lin2db(np.max(np.abs(buf))):6.2f} dBFS | active RMS {active_rms_db(buf, floor_db=-70):6.2f} dBFS")

    # ---------------- narration -------------------------------------------
    narration, sr = sf.read(str(AUDIO / "narration" / "narration.wav"), dtype="float64")
    assert sr == SR and len(narration) == N and narration.ndim == 2

    # ---------------- ducking envelopes -----------------------------------
    duck = np.zeros(N, dtype=np.float64)
    for cid, c in CH.items():
        i0 = max(0, int(round((c["start"] - 0.14) * SR)))
        i1 = min(N, int(round((c["start"] + 0.02) * SR)))
        i2 = min(N, int(round((c["end"] + 0.10) * SR)))
        i3 = min(N, int(round((c["end"] + 0.46) * SR)))
        if i1 > i0:
            duck[i0:i1] = np.maximum(duck[i0:i1], np.linspace(0, 1, i1 - i0))
        if i2 > i1:
            duck[i1:i2] = 1.0
        if i3 > i2:
            duck[i2:i3] = np.maximum(duck[i2:i3], np.linspace(1, 0, i3 - i2))

    # ---------------- hard silence gates ----------------------------------
    def make_gate(regions, edge=0.045):
        g = np.ones(N, dtype=np.float64)
        for (t0, t1, level) in regions:
            n0 = max(0, int(round((t0 - edge) * SR)))
            n1 = max(n0, min(N, int(round(t0 * SR))))
            n2 = max(n1, min(N, int(round(t1 * SR))))
            n3 = max(n2, min(N, int(round((t1 + edge) * SR))))
            if n1 > n0:
                g[n0:n1] = np.minimum(g[n0:n1], np.linspace(1, level, n1 - n0))
            g[n1:n2] = np.minimum(g[n1:n2], level)
            if n3 > n2:
                g[n2:n3] = np.minimum(g[n2:n3], np.linspace(level, 1, n3 - n2))
        return g

    gate = make_gate([
        (s6_end + 0.08, s6_end + 0.43, 0.02),       # near-silence after "detonated"
    ])
    print(f"silence gate: S6 {s6_end + 0.08:.2f}-{s6_end + 0.43:.2f} s (SAFE is spoken at {safe_word:.3f} s with no pause)")

    # ---------------- mix --------------------------------------------------
    premix = narration.copy()
    premix += music * (gate * (1.0 - 0.55 * duck))[:, None]
    premix += aircraft * (gate * (1.0 - 0.40 * duck))[:, None]
    premix += wind * (gate * (1.0 - 0.38 * duck))[:, None]
    premix += radio * (gate * (1.0 - 0.35 * duck))[:, None]
    premix += mech * (gate * (1.0 - 0.20 * duck))[:, None]
    premix += trans * (gate * (1.0 - 0.08 * duck))[:, None]

    # global fade in / fade out
    fi = int(0.22 * SR)
    premix[:fi] *= (np.sin(np.linspace(0, np.pi / 2, fi)) ** 2)[:, None]
    t_out0 = MARKS["fadeOutStart"]
    t_out1 = MARKS["fadeOutEnd"]
    n0 = int(round(t_out0 * SR))
    n1 = N
    premix[n0:n1] *= (np.cos(np.linspace(0, np.pi / 2, n1 - n0)) ** 2)[:, None]

    premix_path = PREP / "premix.wav"
    print(f"premix sample peak before limiting: {lin2db(np.max(np.abs(premix))):.2f} dBFS")
    assert np.max(np.abs(premix)) < 0.995, "premix would clip before the limiter; lower stem peaks"
    write_wav(premix_path, premix)
    d0 = measure_loudness(premix_path)
    print(f"premix: {d0['input_i']} LUFS, TP {d0['input_tp']} dBTP, LRA {d0['input_lra']}")

    # ---------------- master to -16 LUFS / <= -1.5 dBTP -------------------
    final_path = AUDIO / "final_mix.wav"
    target_i, target_tp = -16.0, -1.5
    gain_db = 0.0
    last = None
    for it in range(6):
        af = f"volume={gain_db:.2f}dB,alimiter=limit=0.80:attack=5:release=80:level=disabled"
        subprocess.run([str(FFMPEG), "-y", "-loglevel", "error", "-i", str(premix_path), "-af", af,
                        "-ar", "48000", "-c:a", "pcm_s24le", str(final_path)], check=True)
        d = measure_loudness(final_path)
        I, TP = float(d["input_i"]), float(d["input_tp"])
        last = d
        print(f"master pass {it + 1}: gain {gain_db:+.2f} dB -> I {I:.2f} LUFS, TP {TP:.2f} dBTP, LRA {d['input_lra']}")
        if abs(I - target_i) <= 0.05 and TP <= target_tp + 0.05:
            break
        adj = target_i - I
        if TP > target_tp + 0.05 and adj > 0:
            adj = 0.0
        gain_db += adj
    # If loudness is short due to peak constraint, report it honestly.

    # ---------------- final verification + report -------------------------
    fin, fsr = sf.read(str(final_path), dtype="float64")
    assert fsr == SR and fin.shape == (N, 2)
    peak_db = lin2db(np.max(np.abs(fin)))
    # block analysis for true silence checks
    mono = fin.mean(axis=1)
    bs = int(0.05 * SR)
    blocks = np.sqrt((mono[: (N // bs) * bs].reshape(-1, bs) ** 2).mean(axis=1) + 1e-20)
    bdb = 20 * np.log10(blocks + 1e-9)

    def region_max_db(a, b):
        i0, i1 = int(a * SR / bs), int(b * SR / bs)
        return float(bdb[i0:i1].max())

    silence_s6 = (s6_end + 0.12, s6_end + 0.38)
    print(f"S6 silence {silence_s6[0]:.2f}-{silence_s6[1]:.2f}s max RMS {region_max_db(*silence_s6):.1f} dBFS")
    print(f"final mix: peak {peak_db:.2f} dBFS | integrated {last['input_i']} LUFS | TP {last['input_tp']} dBTP | LRA {last['input_lra']} LU")

    shutil.copy2(final_path, PUBLIC_AUDIO / "final_mix.wav")

    report = {
        "duration_s": DUR, "sample_rate": SR, "channels": 2,
        "final": {"integrated_lufs": float(last["input_i"]), "true_peak_dbtp": float(last["input_tp"]),
                  "lra_lu": float(last["input_lra"]), "sample_peak_dbfs": round(peak_db, 2),
                  "target_integrated_lufs": target_i, "target_true_peak_dbtp": target_tp},
        "narration": {"engine": T.get("voice", {}).get("model", "Kyutai Pocket TTS 4.0.1"),
                      "voice": T.get("voice", {}).get("voice", "marius"),
                      "voice_source": T.get("voice", {}).get("voice_source", ""),
                      "temperature": T.get("voice", {}).get("temperature"),
                      "active_speech_s": round(sum(c["duration"] for c in CH.values()), 2)},
        "silences": {
            "s6_after_detonated": {"start": round(s6_end + 0.08, 3), "end": round(s6_end + 0.43, 3),
                                    "max_rms_dbfs": round(region_max_db(*silence_s6), 1)},
        },
        "ducking": {"music": "-6.9 dB under VO (gain 0.45)", "aircraft": "-4.4 dB", "wind": "-4.1 dB",
                    "radio": "-3.7 dB", "mechanical": "-1.9 dB"},
        "stems": {
            "narration": "audio/narration/narration.wav",
            "music": "audio/music/original_score.wav",
            "aircraft": "audio/ambience/aircraft.wav",
            "wind_environment": "audio/ambience/wind_environment.wav",
            "radio_static": "audio/sound_effects/radio_static.wav",
            "mechanical": "audio/sound_effects/mechanical.wav",
            "transitions_impacts": "audio/sound_effects/transitions_impacts.wav",
        },
        "master_chain": f"volume + alimiter(0.80, attack 5 ms, release 80 ms) via ffmpeg; final gain {gain_db:+.2f} dB",
    }
    (AUDIO / "loudness_report.json").write_text(json.dumps(report, indent=2))
    txt = [
        "GOLDSBORO — 1961 | audio loudness report",
        "=========================================",
        f"Final mix: {report['final']['integrated_lufs']:.2f} LUFS integrated, "
        f"{report['final']['true_peak_dbtp']:.2f} dBTP true peak, LRA {report['final']['lra_lu']:.1f} LU",
        "Target: -16 LUFS integrated (online video), true peak <= -1.5 dBTP",
        f"Format: 48 kHz stereo, 24-bit WAV, {DUR:.1f} s",
        "",
        "Layer roles (pre-duck, see loudness_report.json):",
        f"  narration.wav          male voice (Pocket TTS, {report['narration']['voice']}), dominant layer",
        "  original_score.wav     original synthesised score (numpy); no samples",
        "  aircraft.wav           jet engine / flyby / sub rumble (Freesound CC0)",
        "  wind_environment.wav   wind, gusts, room tone (Freesound CC0 + synth)",
        "  radio_static.wav       AM static + tuning (Freesound CC0)",
        "  mechanical.wav         relay ticks, typewriter, paper, structural creaks",
        "  transitions_impacts.wav risers, swells, low-frequency impact hits",
        "",
        "Ducking: music gain 0.45 while narration is active (about -6.9 dB);",
        "aircraft/wind/radio reduced further; music always below narration.",
        f"No pause before SAFE: the sentence runs straight into 'SAFE position.' (SAFE spoken at {safe_word:.3f} s).",
        f"Brief silence after 'Neither weapon detonated.': {report['silences']['s6_after_detonated']['start']:.2f}-"
        f"{report['silences']['s6_after_detonated']['end']:.2f} s, max RMS "
        f"{report['silences']['s6_after_detonated']['max_rms_dbfs']:.1f} dBFS.",
        f"Master chain: {report['master_chain']}",
    ]
    (AUDIO / "loudness_report.txt").write_text("\n".join(txt) + "\n")


if __name__ == "__main__":
    main()
