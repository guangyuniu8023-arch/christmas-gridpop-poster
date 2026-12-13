#!/usr/bin/env python3
"""Single-command fixed renderer for Christmas GridPop Motion Poster.

Pure local offline video & holiday audio renderer with zero external network calls:
- Reads inline JSON via --config-json (or --config / --image shorthand)
- Normalizes source photo orientation & resolution
- Bundles real commercial-safe CC BY 4.0 Christmas BGM tracks (Jingle Bells / Christmas Rap) + offline UI SFX option
- Emits a 100% offline HyperFrames HTML/Canvas2D bundle (bundle/index.html + assets/)
- Directly renders 60fps H.264 + AAC MP4 (outputs/final.mp4) and 6-frame QA sheet (work/qa_keyframes.png)
"""
from __future__ import annotations

import argparse
import array
from datetime import datetime
import json
import math
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys
import wave

try:
    import numpy as np  # type: ignore
    HAS_NUMPY = True
except Exception:
    HAS_NUMPY = False

try:
    from PIL import Image, ImageOps  # type: ignore
    HAS_PIL = True
except Exception:
    HAS_PIL = False

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
SKILL_ROOT = SCRIPT_DIR.parent
ENGINE_JS = SKILL_ROOT / "assets" / "js" / "xmas-gridpop-engine.js"
FONTS_DIR = SKILL_ROOT / "assets" / "fonts"
AUDIO_DIR = SKILL_ROOT / "assets" / "audio"

ALLOWED_MODES = {"xmas", "gridpop", "polaroid"}
ALLOWED_THEMES = {"auto", "cream", "tartan", "bokeh", "midnight", "aurora", "velvet", "pine", "frost", "cocoa"}
ALLOWED_AUDIO = {"xmas", "jingle", "trendy", "hiphop", "sfx", "mute"}
ALLOWED_ASPECTS = {"auto", "9:16", "1:1", "16:9"}
ALLOWED_DENSITIES = {"fast", "balanced", "cinema"}
ALLOWED_RENDERERS = {"auto", "python", "hyperframes"}
ALLOWED_MOTIONS = {"3d", "flat"}
ALLOWED_TOP_KEYS = {
    "source", "image", "mode", "theme", "audio", "aspect", "density", "motion",
    "title", "subtitle", "fps", "duration", "hold_seconds", "speed",
    "seed", "show_names", "focal_point", "date_str", "renderer",
}

ACT_GATES = {
    "boot": 0.0,
    "pixel": 1.4,
    "vector": 4.6,
    "waveA": 8.0,
    "waveB": 10.4,
    "waveC": 13.0,
    "grade": 15.2,
}


class RenderError(ValueError):
    def __init__(self, code: str, message: str, remedy: str = "", details: dict | None = None):
        self.code = code
        self.message = message
        self.remedy = remedy
        self.details = details or {}
        super().__init__(f"{code}: {message}" + (f" {remedy}" if remedy else ""))


def artifact_relative_path(path: Path) -> str | None:
    try:
        return path.resolve().relative_to(Path.cwd().resolve()).as_posix()
    except ValueError:
        return None


def stage_source_photo(src_path: Path, assets_dir: Path) -> tuple[str, int, int]:
    assets_dir.mkdir(parents=True, exist_ok=True)
    if HAS_PIL:
        try:
            with Image.open(src_path) as im:
                im = ImageOps.exif_transpose(im)
                w, h = im.size
                max_side = max(w, h)
                if max_side > 2400:
                    scale = 2400.0 / max_side
                    lanczos = getattr(getattr(Image, "Resampling", Image), "LANCZOS")
                    im = im.resize((max(2, int(round(w * scale))), max(2, int(round(h * scale)))), lanczos)
                    w, h = im.size
                has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
                if has_alpha:
                    out_name = "photo.png"
                    im.convert("RGBA").save(assets_dir / out_name, format="PNG", optimize=True)
                else:
                    out_name = "photo.jpg"
                    im.convert("RGB").save(assets_dir / out_name, format="JPEG", quality=94, subsampling=0)
                return out_name, int(w), int(h)
        except Exception:
            pass
    ext = src_path.suffix.lower() if src_path.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".gif") else ".jpg"
    out_name = f"photo{ext}"
    shutil.copy2(src_path, assets_dir / out_name)
    return out_name, 1080, 1440


def resolve_canvas_size(aspect: str, img_w: int, img_h: int) -> tuple[int, int]:
    if aspect == "9:16":
        return 1080, 1920
    if aspect == "1:1":
        return 1080, 1080
    if aspect == "16:9":
        return 1920, 1080
    if img_h > img_w * 1.05:
        return 1080, 1920
    if img_w > img_h * 1.15:
        return 1920, 1080
    return 1080, 1080


# ---------------------------------------------------------------------------
# Procedural 128 BPM Christmas Sleigh-Bell + Celesta Electro Audio Synthesizer
# ---------------------------------------------------------------------------

def _mtof(midi: float) -> float:
    return 440.0 * (2.0 ** ((midi - 69.0) / 12.0))


def synthesize_xmas_audio_wav(wav_path: Path, mode: str, duration: float, seed: int = 20261225) -> None:
    """Synthesize a sparkling 44.1kHz 16-bit stereo Christmas Electro-Bell WAV track."""
    sr = 44100
    n_total = max(sr, int(round(duration * sr)))
    if HAS_NUMPY:
        _synth_xmas_numpy(wav_path, mode, duration, sr, n_total, seed)
    else:
        _synth_xmas_stdlib(wav_path, mode, duration, sr, n_total, seed)


def _synth_xmas_numpy(wav_path: Path, mode: str, duration: float, sr: int, n_total: int, seed: int) -> None:
    rng = np.random.default_rng(seed)
    L = np.zeros(n_total, dtype=np.float32)
    R = np.zeros(n_total, dtype=np.float32)

    def mix(t0: float, sig: np.ndarray, pan: float = 0.0, gain: float = 1.0) -> None:
        i0 = int(round(t0 * sr))
        if i0 >= n_total or len(sig) == 0:
            return
        s0 = 0
        if i0 < 0:
            s0 = -i0
            i0 = 0
        rem = min(len(sig) - s0, n_total - i0)
        if rem <= 0:
            return
        p = max(-1.0, min(1.0, pan))
        gl = gain * math.cos((p + 1.0) * math.pi * 0.25)
        gr = gain * math.sin((p + 1.0) * math.pi * 0.25)
        seg = sig[s0 : s0 + rem]
        L[i0 : i0 + rem] += seg * gl
        R[i0 : i0 + rem] += seg * gr

    def make_kick(vel: float) -> np.ndarray:
        n = int(0.18 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        freq = 44.0 + 78.0 * np.exp(-t * 36.0)
        phase = 2.0 * np.pi * np.cumsum(freq) / sr
        env = np.minimum(1.0, t / 0.003) * np.exp(-t * 15.0)
        click = np.exp(-t * 130.0) * 0.22
        return (np.sin(phase) * env + click * np.sin(2.0 * np.pi * 880.0 * t)) * vel

    def make_sleigh_bell(vel: float, dur: float = 0.14) -> np.ndarray:
        """Crisp shimmering metallic sleigh-bell jingle burst."""
        n = int(dur * sr)
        t = np.arange(n, dtype=np.float32) / sr
        # Metallic jingle partials + fine rattle modulation
        ratt = 0.68 + 0.32 * np.sin(2.0 * np.pi * 34.0 * t)
        bell = (
            np.sin(2.0 * np.pi * 6240.0 * t) * 0.34
            + np.sin(2.0 * np.pi * 8420.0 * t) * 0.28
            + np.sin(2.0 * np.pi * 10850.0 * t) * 0.20
            + np.sin(2.0 * np.pi * 13100.0 * t) * 0.12
        )
        noise = rng.uniform(-1.0, 1.0, size=n).astype(np.float32)
        hp = np.diff(noise, prepend=0.0) * 0.25
        env = np.minimum(1.0, t / 0.004) * np.exp(-t / max(0.02, dur * 0.36))
        return (bell * ratt + hp) * env * vel * 0.42

    def make_celesta(freq: float, vel: float, dur: float = 0.42) -> np.ndarray:
        """Sparkling music-box / celesta bell tone using glass-bar harmonic ratios."""
        n = int(dur * sr)
        t = np.arange(n, dtype=np.float32) / sr
        sig = (
            np.sin(2.0 * np.pi * freq * t) * np.exp(-t * 6.5) * 0.65
            + np.sin(2.0 * np.pi * (freq * 2.0) * t) * np.exp(-t * 11.0) * 0.24
            + np.sin(2.0 * np.pi * (freq * 3.98) * t) * np.exp(-t * 22.0) * 0.14
            + np.sin(2.0 * np.pi * (freq * 5.42) * t) * np.exp(-t * 36.0) * 0.07
        )
        atk = np.minimum(1.0, t / 0.0025)
        return sig * atk * vel

    def make_bass(freq: float, vel: float, dur: float = 0.22) -> np.ndarray:
        n = int(dur * sr)
        t = np.arange(n, dtype=np.float32) / sr
        env = np.minimum(1.0, t / 0.005) * np.exp(-t / max(0.05, dur * 0.65))
        sig = np.sin(2.0 * np.pi * freq * t) * 0.72 + np.sin(4.0 * np.pi * freq * t) * 0.22 + np.sin(6.0 * np.pi * freq * t) * 0.06
        return sig * env * vel * 0.78

    def add_warm_chord(t0: float, midis: list[float], vel: float, dur: float) -> None:
        n = int(dur * sr)
        t = np.arange(n, dtype=np.float32) / sr
        env = np.minimum(1.0, t / 0.015) * np.exp(-t / max(0.08, dur * 0.65))
        out_l = np.zeros(n, dtype=np.float32)
        out_r = np.zeros(n, dtype=np.float32)
        for idx, m in enumerate(midis):
            f = _mtof(m)
            w = np.sin(2.0 * np.pi * f * t) * 0.6 + np.sin(2.0 * np.pi * (f * 2.0) * t) * 0.18 * np.exp(-t * 4.5)
            det = np.sin(2.0 * np.pi * (f * 1.003) * t) * 0.35
            if idx % 2 == 0:
                out_l += w
                out_r += det
            else:
                out_l += det
                out_r += w
        scale = vel / max(1.0, math.sqrt(len(midis)))
        i0 = int(round(t0 * sr))
        rem = min(n, n_total - i0)
        if i0 >= 0 and rem > 0:
            L[i0 : i0 + rem] += out_l[:rem] * env[:rem] * scale
            R[i0 : i0 + rem] += out_r[:rem] * env[:rem] * scale

    def add_ui_click(t0: float, pan: float, pitch_hz: float = 1320.0, vel: float = 0.14) -> None:
        n = int(0.028 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        sig = np.sin(2.0 * np.pi * pitch_hz * t) * np.exp(-t * 145.0)
        mix(t0, sig * vel, pan=pan)

    def add_shutter_resolve(t0: float) -> None:
        # Tactile camera shutter click
        for dt_c, freq in ((0.0, 2200.0), (0.042, 1650.0)):
            n = int(0.024 * sr)
            t = np.arange(n, dtype=np.float32) / sr
            sig = (rng.uniform(-1.0, 1.0, size=n).astype(np.float32) * 0.45 + np.sin(2.0 * np.pi * freq * t) * 0.55) * np.exp(-t * 150.0)
            mix(t0 + dt_c, sig * 0.34, pan=0.0)
        # Lush Cmaj9 festive celesta + sleigh bell finale shimmer!
        mix(t0 + 0.03, make_sleigh_bell(0.55, dur=0.55), pan=0.0)
        add_warm_chord(t0 + 0.05, [60, 64, 67, 71, 74], 0.24, 1.85)
        for idx, m in enumerate([72, 76, 79, 83, 86, 88]):
            mix(t0 + 0.06 + idx * 0.045, make_celesta(_mtof(m), 0.17, dur=1.25), pan=(idx - 2.5) * 0.28)

    if mode in ("xmas", "electro"):
        bpm = 128.0
        step_dur = 60.0 / bpm / 4.0  # 16th note = 0.1171875s
        # Joyful modern holiday C-major progression: Cmaj7 -> G6 -> Am7 -> Fmaj7
        roots = [48, 43, 45, 41]
        chord_voicings = [
            [60, 64, 67, 71],  # Cmaj7
            [59, 62, 67, 72],  # G6/Gadd4
            [60, 64, 67, 69],  # Am7
            [60, 64, 65, 69],  # Fmaj7
        ]
        # Original sparkling holiday celesta motif (bright pentatonic bells)
        bell_melodies = [
            [79, 84, 83, 79, 76, 79, 84, 88],
            [86, 83, 79, 83, 86, 88, 86, 83],
            [84, 81, 79, 81, 84, 88, 86, 84],
            [81, 84, 88, 86, 84, 81, 79, 81],
        ]

        t_end_beat = min(duration - 1.9, 17.2)
        step_idx = 0
        while True:
            st = step_idx * step_dur
            if st >= t_end_beat:
                break
            step = step_idx % 16
            bar = (step_idx // 16) % 4
            root = roots[bar]
            voicing = chord_voicings[bar]
            mel = bell_melodies[bar]

            if st < ACT_GATES["pixel"]:
                tier = 0
            elif st < ACT_GATES["vector"]:
                tier = 1
            elif st < ACT_GATES["waveB"]:
                tier = 2
            elif st < ACT_GATES["grade"]:
                tier = 3
            else:
                tier = 1

            # Four-on-the-floor warm holiday kick
            if step % 4 == 0:
                mix(st, make_kick(0.32 if tier == 3 else (0.24 if tier >= 1 else 0.16)), pan=0.0)
            if tier >= 2 and step == 14:
                mix(st, make_kick(0.18), pan=0.0)

            # Metallic Sleigh-Bell shaker driving the Christmas bounce!
            if step % 2 == 0:
                vel_b = (0.38 if step % 4 == 2 else 0.20) * (1.2 if tier == 3 else (0.95 if tier >= 1 else 0.65))
                mix(st, make_sleigh_bell(vel_b, dur=0.14 if step % 4 == 2 else 0.085), pan=0.18 if (step % 4 == 2) else -0.14)

            # Sub-bass bounce
            if tier >= 1 and step in (0, 6, 8, 12, 14):
                oct_up = 12 if step in (6, 14) else 0
                mix(st, make_bass(_mtof(root + oct_up), 0.25 if tier == 3 else 0.19, 0.20), pan=0.0)

            # Warm holiday chord pads
            if tier >= 1 and step == 0:
                add_warm_chord(st, voicing, 0.15 if tier == 3 else 0.11, 0.95)
            elif tier >= 2 and step == 10:
                add_warm_chord(st, voicing, 0.10, 0.42)

            # Sparkling Celesta / Music-Box Bell arpeggio
            if step % 2 == 0 and (tier >= 1 or step in (0, 4, 8, 12)):
                note_m = mel[(step // 2) % len(mel)]
                b_vel = (0.20 if tier == 3 else 0.14) * (1.15 if step % 4 == 0 else 0.85)
                mix(st, make_celesta(_mtof(note_m), b_vel, dur=0.45), pan=math.sin(step_idx * 0.55) * 0.48)

            step_idx += 1

        # Ascending Starlight Harp / Celesta Glissando during Act 5 Clarity Scan (15.2s - 16.9s)!
        gliss_notes = [72, 74, 76, 79, 81, 84, 86, 88, 91, 93, 96]
        for idx, m in enumerate(gliss_notes):
            gt = ACT_GATES["grade"] + 0.08 + idx * 0.135
            if gt < duration - 1.2:
                mix(gt, make_celesta(_mtof(m), 0.20, dur=0.85), pan=-0.55 + (idx / float(len(gliss_notes) - 1)) * 1.1)
        mix(ACT_GATES["grade"] + 0.15, make_sleigh_bell(0.45, dur=0.48), pan=0.0)

    # Subtle tactile UI foley clicks across pixel matrix & macro popups
    for i in range(28):
        add_ui_click(ACT_GATES["pixel"] + i * 0.105, pan=-0.5 + (i % 7) * 0.16, pitch_hz=1180.0 + (i % 5) * 140.0, vel=0.10 if mode != "sfx" else 0.20)
    for t_pop, p_pan in ((ACT_GATES["waveB"] + 0.30, -0.4), (ACT_GATES["waveB"] + 1.10, 0.4)):
        mix(t_pop, make_celesta(_mtof(88), 0.24, dur=0.5), pan=p_pan)
        mix(t_pop, make_sleigh_bell(0.32, dur=0.22), pan=p_pan)

    # Final Act 6 Shutter + Festive Bell Chord Resolve
    add_shutter_resolve(min(duration - 1.9, 17.42))

    # Soft fade-out & master limiter
    fade_n = min(int(0.45 * sr), n_total // 4)
    if fade_n > 0:
        ramp = np.linspace(1.0, 0.0, fade_n, dtype=np.float32)
        L[-fade_n:] *= ramp
        R[-fade_n:] *= ramp

    peak = max(float(np.max(np.abs(L))), float(np.max(np.abs(R))), 1e-5)
    if peak > 0.90:
        sc = 0.90 / peak
        L *= sc
        R *= sc
    L = np.tanh(L * 1.04)
    R = np.tanh(R * 1.04)

    inter = np.empty(n_total * 2, dtype=np.int16)
    inter[0::2] = np.clip(L * 32767.0, -32767, 32767).astype(np.int16)
    inter[1::2] = np.clip(R * 32767.0, -32767, 32767).astype(np.int16)

    wav_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(inter.tobytes())


def _synth_xmas_stdlib(wav_path: Path, mode: str, duration: float, sr: int, n_total: int, seed: int) -> None:
    """Zero-dependency stdlib fallback Christmas chime synthesizer."""
    buf = [0.0] * n_total
    prng = random.Random(seed)

    def add_bell(t0: float, freq: float, vel: float, dur: float) -> None:
        i0 = int(round(t0 * sr))
        n = min(int(dur * sr), n_total - i0)
        if i0 < 0 or n <= 0:
            return
        w1 = 2.0 * math.pi * freq / sr
        for k in range(n):
            t = k / float(sr)
            env = min(1.0, t / 0.003) * math.exp(-t * 7.0)
            buf[i0 + k] += (math.sin(w1 * k) * 0.72 + math.sin(w1 * 2.0 * k) * 0.25) * env * vel

    if mode in ("xmas", "electro"):
        step_dur = 60.0 / 128.0 / 2.0
        notes = [79, 84, 83, 79, 76, 79, 84, 88, 86, 83, 79, 83, 84, 81, 79, 81]
        idx = 0
        while idx * step_dur < min(duration - 1.8, 17.1):
            add_bell(idx * step_dur, _mtof(notes[idx % len(notes)]), 0.16, 0.35)
            idx += 1
    for m in (72, 76, 79, 83, 86):
        add_bell(min(duration - 1.9, 17.42), _mtof(m), 0.12, 1.3)

    peak = max((abs(v) for v in buf), default=1.0)
    sc = (0.88 / peak) if peak > 0.88 else 1.0
    pcm = array.array("h")
    for v in buf:
        iv = int(max(-32767, min(32767, round(v * sc * 32767.0))))
        pcm.append(iv)
        pcm.append(iv)
    wav_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def synthesize_ai_work_sfx_wav(wav_path: Path, duration: float, speed: float = 1.28, seed: int = 20261225) -> None:
    """Synthesize a crisp, tactile, stereo-panned AI-work foley SFX track synced to all 6 acts.

    Designed to layer harmoniously on top of real studio Christmas BGM (or stand alone in 'sfx' mode):
    - 3D card flip-slam whoosh & woody card landing thud
    - Mechanical drafting ticks & crystalline NOEL LOCK focus double-chirp
    - Rapid stereo pixel-block tactile pops & 5 ascending eyedropper glass chimes
    - Pen-tool precision stylus anchor clicks & subtle fairy-light twinkles
    - Accelerating 40-cursor AI-swarm mouse/key flurry + 2 glossy macro-card whoosh-pops + camera glide whooshes
    - Left-to-right panning starlight scan shimmer + tactile typewriter keystrokes
    - Bar-6 climax DSLR mechanical shutter ('Ka-Chik!') + festive confetti popper & foil sparkle tail
    """
    sr = 44100
    n_total = max(sr, int(round(duration * sr)))
    if not HAS_NUMPY:
        _synth_xmas_stdlib(wav_path, "sfx", duration, sr, n_total, seed)
        return

    rng = np.random.default_rng(seed + 404)
    L = np.zeros(n_total, dtype=np.float32)
    R = np.zeros(n_total, dtype=np.float32)
    spd = max(0.5, float(speed))
    climax_t = min(duration - 1.5, 17.1 / spd)
    if abs(climax_t - 13.37) < 0.35:
        climax_t = 13.37

    def mix(t0: float, sig: np.ndarray, pan: float = 0.0, gain: float = 1.0) -> None:
        i0 = int(round(t0 * sr))
        if i0 >= n_total or len(sig) == 0:
            return
        s0 = 0
        if i0 < 0:
            s0 = -i0
            i0 = 0
        rem = min(len(sig) - s0, n_total - i0)
        if rem <= 0:
            return
        p = max(-1.0, min(1.0, pan))
        gl = gain * math.cos((p + 1.0) * math.pi * 0.25)
        gr = gain * math.sin((p + 1.0) * math.pi * 0.25)
        seg = sig[s0 : s0 + rem]
        L[i0 : i0 + rem] += seg * gl
        R[i0 : i0 + rem] += seg * gr

    def mix_stereo_sweep(t0: float, sig: np.ndarray, pan0: float, pan1: float, gain: float = 1.0) -> None:
        i0 = int(round(t0 * sr))
        if i0 >= n_total or len(sig) == 0:
            return
        s0 = max(0, -i0)
        i0 = max(0, i0)
        rem = min(len(sig) - s0, n_total - i0)
        if rem <= 0:
            return
        p = np.linspace(pan0, pan1, len(sig), dtype=np.float32)[s0 : s0 + rem]
        ang = (np.clip(p, -1.0, 1.0) + 1.0) * (np.pi * 0.25)
        seg = sig[s0 : s0 + rem] * gain
        L[i0 : i0 + rem] += seg * np.cos(ang)
        R[i0 : i0 + rem] += seg * np.sin(ang)

    def make_whoosh(dur: float, f_start: float = 280.0, f_end: float = 1600.0, gain: float = 0.34) -> np.ndarray:
        n = max(64, int(dur * sr))
        t = np.arange(n, dtype=np.float32) / sr
        noise = rng.uniform(-1.0, 1.0, size=n).astype(np.float32)
        # Smooth bandpass-like air sweep via soft lowpass difference + swept tonal air whistle
        k_lp = max(3, int(sr / 1800))
        lp = np.convolve(noise, np.ones(k_lp, dtype=np.float32) / k_lp, mode="same")
        air = lp - np.convolve(lp, np.ones(k_lp * 4, dtype=np.float32) / (k_lp * 4), mode="same")
        freq = np.linspace(f_start, f_end, n, dtype=np.float32)
        phase = 2.0 * np.pi * np.cumsum(freq) / sr
        env = np.sin(np.pi * (t / dur)) ** 1.45
        return (air * 1.45 + np.sin(phase) * 0.14) * env * gain

    def make_tactile_click(freq: float = 1950.0, vel: float = 0.32, woody: bool = True) -> np.ndarray:
        """Crisp Apple/Figma tactile UI switch & wooden marimba micro-click."""
        n = int(0.036 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        # Ultra-short sharp transient snap (2ms)
        snap_noise = rng.uniform(-1.0, 1.0, size=n).astype(np.float32)
        hp = np.diff(snap_noise, prepend=0.0) * np.exp(-t * 480.0) * 0.42
        # Crisp pitched tactile body
        f_drop = freq * (1.0 + 0.38 * np.exp(-t * 280.0))
        ph = 2.0 * np.pi * np.cumsum(f_drop) / sr
        body = np.sin(ph) * np.exp(-t * (115.0 if woody else 160.0)) * 0.78
        if woody:
            body += np.sin(ph * 2.04) * np.exp(-t * 210.0) * 0.28
        atk = np.minimum(1.0, t / 0.0012)
        return (body + hp) * atk * vel

    def make_bubble_pop(f0: float = 420.0, f1: float = 1180.0, dur: float = 0.058, vel: float = 0.34) -> np.ndarray:
        """Playful tactile pitch-gliding UI pop for pixel blocks & zoom cards."""
        n = int(dur * sr)
        t = np.arange(n, dtype=np.float32) / sr
        freq = f0 + (f1 - f0) * (1.0 - np.exp(-t * 42.0))
        ph = 2.0 * np.pi * np.cumsum(freq) / sr
        env = np.minimum(1.0, t / 0.0025) * np.exp(-t / (dur * 0.36))
        return (np.sin(ph) * 0.80 + np.sin(ph * 2.0) * 0.22) * env * vel

    def make_glass_chime(freq: float, dur: float = 0.24, vel: float = 0.22) -> np.ndarray:
        n = int(dur * sr)
        t = np.arange(n, dtype=np.float32) / sr
        sig = (
            np.sin(2.0 * np.pi * freq * t) * np.exp(-t * 10.5) * 0.68
            + np.sin(2.0 * np.pi * (freq * 2.0) * t) * np.exp(-t * 17.0) * 0.24
            + np.sin(2.0 * np.pi * (freq * 3.01) * t) * np.exp(-t * 28.0) * 0.10
        )
        return sig * np.minimum(1.0, t / 0.002) * vel

    def make_keystroke(vel: float = 0.30) -> np.ndarray:
        """Crisp mechanical typewriter / tactile keyboard keystroke."""
        n = int(0.032 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        nz = rng.uniform(-1.0, 1.0, size=n).astype(np.float32)
        clack = np.diff(nz, prepend=0.0) * np.exp(-t * 360.0) * 0.58
        thock = np.sin(2.0 * np.pi * float(rng.uniform(280.0, 420.0)) * t) * np.exp(-t * 150.0) * 0.45
        ping = np.sin(2.0 * np.pi * float(rng.uniform(2600.0, 3800.0)) * t) * np.exp(-t * 240.0) * 0.28
        return (clack + thock + ping) * np.minimum(1.0, t / 0.001) * vel

    def make_card_land_thud(vel: float = 0.42) -> np.ndarray:
        n = int(0.14 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        freq = 64.0 + 95.0 * np.exp(-t * 34.0)
        ph = 2.0 * np.pi * np.cumsum(freq) / sr
        nz = rng.uniform(-1.0, 1.0, size=n).astype(np.float32) * np.exp(-t * 120.0) * 0.24
        return (np.sin(ph) * np.exp(-t * 22.0) + nz) * np.minimum(1.0, t / 0.002) * vel

    def make_dslr_shutter(vel: float = 0.54) -> np.ndarray:
        """Authentic 2-blade mechanical DSLR shutter ('Ka-Chik!')."""
        n = int(0.14 * sr)
        out = np.zeros(n, dtype=np.float32)
        for offset_s, f_hi, f_lo, amp in ((0.0, 3400.0, 520.0, 1.0), (0.046, 2650.0, 410.0, 0.82)):
            i0 = int(offset_s * sr)
            ln = min(int(0.042 * sr), n - i0)
            if ln <= 0:
                continue
            t = np.arange(ln, dtype=np.float32) / sr
            nz = rng.uniform(-1.0, 1.0, size=ln).astype(np.float32)
            mech = np.diff(nz, prepend=0.0) * np.exp(-t * 210.0) * 0.62
            spring = np.sin(2.0 * np.pi * f_hi * t) * np.exp(-t * 190.0) * 0.34
            body = np.sin(2.0 * np.pi * f_lo * t) * np.exp(-t * 120.0) * 0.36
            out[i0 : i0 + ln] += (mech + spring + body) * np.minimum(1.0, t / 0.001) * amp
        return out * vel

    def make_confetti_popper(vel: float = 0.46) -> np.ndarray:
        """Festive party-popper pop + gentle shimmering metallic foil flutter tail."""
        n = int(0.95 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        # Crisp cork/air pop
        f_pop = 120.0 + 380.0 * np.exp(-t * 65.0)
        pop = np.sin(2.0 * np.pi * np.cumsum(f_pop) / sr) * np.exp(-t * 42.0) * 0.68
        burst_nz = rng.uniform(-1.0, 1.0, size=n).astype(np.float32)
        air_burst = np.diff(burst_nz, prepend=0.0) * np.exp(-t * 28.0) * 0.48
        # Delicate sparkling foil rain tail
        shimmer = np.zeros(n, dtype=np.float32)
        for f_sh in (4200.0, 5600.0, 7100.0, 8900.0):
            mod = 0.5 + 0.5 * np.sin(2.0 * np.pi * float(rng.uniform(7.0, 15.0)) * t + float(rng.uniform(0, 6.28)))
            shimmer += np.sin(2.0 * np.pi * f_sh * t) * mod * np.exp(-t * 3.8) * 0.055
        return (pop + air_burst + shimmer) * np.minimum(1.0, t / 0.0015) * vel

    # --- ACT 1 (0.0s - 1.1s): 3D Card Flip-Slam Whoosh + Drafting Ticks + NOEL LOCK Double-Chirp ---
    mix_stereo_sweep(0.02, make_whoosh(0.42, 240.0, 1450.0, gain=0.40), -0.65, 0.35, gain=1.0)
    mix(0.24, make_card_land_thud(0.42), pan=0.0)
    for k, dt_t in enumerate((0.36, 0.48, 0.60, 0.72)):
        mix(dt_t / (spd / 1.28), make_tactile_click(1450.0 + k * 140.0, vel=0.28), pan=-0.35 + k * 0.22)
    # Iconic AI Focus-Lock double-chirp right as NOEL LOCK reticle snaps!
    t_lock = 0.78 / (spd / 1.28)
    mix(t_lock, make_glass_chime(1318.5, dur=0.11, vel=0.30), pan=0.15)
    mix(t_lock + 0.075, make_glass_chime(1760.0, dur=0.18, vel=0.34), pan=0.20)

    # --- ACT 2 (1.1s - 3.6s): 48-Cell Pixel Snow Pops + 5 Eyedropper Swatch Glass Chimes ---
    t_pix0 = ACT_GATES["pixel"] / spd
    t_vec0 = ACT_GATES["vector"] / spd
    scale_notes = [523.25, 587.33, 659.25, 783.99, 880.00, 1046.50, 1174.66, 1318.51]  # C major pentatonic
    n_pix_sfx = 34
    for i in range(n_pix_sfx):
        u = i / float(max(1, n_pix_sfx - 1))
        tt = t_pix0 + u * (t_vec0 - t_pix0 - 0.12) + float(rng.uniform(-0.015, 0.015))
        pan = float(rng.uniform(-0.68, 0.68))
        base_f = scale_notes[i % len(scale_notes)]
        if i % 3 == 0:
            mix(tt, make_bubble_pop(base_f * 0.72, base_f * 1.45, dur=0.052, vel=0.26), pan=pan)
        else:
            mix(tt, make_tactile_click(base_f * 1.85, vel=0.29, woody=True), pan=pan)
    # 5 ascending crystalline eyedropper sample chimes
    for s_i in range(5):
        tsw = t_pix0 + 0.45 + s_i * ((t_vec0 - t_pix0 - 0.75) / 4.5)
        mix(tsw, make_glass_chime(scale_notes[s_i + 2], dur=0.26, vel=0.25), pan=-0.45 + s_i * 0.22)

    # --- ACT 3 (3.6s - 6.25s): Pen-Tool Fairy-Light Vector Contour Clicks + Laser Scan Swish ---
    t_wavA = ACT_GATES["waveA"] / spd
    mix_stereo_sweep(t_vec0 + 0.04, make_whoosh(0.55, 600.0, 2400.0, gain=0.26), -0.7, 0.7)
    n_pen = 30
    for i in range(n_pen):
        tt = t_vec0 + (i / float(n_pen)) * (t_wavA - t_vec0 - 0.08) + float(rng.uniform(-0.012, 0.012))
        pan = float(rng.uniform(-0.62, 0.62))
        mix(tt, make_tactile_click(2350.0 + (i % 5) * 240.0, vel=0.26, woody=False), pan=pan)
        if i % 4 == 0:
            mix(tt + 0.01, make_glass_chime(scale_notes[(i // 4) % len(scale_notes)] * 2.0, dur=0.14, vel=0.15), pan=pan)

    # --- ACT 4A / 4B / 4C (6.25s - 11.9s): Accelerating 40-Cursor Swarm Flurry + Macro Card Pops + Camera Glides ---
    t_wavB = ACT_GATES["waveB"] / spd
    t_grade = ACT_GATES["grade"] / spd
    # Camera macro push-in & pull-back air glides
    mix_stereo_sweep(climax_t * 0.50, make_whoosh(0.68, 220.0, 1280.0, gain=0.30), -0.5, 0.5)
    mix_stereo_sweep(climax_t * 0.74, make_whoosh(0.62, 1280.0, 260.0, gain=0.28), 0.5, -0.5)

    # Accelerating tactile multi-cursor flurry (denser during 4B Jingle Surge!)
    t_cur = t_wavA + 0.06
    idx_c = 0
    while t_cur < t_grade - 0.08:
        in_surge = (t_cur >= t_wavB)
        step_t = float(rng.uniform(0.055, 0.095)) if in_surge else float(rng.uniform(0.095, 0.155))
        pan = float(rng.uniform(-0.78, 0.78))
        pitch = 1650.0 + (idx_c % 7) * 210.0 + (260.0 if in_surge else 0.0)
        if idx_c % 5 == 0:
            mix(t_cur, make_bubble_pop(540.0 + (idx_c % 4) * 110.0, 1240.0 + (idx_c % 4) * 160.0, dur=0.048, vel=0.24), pan=pan)
        else:
            mix(t_cur, make_tactile_click(pitch, vel=0.26 if in_surge else 0.21, woody=(idx_c % 2 == 0)), pan=pan)
        t_cur += step_t
        idx_c += 1

    # 2 Unmistakable Glossy Macro Zoom Card Pop-Ups!
    for z_idx, z_off, z_pan in ((0, 0.25, -0.55), (1, 1.05, 0.55)):
        tz = (ACT_GATES["waveB"] + z_off) / spd
        mix(tz - 0.10, make_whoosh(0.22, 420.0, 1950.0, gain=0.32), pan=z_pan)
        mix(tz + 0.02, make_bubble_pop(460.0 + z_idx * 120.0, 1380.0 + z_idx * 160.0, dur=0.075, vel=0.42), pan=z_pan)
        mix(tz + 0.03, make_glass_chime(1568.0 + z_idx * 192.0, dur=0.22, vel=0.24), pan=z_pan)

    # --- ACT 5 (11.88s - 13.37s): Panning Golden Starlight Clarity Scan + Typewriter Keystrokes ---
    scan_dur = max(0.85, climax_t - t_grade)
    # Lush sweeping starlight air + rising pentatonic wind-chime shimmer gliding left -> right!
    mix_stereo_sweep(t_grade, make_whoosh(scan_dur, 480.0, 3200.0, gain=0.30), -0.82, 0.82)
    chime_notes = [587.33, 659.25, 783.99, 880.00, 1046.50, 1174.66, 1318.51, 1567.98, 1760.00, 2093.00]
    for ci, freq_c in enumerate(chime_notes):
        u = ci / float(len(chime_notes) - 1)
        mix(t_grade + u * (scan_dur * 0.92), make_glass_chime(freq_c, dur=0.34, vel=0.22), pan=-0.75 + u * 1.50)
    # Crisp typewriter keystrokes for the festive title typing in
    t_type = t_grade + 0.24 / spd
    for k in range(16):
        if t_type < climax_t - 0.08:
            mix(t_type, make_keystroke(vel=0.28), pan=-0.38 + (k / 16.0) * 0.45)
        t_type += float(rng.uniform(0.048, 0.078))

    # --- ACT 6 CLIMAX (13.37s Bar-6 Beat Drop): DSLR Mechanical Shutter + Confetti Party Popper! ---
    mix(climax_t - 0.02, make_dslr_shutter(vel=0.58), pan=0.0)
    mix(climax_t + 0.02, make_confetti_popper(vel=0.46), pan=0.0)
    # Subtle joyful final resolution chime triad
    for idx_f, mf in enumerate((1046.50, 1318.51, 1567.98, 2093.00)):
        mix(climax_t + 0.05 + idx_f * 0.032, make_glass_chime(mf, dur=0.85, vel=0.18), pan=-0.42 + idx_f * 0.28)

    # Smooth tail fade & soft saturation limiter
    fade_n = min(int(0.8 * sr), n_total // 4)
    if fade_n > 0:
        ramp = np.linspace(1.0, 0.0, fade_n, dtype=np.float32)
        L[-fade_n:] *= ramp
        R[-fade_n:] *= ramp
    peak = max(float(np.max(np.abs(L))), float(np.max(np.abs(R))), 1e-5)
    if peak > 0.92:
        sc = 0.92 / peak
        L *= sc
        R *= sc
    L = np.tanh(L * 1.05)
    R = np.tanh(R * 1.05)

    inter = np.empty(n_total * 2, dtype=np.int16)
    inter[0::2] = np.clip(L * 32767.0, -32767, 32767).astype(np.int16)
    inter[1::2] = np.clip(R * 32767.0, -32767, 32767).astype(np.int16)

    wav_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(inter.tobytes())


# ---------------------------------------------------------------------------
# Offline HyperFrames Bundle Builder & Direct FFmpeg Renderer
# ---------------------------------------------------------------------------

def build_hyperframes_bundle(bundle_dir: Path, src_path: Path, cfg: dict) -> dict:
    if not ENGINE_JS.is_file():
        raise RenderError("ENGINE_MISSING", f"Canvas engine script not found: {ENGINE_JS}")

    bundle_dir.mkdir(parents=True, exist_ok=True)
    assets_dir = bundle_dir / "assets"
    js_dir = assets_dir / "js"
    js_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ENGINE_JS, js_dir / "xmas-gridpop-engine.js")

    photo_name, img_w, img_h = stage_source_photo(src_path, assets_dir)
    vid_w, vid_h = resolve_canvas_size(cfg["aspect"], img_w, img_h)

    audio_rel = None
    audio_file_path: Path | None = None
    sfx_wav_path: Path | None = None
    audio_mode = cfg["audio"]
    if audio_mode in ("xmas", "jingle", "trendy", "hiphop"):
        src_bgm = AUDIO_DIR / ("xmas_trendy.mp3" if audio_mode in ("trendy", "hiphop") else "xmas_jingle.mp3")
        sfx_tmp = bundle_dir.parent / "work" / "ai_work_sfx.wav"
        synthesize_ai_work_sfx_wav(sfx_tmp, cfg["duration"], cfg["speed"], cfg["seed"])
        sfx_wav_path = sfx_tmp
        if src_bgm.is_file():
            dst_mixed = assets_dir / "audio.wav"
            # Pre-mix real studio Christmas BGM + crisp tactile AI-work foley SFX via ffmpeg (lossless PCM WAV, universal codec!)
            ff_bin = locate_ffmpeg()
            fade_out_st = max(0.5, float(cfg["duration"]) - 1.5)
            mixed_ok = False
            if ff_bin:
                mix_cmd = [
                    ff_bin, "-y", "-loglevel", "error",
                    "-stream_loop", "-1", "-i", str(src_bgm),
                    "-i", str(sfx_tmp),
                    "-t", f"{float(cfg['duration']):.3f}",
                    "-filter_complex",
                    (
                        f"[0:a]aresample=48000,volume=0.66,afade=t=in:st=0:d=0.10,afade=t=out:st={fade_out_st:.2f}:d=1.5[bgm];"
                        f"[1:a]aresample=48000,volume=1.18[sfx];"
                        f"[bgm][sfx]amix=inputs=2:duration=longest:dropout_transition=0:normalize=0,alimiter=limit=0.95[out]"
                    ),
                    "-map", "[out]",
                    "-c:a", "pcm_s16le",
                    str(dst_mixed),
                ]
                res = subprocess.run(mix_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                mixed_ok = (res.returncode == 0 and dst_mixed.is_file() and dst_mixed.stat().st_size > 4096)
            if mixed_ok:
                audio_rel = "assets/audio.wav"
                audio_file_path = dst_mixed
            else:
                dst_bgm = assets_dir / "audio.mp3"
                shutil.copy2(src_bgm, dst_bgm)
                audio_rel = "assets/audio.mp3"
                audio_file_path = dst_bgm
        else:
            wav_path = assets_dir / "audio.wav"
            synthesize_xmas_audio_wav(wav_path, "xmas", cfg["duration"], cfg["seed"])
            audio_rel = "assets/audio.wav"
            audio_file_path = wav_path
    elif audio_mode == "sfx":
        wav_path = assets_dir / "audio.wav"
        synthesize_ai_work_sfx_wav(wav_path, cfg["duration"], cfg["speed"], cfg["seed"])
        audio_rel = "assets/audio.wav"
        audio_file_path = wav_path

    bundle_cfg = {
        "imageSrc": f"assets/{photo_name}",
        "fileName": src_path.name,
        "mode": cfg["mode"],
        "theme": cfg["theme"],
        "audio": cfg["audio"],
        "aspect": cfg["aspect"],
        "density": cfg["density"],
        "title": cfg["title"],
        "subtitle": cfg["subtitle"],
        "dateStr": cfg["date_str"],
        "seed": cfg["seed"],
        "showNames": cfg["show_names"],
        "exitOnFinish": True,
        "hideHud": True,
        "speed": cfg["speed"],
        "holdSec": cfg["hold_seconds"],
        "duration": cfg["duration"],
        "exportW": vid_w,
        "exportH": vid_h,
        "exportDpr": 2,
        "hyperframes": True,
    }
    if cfg.get("focal_point"):
        bundle_cfg["focalPoint"] = cfg["focal_point"]

    audio_tag = f'\n  <audio id="bgm" src="{audio_rel}" data-start="0" data-duration="{cfg["duration"]:.2f}"></audio>' if audio_rel else ""
    cfg_json = json.dumps(bundle_cfg, ensure_ascii=False).replace("</", "<\\/")
    html_out = (
        "<!doctype html>\n"
        '<html lang="zh-CN">\n'
        "<head>\n"
        '<meta charset="utf-8" />\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1.0" />\n'
        "<title>Christmas GridPop Motion Poster</title>\n"
        "<style>\n"
        "  * { box-sizing: border-box; margin: 0; padding: 0; }\n"
        "  html, body { width: 100%; height: 100%; overflow: hidden; background: #14080c; }\n"
        "  #root { position: fixed; inset: 0; display: flex; align-items: center; justify-content: center; background: #14080c; overflow: hidden; }\n"
        "  #stage { display: block; width: 100%; height: 100%; }\n"
        "</style>\n"
        "</head>\n"
        "<body>\n"
        f'<div id="root" data-composition-id="xmas-gridpop" data-width="{vid_w}" data-height="{vid_h}" data-start="0" data-duration="{cfg["duration"]:.2f}">\n'
        f'  <img id="source-photo" src="assets/{photo_name}" alt="" style="display:none" />\n'
        f'  <canvas id="stage"></canvas>{audio_tag}\n'
        "</div>\n"
        f"<script>window.__XMAS_GRIDPOP_CONFIG__ = {cfg_json};</script>\n"
        '<script src="assets/js/xmas-gridpop-engine.js"></script>\n'
        "</body>\n"
        "</html>\n"
    )
    if "://" in html_out:
        raise RenderError("EXTERNAL_URL_FORBIDDEN", "Generated offline bundle contained an external scheme.")

    index_path = bundle_dir / "index.html"
    index_path.write_text(html_out, encoding="utf-8")

    hf_meta = {
        "name": "xmas-gridpop",
        "version": "1.0.0",
        "entry": "index.html",
        "width": vid_w,
        "height": vid_h,
        "fps": cfg["fps"],
        "duration": cfg["duration"],
    }
    (bundle_dir / "hyperframes.json").write_text(json.dumps(hf_meta, indent=2), encoding="utf-8")

    return {
        "entry_html": index_path,
        "audio_wav": audio_file_path,
        "canvas": [vid_w, vid_h],
        "source_size": [img_w, img_h],
    }


def locate_ffmpeg() -> str | None:
    env_bin = os.environ.get("FFMPEG_BINARY") or os.environ.get("FFMPEG_PATH")
    if env_bin and Path(env_bin).is_file():
        return env_bin
    found = shutil.which("ffmpeg")
    if found:
        return found
    for cand in ("/usr/bin/ffmpeg", "/usr/local/bin/ffmpeg", "/opt/homebrew/bin/ffmpeg"):
        if Path(cand).is_file():
            return cand
    try:
        import imageio_ffmpeg  # type: ignore
        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if exe and Path(exe).is_file():
            return exe
    except Exception:
        pass
    return None


def _render_mp4_with_python_engine(
    src_staged: Path,
    file_name: str,
    vid_w: int,
    vid_h: int,
    cfg: dict,
    audio_wav: Path | None,
    final_mp4_path: Path,
    qa_keyframes_path: Path,
    ffmpeg_bin: str | None,
) -> dict:
    import xmas_engine as xe

    with Image.open(src_staged) as im:
        src_rgb = ImageOps.exif_transpose(im).convert("RGB")

    engine = xe.XmasGridPopRenderer(src_rgb, vid_w, vid_h, cfg, FONTS_DIR, file_name=file_name)
    fps = int(cfg["fps"])
    dur = float(cfg["duration"])
    total_frames = max(1, int(round(dur * fps)))

    qa_times = [
        round(dur * 0.05, 1),
        round(dur * 0.22, 1),
        round(dur * 0.38, 1),
        round(dur * 0.56, 1),
        round(dur * 0.86, 1),
        round(dur - 0.55, 1),
    ]
    qa_indices = {min(total_frames - 1, max(0, int(round(qt * fps)))): qt for qt in qa_times}
    captured: list[tuple[float, str, "np.ndarray"]] = []

    if ffmpeg_bin is None or cfg.get("renderer") == "hyperframes":
        sim_steps = 0
        dt_sim = 1.0 / 60.0
        for qt in qa_times:
            target_step = int(round(qt * 60.0))
            while sim_steps < target_step:
                engine.step(dt_sim)
                sim_steps += 1
            captured.append((qt, engine.phase_code, engine.render_frame()))
        xe.save_keyframes_qa_sheet(qa_keyframes_path, captured)
        return {"encoded": False, "theme": engine.theme["name"], "tasks_total": len(engine.tasks)}

    final_mp4_path.parent.mkdir(parents=True, exist_ok=True)
    ff_cmd = [
        ffmpeg_bin, "-y",
        "-loglevel", "error",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{vid_w}x{vid_h}",
        "-pix_fmt", "rgb24",
        "-r", str(fps),
        "-i", "-",
    ]
    if audio_wav is not None and audio_wav.is_file():
        # Audio is already duration-matched & smoothly faded during BGM+SFX pre-mix (avoid double fade!)
        ff_cmd += [
            "-i", str(audio_wav),
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",
        ]
    else:
        ff_cmd += ["-an"]
    ff_cmd += [
        "-vcodec", "libx264",
        "-preset", "veryfast",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        str(final_mp4_path),
    ]

    ff_log_path = qa_keyframes_path.parent / "ffmpeg.log"
    ff_log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(ff_log_path, "wb") as ff_err:
        proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=ff_err)
        assert proc.stdin is not None
        dt_sim = 1.0 / 60.0
        sim_steps = 0
        try:
            for f_idx in range(total_frames):
                target_step = int(round((f_idx / float(fps)) * 60.0))
                while sim_steps < target_step:
                    engine.step(dt_sim)
                    sim_steps += 1
                rgb_frame = engine.render_frame()
                if f_idx in qa_indices:
                    captured.append((qa_indices[f_idx], engine.phase_code, rgb_frame.copy()))
                proc.stdin.write(rgb_frame.tobytes())
            proc.stdin.close()
            ret = proc.wait()
        except Exception as exc:
            proc.kill()
            raise RenderError("VIDEO_ENCODE_FAILED", f"FFmpeg video encoding failed: {exc}") from exc

    if ret != 0 or not final_mp4_path.is_file() or final_mp4_path.stat().st_size < 1024:
        err_msg = ff_log_path.read_text(encoding="utf-8", errors="replace")[-400:] if ff_log_path.is_file() else ""
        raise RenderError("VIDEO_ENCODE_FAILED", f"FFmpeg exited with code {ret}: {err_msg}")

    xe.save_keyframes_qa_sheet(qa_keyframes_path, captured)
    return {
        "encoded": True,
        "theme": engine.theme["name"],
        "tasks_total": len(engine.tasks),
        "tasks_done": engine.done_count,
        "complete": engine.complete,
        "final_cursors": len(engine.cursors),
    }


def validate_and_normalize_config(raw: dict, base_dir: Path) -> tuple[dict, Path]:
    if not isinstance(raw, dict):
        raise RenderError("INVALID_CONFIG", "Config must be a JSON object.")
    unknown = set(raw.keys()) - ALLOWED_TOP_KEYS
    if unknown:
        raise RenderError("INVALID_CONFIG", f"Unknown config keys: {sorted(unknown)}")

    src_raw = str(raw.get("source") or raw.get("image") or "").strip()
    if not src_raw:
        raise RenderError("FILE_NOT_FOUND", "Missing required 'source' image path.", "Pass the local path to the input image.")
    src_path = Path(src_raw).expanduser()
    src_path = (base_dir / src_path).resolve() if not src_path.is_absolute() else src_path.resolve()
    if not src_path.is_file():
        raise RenderError("FILE_NOT_FOUND", f"Source image not found: {src_raw}", "Check the input image file path.")

    mode = str(raw.get("mode", "xmas")).strip().lower()
    if mode not in ALLOWED_MODES:
        raise RenderError("INVALID_CONFIG", f"Invalid mode {mode!r}; expected one of {sorted(ALLOWED_MODES)}.")
    if mode == "gridpop":
        mode = "xmas"

    theme = str(raw.get("theme", "auto")).strip().lower()
    if theme not in ALLOWED_THEMES:
        raise RenderError("INVALID_CONFIG", f"Invalid theme {theme!r}; expected one of {sorted(ALLOWED_THEMES)}.")

    audio = str(raw.get("audio", "xmas")).strip().lower()
    if audio not in ALLOWED_AUDIO:
        raise RenderError("INVALID_CONFIG", f"Invalid audio {audio!r}; expected one of {sorted(ALLOWED_AUDIO)}.")

    aspect = str(raw.get("aspect", "auto")).strip().lower()
    if aspect not in ALLOWED_ASPECTS:
        raise RenderError("INVALID_CONFIG", f"Invalid aspect {aspect!r}; expected one of {sorted(ALLOWED_ASPECTS)}.")

    density = str(raw.get("density", "balanced")).strip().lower()
    if density not in ALLOWED_DENSITIES:
        raise RenderError("INVALID_CONFIG", f"Invalid density {density!r}; expected one of {sorted(ALLOWED_DENSITIES)}.")

    renderer = str(raw.get("renderer", "auto")).strip().lower()
    if renderer not in ALLOWED_RENDERERS:
        raise RenderError("INVALID_CONFIG", f"Invalid renderer {renderer!r}; expected one of {sorted(ALLOWED_RENDERERS)}.")

    motion = str(raw.get("motion", "3d")).strip().lower()
    if motion not in ALLOWED_MOTIONS:
        raise RenderError("INVALID_CONFIG", f"Invalid motion {motion!r}; expected one of {sorted(ALLOWED_MOTIONS)}.")

    fps = int(raw.get("fps", 60))
    if not (24 <= fps <= 60):
        raise RenderError("INVALID_CONFIG", f"fps must be 24..60, got {fps}.")

    duration = float(raw.get("duration", 16.0))
    if not (13.0 <= duration <= 24.0):
        raise RenderError("INVALID_CONFIG", f"duration must be 13.0..24.0, got {duration}.")

    if raw.get("speed") is not None:
        speed = float(raw["speed"])
    else:
        speed = 1.28 if abs(duration - 16.0) < 0.05 else round(17.1 / max(10.0, duration - 2.63), 3)

    focal_point = None
    if raw.get("focal_point") is not None:
        fp = raw["focal_point"]
        if isinstance(fp, dict) and "nx" in fp and "ny" in fp:
            focal_point = {"nx": max(0.1, min(0.9, float(fp["nx"]))), "ny": max(0.1, min(0.9, float(fp["ny"])))}

    cfg = {
        "mode": mode,
        "theme": theme,
        "audio": audio,
        "aspect": aspect,
        "density": density,
        "motion": motion,
        "title": str(raw.get("title", "") or "").strip()[:40],
        "subtitle": str(raw.get("subtitle", "") or "").strip()[:60],
        "fps": fps,
        "duration": duration,
        "hold_seconds": float(raw.get("hold_seconds", 2.0)),
        "speed": speed,
        "seed": int(raw.get("seed", 20261225)),
        "show_names": bool(raw.get("show_names", True)),
        "date_str": str(raw.get("date_str", "") or "").strip() or datetime.now().strftime("%Y.12.25"),
        "focal_point": focal_point,
        "renderer": renderer,
    }
    return cfg, src_path


def run_pipeline(cfg: dict, src_path: Path, out_dir: Path) -> tuple[dict, int]:
    out_dir.mkdir(parents=True, exist_ok=True)
    bundle_dir = out_dir / "bundle"
    work_dir = out_dir / "work"
    outputs_dir = out_dir / "outputs"
    work_dir.mkdir(parents=True, exist_ok=True)
    outputs_dir.mkdir(parents=True, exist_ok=True)

    bundle_meta = build_hyperframes_bundle(bundle_dir, src_path, cfg)
    vid_w, vid_h = bundle_meta["canvas"]
    qa_keyframes_path = work_dir / "qa_keyframes.png"
    final_mp4_path = outputs_dir / "final.mp4"

    staged_photo = bundle_dir / "assets" / ("photo.png" if (bundle_dir / "assets" / "photo.png").is_file() else "photo.jpg")
    if not staged_photo.is_file():
        staged_photo = src_path

    ffmpeg_bin = locate_ffmpeg()
    use_python_direct = (cfg.get("renderer", "auto") != "hyperframes") and HAS_PIL and HAS_NUMPY and (ffmpeg_bin is not None)

    py_meta: dict = {"encoded": False}
    if HAS_PIL and HAS_NUMPY:
        py_meta = _render_mp4_with_python_engine(
            staged_photo, src_path.name, vid_w, vid_h, cfg,
            bundle_meta["audio_wav"], final_mp4_path, qa_keyframes_path,
            ffmpeg_bin if use_python_direct else None,
        )

    if py_meta.get("encoded"):
        report = {
            "status": "success",
            "artifact": {
                "path": str(final_mp4_path),
                "relative_path": artifact_relative_path(final_mp4_path),
                "format": "mp4",
                "canvas": [vid_w, vid_h],
                "fps": cfg["fps"],
                "duration": cfg["duration"],
                "bytes": final_mp4_path.stat().st_size,
            },
            "qa": {
                "keyframes_sheet": str(qa_keyframes_path),
                "keyframes_relative_path": artifact_relative_path(qa_keyframes_path),
            },
            "bundle": {
                "path": str(bundle_dir),
                "relative_path": artifact_relative_path(bundle_dir),
                "entry_html": str(bundle_meta["entry_html"]),
            },
            "composition": {
                "mode": cfg["mode"],
                "theme": py_meta.get("theme", cfg["theme"]),
                "audio": cfg["audio"],
                "aspect": cfg["aspect"],
                "title": cfg["title"] or "MERRY & BRIGHT // DEC 25",
                "source_size": bundle_meta["source_size"],
            },
            "checks": {
                "external_network_urls": 0,
                "offline_only": True,
                "deterministic_seed": cfg["seed"],
                "audio_wav_ready": bundle_meta["audio_wav"] is not None,
                "tasks_done": py_meta.get("tasks_done"),
                "tasks_total": py_meta.get("tasks_total"),
                "complete": py_meta.get("complete"),
                "final_cursors": py_meta.get("final_cursors"),
            },
            "visual_review": "not_performed",
        }
        (out_dir / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        return report, 0

    report = {
        "status": "needs_hyperframes_render",
        "bundle": {
            "path": str(bundle_dir),
            "relative_path": artifact_relative_path(bundle_dir),
            "entry_html": str(bundle_meta["entry_html"]),
            "audio_wav": str(bundle_meta["audio_wav"]) if bundle_meta["audio_wav"] else None,
        },
        "render_params": {
            "Video": {"Quality": "standard"},
            "Output": {"Format": "mp4", "Fps": cfg["fps"]},
        },
        "qa": {
            "keyframes_sheet": str(qa_keyframes_path) if qa_keyframes_path.is_file() else None,
            "keyframes_relative_path": artifact_relative_path(qa_keyframes_path) if qa_keyframes_path.is_file() else None,
        },
        "video": {"format": "mp4", "width": vid_w, "height": vid_h, "fps": cfg["fps"], "duration": cfg["duration"]},
        "composition": {
            "mode": cfg["mode"],
            "theme": py_meta.get("theme", cfg["theme"]),
            "audio": cfg["audio"],
            "aspect": cfg["aspect"],
            "title": cfg["title"] or "MERRY & BRIGHT // DEC 25",
            "source_size": bundle_meta["source_size"],
        },
        "checks": {
            "external_network_urls": 0,
            "offline_only": True,
            "deterministic_seed": cfg["seed"],
            "audio_wav_ready": bundle_meta["audio_wav"] is not None,
        },
        "visual_review": "not_performed",
    }
    (out_dir / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report, 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Christmas GridPop Motion Poster in one fixed command.")
    parser.add_argument("--out", required=True, help="Output directory")
    parser.add_argument("--config-json", help="Inline JSON configuration object")
    parser.add_argument("--config", help="Path to JSON configuration file")
    parser.add_argument("--image", help="Input image path (shorthand alternative to --config-json)")
    parser.add_argument("--mode", default="xmas", help="xmas | polaroid")
    parser.add_argument("--theme", default="auto", help="auto | cream | tartan | bokeh | midnight | aurora")
    parser.add_argument("--audio", default="xmas", help="xmas | jingle | trendy | sfx | mute")
    parser.add_argument("--aspect", default="auto", help="auto | 9:16 | 1:1 | 16:9")
    parser.add_argument("--density", default="balanced", help="fast | balanced | cinema")
    parser.add_argument("--title", default="", help="Optional holiday lookbook title")
    parser.add_argument("--subtitle", default="", help="Optional holiday subtitle")
    parser.add_argument("--fps", type=int, default=60, help="Output fps (24-60)")
    parser.add_argument("--duration", type=float, default=16.0, help="Output duration in seconds (default 16.0s = 6 bars @ 90 BPM)")
    parser.add_argument("--motion", default="3d", help="3d | flat")
    parser.add_argument("--renderer", default="auto", help="auto | python | hyperframes")
    args = parser.parse_args()

    out_dir = Path(args.out).expanduser()
    out_dir = out_dir.resolve() if out_dir.is_absolute() else (Path.cwd() / out_dir).resolve()

    try:
        if args.config_json is not None:
            try:
                raw_data = json.loads(args.config_json)
            except ValueError as exc:
                raise RenderError("INVALID_CONFIG", f"Malformed --config-json: {exc}", "Pass a valid JSON object.") from exc
            base_dir = Path.cwd()
        elif args.config is not None:
            cfg_path = Path(args.config).expanduser().resolve()
            raw_text, base_dir = cfg_path.read_text(encoding="utf-8"), cfg_path.parent
            try:
                raw_data = json.loads(raw_text)
            except ValueError as exc:
                raise RenderError("INVALID_CONFIG", f"Malformed JSON config: {exc}") from exc
        elif args.image is not None:
            raw_data = {
                "source": args.image,
                "mode": args.mode,
                "theme": args.theme,
                "audio": args.audio,
                "aspect": args.aspect,
                "density": args.density,
                "title": args.title,
                "subtitle": args.subtitle,
                "fps": args.fps,
                "duration": args.duration,
                "motion": args.motion,
                "renderer": args.renderer,
            }
            base_dir = Path.cwd()
        else:
            raise RenderError("INVALID_CONFIG", "Provide --image, --config-json, or --config.")

        cfg, src_path = validate_and_normalize_config(raw_data, base_dir)
        result, code = run_pipeline(cfg, src_path, out_dir)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        raise SystemExit(code)
    except RenderError as err:
        fail_payload = {
            "status": "failed",
            "error": {"code": err.code, "message": err.message, "remedy": err.remedy, "details": err.details},
        }
        print(json.dumps(fail_payload, ensure_ascii=False, indent=2))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
