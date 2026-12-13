#!/usr/bin/env python3
"""Deterministic 6-Act Christmas Python Canvas Engine for Christmas GridPop Motion Poster.

Offline anti-aliased Python renderer (NumPy + Pillow + optional OpenCV LINE_AA):
- 2 Flagship Light Editorial Holiday Backdrops (auto-selected):
    * cream  — NORDIC CREAM (Scandinavian warm cream art-paper + sage dot-matrix + gold/pine double frame)
    * tartan — WINTER TARTAN POP (Scottish pine/berry/gold woven holiday giftwrap plaid + textile twill)
  Plus 3 optional dark-winter atmospheric themes (bokeh / midnight / aurora)
- Lush top evergreen pine-needle garland with glowing vintage bulbs & swaying crimson-gold bauble
- Die-cut holiday stickers (tree, gift box + candy cane, crown velvet bow, holly sprig, snow frosting cap)
- 40+ festive designer cursors wearing mini Santa hats with smooth trails and star sparkles
- 48-cell pixel snow matrix + real 5-color palette bar + fairy-light pen-tool vector contours
- Dual red-and-gold double-bordered macro zoom callout cards (NOEL 2.4x CORE + GIFT 2.2x SPEC)
- Golden-white starlight clarity scan resolving cleanly into 100% lossless unobstructed original photo
"""
from __future__ import annotations

from datetime import datetime
import math
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import xmas_stickers as xst

try:
    import cv2  # type: ignore
    HAS_CV2 = True
except Exception:
    HAS_CV2 = False


# ---------------------------------------------------------------------------
# Holiday Design Tokens & 4 Editorial Christmas Colorways
# ---------------------------------------------------------------------------

HOLLY_RED = (224, 38, 52)
HOLLY_DARK = (166, 20, 34)
GOLD = (245, 198, 86)
GOLD_BRIGHT = (255, 229, 146)
PINE_GREEN = (16, 138, 96)
ICE_CYAN = (84, 214, 255)
INK = (20, 22, 29)
WHITE = (255, 255, 255)
RULER = 20.0

XMAS_THEMES: dict[str, dict[str, Any]] = {
    "cream": {
        "name": "NORDIC CREAM",
        "bgStyle": "cream",
        "bgA": (253, 247, 236),
        "bgB": (239, 226, 203),
        "gridLine": (32, 112, 82, 0.20),
        "accent": HOLLY_RED,
        "pillBg": HOLLY_RED,
        "pillFg": WHITE,
        "textDark": True,
        "rulerBg": (242, 232, 212, 0.94),
        "rulerTick": (32, 108, 78),
        "rulerText": (34, 72, 56, 215),
        "artboardDraftBg": (255, 250, 240),
        "artboardDraftAlpha": 0.56,
        "snowPrimary": (110, 168, 198),
        "snowSecondary": (206, 158, 56),
        "bokehScale": 0.22,
        "bokehColors": [(255, 248, 224), (255, 214, 120), (228, 66, 78), (42, 166, 120)],
        "garlandWire": (32, 68, 52),
    },
    "tartan": {
        "name": "WINTER TARTAN POP",
        "bgStyle": "tartan",
        "bgA": (249, 242, 227),
        "bgB": (236, 224, 200),
        "gridLine": (255, 255, 255, 0.35),
        "accent": PINE_GREEN,
        "pillBg": (18, 116, 82),
        "pillFg": WHITE,
        "textDark": True,
        "rulerBg": (240, 232, 214, 0.94),
        "rulerTick": (24, 98, 72),
        "rulerText": (28, 74, 54, 215),
        "artboardDraftBg": (255, 250, 240),
        "artboardDraftAlpha": 0.60,
        "snowPrimary": (108, 164, 196),
        "snowSecondary": (206, 158, 56),
        "bokehScale": 0.22,
        "bokehColors": [(255, 250, 234), (255, 214, 120), (224, 62, 76), (34, 146, 104)],
        "garlandWire": (28, 64, 48),
    },
    "bokeh": {
        "name": "WARM BOKEH WINDOW",
        "bgStyle": "bokeh",
        "bgA": (22, 44, 40),
        "bgB": (9, 17, 22),
        "gridLine": (255, 224, 150, 0.18),
        "accent": GOLD,
        "pillBg": HOLLY_RED,
        "pillFg": WHITE,
        "textDark": False,
        "rulerBg": (12, 24, 24, 0.92),
        "rulerTick": GOLD_BRIGHT,
        "rulerText": (255, 240, 200, 185),
        "artboardDraftBg": (24, 18, 22),
        "artboardDraftAlpha": 0.45,
        "snowPrimary": (255, 250, 236),
        "snowSecondary": GOLD_BRIGHT,
        "bokehScale": 0.72,
        "bokehColors": [(255, 218, 128), (255, 244, 214), (238, 86, 102), (96, 222, 174)],
        "garlandWire": (14, 38, 30),
    },
    "midnight": {
        "name": "MIDNIGHT SNOW",
        "bgStyle": "midnight",
        "bgA": (16, 32, 68),
        "bgB": (7, 13, 30),
        "gridLine": (255, 224, 152, 0.26),
        "accent": GOLD,
        "pillBg": HOLLY_RED,
        "pillFg": WHITE,
        "textDark": False,
        "rulerBg": (10, 18, 38, 0.92),
        "rulerTick": GOLD_BRIGHT,
        "rulerText": (255, 240, 200, 185),
        "artboardDraftBg": (20, 24, 38),
        "artboardDraftAlpha": 0.45,
        "snowPrimary": WHITE,
        "snowSecondary": (220, 240, 255),
        "bokehScale": 0.85,
        "bokehColors": [(255, 224, 140), (255, 248, 226), (132, 206, 255), (255, 118, 132)],
        "garlandWire": (12, 24, 48),
    },
    "aurora": {
        "name": "FROST AURORA",
        "bgStyle": "aurora",
        "bgA": (12, 28, 56),
        "bgB": (26, 20, 60),
        "gridLine": (206, 246, 255, 0.16),
        "accent": ICE_CYAN,
        "pillBg": HOLLY_RED,
        "pillFg": WHITE,
        "textDark": False,
        "rulerBg": (12, 22, 42, 0.92),
        "rulerTick": (190, 242, 255),
        "rulerText": (226, 248, 255, 195),
        "artboardDraftBg": (16, 24, 42),
        "artboardDraftAlpha": 0.45,
        "snowPrimary": (244, 252, 255),
        "snowSecondary": (176, 236, 255),
        "bokehScale": 0.78,
        "bokehColors": [(140, 245, 228), (168, 232, 255), (206, 178, 255), (255, 236, 174)],
        "garlandWire": (18, 36, 56),
    },
}

THEME_ALIASES: dict[str, str] = {
    "cocoa": "tartan",
    "velvet": "tartan",
    "plaid": "tartan",
    "pine": "cream",
    "nordic": "cream",
    "frost": "aurora",
    "night": "midnight",
    "window": "bokeh",
}

XMAS_AGENT_NAMES = [
    "Noel", "Frost", "Pine", "Holly", "Star", "Glint",
    "Snow", "Tinsel", "Claus", "Mirth", "Bells", "Cocoa",
    "Mint", "Glow", "Carol", "Wish", "Crisp", "Sleigh",
    "Spark", "Ribbon", "Gift", "Velvet", "Cedar", "Ivory",
    "Jingle", "Wreath", "Twinkle", "Spruce", "Flake", "Gold", "Eve", "Cheer",
]

XMAS_AGENT_COLORS = [
    (224, 38, 52), (16, 168, 118), (235, 174, 36), (14, 184, 224),
    (236, 72, 118), (20, 148, 108), (245, 148, 24), (244, 63, 94),
    (16, 185, 129), (218, 46, 68), (56, 189, 248), (234, 179, 8),
]

ACT_GATES = {
    "boot": 0.0,
    "pixel": 1.4,
    "vector": 4.6,
    "waveA": 8.0,
    "waveB": 10.4,
    "waveC": 13.0,
    "grade": 15.2,
}

HOTSPOTS = {
    "arrow": (5.0, 3.5),
    "pen": (3.0, 3.0),
    "pen-add": (3.0, 3.0),
    "cross": (12.0, 12.0),
    "ibeam": (12.0, 12.0),
    "ew": (12.0, 12.0),
    "ns": (12.0, 12.0),
    "eyedropper": (4.0, 21.0),
}


# ---------------------------------------------------------------------------
# Deterministic Park-Miller PRNG & Math Helpers
# ---------------------------------------------------------------------------

class ParkMillerRNG:
    def __init__(self, seed: int = 20261225) -> None:
        self.reset(seed)

    def reset(self, seed: int = 20261225) -> None:
        s = abs(int(seed or 20261225)) % 2147483646
        self.state = s if s > 0 else 20261225

    def random(self) -> float:
        self.state = (self.state * 16807) % 2147483647
        return (self.state - 1) / 2147483646.0

    def rand(self, a: float, b: float) -> float:
        return a + self.random() * (b - a)


def clamp(v: float, a: float, b: float) -> float:
    return a if v < a else (b if v > b else v)


def ease_out(t: float) -> float:
    u = 1.0 - clamp(t, 0.0, 1.0)
    return 1.0 - u * u * u


def ease_out_back(t: float) -> float:
    t = clamp(t, 0.0, 1.0)
    c1 = 1.70158
    c3 = c1 + 1.0
    u = t - 1.0
    return 1.0 + c3 * (u * u * u) + c1 * (u * u)


def ease_in_out(t: float) -> float:
    t = clamp(t, 0.0, 1.0)
    if t < 0.5:
        return 4.0 * t * t * t
    u = -2.0 * t + 2.0
    return 1.0 - (u * u * u) / 2.0


def smoothstep(t: float) -> float:
    t = clamp(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


BEAT_PERIOD_90 = 2.0 / 3.0   # Exact 90.0 BPM downbeat period of bundled studio tracks
BEAT_OFFSET_90 = 0.03


def real_beat_pulse(t: float, decay: float = 0.14) -> float:
    if t < BEAT_OFFSET_90:
        return 0.0
    phase = (t - BEAT_OFFSET_90) % BEAT_PERIOD_90
    return math.exp(-phase / decay)


def _compute_3d_homography(
    w: int,
    h: int,
    yaw_deg: float,
    pitch_deg: float,
    roll_deg: float,
    scale: float,
    tx: float = 0.0,
    ty: float = 0.0,
    focal_mult: float = 1.60,
) -> tuple[np.ndarray, np.ndarray]:
    """Compute true 3D perspective projection quad for a floating poster desk plane."""
    f = max(w, h) * focal_mult
    cx, cy = w * 0.5, h * 0.5
    ry, rx, rz = math.radians(yaw_deg), math.radians(pitch_deg), math.radians(roll_deg)
    Ry = np.array([[math.cos(ry), 0.0, math.sin(ry)], [0.0, 1.0, 0.0], [-math.sin(ry), 0.0, math.cos(ry)]], dtype=np.float64)
    Rx = np.array([[1.0, 0.0, 0.0], [0.0, math.cos(rx), -math.sin(rx)], [0.0, math.sin(rx), math.cos(rx)]], dtype=np.float64)
    Rz = np.array([[math.cos(rz), -math.sin(rz), 0.0], [math.sin(rz), math.cos(rz), 0.0], [0.0, 0.0, 1.0]], dtype=np.float64)
    R = Rz @ Rx @ Ry
    src = np.array([[0.0, 0.0], [w, 0.0], [w, h], [0.0, h]], dtype=np.float32)
    dst = np.zeros((4, 2), dtype=np.float32)
    for i, (px, py) in enumerate(src):
        p3 = np.array([(px - cx) * scale, (py - cy) * scale, 0.0], dtype=np.float64)
        q = R @ p3
        z = f + q[2]
        dst[i, 0] = cx + tx + (q[0] * f) / max(120.0, z)
        dst[i, 1] = cy + ty + (q[1] * f) / max(120.0, z)
    return src, dst


def _warp_perspective_safe(frame: np.ndarray, src: np.ndarray, dst: np.ndarray) -> np.ndarray:
    h, w = frame.shape[:2]
    if HAS_CV2:
        H_mat = cv2.getPerspectiveTransform(src, dst)
        return cv2.warpPerspective(frame, H_mat, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    # Pure Pillow fallback when OpenCV is absent (solve inverse projective coefficients dst -> src)
    A = []
    B = []
    for (sx, sy), (dx, dy) in zip(src, dst):
        A.append([dx, dy, 1.0, 0.0, 0.0, 0.0, -sx * dx, -sx * dy])
        A.append([0.0, 0.0, 0.0, dx, dy, 1.0, -sy * dx, -sy * dy])
        B.extend([sx, sy])
    coeffs = np.linalg.solve(np.array(A, dtype=np.float64), np.array(B, dtype=np.float64)).tolist()
    pil = Image.fromarray(frame, mode="RGB").transform((w, h), Image.Transform.PERSPECTIVE, coeffs, resample=Image.Resampling.BILINEAR)
    return np.asarray(pil, dtype=np.uint8)


def _apply_camera_zoom(frame: np.ndarray, zoom: float, cx_norm: float, cy_norm: float) -> np.ndarray:
    if abs(zoom - 1.0) < 1e-4:
        return frame
    h, w = frame.shape[:2]
    half_w = 0.5 / max(1.0, zoom)
    half_h = 0.5 / max(1.0, zoom)
    cx = clamp(cx_norm, half_w, 1.0 - half_w) * w
    cy = clamp(cy_norm, half_h, 1.0 - half_h) * h
    if HAS_CV2:
        M = cv2.getRotationMatrix2D((cx, cy), 0.0, zoom)
        M[0, 2] += (w * 0.5) - cx
        M[1, 2] += (h * 0.5) - cy
        return cv2.warpAffine(frame, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    cw, ch = w / zoom, h / zoom
    x0, y0 = clamp(cx - cw * 0.5, 0.0, w - cw), clamp(cy - ch * 0.5, 0.0, h - ch)
    pil = Image.fromarray(frame, mode="RGB").crop((x0, y0, x0 + cw, y0 + ch)).resize((w, h), Image.Resampling.BILINEAR)
    return np.asarray(pil, dtype=np.uint8)


def _draw_glossy_sheen(frame: np.ndarray, px: int, py: int, pw: int, ph: int, prog: float) -> None:
    if prog <= 0.0 or prog >= 1.0:
        return
    h, w = frame.shape[:2]
    x0, y0 = max(0, px), max(0, py)
    x1, y1 = min(w, px + pw), min(h, py + ph)
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    u = (xx - px) / float(max(1, pw))
    v = (yy - py) / float(max(1, ph))
    diag = u * 0.72 + v * 0.28
    center = -0.25 + prog * 1.50
    band = np.exp(-((diag - center) / 0.085) ** 2).astype(np.float32) * 0.34 * math.sin(prog * math.pi)
    roi = frame[y0:y1, x0:x1].astype(np.float32)
    sheen = np.array([255.0, 250.0, 236.0], dtype=np.float32)
    frame[y0:y1, x0:x1] = np.clip(roi + (sheen - roi) * band[:, :, None], 0.0, 255.0).astype(np.uint8)


def _apply_warm_flash(frame: np.ndarray, intensity: float) -> None:
    if intensity <= 0.004:
        return
    a = clamp(intensity, 0.0, 0.65)
    tint = np.array([255.0, 246.0, 224.0], dtype=np.float32)
    frame[:, :, :] = np.clip(frame.astype(np.float32) * (1.0 - a) + tint * a, 0.0, 255.0).astype(np.uint8)


def rgb_to_hex(r: float, g: float, b: float) -> str:
    ri = int(clamp(round(r), 0, 255))
    gi = int(clamp(round(g), 0, 255))
    bi = int(clamp(round(b), 0, 255))
    return f"#{ri:02X}{gi:02X}{bi:02X}"


# ---------------------------------------------------------------------------
# Photo Analysis: Smart Holiday Theme, Saliency, Nodes, Palette, Contours, Quadtree
# ---------------------------------------------------------------------------

def build_jagged_border_points(segs_per_side: int = 42) -> list[tuple[float, float]]:
    pts: list[tuple[float, float]] = []
    seed = 1225

    def next_r() -> float:
        nonlocal seed
        seed = (seed * 16807) % 2147483647
        return (seed - 1) / 2147483646.0

    def jitter() -> float:
        return (next_r() - 0.5) * 0.017

    inv = 1.0 / segs_per_side
    half = 0.5 * inv
    for i in range(segs_per_side):
        t = i * inv
        j = 0.0 if (i == 0 or i == segs_per_side - 1) else jitter()
        pts.append((t, j))
        pts.append((t + half, j))
    for i in range(segs_per_side):
        t = i * inv
        j = 0.0 if (i == 0 or i == segs_per_side - 1) else jitter()
        pts.append((1.0 + j, t))
        pts.append((1.0 + j, t + half))
    for i in range(segs_per_side):
        t = 1.0 - i * inv
        j = 0.0 if (i == 0 or i == segs_per_side - 1) else jitter()
        pts.append((t, 1.0 + j))
        pts.append((t - half, 1.0 + j))
    for i in range(segs_per_side):
        t = 1.0 - i * inv
        j = 0.0 if (i == 0 or i == segs_per_side - 1) else jitter()
        pts.append((j, t))
        pts.append((j, t - half))
    return pts


def simplify_polyline(pts: list[tuple[int, int]], eps: float) -> list[tuple[int, int]]:
    if len(pts) <= 2:
        return pts
    x0, y0 = pts[0]
    x1, y1 = pts[-1]
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy) or 1.0
    cross = x1 * y0 - y1 * x0
    max_d = 0.0
    idx = 0
    for i in range(1, len(pts) - 1):
        px, py = pts[i]
        d = abs(dy * px - dx * py + cross) / length
        if d > max_d:
            max_d = d
            idx = i
    if max_d > eps:
        left = simplify_polyline(pts[: idx + 1], eps)
        right = simplify_polyline(pts[idx:], eps)
        return left[:-1] + right
    return [pts[0], pts[-1]]


def extract_contours(
    grad: np.ndarray, sal: np.ndarray, aw: int, ah: int, max_paths: int
) -> list[dict[str, Any]]:
    visited = np.zeros((ah, aw), dtype=np.uint8)
    scores = grad * (0.62 + sal * 0.98)
    inner = scores[2 : ah - 2, 2 : aw - 2]
    ys, xs = np.where(inner > 0.15)
    ys, xs = ys + 2, xs + 2
    order = np.argsort(-scores[ys, xs])

    dirs = [(-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0)]
    raw_paths: list[dict[str, Any]] = []
    limit_raw = int(max_paths * 2.5)

    def trace_dir(sx: int, sy: int, init_dx: int, init_dy: int) -> list[tuple[int, int]]:
        pts: list[tuple[int, int]] = []
        cx, cy = sx, sy
        ldx, ldy = init_dx, init_dy
        for _ in range(56):
            best_x, best_y, best_sc = -1, -1, 0.085
            l_norm = math.hypot(ldx, ldy)
            for dx, dy in dirs:
                nx, ny = cx + dx, cy + dy
                if nx < 2 or nx >= aw - 2 or ny < 2 or ny >= ah - 2 or visited[ny, nx]:
                    continue
                dot = 1.0 if l_norm == 0.0 else (dx * ldx + dy * ldy) / (math.hypot(dx, dy) * l_norm)
                if dot < -0.1:
                    continue
                sc = float(grad[ny, nx]) * (0.65 + float(sal[ny, nx]) * 0.65) * (0.7 + 0.3 * dot)
                if sc > best_sc:
                    best_sc, best_x, best_y = sc, nx, ny
            if best_x < 0:
                break
            visited[best_y, best_x] = 1
            ldx, ldy = best_x - cx, best_y - cy
            cx, cy = best_x, best_y
            pts.append((cx, cy))
        return pts

    for idx in order:
        if len(raw_paths) >= limit_raw:
            break
        sx, sy = int(xs[idx]), int(ys[idx])
        if visited[sy, sx]:
            continue
        visited[sy, sx] = 1
        fwd = trace_dir(sx, sy, 0, 0)
        bwd = trace_dir(sx, sy, -(fwd[0][0] - sx) if fwd else 0, -(fwd[0][1] - sy) if fwd else 0)
        full = list(reversed(bwd)) + [(sx, sy)] + fwd
        for px, py in full:
            visited[max(0, py - 2) : min(ah, py + 3), max(0, px - 2) : min(aw, px + 3)] = 1
        if len(full) >= 9:
            simp = simplify_polyline(full, 2.0)
            if len(simp) >= 3:
                step = max(1, math.ceil(len(simp) / 9))
                trimmed = [p for i, p in enumerate(simp) if (i % step == 0 or i == len(simp) - 1)]
                avg_sal = sum(float(sal[p[1], p[0]]) for p in trimmed) / len(trimmed)
                raw_paths.append(
                    {"pts": [(p[0] / float(aw), p[1] / float(ah)) for p in trimmed], "priority": avg_sal * len(trimmed)}
                )
    raw_paths.sort(key=lambda item: -item["priority"])
    return raw_paths[:max_paths]


def analyze_photo(
    src_img: Image.Image,
    density: str,
    focal_override: dict[str, float] | None,
    prng: ParkMillerRNG,
) -> dict[str, Any]:
    iw, ih = src_img.size
    max_dim = 220
    scale = min(1.0, max_dim / float(max(iw, ih)))
    aw = max(48, int(round(iw * scale)))
    ah = max(48, int(round(ih * scale)))

    small = src_img.convert("RGB").resize((aw, ah), Image.Resampling.BILINEAR)
    rgb = np.asarray(small, dtype=np.float32)

    border_pixels = np.concatenate(
        [rgb[0, :, :], rgb[ah - 1, :, :], rgb[1 : ah - 1, 0, :], rgb[1 : ah - 1, aw - 1, :]],
        axis=0,
    )
    br, bg, bb = border_pixels.mean(axis=0)
    avg_r, avg_g, avg_b = rgb.mean(axis=(0, 1))
    avg_lum = 0.2126 * avg_r + 0.7152 * avg_g + 0.0722 * avg_b

    # Smart Flagship Light-Editorial Holiday Picker (Nordic Cream vs Winter Tartan Pop):
    # Vivid / neon / high-chroma graphic posters -> airy NORDIC CREAM paper so the photo shines cleanly;
    # Clean portraits / soft studio / monochrome / cozy shots -> tactile WINTER TARTAN POP giftwrap plaid!
    c_max = np.maximum(np.maximum(rgb[:, :, 0], rgb[:, :, 1]), rgb[:, :, 2])
    c_min = np.minimum(np.minimum(rgb[:, :, 0], rgb[:, :, 1]), rgb[:, :, 2])
    mean_chroma = float(np.mean(c_max - c_min))
    border_chroma = float(np.mean(np.max(border_pixels, axis=1) - np.min(border_pixels, axis=1)))
    if border_chroma > 68.0 or mean_chroma > 64.0:
        auto_theme = "cream"
    else:
        auto_theme = "tartan"

    lum = 0.2126 * rgb[:, :, 0] + 0.7152 * rgb[:, :, 1] + 0.0722 * rgb[:, :, 2]

    grad = np.zeros((ah, aw), dtype=np.float32)
    gx = -lum[:-2, :-2] + lum[:-2, 2:] - 2.0 * lum[1:-1, :-2] + 2.0 * lum[1:-1, 2:] - lum[2:, :-2] + lum[2:, 2:]
    gy = -lum[:-2, :-2] - 2.0 * lum[:-2, 1:-1] - lum[:-2, 2:] + lum[2:, :-2] + 2.0 * lum[2:, 1:-1] + lum[2:, 2:]
    grad[1:-1, 1:-1] = np.hypot(gx, gy)
    norm_grad = max(1.0, float(np.percentile(grad[1:-1, 1:-1], 98.0)))
    grad = np.clip(grad / norm_grad, 0.0, 1.0)

    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    cb = 128.0 - 0.168736 * r - 0.331264 * g + 0.5 * b
    cr = 128.0 + 0.5 * r - 0.418688 * g - 0.081312 * b
    warm_mask = np.where((r > 55.0) & (r > g * 0.9), 1.0, 0.25)
    warm_weight = np.exp(-0.5 * (((cb - 102.0) / 24.0) ** 2 + ((cr - 152.0) / 20.0) ** 2)) * warm_mask
    fg = np.sqrt((r - br) ** 2 + (g - bg) ** 2 + (b - bb) ** 2) / 442.0

    ny_grid = (np.arange(ah, dtype=np.float32) / float(ah))[:, None]
    nx_grid = (np.arange(aw, dtype=np.float32) / float(aw))[None, :]
    prior = np.exp(-0.5 * (((nx_grid - 0.5) / 0.34) ** 2 + ((ny_grid - 0.40) / 0.34) ** 2))
    sal_raw = (grad * 0.52 + warm_weight * 0.42 + fg * 0.36) * (0.45 + 0.75 * prior)

    rad = 5
    tmp = np.zeros_like(sal_raw)
    for x in range(aw):
        tmp[:, x] = sal_raw[:, max(0, x - rad) : min(aw, x + rad + 1)].mean(axis=1)
    sal = np.zeros_like(sal_raw)
    for y in range(ah):
        sal[y, :] = tmp[max(0, y - rad) : min(ah, y + rad + 1), :].mean(axis=0)

    iy0, iy1 = int(ah * 0.14), max(int(ah * 0.14) + 1, int(ah * 0.82))
    ix0, ix1 = int(aw * 0.16), max(int(aw * 0.16) + 1, int(aw * 0.84))
    peak_flat = int(np.argmax(sal[iy0:iy1, ix0:ix1]))
    peak_y = iy0 + peak_flat // (ix1 - ix0)
    peak_x = ix0 + peak_flat % (ix1 - ix0)
    sal = np.clip(sal / max(0.001, float(sal[peak_y, peak_x])), 0.0, 1.0)

    if focal_override:
        focal = {"nx": clamp(float(focal_override["nx"]), 0.12, 0.88), "ny": clamp(float(focal_override["ny"]), 0.12, 0.88)}
        d2 = (nx_grid - focal["nx"]) ** 2 + (ny_grid - focal["ny"]) ** 2
        sal = np.clip(sal * 0.65 + np.exp(-d2 / 0.05) * 0.75, 0.0, 1.0)
    else:
        focal = {"nx": peak_x / float(aw), "ny": peak_y / float(ah)}

    # 6 Festive Tracking Constellation Nodes
    track_nodes: list[dict[str, Any]] = [{"nx": focal["nx"], "ny": focal["ny"], "label": "NOEL · 01"}]
    node_labels = ["GLOW · 02", "FROST · +0.4", "STAR · SYNC", "PINE · LOCK", "SPARK"]
    pool: list[tuple[float, float, float]] = []
    for y in range(int(round(ah * 0.14)), int(ah * 0.86), 8):
        for x in range(int(round(aw * 0.14)), int(aw * 0.86), 8):
            pool.append((float(sal[y, x]) * 0.65 + float(grad[y, x]) * 0.55, x / float(aw), y / float(ah)))
    pool.sort(key=lambda it: -it[0])
    for _, cnx, cny in pool:
        if len(track_nodes) >= 6:
            break
        if all(math.hypot(n["nx"] - cnx, n["ny"] - cny) > 0.17 for n in track_nodes):
            lbl = node_labels[len(track_nodes) - 1] if len(track_nodes) - 1 < len(node_labels) else f"STAR · 0{len(track_nodes) + 1}"
            track_nodes.append({"nx": cnx, "ny": cny, "label": lbl})

    # 2 Festive Macro Zoom Callout targets
    lower_node = next((n for n in track_nodes[1:] if n["ny"] > focal["ny"] + 0.14), None)
    if lower_node is None and len(track_nodes) > 1:
        lower_node = track_nodes[1]
    zoom_targets = [
        {"nx": focal["nx"], "ny": focal["ny"], "tag": "NOEL · 2.4× · CORE", "corner": "tl"},
        {
            "nx": lower_node["nx"] if lower_node else clamp(focal["nx"] + 0.08, 0.22, 0.78),
            "ny": lower_node["ny"] if lower_node else clamp(focal["ny"] + 0.26, 0.45, 0.80),
            "tag": "GIFT · 2.2× · SPEC",
            "corner": "br",
        },
    ]

    # Dominant 5-Color Palette via K-Means++
    flat_rgb = rgb.reshape(-1, 3)
    stride = max(1, flat_rgb.shape[0] // 900)
    idx_s = np.arange(0, flat_rgb.shape[0], stride)
    s_rgb = flat_rgb[idx_s]
    s_nx = (idx_s % aw) / float(aw)
    s_ny = (idx_s // aw) / float(ah)

    chroma = s_rgb.max(axis=1) - s_rgb.min(axis=1)
    centers = [s_rgb[int(np.argmax(chroma))].copy()]
    while len(centers) < 5:
        c_arr = np.stack(centers, axis=0)
        d2_mat = ((s_rgb[:, None, :] - c_arr[None, :, :]) ** 2).sum(axis=2)
        centers.append(s_rgb[int(np.argmax(d2_mat.min(axis=1)))].copy())
    c_arr = np.stack(centers, axis=0)
    for _ in range(6):
        labels = np.argmin(((s_rgb[:, None, :] - c_arr[None, :, :]) ** 2).sum(axis=2), axis=1)
        for j in range(5):
            mj = labels == j
            if np.any(mj):
                c_arr[j] = s_rgb[mj].mean(axis=0)

    palette: list[dict[str, Any]] = []
    for j in range(5):
        c = c_arr[j]
        best_i = int(np.argmin(((s_rgb - c[None, :]) ** 2).sum(axis=1)))
        l_val = 0.2126 * float(c[0]) + 0.7152 * float(c[1]) + 0.0722 * float(c[2])
        palette.append(
            {
                "rgb": (int(round(c[0])), int(round(c[1])), int(round(c[2]))),
                "hex": rgb_to_hex(float(c[0]), float(c[1]), float(c[2])),
                "lum": l_val,
                "nx": float(s_nx[best_i]),
                "ny": float(s_ny[best_i]),
            }
        )
    palette.sort(key=lambda item: item["lum"])

    def cell_stats(x0: float, y0: float, w: float, h: float) -> dict[str, Any]:
        c_x0 = int(clamp(math.floor(x0 * aw), 0, aw - 1))
        c_y0 = int(clamp(math.floor(y0 * ah), 0, ah - 1))
        c_x1 = int(clamp(math.ceil((x0 + w) * aw), c_x0 + 1, aw))
        c_y1 = int(clamp(math.ceil((y0 + h) * ah), c_y0 + 1, ah))
        step = 2 if (c_x1 - c_x0) * (c_y1 - c_y0) > 400 else 1
        patch = rgb[c_y0:c_y1:step, c_x0:c_x1:step, :]
        mr, mg, mb = float(patch[:, :, 0].mean()), float(patch[:, :, 1].mean()), float(patch[:, :, 2].mean())
        return {
            "rgb": (int(round(mr)), int(round(mg)), int(round(mb))),
            "hex": rgb_to_hex(mr, mg, mb),
            "std": float(math.sqrt(max(0.0, float(patch.var(axis=(0, 1)).mean())))),
            "edge": float(grad[c_y0:c_y1:step, c_x0:c_x1:step].mean()),
            "saliency": float(sal[c_y0:c_y1:step, c_x0:c_x1:step].mean()),
        }

    img_aspect = iw / float(ih)
    cols = 6 if img_aspect < 0.88 else (8 if img_aspect > 1.15 else 7)
    rows = 8 if img_aspect < 0.88 else (6 if img_aspect > 1.15 else 7)
    pixel_grid: list[dict[str, Any]] = []
    for gy in range(rows):
        for gx in range(cols):
            nx, ny, nw, nh = gx / float(cols), gy / float(rows), 1.0 / float(cols), 1.0 / float(rows)
            st = cell_stats(nx, ny, nw, nh)
            wave = (gx / float(cols)) * 0.45 + (gy / float(rows)) * 0.55 + prng.rand(-0.04, 0.04)
            pixel_grid.append({"nx": nx, "ny": ny, "nw": nw, "nh": nh, "gx": gx, "gy": gy, "wave": wave, **st})
    pixel_grid.sort(key=lambda item: item["wave"])

    contour_count = 16 if density == "fast" else (28 if density == "cinema" else 22)
    contours = extract_contours(grad, sal, aw, ah, contour_count)

    q_cfg = {
        "fast": {"maxDepth": 5, "minFrac": 0.052, "varThresh": 24.0, "maxLeaves": 185},
        "balanced": {"maxDepth": 6, "minFrac": 0.036, "varThresh": 19.0, "maxLeaves": 265},
        "cinema": {"maxDepth": 6, "minFrac": 0.028, "varThresh": 15.0, "maxLeaves": 345},
    }.get(density, {"maxDepth": 6, "minFrac": 0.036, "varThresh": 19.0, "maxLeaves": 265})

    leaves: list[dict[str, Any]] = [{"nx": 0.0, "ny": 0.0, "nw": 1.0, "nh": 1.0, "depth": 0, **cell_stats(0.0, 0.0, 1.0, 1.0)}]

    def split_score(node: dict[str, Any]) -> float:
        if node["depth"] >= q_cfg["maxDepth"] or min(node["nw"], node["nh"]) < q_cfg["minFrac"]:
            return -1.0
        if node["depth"] < 2:
            return 10000.0 - node["depth"] * 100.0
        dist_f = math.hypot(node["nx"] + node["nw"] * 0.5 - focal["nx"], node["ny"] + node["nh"] * 0.5 - focal["ny"])
        focal_boost = 1.0 + math.exp(-dist_f * dist_f / 0.085) * 1.5
        sc = (node["std"] + node["edge"] * 95.0) * (0.7 + node["saliency"] * 1.1) * focal_boost * ((node["nw"] * node["nh"]) ** 0.22)
        return sc if sc > q_cfg["varThresh"] * 0.35 else -1.0

    while len(leaves) < q_cfg["maxLeaves"]:
        best_idx, best_sc = -1, -1.0
        for i, node in enumerate(leaves):
            sc = split_score(node)
            if sc > best_sc:
                best_sc, best_idx = sc, i
        if best_idx < 0:
            break
        node = leaves.pop(best_idx)
        hw, hh, nd = node["nw"] * 0.5, node["nh"] * 0.5, node["depth"] + 1
        for ox, oy in ((0.0, 0.0), (hw, 0.0), (0.0, hh), (hw, hh)):
            leaves.append({"nx": node["nx"] + ox, "ny": node["ny"] + oy, "nw": hw, "nh": hh, "depth": nd, **cell_stats(node["nx"] + ox, node["ny"] + oy, hw, hh)})

    detail_cells: list[dict[str, Any]] = []
    for leaf in leaves:
        dist = math.hypot(leaf["nx"] + leaf["nw"] * 0.5 - focal["nx"], leaf["ny"] + leaf["nh"] * 0.5 - focal["ny"])
        leaf["dist"] = dist
        leaf["isFocus"] = (dist < 0.23) or (leaf["saliency"] > 0.6)
        leaf["order"] = (1.0 - dist) * 1.2 + leaf["depth"] * 0.26 + leaf["saliency"] * 0.55 + prng.rand(-0.07, 0.07)
        detail_cells.append(leaf)
    detail_cells.sort(key=lambda item: item["order"])

    return {
        "iw": iw, "ih": ih, "aspect": img_aspect, "autoTheme": auto_theme,
        "focal": focal, "trackNodes": track_nodes, "zoomTargets": zoom_targets,
        "palette": palette, "pixelGrid": pixel_grid, "contours": contours,
        "detailCells": detail_cells, "jagged": build_jagged_border_points(42),
    }


# ---------------------------------------------------------------------------
# Fast Anti-Aliased Drawing & Holiday Vector Primitives
# ---------------------------------------------------------------------------

def _blend_rgba_onto_rgb(dst: np.ndarray, src_rgba: np.ndarray, x: int, y: int, alpha_mul: float = 1.0) -> None:
    if alpha_mul <= 0.005:
        return
    dh, dw, _ = dst.shape
    sh, sw, _ = src_rgba.shape
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(dw, x + sw), min(dh, y + sh)
    if x0 >= x1 or y0 >= y1:
        return
    sx0, sy0 = x0 - x, y0 - y
    patch = src_rgba[sy0 : sy0 + (y1 - y0), sx0 : sx0 + (x1 - x0)]
    a16 = patch[:, :, 3:4].astype(np.uint16)
    if alpha_mul < 0.995:
        a16 = (a16 * int(round(alpha_mul * 256.0))) >> 8
    inv = 255 - a16
    bg = dst[y0:y1, x0:x1].astype(np.uint16)
    fg = patch[:, :, :3].astype(np.uint16)
    dst[y0:y1, x0:x1] = ((fg * a16 + bg * inv + 127) // 255).astype(np.uint8)


def _add_glow_onto_rgb(dst: np.ndarray, glow_rgba: np.ndarray, x: int, y: int, intensity: float = 1.0) -> None:
    """Soft additive fairy-light glow onto RGB canvas."""
    if intensity <= 0.01:
        return
    dh, dw, _ = dst.shape
    sh, sw, _ = glow_rgba.shape
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(dw, x + sw), min(dh, y + sh)
    if x0 >= x1 or y0 >= y1:
        return
    sx0, sy0 = x0 - x, y0 - y
    patch = glow_rgba[sy0 : sy0 + (y1 - y0), sx0 : sx0 + (x1 - x0)]
    a16 = (patch[:, :, 3:4].astype(np.uint16) * int(round(clamp(intensity, 0.0, 1.5) * 256.0))) >> 8
    add = (patch[:, :, :3].astype(np.uint16) * a16) >> 8
    res = dst[y0:y1, x0:x1].astype(np.uint16) + add
    dst[y0:y1, x0:x1] = np.minimum(res, 255).astype(np.uint8)


def _draw_line_aa(img: np.ndarray, p0: tuple[float, float], p1: tuple[float, float], color: tuple[int, int, int], thickness: float = 1.0, alpha: float = 1.0) -> None:
    if alpha <= 0.01:
        return
    h, w, _ = img.shape
    x0, y0 = int(round(p0[0])), int(round(p0[1]))
    x1, y1 = int(round(p1[0])), int(round(p1[1]))
    th = max(1, int(round(thickness)))
    if HAS_CV2:
        if alpha >= 0.99:
            cv2.line(img, (x0, y0), (x1, y1), color, th, cv2.LINE_AA)
        else:
            pad = th + 4
            rx0, ry0 = max(0, min(x0, x1) - pad), max(0, min(y0, y1) - pad)
            rx1, ry1 = min(w, max(x0, x1) + pad + 1), min(h, max(y0, y1) + pad + 1)
            if rx0 >= rx1 or ry0 >= ry1:
                return
            roi = img[ry0:ry1, rx0:rx1]
            over = roi.copy()
            cv2.line(over, (x0 - rx0, y0 - ry0), (x1 - rx0, y1 - ry0), color, th, cv2.LINE_AA)
            cv2.addWeighted(over, float(alpha), roi, 1.0 - float(alpha), 0.0, roi)
    else:
        pil = Image.fromarray(img, mode="RGB")
        ImageDraw.Draw(pil, "RGBA").line([(x0, y0), (x1, y1)], fill=(*color, int(255 * alpha)), width=th)
        img[:, :, :] = np.asarray(pil)


def _draw_rect_alpha(img: np.ndarray, x: int, y: int, w: int, h: int, color: tuple[int, int, int], alpha: float = 1.0) -> None:
    if alpha <= 0.01 or w <= 0 or h <= 0:
        return
    dh, dw, _ = img.shape
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(dw, x + w), min(dh, y + h)
    if x0 >= x1 or y0 >= y1:
        return
    if alpha >= 0.995:
        img[y0:y1, x0:x1] = color
    else:
        a = int(round(alpha * 255))
        inv = 255 - a
        roi = img[y0:y1, x0:x1].astype(np.uint16)
        c = np.array(color, dtype=np.uint16)
        img[y0:y1, x0:x1] = ((c * a + roi * inv + 127) // 255).astype(np.uint8)


def _draw_rect_stroke(img: np.ndarray, x: int, y: int, w: int, h: int, color: tuple[int, int, int], thickness: int = 2, alpha: float = 1.0) -> None:
    if alpha <= 0.01 or w <= 0 or h <= 0:
        return
    t = max(1, thickness)
    _draw_rect_alpha(img, x, y, w, t, color, alpha)
    _draw_rect_alpha(img, x, y + h - t, w, t, color, alpha)
    _draw_rect_alpha(img, x, y + t, t, max(0, h - 2 * t), color, alpha)
    _draw_rect_alpha(img, x + w - t, y + t, t, max(0, h - 2 * t), color, alpha)


def _draw_circle_aa(img: np.ndarray, cx: float, cy: float, radius: float, fill: tuple[int, int, int] | None, stroke: tuple[int, int, int] | None = None, stroke_w: float = 2.0, alpha: float = 1.0) -> None:
    if alpha <= 0.01 or radius <= 0.2:
        return
    ih, iw, _ = img.shape
    ix, iy, ir, sw = int(round(cx)), int(round(cy)), max(1, int(round(radius))), max(1, int(round(stroke_w)))
    if HAS_CV2:
        if alpha >= 0.99:
            if fill is not None:
                cv2.circle(img, (ix, iy), ir, fill, -1, cv2.LINE_AA)
            if stroke is not None:
                cv2.circle(img, (ix, iy), ir, stroke, sw, cv2.LINE_AA)
        else:
            pad = ir + sw + 4
            x0, y0 = max(0, ix - pad), max(0, iy - pad)
            x1, y1 = min(iw, ix + pad + 1), min(ih, iy + pad + 1)
            if x0 >= x1 or y0 >= y1:
                return
            roi = img[y0:y1, x0:x1]
            over = roi.copy()
            if fill is not None:
                cv2.circle(over, (ix - x0, iy - y0), ir, fill, -1, cv2.LINE_AA)
            if stroke is not None:
                cv2.circle(over, (ix - x0, iy - y0), ir, stroke, sw, cv2.LINE_AA)
            cv2.addWeighted(over, float(alpha), roi, 1.0 - float(alpha), 0.0, roi)
    else:
        pil = Image.fromarray(img, mode="RGB")
        draw = ImageDraw.Draw(pil, "RGBA")
        box = [ix - ir, iy - ir, ix + ir, iy + ir]
        if fill is not None:
            draw.ellipse(box, fill=(*fill, int(255 * alpha)))
        if stroke is not None:
            draw.ellipse(box, outline=(*stroke, int(255 * alpha)), width=sw)
        img[:, :, :] = np.asarray(pil)


def _draw_polyline_aa(img: np.ndarray, pts: list[tuple[float, float]], color: tuple[int, int, int], thickness: float = 2.0, alpha: float = 1.0, closed: bool = False) -> None:
    if alpha <= 0.01 or len(pts) < 2:
        return
    th = max(1, int(round(thickness)))
    if HAS_CV2:
        arr = np.array([[int(round(px)), int(round(py))] for px, py in pts], dtype=np.int32).reshape((-1, 1, 2))
        if alpha >= 0.99:
            cv2.polylines(img, [arr], closed, color, th, cv2.LINE_AA)
        else:
            ih, iw, _ = img.shape
            pad = th + 4
            x0, y0 = max(0, int(arr[:, 0, 0].min()) - pad), max(0, int(arr[:, 0, 1].min()) - pad)
            x1, y1 = min(iw, int(arr[:, 0, 0].max()) + pad + 1), min(ih, int(arr[:, 0, 1].max()) + pad + 1)
            if x0 >= x1 or y0 >= y1:
                return
            roi = img[y0:y1, x0:x1]
            over = roi.copy()
            shifted = arr.copy()
            shifted[:, 0, 0] -= x0
            shifted[:, 0, 1] -= y0
            cv2.polylines(over, [shifted], closed, color, th, cv2.LINE_AA)
            cv2.addWeighted(over, float(alpha), roi, 1.0 - float(alpha), 0.0, roi)
    else:
        pil = Image.fromarray(img, mode="RGB")
        seq = [(int(round(px)), int(round(py))) for px, py in pts]
        if closed:
            seq.append(seq[0])
        ImageDraw.Draw(pil, "RGBA").line(seq, fill=(*color, int(255 * alpha)), width=th)
        img[:, :, :] = np.asarray(pil)


def _draw_dashed_line_aa(img: np.ndarray, p0: tuple[float, float], p1: tuple[float, float], color: tuple[int, int, int], thickness: float = 1.5, alpha: float = 1.0, dash: float = 5.0, gap: float = 5.0) -> None:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    dist = math.hypot(dx, dy)
    if dist < 1.0:
        return
    ux, uy = dx / dist, dy / dist
    pos = 0.0
    while pos < dist:
        e = min(dist, pos + dash)
        _draw_line_aa(img, (p0[0] + ux * pos, p0[1] + uy * pos), (p0[0] + ux * e, p0[1] + uy * e), color, thickness, alpha)
        pos += dash + gap


def _draw_vector_snowflake(img: np.ndarray, cx: float, cy: float, radius: float, rot: float, color: tuple[int, int, int], thickness: float = 1.5, alpha: float = 0.85) -> None:
    """Delicate 6-spoke crystalline snowflake drawn with anti-aliased lines (zero font dependency)."""
    if alpha <= 0.02 or radius < 2.0:
        return
    for k in range(3):
        ang = rot + k * (math.pi / 3.0)
        ca, sa = math.cos(ang), math.sin(ang)
        _draw_line_aa(img, (cx - ca * radius, cy - sa * radius), (cx + ca * radius, cy + sa * radius), color, thickness, alpha)
        if radius >= 9.0:
            # Tiny crystal chevron ticks on each arm
            for sgn in (-1.0, 1.0):
                bx = cx + ca * radius * 0.58 * sgn
                by = cy + sa * radius * 0.58 * sgn
                blen = radius * 0.30
                for d_ang in (0.65, -0.65):
                    a2 = ang + (0.0 if sgn > 0 else math.pi) + d_ang
                    _draw_line_aa(img, (bx, by), (bx + math.cos(a2) * blen, by + math.sin(a2) * blen), color, max(1.0, thickness * 0.75), alpha * 0.85)


def _draw_vector_sparkle(img: np.ndarray, cx: float, cy: float, radius: float, color: tuple[int, int, int], alpha: float = 0.9) -> None:
    """Crisp 4-point editorial starlight sparkle."""
    if alpha <= 0.02 or radius < 2.0:
        return
    _draw_line_aa(img, (cx - radius, cy), (cx + radius, cy), color, max(1.2, radius * 0.22), alpha)
    _draw_line_aa(img, (cx, cy - radius), (cx, cy + radius), color, max(1.2, radius * 0.22), alpha)
    d = radius * 0.42
    _draw_line_aa(img, (cx - d, cy - d), (cx + d, cy + d), color, max(1.0, radius * 0.14), alpha * 0.7)
    _draw_line_aa(img, (cx - d, cy + d), (cx + d, cy - d), color, max(1.0, radius * 0.14), alpha * 0.7)


def _draw_vector_star5(img: np.ndarray, cx: float, cy: float, r_out: float, color: tuple[int, int, int], alpha: float = 1.0) -> None:
    """Crisp filled 5-point holiday star."""
    if alpha <= 0.02:
        return
    r_in = r_out * 0.42
    pts = []
    for i in range(10):
        ang = -math.pi * 0.5 + i * (math.pi / 5.0)
        rr = r_out if (i % 2 == 0) else r_in
        pts.append([int(round(cx + math.cos(ang) * rr)), int(round(cy + math.sin(ang) * rr))])
    arr = np.array(pts, dtype=np.int32)
    if HAS_CV2:
        if alpha >= 0.99:
            cv2.fillPoly(img, [arr], color, cv2.LINE_AA)
        else:
            ih, iw, _ = img.shape
            pad = int(r_out) + 4
            x0, y0 = max(0, int(cx) - pad), max(0, int(cy) - pad)
            x1, y1 = min(iw, int(cx) + pad + 1), min(ih, int(cy) + pad + 1)
            if x0 >= x1 or y0 >= y1:
                return
            roi = img[y0:y1, x0:x1]
            over = roi.copy()
            s = arr.copy()
            s[:, 0] -= x0
            s[:, 1] -= y0
            cv2.fillPoly(over, [s], color, cv2.LINE_AA)
            cv2.addWeighted(over, float(alpha), roi, 1.0 - float(alpha), 0.0, roi)
    else:
        pil = Image.fromarray(img, mode="RGB")
        ImageDraw.Draw(pil, "RGBA").polygon([tuple(p) for p in pts], fill=(*color, int(255 * alpha)))
        img[:, :, :] = np.asarray(pil)


# ---------------------------------------------------------------------------
# Font, Glow & Cached Sprite Manager
# ---------------------------------------------------------------------------

class XmasStampCache:
    def __init__(self, fonts_dir: Path) -> None:
        self.mono_path = fonts_dir / "JetBrainsMono-Bold.ttf"
        self.sans_path = fonts_dir / "SpaceGrotesk-Bold.ttf"
        self.cjk_path = self._find_system_cjk_font()
        self._fonts: dict[tuple[str, int], ImageFont.FreeTypeFont | ImageFont.ImageFont] = {}
        self._pills: dict[tuple[Any, ...], np.ndarray] = {}
        self._texts: dict[tuple[Any, ...], np.ndarray] = {}
        self._cursors: dict[tuple[Any, ...], tuple[np.ndarray, float, float]] = {}
        self._glows: dict[tuple[tuple[int, int, int], int], np.ndarray] = {}

    @staticmethod
    def _find_system_cjk_font() -> Path | None:
        for p in (
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
            "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
            "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
            "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
            "C:/Windows/Fonts/msyhbd.ttc",
            "C:/Windows/Fonts/simhei.ttf",
        ):
            if Path(p).is_file():
                return Path(p)
        return None

    def font(self, family: str, size_px: int, has_cjk: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
        key = ("cjk" if has_cjk and self.cjk_path else family, size_px)
        if key in self._fonts:
            return self._fonts[key]
        path: Path | None = None
        if key[0] == "cjk" and self.cjk_path:
            path = self.cjk_path
        elif family == "mono" and self.mono_path.is_file():
            path = self.mono_path
        elif self.sans_path.is_file():
            path = self.sans_path
        elif self.mono_path.is_file():
            path = self.mono_path
        try:
            f = ImageFont.truetype(str(path), size=size_px) if path else ImageFont.load_default()
        except Exception:
            f = ImageFont.load_default()
        self._fonts[key] = f
        return f

    @staticmethod
    def _has_cjk(text: str) -> bool:
        return any(ord(ch) > 127 and ("\u4e00" <= ch <= "\u9fff" or "\u3000" <= ch <= "\u303f") for ch in text)

    def radial_glow(self, color: tuple[int, int, int], radius_px: int) -> np.ndarray:
        key = (color, radius_px)
        if key in self._glows:
            return self._glows[key]
        sz = max(8, radius_px * 2 + 1)
        yy, xx = np.mgrid[0:sz, 0:sz].astype(np.float32)
        c = sz * 0.5
        r_norm = np.sqrt((xx - c) ** 2 + (yy - c) ** 2) / max(1.0, float(radius_px))
        # Soft Gaussian bokeh halo
        alpha = np.clip(np.exp(-r_norm * r_norm * 3.4) * (1.0 - np.clip(r_norm, 0.0, 1.0) ** 3), 0.0, 1.0)
        rgba = np.zeros((sz, sz, 4), dtype=np.uint8)
        rgba[:, :, 0] = color[0]
        rgba[:, :, 1] = color[1]
        rgba[:, :, 2] = color[2]
        rgba[:, :, 3] = np.clip(alpha * 255.0, 0.0, 255.0).astype(np.uint8)
        self._glows[key] = rgba
        return rgba

    def render_pill(
        self, text: str, bg_rgba: tuple[int, int, int, int], fg_rgb: tuple[int, int, int],
        font_family: str, font_px: int, pad_x: int, height_px: int, radius_px: int,
        border_rgba: tuple[int, int, int, int] | None = None, shadow: bool = False,
    ) -> np.ndarray:
        key = (text, bg_rgba, fg_rgb, font_family, font_px, pad_x, height_px, radius_px, border_rgba, shadow)
        if key in self._pills:
            return self._pills[key]
        f = self.font(font_family, font_px, self._has_cjk(text))
        bbox = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textbbox((0, 0), text, font=f)
        tw, th = max(1, bbox[2] - bbox[0]), max(1, bbox[3] - bbox[1])
        w, h = tw + pad_x * 2, max(height_px, th + 6)
        pad = 6 if shadow else 0
        im = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
        if shadow:
            sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ImageDraw.Draw(sh).rounded_rectangle([pad, pad + 2, pad + w - 1, pad + h + 1], radius=radius_px, fill=(0, 0, 0, 82))
            im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(radius=3)))
        draw = ImageDraw.Draw(im)
        draw.rounded_rectangle([pad, pad, pad + w - 1, pad + h - 1], radius=radius_px, fill=bg_rgba, outline=border_rgba, width=2 if border_rgba else 0)
        draw.text((pad + pad_x - bbox[0], pad + (h - th) // 2 - bbox[1]), text, font=f, fill=(*fg_rgb, 255))
        arr = np.asarray(im, dtype=np.uint8)
        if len(self._pills) < 400:
            self._pills[key] = arr
        return arr

    def render_text_stamp(self, text: str, fg_rgba: tuple[int, int, int, int], font_family: str, font_px: int) -> np.ndarray:
        key = (text, fg_rgba, font_family, font_px)
        if key in self._texts:
            return self._texts[key]
        if not text:
            return np.zeros((1, 1, 4), dtype=np.uint8)
        f = self.font(font_family, font_px, self._has_cjk(text))
        bbox = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textbbox((0, 0), text, font=f)
        w, h = max(2, bbox[2] - bbox[0] + 6), max(2, bbox[3] - bbox[1] + 8)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((2 - bbox[0], 2 - bbox[1]), text, font=f, fill=fg_rgba)
        arr = np.asarray(im, dtype=np.uint8)
        if len(self._texts) < 400:
            self._texts[key] = arr
        return arr

    def cursor_sprite(self, shape: str, color: tuple[int, int, int], sample_color: tuple[int, int, int] | None, dpr: float) -> tuple[np.ndarray, float, float]:
        key = (shape, color, sample_color if shape == "eyedropper" else None, round(dpr, 2))
        if key in self._cursors:
            return self._cursors[key]
        ss, logical_box, off = 4, 56, 16.0
        s = dpr * ss
        sz = int(round(logical_box * s))
        im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
        draw = ImageDraw.Draw(im)

        def pt(x: float, y: float) -> tuple[float, float]:
            return ((x + off) * s, (y + off) * s)

        hx, hy = HOTSPOTS.get(shape, (5.0, 3.5))
        col_a = (*color, 255)
        wht_a = (255, 255, 255, 255)

        if shape == "arrow":
            poly = [pt(4.7, 3.5), pt(20.8, 10.2), pt(13.5, 13.0), pt(10.5, 20.8)]
            sh = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
            ImageDraw.Draw(sh).polygon([(px, py + 1.5 * s) for px, py in poly], fill=(0, 0, 0, 88))
            im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(radius=max(1.0, 2.2 * s * 0.5))))
            draw = ImageDraw.Draw(im)
            draw.polygon(poly, fill=col_a)
            draw.line(poly + [poly[0]], fill=wht_a, width=max(1, int(round(1.7 * s))), joint="curve")
            # Cute tilted mini Santa hat perched on every festive arrow cursor!
            xst.draw_mini_santa_hat(draw, pt, s)
        elif shape == "cross":
            w_out, w_in = max(1, int(round(3.8 * s))), max(1, int(round(1.65 * s)))
            draw.line([pt(12, 3.5), pt(12, 20.5)], fill=wht_a, width=w_out)
            draw.line([pt(3.5, 12), pt(20.5, 12)], fill=wht_a, width=w_out)
            draw.line([pt(12, 3.5), pt(12, 20.5)], fill=col_a, width=w_in)
            draw.line([pt(3.5, 12), pt(20.5, 12)], fill=col_a, width=w_in)
        elif shape in ("pen", "pen-add"):
            p_a = [pt(17.4, 10.6), pt(20.6, 13.8), pt(13.8, 20.6), pt(10.6, 17.4)]
            p_b = [pt(3.0, 3.0), pt(13.1, 6.3), pt(17.4, 10.6), pt(10.6, 17.4), pt(6.3, 13.1)]
            w_str = max(1, int(round(1.5 * s)))
            draw.polygon(p_a, fill=col_a)
            draw.line(p_a + [p_a[0]], fill=wht_a, width=w_str)
            draw.polygon(p_b, fill=col_a)
            draw.line(p_b + [p_b[0]], fill=wht_a, width=w_str)
            draw.line([pt(3.6, 3.6), pt(8.9, 8.9)], fill=wht_a, width=max(1, int(round(1.25 * s))))
            cx, cy = pt(10.2, 10.2)
            rr = 1.75 * s
            draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=wht_a, width=max(1, int(round(1.2 * s))))
            if shape == "pen-add":
                draw.line([pt(22.5, 19), pt(22.5, 26)], fill=wht_a, width=max(1, int(round(3.2 * s))))
                draw.line([pt(19, 22.5), pt(26, 22.5)], fill=wht_a, width=max(1, int(round(3.2 * s))))
                draw.line([pt(22.5, 19), pt(22.5, 26)], fill=(17, 17, 17, 255), width=max(1, int(round(1.3 * s))))
                draw.line([pt(19, 22.5), pt(26, 22.5)], fill=(17, 17, 17, 255), width=max(1, int(round(1.3 * s))))
        elif shape == "ibeam":
            w_out, w_in = max(1, int(round(3.6 * s))), max(1, int(round(1.5 * s)))
            for seg in ((pt(8.5, 4.5), pt(15.5, 4.5)), (pt(12, 4.5), pt(12, 19.5)), (pt(8.5, 19.5), pt(15.5, 19.5))):
                draw.line(seg, fill=wht_a, width=w_out)
                draw.line(seg, fill=col_a, width=w_in)
        elif shape in ("ew", "ns"):
            pts_ew = [(2.5, 12), (7, 7.5), (7, 10.4), (17, 10.4), (17, 7.5), (21.5, 12), (17, 16.5), (17, 13.6), (7, 13.6), (7, 16.5)]
            if shape == "ns":
                pts_ew = [(12 - (y - 12), 12 + (x - 12)) for x, y in pts_ew]
            poly = [pt(x, y) for x, y in pts_ew]
            draw.polygon(poly, fill=col_a)
            draw.line(poly + [poly[0]], fill=wht_a, width=max(1, int(round(1.5 * s))))
        elif shape == "eyedropper":
            sc = sample_color or WHITE
            tip = [pt(4, 21), pt(9, 12), pt(13, 16)]
            draw.polygon(tip, fill=(*sc, 255))
            draw.line(tip + [tip[0]], fill=wht_a, width=max(1, int(round(1.5 * s))))
            draw.line([pt(11, 14), pt(18.5, 6.5)], fill=wht_a, width=max(1, int(round(5.0 * s))))
            draw.line([pt(11, 14), pt(18.5, 6.5)], fill=col_a, width=max(1, int(round(2.6 * s))))
            if sample_color:
                cx, cy = pt(4, 21)
                r1, r2 = 14.0 * s, 16.5 * s
                draw.ellipse([cx - r1, cy - r1, cx + r1, cy + r1], outline=(*sc, 255), width=max(1, int(round(4.5 * s))))
                draw.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], outline=wht_a, width=max(1, int(round(1.3 * s))))

        out_sz = int(round(logical_box * dpr))
        arr = np.asarray(im.resize((out_sz, out_sz), Image.Resampling.LANCZOS), dtype=np.uint8)
        res = (arr, (hx + off) * dpr, (hy + off) * dpr)
        if len(self._cursors) < 256:
            self._cursors[key] = res
        return res


# ---------------------------------------------------------------------------
# Main 6-Act Christmas Studio Renderer
# ---------------------------------------------------------------------------

class XmasGridPopRenderer:
    def __init__(
        self,
        src_img: Image.Image,
        vid_w: int,
        vid_h: int,
        cfg: dict[str, Any],
        fonts_dir: Path,
        file_name: str = "",
    ) -> None:
        self.src_img = src_img.convert("RGB")
        self.vid_w, self.vid_h = int(vid_w), int(vid_h)
        self.dpr = 2.0
        self.W = self.vid_w / self.dpr
        self.H = self.vid_h / self.dpr
        self.cfg = cfg
        self.file_name = file_name
        self.stamps = XmasStampCache(fonts_dir)

        self.prng = ParkMillerRNG(int(cfg.get("seed", 20261225)))
        self.analysis = analyze_photo(self.src_img, cfg.get("density", "balanced"), cfg.get("focal_point"), self.prng)
        self.theme = self._resolve_theme()
        self.layout = self._compute_layout()

        self.bg_gradient = self._build_bg_backdrop()
        self.bg_gradient_blur = self._build_bg_blurred(self.bg_gradient)
        self.bg_blur_t = 0.0
        bg_mid = tuple(float(v) for v in self.bg_gradient.mean(axis=(0, 1)))
        gl_r, gl_g, gl_b, gl_a = self.theme["gridLine"]
        self.grid_col_blended = tuple(int(round(gl_c * gl_a + bg_mid[i] * (1.0 - gl_a))) for i, gl_c in enumerate((gl_r, gl_g, gl_b)))

        P = self.layout["photo"]
        self.pw_px = max(2, int(round(P["w"] * self.dpr)))
        self.ph_px = max(2, int(round(P["h"] * self.dpr)))
        self.px_px = int(round(P["x"] * self.dpr))
        self.py_px = int(round(P["y"] * self.dpr))
        self.photo_px = np.asarray(self.src_img.resize((self.pw_px, self.ph_px), Image.Resampling.LANCZOS), dtype=np.uint8)
        self.reveal_buf = np.zeros((self.ph_px, self.pw_px, 3), dtype=np.uint8)
        self.reveal_mask = np.zeros((self.ph_px, self.pw_px), dtype=bool)
        self.shadow_photo = self._build_drop_shadow(self.pw_px, self.ph_px, 38, 18, 0.46)

        self.stage_margin = int(round(max(self.pw_px, self.ph_px) * 0.025)) + 6
        self.stage_sx0 = max(0, self.px_px - self.stage_margin)
        self.stage_sy0 = max(0, self.py_px - self.stage_margin)
        self.stage_sx1 = min(self.vid_w, self.px_px + self.pw_px + self.stage_margin)
        self.stage_sy1 = min(self.vid_h, self.py_px + self.ph_px + self.stage_margin)
        self.stage_ox = self.px_px - self.stage_sx0
        self.stage_oy = self.py_px - self.stage_sy0
        self.jagged_poly_1 = self._jagged_polygon_px(1.0)
        self.jagged_mask_1 = self._build_stage_mask(self.jagged_poly_1)
        self.swatch_stamps: list[np.ndarray] = []
        self.zoom_crops: list[np.ndarray] = []

        # Seeded 3D ambient snowflakes & warm fairy bokeh orbs
        self._init_holiday_atmosphere()
        self.start_run()

    def _resolve_theme(self) -> dict[str, Any]:
        tk = str(self.cfg.get("theme", "auto") or "auto").strip().lower()
        if tk == "auto":
            tk = self.analysis["autoTheme"]
        tk = THEME_ALIASES.get(tk, tk)
        return XMAS_THEMES.get(tk, XMAS_THEMES["cream"])

    def _build_bg_backdrop(self) -> np.ndarray:
        """Build static high-craft holiday backdrop ONCE during init for zero per-frame overhead."""
        w, h = self.vid_w, self.vid_h
        style = self.theme.get("bgStyle", "cream")
        u = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
        v = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]

        if style == "cream":
            # Warm Scandinavian handmade editorial art-paper + crisp architectural blueprint grid, '+' ticks & gold stars
            a = np.array([254.0, 248.0, 238.0], dtype=np.float32)
            b = np.array([240.0, 227.0, 204.0], dtype=np.float32)
            d = np.sqrt(((u - 0.5) * 1.15) ** 2 + ((v - 0.46) * 1.15) ** 2)
            t = np.clip(d * 1.12, 0.0, 1.0)[:, :, None]
            bg = a[None, None, :] * (1.0 - t) + b[None, None, :] * t
            rng = np.random.default_rng(1225)
            grain = rng.normal(0.0, 3.0, size=(h, w, 1)).astype(np.float32)
            out = np.clip(bg + grain, 0.0, 255.0).astype(np.uint8)
            scale_ref = min(w, h) / 1080.0
            step = max(44, int(round(68 * scale_ref)))
            # Crisp thin Scandinavian pine-sage editorial grid lines (clearly sharp at 0s -> melts cleanly to bokeh!)
            grid_col = (146, 174, 156)
            for gx in range(42, w - 24, step):
                _draw_line_aa(out, (gx, int(round(124 * h / 1920.0))), (gx, h - 44), grid_col, 1.1, 0.34)
            for gy in range(int(round(132 * h / 1920.0)), h - 40, step):
                _draw_line_aa(out, (30, gy), (w - 30, gy), grid_col, 1.1, 0.34)
            # Crisp architectural '+' crosshairs & miniature gold diamond stars at intersections
            cross_col = (52, 118, 90)
            tick = max(4, int(round(6 * scale_ref)))
            for idx_y, gy in enumerate(range(int(round(132 * h / 1920.0)), h - 40, step)):
                for idx_x, gx in enumerate(range(42, w - 24, step)):
                    if (idx_x + idx_y) % 2 == 0:
                        _draw_line_aa(out, (gx - tick, gy), (gx + tick, gy), cross_col, 1.6, 0.62)
                        _draw_line_aa(out, (gx, gy - tick), (gx, gy + tick), cross_col, 1.6, 0.62)
                    else:
                        _draw_vector_sparkle(out, gx, gy, 5.5 * scale_ref, (206, 154, 46), 0.72)
            _draw_rect_stroke(out, 28, 122, w - 56, h - 164, (28, 106, 76), 3, 0.56)
            _draw_rect_stroke(out, 38, 132, w - 76, h - 184, (208, 156, 44), 2, 0.68)
            return out

        if style == "tartan":
            # Crisp high-definition Scottish holiday giftwrap plaid (clearly sharp at 0s -> melts into painterly bokeh!)
            bg = np.full((h, w, 3), [250.0, 243.0, 229.0], dtype=np.float32)
            yy, xx = np.mgrid[0:h, 0:w]
            period = max(96, int(round(156 * min(w, h) / 1080.0)))
            bw = int(round(period * 0.36))
            bx = ((xx % period) < bw).astype(np.float32)[:, :, None]
            by = ((yy % period) < bw).astype(np.float32)[:, :, None]
            pine = np.array([18.0, 96.0, 72.0], dtype=np.float32)
            bg = bg * (1.0 - bx * 0.21) + pine * (bx * 0.21)
            bg = bg * (1.0 - by * 0.21) + pine * (by * 0.21)
            r1, r2 = int(round(period * 0.525)), int(round(period * 0.602))
            rx = ((((xx + r1) % period) < 6) | (((xx + r2) % period) < 6)).astype(np.float32)[:, :, None]
            ry = ((((yy + r1) % period) < 6) | (((yy + r2) % period) < 6)).astype(np.float32)[:, :, None]
            berry = np.array([196.0, 38.0, 52.0], dtype=np.float32)
            rm = np.maximum(rx, ry)
            bg = bg * (1.0 - rm * 0.30) + berry * (rm * 0.30)
            g1 = int(round(period * 0.166))
            gx = (((xx + g1) % period) < 5).astype(np.float32)[:, :, None]
            gy = (((yy + g1) % period) < 5).astype(np.float32)[:, :, None]
            gold = np.array([216.0, 160.0, 42.0], dtype=np.float32)
            gm = np.maximum(gx, gy)
            bg = bg * (1.0 - gm * 0.34) + gold * (gm * 0.34)
            twill = (((xx + yy) % 4) == 0).astype(np.float32)[:, :, None] * -6.0
            rng = np.random.default_rng(1225)
            grain = rng.normal(0.0, 2.2, size=(h, w, 1)).astype(np.float32)
            out = np.clip(bg + twill + grain, 0.0, 255.0).astype(np.uint8)
            _draw_rect_stroke(out, 28, 122, w - 56, h - 164, (20, 94, 68), 3, 0.54)
            _draw_rect_stroke(out, 38, 132, w - 76, h - 184, (214, 156, 42), 2, 0.72)
            return out

        if style == "bokeh":
            # Deep cozy forest-slate winter night with warm f/1.4 Christmas tree & fireplace optical bokeh rings
            top = np.array([22.0, 44.0, 40.0], dtype=np.float32)
            mid = np.array([13.0, 27.0, 30.0], dtype=np.float32)
            bot = np.array([9.0, 17.0, 22.0], dtype=np.float32)
            bg = np.where(
                v[:, :, None] < 0.48,
                top * (1.0 - v[:, :, None] / 0.48) + mid * (v[:, :, None] / 0.48),
                mid * (1.0 - (v[:, :, None] - 0.48) / 0.52) + bot * ((v[:, :, None] - 0.48) / 0.52),
            )
            d_top = ((u - 0.5) / 0.65) ** 2 + ((v - 0.14) / 0.28) ** 2
            d_bot = ((u - 0.5) / 0.72) ** 2 + ((v - 0.90) / 0.25) ** 2
            bg = bg + np.exp(-d_top * 1.4)[:, :, None] * np.array([44.0, 34.0, 16.0], dtype=np.float32)
            bg = bg + np.exp(-d_bot * 1.6)[:, :, None] * np.array([34.0, 26.0, 14.0], dtype=np.float32)
            rng = np.random.default_rng(202612)
            palette = [(255, 214, 122), (255, 236, 176), (255, 178, 92), (72, 204, 152), (238, 86, 102), (160, 224, 255)]
            weights = [0.34, 0.26, 0.16, 0.10, 0.08, 0.06]
            bokeh_layer = np.zeros((h, w, 3), dtype=np.float32)
            scale_ref = min(w, h) / 1080.0
            for layer_scale, count, alpha_range in [(1.0, 26, (0.12, 0.24)), (0.58, 38, (0.16, 0.32)), (0.28, 44, (0.24, 0.44))]:
                for _ in range(count):
                    if rng.random() < 0.72:
                        zone = int(rng.integers(0, 4))
                        if zone == 0:
                            cx, cy = rng.uniform(0, w), rng.uniform(40, h * 0.26)
                        elif zone == 1:
                            cx, cy = rng.uniform(0, w), rng.uniform(h * 0.78, h - 30)
                        elif zone == 2:
                            cx, cy = rng.uniform(0, w * 0.18), rng.uniform(h * 0.18, h * 0.85)
                        else:
                            cx, cy = rng.uniform(w * 0.82, w), rng.uniform(h * 0.18, h * 0.85)
                    else:
                        cx, cy = rng.uniform(0, w), rng.uniform(0, h)
                    rad = max(8, int(round(rng.uniform(36, 118) * layer_scale * scale_ref)))
                    col = np.array(palette[int(rng.choice(len(palette), p=weights))], dtype=np.float32)
                    al = float(rng.uniform(*alpha_range))
                    x0, y0 = max(0, int(cx) - rad - 4), max(0, int(cy) - rad - 4)
                    x1, y1 = min(w, int(cx) + rad + 5), min(h, int(cy) + rad + 5)
                    if x1 <= x0 or y1 <= y0:
                        continue
                    yy, xx = np.mgrid[y0:y1, x0:x1]
                    rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / max(1.0, float(rad))
                    disc = np.clip((1.0 - rr) * 4.5, 0.0, 1.0) * 0.62
                    rim = np.exp(-((rr - 0.86) / 0.12) ** 2) * 0.48
                    mask = np.clip(disc + rim, 0.0, 1.0) * al
                    bokeh_layer[y0:y1, x0:x1] += mask[:, :, None] * col[None, None, :]
            if HAS_CV2:
                bokeh_layer = cv2.GaussianBlur(bokeh_layer, (0, 0), sigmaX=4.2)
            out = np.clip(bg + bokeh_layer, 0.0, 255.0).astype(np.uint8)
            _draw_rect_stroke(out, 36, 128, w - 72, h - 188, (255, 224, 150), 2, 0.34)
            _draw_rect_stroke(out, 46, 138, w - 92, h - 208, (255, 224, 150), 1, 0.18)
            return out

        if style == "aurora":
            # Arctic northern lights emerald/cyan/violet ribbons + starlight
            c_top = np.array([12.0, 28.0, 56.0], dtype=np.float32)
            c_mid = np.array([14.0, 62.0, 78.0], dtype=np.float32)
            c_bot = np.array([26.0, 20.0, 60.0], dtype=np.float32)
            bg = np.where(
                v[:, :, None] < 0.48,
                c_top * (1.0 - v[:, :, None] / 0.48) + c_mid * (v[:, :, None] / 0.48),
                c_mid * (1.0 - (v[:, :, None] - 0.48) / 0.52) + c_bot * ((v[:, :, None] - 0.48) / 0.52),
            )
            w1 = np.exp(-(((v - 0.18 - 0.10 * np.sin(u * 5.2 + 0.3)) / 0.11) ** 2))[:, :, None]
            w2 = np.exp(-(((v - 0.42 + 0.08 * np.cos(u * 4.0 - 0.6)) / 0.14) ** 2))[:, :, None]
            w3 = np.exp(-(((v - 0.84 - 0.07 * np.sin(u * 3.6 + 1.2)) / 0.12) ** 2))[:, :, None]
            bg = bg + w1 * np.array([34.0, 158.0, 134.0], dtype=np.float32) * 0.62
            bg = bg + w2 * np.array([48.0, 128.0, 176.0], dtype=np.float32) * 0.42
            bg = bg + w3 * np.array([112.0, 74.0, 186.0], dtype=np.float32) * 0.58
            out = np.clip(bg, 0.0, 255.0).astype(np.uint8)
            rng = np.random.default_rng(7725)
            for _ in range(85):
                _draw_circle_aa(out, int(rng.integers(12, w - 12)), int(rng.integers(60, h - 24)), float(rng.uniform(0.9, 2.2)), (228, 252, 255), None, 1.0, float(rng.uniform(0.3, 0.85)))
            _draw_rect_stroke(out, 32, 126, w - 64, h - 172, (164, 244, 255), 2, 0.28)
            return out

        # midnight (Deep winter night blue + warm skylight + starfield)
        top = np.array([16.0, 32.0, 68.0], dtype=np.float32)
        bot = np.array([7.0, 13.0, 30.0], dtype=np.float32)
        bg = top[None, None, :] * (1.0 - v[:, :, None]) + bot[None, None, :] * v[:, :, None]
        d2 = ((u - 0.5) / 0.55) ** 2 + ((v - 0.22) / 0.42) ** 2
        glow = np.exp(-d2 * 1.4)[:, :, None] * np.array([32.0, 38.0, 56.0], dtype=np.float32)
        out = np.clip(bg + glow, 0.0, 255.0).astype(np.uint8)
        rng = np.random.default_rng(1225)
        for _ in range(95):
            col = (255, 246, 214) if rng.random() < 0.45 else (210, 232, 255)
            _draw_circle_aa(out, int(rng.integers(12, w - 12)), int(rng.integers(60, h - 24)), float(rng.uniform(1.0, 2.4)), col, None, 1.0, float(rng.uniform(0.35, 0.85)))
        return out

    def _build_bg_blurred(self, sharp_bg: np.ndarray) -> np.ndarray:
        """Precompute dramatic f/1.2 shallow-DOF optical blur + depth shadow separation + soft perimeter bokeh ONCE."""
        h, w = sharp_bg.shape[:2]
        scale_ref = min(w, h) / 1080.0
        sigma = max(12.0, 29.0 * scale_ref)
        if HAS_CV2:
            blurred = cv2.GaussianBlur(sharp_bg, (0, 0), sigmaX=sigma, sigmaY=sigma).astype(np.float32)
        else:
            pil_b = Image.fromarray(sharp_bg, mode="RGB").filter(ImageFilter.GaussianBlur(radius=sigma))
            blurred = np.asarray(pil_b, dtype=np.float32)
        # Dramatic studio depth-separation falloff so bright sharp foreground photo pops unmistakably!
        u = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
        v = np.linspace(-1.0, 1.0, h, dtype=np.float32)[:, None]
        r2 = np.clip(u * u * 0.80 + v * v * 0.90, 0.0, 1.5)
        is_light = bool(self.theme.get("textDark", False))
        # Pull background gently darker & warmer behind the foreground plane (~0.90 center -> ~0.77 outer margins)
        vig = (0.91 - 0.145 * (r2 / 1.5)) if is_light else (0.88 - 0.22 * (r2 / 1.5))
        out = blurred * vig[:, :, None]

        # Bloom large soft f/1.2 optical bokeh circles in outer margins when out of focus
        rng = np.random.default_rng(202699)
        bokeh_cols = [(255, 244, 214), (255, 224, 148), (218, 242, 232), (255, 216, 218)] if is_light else [(255, 224, 142), (168, 232, 255), (255, 136, 146), (112, 232, 188)]
        b_layer = np.zeros((h, w, 3), dtype=np.float32)
        for i in range(28):
            zone = i % 4
            if zone == 0:
                cx, cy = rng.uniform(0, w), rng.uniform(40, h * 0.24)
            elif zone == 1:
                cx, cy = rng.uniform(0, w), rng.uniform(h * 0.78, h - 20)
            elif zone == 2:
                cx, cy = rng.uniform(0, w * 0.18), rng.uniform(h * 0.18, h * 0.85)
            else:
                cx, cy = rng.uniform(w * 0.82, w), rng.uniform(h * 0.18, h * 0.85)
            rad = max(24, int(round(rng.uniform(46, 118) * scale_ref)))
            col = np.array(bokeh_cols[i % len(bokeh_cols)], dtype=np.float32)
            x0, y0 = max(0, int(cx) - rad), max(0, int(cy) - rad)
            x1, y1 = min(w, int(cx) + rad), min(h, int(cy) + rad)
            if x1 <= x0 or y1 <= y0:
                continue
            yy, xx = np.mgrid[y0:y1, x0:x1]
            rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / float(rad)
            disc = np.clip(1.0 - rr * rr, 0.0, 1.0) ** 1.6
            gain = 0.24 if is_light else 0.26
            b_layer[y0:y1, x0:x1] += disc[:, :, None] * col[None, None, :] * gain
        if is_light:
            # Blend soft pastel bokeh gently without blowing out highlights
            out = out * 0.88 + np.clip(out + b_layer * 0.55, 0.0, 255.0) * 0.12 + b_layer * 0.22
        else:
            out = out + b_layer
        return np.clip(out, 0.0, 255.0).astype(np.uint8)

    @staticmethod
    def _build_drop_shadow(w_px: int, h_px: int, blur_logical: int, off_y_logical: int, opacity: float) -> tuple[np.ndarray, int]:
        blur_px = int(round(blur_logical * 1.4))
        pad = blur_px * 2
        off_y = int(round(off_y_logical * 2))
        im = Image.new("RGBA", (w_px + pad * 2, h_px + pad * 2 + off_y), (0, 0, 0, 0))
        ImageDraw.Draw(im).rectangle([pad, pad + off_y, pad + w_px, pad + off_y + h_px], fill=(10, 6, 12, int(255 * opacity)))
        return np.asarray(im.filter(ImageFilter.GaussianBlur(radius=blur_px)), dtype=np.uint8), pad

    def _compute_layout(self) -> dict[str, Any]:
        W, H = self.W, self.H
        img_aspect = self.analysis["aspect"]
        mode = self.cfg.get("mode", "xmas")
        is_polaroid = mode == "polaroid"
        is_tall = H > W * 1.2

        pad_top = RULER + (126.0 if is_tall else 94.0)
        pad_bottom = (144.0 if is_tall else 96.0) + (48.0 if is_polaroid else 0.0)
        pad_side = RULER + max(36.0, min(82.0, W * 0.085))
        avail_w = max(160.0, W - pad_side * 2.0)
        avail_h = max(160.0, H - pad_top - pad_bottom)
        if avail_w / avail_h > img_aspect:
            ph = avail_h
            pw = ph * img_aspect
        else:
            pw = avail_w
            ph = pw / img_aspect

        px, py = round((W - pw) / 2.0), round(pad_top + (avail_h - ph) * 0.45)
        pw, ph = round(pw), round(ph)
        card_pad_x = round(max(15.0, pw * 0.044)) if is_polaroid else 0
        card_pad_top = round(max(15.0, pw * 0.044)) if is_polaroid else 0
        card_pad_bot = round(max(66.0, ph * 0.145)) if is_polaroid else 0
        return {
            "photo": {"x": float(px), "y": float(py), "w": float(pw), "h": float(ph)},
            "card": {"x": float(px - card_pad_x), "y": float(py - card_pad_top), "w": float(pw + card_pad_x * 2), "h": float(ph + card_pad_top + card_pad_bot)},
            "focalX": float(px) + self.analysis["focal"]["nx"] * float(pw),
            "focalY": float(py) + self.analysis["focal"]["ny"] * float(ph),
        }

    def _init_holiday_atmosphere(self) -> None:
        r_atmo = ParkMillerRNG(int(self.cfg.get("seed", 20261225)) + 77)
        b_cols = self.theme["bokehColors"]
        # 24 rich floating warm fairy-light bokeh orbs
        self.bokeh_orbs = []
        for i in range(24):
            self.bokeh_orbs.append({
                "x0": r_atmo.rand(0.02, 0.98) * self.vid_w,
                "y0": r_atmo.rand(0.04, 0.96) * self.vid_h,
                "r": int(round(r_atmo.rand(32.0, 82.0))),
                "col": b_cols[i % len(b_cols)],
                "phase": r_atmo.rand(0.0, math.tau),
                "speed": r_atmo.rand(0.45, 1.35),
                "amp_x": r_atmo.rand(14.0, 42.0),
                "amp_y": r_atmo.rand(12.0, 32.0),
                "base_a": r_atmo.rand(0.24, 0.50),
            })

        # 48 multi-depth snowflakes (bigger crisp 6-spoke ice crystals + soft snow puffs)
        self.snowflakes = []
        for i in range(48):
            is_crystal = (i % 3 != 2)
            self.snowflakes.append({
                "x0": r_atmo.rand(0.0, 1.0) * self.vid_w,
                "y0": r_atmo.rand(0.0, 1.0) * self.vid_h,
                "vy": r_atmo.rand(42.0, 112.0) if not is_crystal else r_atmo.rand(34.0, 74.0),
                "sway_f": r_atmo.rand(0.6, 1.8),
                "sway_a": r_atmo.rand(16.0, 44.0),
                "phase": r_atmo.rand(0.0, math.tau),
                "size": r_atmo.rand(11.0, 22.0) if is_crystal else r_atmo.rand(3.0, 6.8),
                "rot_v": r_atmo.rand(-0.9, 0.9),
                "crystal": is_crystal,
                "alpha": r_atmo.rand(0.55, 0.92),
            })

        # 12 subtle foreground edge snowflakes (strictly outer left/right margins for 3D depth)
        self.fg_snow = []
        for i in range(12):
            on_left = (i % 2 == 0)
            self.fg_snow.append({
                "x0": r_atmo.rand(0.01, 0.13) * self.vid_w if on_left else r_atmo.rand(0.87, 0.99) * self.vid_w,
                "y0": r_atmo.rand(0.0, 1.0) * self.vid_h,
                "vy": r_atmo.rand(78.0, 138.0),
                "sway_f": r_atmo.rand(0.8, 1.6),
                "sway_a": r_atmo.rand(10.0, 22.0),
                "phase": r_atmo.rand(0.0, math.tau),
                "size": r_atmo.rand(13.0, 20.0),
                "rot_v": r_atmo.rand(-1.1, 1.1),
            })

        # Pre-render high-craft 4x supersampled die-cut Christmas decorations ONCE
        self.pine_garland, raw_bulbs = xst.build_top_pine_garland(self.vid_w)
        self.garland_bulbs = [{"x": bx, "y": by, "col": bcol, "phase": idx * 0.78} for idx, (bx, by, bcol) in enumerate(raw_bulbs)]

        scale_ref = min(self.vid_w, self.vid_h) / 1080.0
        self.tree_sticker = xst.build_christmas_tree_sticker(int(round(198 * scale_ref)))
        self.gift_sticker = xst.build_gift_and_candycane_sticker(int(round(172 * scale_ref)))
        self.crown_bow = xst.build_frame_crown_bow(int(round(188 * scale_ref)))
        self.holly_sprig = xst.build_holly_sprig_sticker(int(round(124 * scale_ref)))
        self.bauble_sticker = xst.build_hanging_ornament_bauble(int(round(78 * scale_ref)))
        self.candycane_rim_px = 12
        self.candycane_border = xst.build_candycane_frame_border(self.pw_px, self.ph_px, self.candycane_rim_px)
        self.snow_cap = xst.build_snow_frosting_cap(self.pw_px)

        # Deterministic 3D metallic holiday confetti ribbons erupting from outer perimeter on climax beat drop
        conf_colors = [(248, 206, 84), (255, 234, 150), (224, 42, 56), (22, 146, 102), (255, 250, 240), (114, 188, 224)]
        self.confetti: list[dict[str, Any]] = []
        for i in range(84):
            on_left = (i % 2 == 0)
            origin_x = self.vid_w * (r_atmo.rand(0.06, 0.28) if on_left else r_atmo.rand(0.72, 0.94))
            origin_y = self.vid_h * r_atmo.rand(0.18, 0.62)
            out_dir = -1.0 if on_left else 1.0
            vx = out_dir * r_atmo.rand(180.0, 620.0) * scale_ref
            vy = -r_atmo.rand(260.0, 740.0) * scale_ref
            self.confetti.append({
                "x0": origin_x, "y0": origin_y, "vx": vx, "vy": vy,
                "g": r_atmo.rand(440.0, 700.0) * scale_ref,
                "drag": r_atmo.rand(1.2, 2.3),
                "rot0": r_atmo.rand(0.0, math.tau),
                "rot_v": r_atmo.rand(-9.0, 9.0),
                "flip_v": r_atmo.rand(5.0, 12.5),
                "phase": r_atmo.rand(0.0, math.tau),
                "w": r_atmo.rand(10.0, 21.0) * scale_ref,
                "h": r_atmo.rand(6.0, 13.0) * scale_ref,
                "col": conf_colors[i % len(conf_colors)],
                "sway": r_atmo.rand(18.0, 44.0) * scale_ref,
            })

    def _build_stage_mask(self, poly_full: list[tuple[float, float]]) -> np.ndarray:
        sh, sw = self.stage_sy1 - self.stage_sy0, self.stage_sx1 - self.stage_sx0
        poly_loc = np.array([[int(round(px - self.stage_sx0)), int(round(py - self.stage_sy0))] for px, py in poly_full], dtype=np.int32)
        mask = np.zeros((sh, sw), dtype=np.uint8)
        if HAS_CV2:
            cv2.fillPoly(mask, [poly_loc], 255)
        else:
            m_im = Image.new("L", (sw, sh), 0)
            ImageDraw.Draw(m_im).polygon([tuple(p) for p in poly_loc], fill=255)
            mask = np.asarray(m_im, dtype=np.uint8)
        return mask > 127

    # ------------------------------------------------------------------ Simulation & Choreography

    def start_run(self) -> None:
        self.prng.reset(int(self.cfg.get("seed", 20261225)))
        self.time = 0.0
        self.started = True
        self.complete = False
        self.flocking = False
        self.end_time = 0.0
        self.next_id = 0
        self.cursors: list[dict[str, Any]] = []
        self.tasks: list[dict[str, Any]] = []
        self.done_count = 0
        self.wait_count = 0
        self.spawn_cooldown = 0.0
        self.sfx_flags = {"vector": False, "peak": False}

        self.rulers = {"want": 0, "t": 0.0, "lastNeed": -10.0}
        self.guides: list[dict[str, Any]] = []
        self.artboard: dict[str, Any] = {"vis": False, "draw": None, "styled": False}
        self.pixel_blocks: list[dict[str, Any]] = []
        self.contours: list[dict[str, Any]] = []
        self.tiles: list[dict[str, Any]] = []
        self.swatches: list[dict[str, Any]] = []
        self.texts: list[dict[str, Any]] = []
        self.zoom_cards: list[dict[str, Any]] = []
        self.outer_nodes: list[dict[str, Any]] = []
        self.vector_scan = {"active": False, "y": 0.0, "alpha": 0.0}
        self.track_alpha = 0.0
        self.grade_sweep = {"active": False, "progress": 0.0, "done": False}
        self.final_blend = 0.0
        self.bg_blur_t = 0.0
        self.phase_code = "01 // XMAS GRID"
        self.reveal_buf.fill(0)
        self.reveal_mask.fill(False)

        self._build_choreography()
        for i in range(20):
            left = (i % 2 == 0)
            cx = (-36.0 - self.prng.rand(0.0, 150.0)) if left else (self.W + 36.0 + self.prng.rand(0.0, 150.0))
            c = self._make_cursor(cx, self.prng.rand(0.08, 0.92) * self.H, home=(i < 12))
            c["follow"] = True
            self.cursors.append(c)
        self.intro_hold = 0.42

    def _build_choreography(self) -> None:
        L, P, A = self.layout, self.layout["photo"], self.analysis
        mode = self.cfg.get("mode", "xmas")
        tasks: list[dict[str, Any]] = []
        tid = 0

        def mk(phase: int, start_at: float, spec: dict[str, Any], deps: list[dict[str, Any]] | None = None) -> dict[str, Any]:
            nonlocal tid
            t = {"id": tid, "phase": phase, "startAt": start_at, "spec": spec, "deps": deps or [], "state": "wait", "doneAt": 0.0}
            tid += 1
            tasks.append(t)
            return t

        # Holiday countdown perimeter ornament baubles (cleanly spaced away from crown bow & holly sprig)
        self.outer_nodes = [
            {"side": "top", "t": 0.24, "off": -24.0, "kind": "text", "label": "12"},
            {"side": "top", "t": 0.78, "off": -24.0, "kind": "text", "label": "24"},
            {"side": "right", "t": 0.24, "off": 24.0, "kind": "text", "label": "25"},
            {"side": "right", "t": 0.56, "off": 24.0, "kind": "sparkle", "label": ""},
            {"side": "left", "t": 0.46, "off": -24.0, "kind": "star", "label": ""},
            {"side": "left", "t": 0.78, "off": -24.0, "kind": "snow", "label": ""},
        ]

        t_artboard = mk(1, 0.42, {"type": "artboard"}, [])
        g_v = {"axis": "x", "pos": L["focalX"], "cur": RULER, "op": 1.0, "flash": 0.0, "dragging": False, "vis": False}
        g_h = {"axis": "y", "pos": L["focalY"], "cur": RULER, "op": 1.0, "flash": 0.0, "dragging": False, "vis": False}
        self.guides = [g_v, g_h]
        mk(1, 0.78, {"type": "guide", "g": g_v}, [t_artboard])
        mk(1, 0.88, {"type": "guide", "g": g_h}, [t_artboard])

        self.pixel_blocks = [
            {
                "nx": m["nx"], "ny": m["ny"], "nw": m["nw"], "nh": m["nh"],
                "x": P["x"] + m["nx"] * P["w"], "y": P["y"] + m["ny"] * P["h"],
                "w": m["nw"] * P["w"], "h": m["nh"] * P["h"],
                "rgb": m["rgb"], "hex": m["hex"], "gy": m["gy"],
                "vis": False, "draw": None, "styled": False, "popP": 0.0, "flash": 0.0, "done": False, "idx": idx,
            }
            for idx, m in enumerate(A["pixelGrid"])
        ]
        n_pb = max(1, len(self.pixel_blocks))
        for idx, pb in enumerate(self.pixel_blocks):
            mk(2, ACT_GATES["pixel"] + (idx / float(n_pb)) * 2.35, {"type": "pixel", "pb": pb}, [t_artboard])

        sw_size, sw_gap = 15.0, 7.0
        total_w = len(A["palette"]) * sw_size + max(0, len(A["palette"]) - 1) * sw_gap
        C = L["card"]
        start_x = (C["x"] + C["w"] - (C["w"] - P["w"]) * 0.5 - total_w) if mode == "polaroid" else (P["x"] + P["w"] - total_w)
        start_y = (P["y"] + P["h"] + 26.0) if mode == "polaroid" else (P["y"] + P["h"] + 30.0)
        self.swatches = []
        self.swatch_stamps = []
        sw_px = int(round(sw_size * self.dpr))
        sw_border = (20, 22, 29, 100) if self.theme["textDark"] else (255, 226, 152, 140)
        for idx, p in enumerate(A["palette"]):
            sw = {
                "nx": p["nx"], "ny": p["ny"], "x": start_x + idx * (sw_size + sw_gap), "y": start_y, "w": sw_size, "h": sw_size,
                "rgb": p["rgb"], "hex": p["hex"], "sampleX": P["x"] + p["nx"] * P["w"], "sampleY": P["y"] + p["ny"] * P["h"],
                "vis": False, "styled": False, "done": False,
            }
            self.swatches.append(sw)
            sw_im = Image.new("RGBA", (sw_px, sw_px), (0, 0, 0, 0))
            ImageDraw.Draw(sw_im).rounded_rectangle([0, 0, sw_px - 1, sw_px - 1], radius=int(round(3.5 * self.dpr)), fill=(*p["rgb"], 255), outline=sw_border, width=max(1, int(round(1.1 * self.dpr))))
            self.swatch_stamps.append(np.asarray(sw_im, dtype=np.uint8))
            mk(2, ACT_GATES["pixel"] + 1.1 + idx * 0.28, {"type": "swatch", "sw": sw}, [t_artboard])

        contour_cols = [WHITE, GOLD_BRIGHT, HOLLY_RED]
        self.contours = [
            {
                "pts": [(P["x"] + nx * P["w"], P["y"] + ny * P["h"]) for nx, ny in c["pts"]],
                "color": contour_cols[idx % 3],
                "placed": 0, "edit": False, "done": False, "owner": None, "fade": 1.0,
            }
            for idx, c in enumerate(A["contours"])
        ]
        n_ct = max(1, len(self.contours))
        for idx, ct in enumerate(self.contours):
            mk(3, ACT_GATES["vector"] + 0.15 + (idx / float(n_ct)) * 2.25, {"type": "contour", "ct": ct}, [t_artboard])

        self.tiles = [
            {
                "nx": cell["nx"], "ny": cell["ny"], "nw": cell["nw"], "nh": cell["nh"],
                "x": P["x"] + cell["nx"] * P["w"], "y": P["y"] + cell["ny"] * P["h"],
                "w": cell["nw"] * P["w"], "h": cell["nh"] * P["h"],
                "lx": cell["nx"] * P["w"], "ly": cell["ny"] * P["h"],
                "rgb": cell["rgb"], "depth": cell["depth"], "isFocus": cell["isFocus"],
                "vis": False, "draw": None, "styled": False, "revealP": 0.0, "flash": 0.0, "done": False, "committed": False,
            }
            for cell in A["detailCells"]
        ]
        total_t = len(self.tiles)
        cut_a, cut_b = int(total_t * 0.36), int(total_t * 0.78)
        all_tile_tasks: list[dict[str, Any]] = []
        for idx, tile in enumerate(self.tiles):
            if idx < cut_a:
                all_tile_tasks.append(mk(4, ACT_GATES["waveA"] + (idx / float(max(1, cut_a))) * 1.9, {"type": "tile", "tile": tile, "wave": "A"}, [t_artboard]))
            elif idx < cut_b:
                all_tile_tasks.append(mk(5, ACT_GATES["waveB"] + ((idx - cut_a) / float(max(1, cut_b - cut_a))) * 1.8, {"type": "tile", "tile": tile, "wave": "B"}, [t_artboard]))
            else:
                all_tile_tasks.append(mk(6, ACT_GATES["waveC"] + ((idx - cut_b) / float(max(1, total_t - cut_b))) * 1.55, {"type": "tile", "tile": tile, "wave": "C"}, [t_artboard]))

        # Dual Festive Red-and-Gold Macro Zoom Callout Cards
        self.zoom_cards = []
        self.zoom_crops = []
        size = float(round(clamp(min(self.W, self.H) * 0.195, 92.0, 140.0)))
        size_px = int(round(size * self.dpr))
        for zt in A["zoomTargets"]:
            if zt["corner"] == "tl":
                zx, zy = max(RULER + 12.0, P["x"] - round(size * 0.26)), P["y"] + 48.0
            else:
                zx, zy = min(self.W - size - 12.0, P["x"] + P["w"] - round(size * 0.74)), P["y"] + P["h"] - size - 14.0
            zc = {**zt, "x": zx, "y": zy, "w": size, "h": size, "tx": P["x"] + zt["nx"] * P["w"], "ty": P["y"] + zt["ny"] * P["h"], "vis": False, "popP": 0.0}
            self.zoom_cards.append(zc)
            sw_c = min(A["iw"], A["ih"]) * 0.24
            sx = clamp(zt["nx"] * A["iw"] - sw_c * 0.5, 0.0, max(0.0, A["iw"] - sw_c))
            sy = clamp(zt["ny"] * A["ih"] - sw_c * 0.5, 0.0, max(0.0, A["ih"] - sw_c))
            crop = self.src_img.crop((sx, sy, sx + sw_c, sy + sw_c)).resize((size_px, size_px), Image.Resampling.LANCZOS)
            self.zoom_crops.append(np.asarray(crop, dtype=np.uint8))

        mk(5, ACT_GATES["waveB"] + 0.25, {"type": "zoomCard", "zc": self.zoom_cards[0]}, [t_artboard])
        mk(5, ACT_GATES["waveB"] + 1.05, {"type": "zoomCard", "zc": self.zoom_cards[1]}, [t_artboard])

        t_grade = mk(7, ACT_GATES["grade"], {"type": "grade"}, all_tile_tasks)
        title_text = self.cfg.get("title") or "MERRY & BRIGHT // DEC 25"
        date_str = self.cfg.get("date_str") or datetime.now().strftime("%Y.12.25")
        sub_text = self.cfg.get("subtitle") or f"{A['iw']}×{A['ih']} · NOEL EDITION · {date_str}"
        is_pol = mode == "polaroid"
        dark_text = is_pol or bool(self.theme["textDark"])
        sz_scale = min(1.0, self.W / 500.0)
        cap_main = {
            "role": "capMain", "x": P["x"] + (2.0 if is_pol else 0.0), "y": P["y"] + P["h"] + (26.0 if is_pol else 19.0),
            "text": title_text, "shown": 0, "editing": False, "vis": False, "done": False,
            "family": "sans", "size": (15.0 if is_pol else 13.5) * sz_scale,
            "color": (20, 22, 29, 255) if dark_text else (255, 246, 224, 255),
        }
        cap_sub = {
            "role": "capSub", "x": P["x"] + (2.0 if is_pol else 0.0), "y": P["y"] + P["h"] + (46.0 if is_pol else 37.0),
            "text": sub_text, "shown": 0, "editing": False, "vis": False, "done": False,
            "family": "mono", "size": 9.5 * sz_scale,
            "color": (20, 22, 29, 184) if dark_text else (255, 226, 162, 210),
        }
        self.texts = [cap_main, cap_sub]
        mk(7, ACT_GATES["grade"] + 0.3, {"type": "text", "it": cap_main}, [t_grade])
        mk(7, ACT_GATES["grade"] + 0.55, {"type": "text", "it": cap_sub}, [t_grade])

        self.tasks = tasks
        self.wait_count = len(tasks)

    def _make_cursor(self, x: float, y: float, home: bool = False) -> dict[str, Any]:
        cid = self.next_id
        self.next_id += 1
        fast = self.prng.random() < 0.35
        return {
            "id": cid, "x": x, "y": y, "home": home,
            "name": XMAS_AGENT_NAMES[cid % len(XMAS_AGENT_NAMES)],
            "color": XMAS_AGENT_COLORS[cid % len(XMAS_AGENT_COLORS)],
            "shape": "arrow", "press": 0.0, "task": None, "gen": None, "gen_primed": False, "ov": None,
            "sampleColor": None, "showTag": (cid % 2 == 0), "trail": [],
            "idleFor": 0.0, "leaving": False, "worked": False,
            "vx": 0.0, "vy": 0.0, "angle": 0.0,
            "speed": self.prng.rand(980.0, 1480.0) if fast else self.prng.rand(460.0, 780.0),
            "force": self.prng.rand(3400.0, 5400.0) if fast else self.prng.rand(1200.0, 2300.0),
            "spin": self.prng.rand(2.2, 3.3) if fast else self.prng.rand(1.1, 2.0),
            "swirl": self.prng.rand(-1.0, 1.0), "orbit": self.prng.rand(65.0, 165.0), "follow": False,
        }

    @property
    def phase_tempo(self) -> float:
        spd = float(self.cfg.get("speed", 1.0))
        t = self.time * spd
        if t < ACT_GATES["pixel"]:
            base = 1.75
        elif t < ACT_GATES["vector"]:
            base = 1.65
        elif t < ACT_GATES["waveA"]:
            base = 1.68
        elif t < ACT_GATES["waveB"]:
            base = 1.95
        elif t < ACT_GATES["waveC"]:
            base = 2.65
        else:
            base = 1.55
        return base * spd

    def _available_tasks(self) -> list[dict[str, Any]]:
        st = self.time * float(self.cfg.get("speed", 1.0))
        return [t for t in self.tasks if t["state"] == "wait" and st >= t["startAt"] and all(d["state"] == "done" for d in t["deps"])]

    def _task_anchor(self, t: dict[str, Any]) -> tuple[float, float]:
        s = t["spec"]
        tp = s["type"]
        if tp == "artboard":
            return (self.layout["photo"]["x"], self.layout["photo"]["y"])
        if tp == "guide":
            return (RULER, self.H * 0.4) if s["g"]["axis"] == "x" else (self.W * 0.4, RULER)
        if tp == "pixel":
            return (s["pb"]["x"], s["pb"]["y"])
        if tp == "contour":
            return s["ct"]["pts"][0]
        if tp == "tile":
            return (s["tile"]["x"], s["tile"]["y"])
        if tp == "swatch":
            return (s["sw"]["sampleX"], s["sw"]["sampleY"])
        if tp == "zoomCard":
            return (s["zc"]["tx"], s["zc"]["ty"])
        if tp == "grade":
            return (self.layout["photo"]["x"], self.layout["photo"]["y"])
        if tp == "text":
            return (s["it"]["x"], s["it"]["y"])
        return (self.W * 0.5, self.H * 0.5)

    def _pick_task(self, c: dict[str, Any], avail: list[dict[str, Any]]) -> dict[str, Any] | None:
        best, best_s = None, float("inf")
        cx, cy = c["x"], c["y"]
        for t in avail:
            ax, ay = self._task_anchor(t)
            bonus = -5000.0 if t["spec"]["type"] in ("guide", "zoomCard") else 0.0
            s = t["phase"] * 12000.0 + math.hypot(ax - cx, ay - cy) + bonus
            if s < best_s:
                best_s, best = s, t
        return best

    @staticmethod
    def _set_gen(c: dict[str, Any], gen: Any) -> None:
        c["gen"] = gen
        c["gen_primed"] = False

    @staticmethod
    def _advance_gen(c: dict[str, Any], dt: float) -> bool:
        gen = c.get("gen")
        if gen is None:
            return False
        try:
            if not c.get("gen_primed", False):
                c["gen_primed"] = True
                next(gen)
            else:
                gen.send(dt)
            return False
        except StopIteration:
            return True

    def _commit_tile(self, tile: dict[str, Any]) -> None:
        tile["committed"] = True
        x0 = max(0, int(math.floor(tile["lx"] * self.dpr)) - 1)
        y0 = max(0, int(math.floor(tile["ly"] * self.dpr)) - 1)
        x1 = min(self.pw_px, int(math.ceil((tile["lx"] + tile["w"]) * self.dpr)) + 1)
        y1 = min(self.ph_px, int(math.ceil((tile["ly"] + tile["h"]) * self.dpr)) + 1)
        if x1 > x0 and y1 > y0:
            self.reveal_buf[y0:y1, x0:x1] = self.photo_px[y0:y1, x0:x1]
            self.reveal_mask[y0:y1, x0:x1] = True

    def step(self, dt: float) -> None:
        dt = min(dt, 0.05)
        spd = float(self.cfg.get("speed", 1.0))
        self.time += dt
        st = self.time * spd

        if not self.sfx_flags["vector"] and st >= ACT_GATES["vector"]:
            self.sfx_flags["vector"] = True
            self.vector_scan = {"active": True, "y": 0.0, "alpha": 1.0}
        if not self.sfx_flags["peak"] and st >= ACT_GATES["waveB"]:
            self.sfx_flags["peak"] = True

        if self.vector_scan["active"]:
            self.vector_scan["y"] += dt * 0.9 * spd
            if self.vector_scan["y"] >= 1.0:
                self.vector_scan["alpha"] = max(0.0, self.vector_scan["alpha"] - dt * 2.8)
                if self.vector_scan["alpha"] <= 0.0:
                    self.vector_scan["active"] = False

        active_track = st >= ACT_GATES["vector"] + 0.5 and not self.grade_sweep["active"] and not self.grade_sweep["done"] and not self.complete
        self.track_alpha += ((0.96 if active_track else 0.0) - self.track_alpha) * min(1.0, dt * (4.5 if active_track else 8.0))

        # Smooth dramatic cinema rack-focus (100% crisp textured bg at opening -> f/1.2 deep optical bokeh once foreground appears!)
        if not self.artboard["styled"]:
            target_blur = 0.0
        elif st < ACT_GATES["waveA"]:
            target_blur = 0.92
        elif st < ACT_GATES["grade"]:
            target_blur = 1.0
        else:
            target_blur = 0.95
        self.bg_blur_t += (target_blur - self.bg_blur_t) * min(1.0, dt * 3.2)

        for zc in self.zoom_cards:
            if zc["vis"] and zc["popP"] < 1.0:
                zc["popP"] = min(1.0, zc["popP"] + dt * 3.2 * spd)

        if self.rulers["want"] > 0:
            self.rulers["lastNeed"] = self.time
        rt = 1.0 if (self.time - self.rulers["lastNeed"] < 1.1) else 0.0
        self.rulers["t"] += (rt - self.rulers["t"]) * min(1.0, dt * 8.0)
        if abs(rt - self.rulers["t"]) < 0.002:
            self.rulers["t"] = rt

        for pb in self.pixel_blocks:
            if pb["styled"] and pb["popP"] < 1.0:
                pb["popP"] = min(1.0, pb["popP"] + dt * 4.4 * spd)
            if pb["flash"] > 0.0:
                pb["flash"] = max(0.0, pb["flash"] - dt * 2.8 * spd)

        styled_tiles = 0
        for tile in self.tiles:
            if tile["flash"] > 0.0:
                tile["flash"] = max(0.0, tile["flash"] - dt * 3.0 * spd)
            if tile["styled"]:
                styled_tiles += 1
                if tile["revealP"] < 1.0:
                    tile["revealP"] = min(1.0, tile["revealP"] + dt * 2.9 * spd)
                    if tile["revealP"] >= 1.0 and not tile["committed"]:
                        self._commit_tile(tile)

        tile_done_ratio = styled_tiles / float(len(self.tiles)) if self.tiles else 0.0
        for ct in self.contours:
            if ct["done"] and (tile_done_ratio > 0.52 or self.grade_sweep["active"]):
                ct["fade"] = max(0.0, ct["fade"] - dt * 0.8 * spd)

        for g in self.guides:
            if not g["vis"]:
                continue
            if g["flash"] > 0.0:
                g["flash"] = max(0.0, g["flash"] - dt * 1.8)
            if not g["dragging"] and (self.grade_sweep["active"] or self.complete):
                g["op"] = max(0.0, g["op"] - dt * 1.3)

        self._update_phase_label()

        for c in self.cursors:
            c["trail"].append((c["x"], c["y"]))
            if len(c["trail"]) > 9:
                c["trail"].pop(0)

        if self.intro_hold > 0.0:
            self.intro_hold -= dt * spd
            self._follow_boids(dt, self.cursors, (self.layout["focalX"], self.layout["focalY"]), 0.88)
            if self.intro_hold <= 0.0:
                for c in self.cursors:
                    c["follow"] = False
                    self._set_gen(c, None)
            return

        if not self.flocking and self.started and self.wait_count == 0:
            for c in self.cursors:
                if not c["task"] and not c["follow"] and not c["leaving"]:
                    c["leaving"] = True
                    self._set_gen(c, self._leave(c))
                    c["ov"] = None
                    c["shape"] = "arrow"
            if all(not c["task"] for c in self.cursors) and not self.complete:
                self.complete = True
                self.flocking = True
                self.end_time = self.time

        if self.flocking:
            for c in list(self.cursors):
                if not c["leaving"]:
                    c["leaving"] = True
                    c["follow"] = False
                    self._set_gen(c, self._leave(c))
                if self._advance_gen(c, dt):
                    self.cursors.remove(c)
            return

        avail = self._available_tasks()
        target_cap = 22 if st < ACT_GATES["vector"] else (18 if st < ACT_GATES["waveA"] else (28 if st < ACT_GATES["waveB"] else ((44 if self.cfg.get("density") == "cinema" else 40) if st < ACT_GATES["waveC"] else (24 if st < ACT_GATES["grade"] else 16))))
        want = int(clamp(10 + int(len(avail) * 0.65), 10, target_cap))
        self.spawn_cooldown -= dt
        active_count = sum(1 for c in self.cursors if not c["leaving"])
        busy_count = sum(1 for c in self.cursors if c["task"])
        if active_count < want and len(avail) > (active_count - busy_count) and self.spawn_cooldown <= 0.0:
            left = self.prng.random() < 0.5
            self.cursors.append(self._make_cursor(-36.0 if left else self.W + 36.0, self.prng.rand(0.12, 0.88) * self.H))
            self.spawn_cooldown = 0.032

        for c in self.cursors:
            if c["task"] or c["leaving"] or c["follow"]:
                continue
            t = self._pick_task(c, avail)
            if t is None:
                continue
            avail.remove(t)
            t["state"] = "active"
            self.wait_count -= 1
            c["task"] = t
            c["worked"] = True
            c["idleFor"] = 0.0
            self._set_gen(c, self._run_task(c, t))

        for c in list(self.cursors):
            if c["follow"]:
                continue
            c["press"] = max(0.0, c["press"] - dt * 6.5)
            if c["angle"] != 0.0:
                c["angle"] = 0.0 if abs(c["angle"]) < 0.4 else c["angle"] * (1.0 - min(1.0, dt * 10.0))
            if not c["task"]:
                c["idleFor"] += dt
                if not c["leaving"] and c["idleFor"] > 1.5 and sum(1 for m in self.cursors if not m["leaving"]) > 10 and not c["home"]:
                    c["leaving"] = True
                    self._set_gen(c, self._leave(c))
                if c["gen"] is None:
                    self._set_gen(c, self._idle(c))
            if c["gen"] is not None and self._advance_gen(c, dt):
                if c["task"]:
                    c["task"]["state"] = "done"
                    c["task"]["doneAt"] = self.time
                    self.done_count += 1
                    c["task"] = None
                    c["ov"] = None
                    c["sampleColor"] = None
                    c["shape"] = "arrow"
                self._set_gen(c, None)
                if c["leaving"] and c in self.cursors:
                    self.cursors.remove(c)

    def _update_phase_label(self) -> None:
        st = self.time * float(self.cfg.get("speed", 1.0))
        if self.complete:
            self.phase_code = "06 // MERRY READY"
        elif self.grade_sweep["active"] or st >= ACT_GATES["grade"]:
            self.phase_code = "05 // STARLIGHT SCAN"
        elif st < ACT_GATES["pixel"]:
            self.phase_code = "01 // XMAS GRID"
        elif st < ACT_GATES["vector"]:
            self.phase_code = "02 // PIXEL SNOW"
        elif st < ACT_GATES["waveA"]:
            self.phase_code = "03 // TINSEL MESH"
        elif st < ACT_GATES["waveB"]:
            self.phase_code = "04A // SNOW SYNC"
        elif st < ACT_GATES["waveC"]:
            self.phase_code = "04B // JINGLE SURGE"
        else:
            self.phase_code = "04C // STARLIGHT BLOOM"

    def _follow_boids(self, dt: float, clist: list[dict[str, Any]], target: tuple[float, float], scale: float = 1.0) -> None:
        ox, oy = target
        t = self.time
        R = 145.0 * scale * (1.0 + 0.16 * math.sin(t * 0.6))
        swirl = math.tanh(math.cos(t * 0.14) * 3.0)
        want = []
        for c in clist:
            vx, vy = c["x"] - ox, c["y"] - oy
            d = math.hypot(vx, vy) or 0.01
            nx, ny = vx / d, vy / d
            rr = R * (1.0 + 0.26 * math.sin(3.0 * math.atan2(vy, vx) + t * 0.7)) + (c["orbit"] - 115.0) * 0.55 * scale
            tang = 310.0 * (0.7 + c["spin"] * 0.2) * swirl
            rad = clamp((rr - d) * 4.0, -2400.0, 1400.0)
            far = clamp((d - rr) / 560.0, 0.0, 1.0)
            want.append((-ny * tang + nx * rad - ny * c["swirl"] * 380.0 * far, nx * tang + ny * rad + nx * c["swirl"] * 380.0 * far))
        for i, c in enumerate(clist):
            ax = ay = wsum = 0.0
            for j, q in enumerate(clist):
                if j == i:
                    continue
                d = math.hypot(q["x"] - c["x"], q["y"] - c["y"])
                if d <= 86.0:
                    w = 1.0 - d / 86.0
                    ax += q["vx"] * w
                    ay += q["vy"] * w
                    wsum += w
            fx, fy = want[i]
            if wsum > 0.0:
                fx, fy = fx * 0.7 + (ax / wsum) * 0.3, fy * 0.7 + (ay / wsum) * 0.3
            dist = max(0.0, math.hypot(c["x"] - ox, c["y"] - oy) - 180.0 * scale)
            max_v = c["speed"] * (1.25 + min(3.0, dist / 90.0))
            L_v = math.hypot(fx, fy)
            if L_v > max_v and L_v > 0.0:
                fx, fy = fx * max_v / L_v, fy * max_v / L_v
            gx, gy = (fx - c["vx"]) * 6.0, (fy - c["vy"]) * 6.0
            max_f = c["force"] * (1.4 + min(4.8, dist / 50.0))
            G_v = math.hypot(gx, gy)
            if G_v > max_f and G_v > 0.0:
                gx, gy = gx * max_f / G_v, gy * max_f / G_v
            c["vx"] += gx * dt
            c["vy"] += gy * dt
            c["x"] += c["vx"] * dt
            c["y"] += c["vy"] * dt
        for c in clist:
            if math.hypot(c["vx"], c["vy"]) >= 30.0:
                d_ang = ((((math.degrees(math.atan2(c["vy"], c["vx"])) + 128.0 - c["angle"] + 540.0) % 360.0) + 360.0) % 360.0) - 180.0
                c["angle"] += d_ang * min(1.0, dt * 8.0)
                c["press"] = max(0.0, c["press"] - dt * 6.0)

    def _wait(self, dur: float):
        n = 0.0
        while n < dur:
            n += (yield) * self.phase_tempo

    def _move_to(self, c: dict[str, Any], target: Any, speed: float = 1.0, drag: bool = False, bend: float | None = None, on_step: Any = None):
        get_pt = target if callable(target) else (lambda: target)
        x0, y0 = c["x"], c["y"]
        px0, py0 = get_pt()
        dist = math.hypot(px0 - x0, py0 - y0)
        if dist < 0.6:
            c["x"], c["y"] = px0, py0
            if on_step:
                on_step()
            return
        dur = clamp(0.12 + math.sqrt(dist) * 0.02, 0.14, 0.85) / max(0.05, speed)
        b_coef = bend if bend is not None else ((-1.0 if self.prng.random() < 0.5 else 1.0) * self.prng.rand(0.04, 0.14))
        b_amp = b_coef * min(dist, 500.0)
        t = 0.0
        while t < dur:
            t += (yield) * self.phase_tempo
            k = min(1.0, t / dur)
            e = ease_in_out(k) if (drag or k < 0.15) else ease_out(k)
            px, py = get_pt()
            dx, dy = px - x0, py - y0
            L_v = math.hypot(dx, dy) or 1.0
            off = math.sin(math.pi * e) * b_amp
            c["x"] = x0 + dx * e + (-dy / L_v) * off
            c["y"] = y0 + dy * e + (dx / L_v) * off
            if on_step:
                on_step()
        c["x"], c["y"] = get_pt()
        if on_step:
            on_step()

    def _click(self, c: dict[str, Any]):
        c["press"] = 1.0
        yield from self._wait(0.06)

    def _idle(self, c: dict[str, Any]):
        P = self.layout["photo"]
        while True:
            tx = clamp(P["x"] + self.prng.rand(-65.0, P["w"] + 65.0), 30.0, self.W - 30.0)
            ty = clamp(P["y"] + self.prng.rand(-45.0, P["h"] + 45.0), 30.0, self.H - 30.0)
            yield from self._move_to(c, (tx, ty), speed=0.45)
            w = self.prng.rand(0.25, 0.85)
            while w > 0.0:
                w -= yield

    def _leave(self, c: dict[str, Any]):
        tx = (self.W + 75.0) if (c["x"] > self.W * 0.5) else -75.0
        ty = clamp(c["y"] + self.prng.rand(-60.0, 60.0), 30.0, self.H - 30.0)
        yield from self._move_to(c, (tx, ty), speed=1.05)

    def _run_task(self, c: dict[str, Any], t: dict[str, Any]):
        s = t["spec"]
        tp = s["type"]
        return {
            "artboard": lambda: self._act_artboard(c),
            "guide": lambda: self._act_guide(c, s["g"]),
            "pixel": lambda: self._act_pixel(c, s["pb"]),
            "swatch": lambda: self._act_swatch(c, s["sw"]),
            "contour": lambda: self._act_contour(c, s["ct"]),
            "tile": lambda: self._act_tile(c, s["tile"], s["wave"]),
            "zoomCard": lambda: self._act_zoom_card(c, s["zc"]),
            "grade": lambda: self._act_grade(c),
            "text": lambda: self._act_text(c, s["it"]),
        }.get(tp, lambda: self._wait(0.05))()

    def _act_artboard(self, c: dict[str, Any]):
        self.rulers["want"] += 1
        try:
            box = self.layout["card"] if self.cfg.get("mode") == "polaroid" else self.layout["photo"]
            c["shape"] = "cross"
            yield from self._move_to(c, (box["x"], box["y"]), speed=1.2)
            c["press"] = 1.0
            self.artboard["vis"] = True
            self.artboard["draw"] = {"x": box["x"], "y": box["y"], "w": 0.0, "h": 0.0}
            c["ov"] = lambda: [{"t": "box", "b": self.artboard["draw"] or box, "color": "gold", "handles": True, "rulerLines": True, "badge": f"{int(round((self.artboard['draw'] or box)['w']))} × {int(round((self.artboard['draw'] or box)['h']))}"}]
            yield from self._move_to(c, (box["x"] + box["w"], box["y"] + box["h"]), speed=0.78, drag=True, bend=0.0, on_step=lambda: self.artboard.__setitem__("draw", {"x": box["x"], "y": box["y"], "w": max(0.0, c["x"] - box["x"]), "h": max(0.0, c["y"] - box["y"])}))
            self.artboard["draw"] = None
            self.artboard["styled"] = True
            c["shape"] = "arrow"
            yield from self._wait(0.24)
            c["ov"] = None
        finally:
            self.rulers["want"] -= 1

    def _act_guide(self, c: dict[str, Any], g: dict[str, Any]):
        self.rulers["want"] += 1
        try:
            P = self.layout["photo"]
            pt_from = (RULER * 0.5, clamp(P["y"] + P["h"] * self.prng.rand(0.25, 0.65), 40.0, self.H - 40.0)) if g["axis"] == "x" else (clamp(P["x"] + P["w"] * self.prng.rand(0.25, 0.65), 40.0, self.W - 40.0), RULER * 0.5)
            c["shape"] = "arrow"
            yield from self._move_to(c, pt_from, speed=1.15)
            while self.rulers["t"] < 0.8:
                yield
            c["press"] = 1.0
            c["shape"] = "ew" if g["axis"] == "x" else "ns"
            g["vis"], g["dragging"], g["op"] = True, True, 1.0
            upd = lambda: g.__setitem__("cur", c["x"] if g["axis"] == "x" else c["y"])
            upd()
            pt_to = (g["pos"], pt_from[1] + 30.0) if g["axis"] == "x" else (pt_from[0] + 24.0, g["pos"])
            yield from self._move_to(c, pt_to, speed=0.68, drag=True, bend=0.0, on_step=upd)
            g["cur"], g["dragging"], g["flash"] = g["pos"], False, 1.0
            c["shape"] = "arrow"
            yield from self._wait(0.24)
        finally:
            self.rulers["want"] -= 1

    def _act_pixel(self, c: dict[str, Any], pb: dict[str, Any]):
        c["shape"] = "cross"
        yield from self._move_to(c, (pb["x"], pb["y"]), speed=1.25)
        c["press"] = 0.9
        pb["vis"], pb["draw"] = True, {"w": 0.0, "h": 0.0}
        show_hex = (pb["idx"] % 6 == 0)
        c["ov"] = lambda: [{"t": "box", "color": "gold", "b": {"x": pb["x"], "y": pb["y"], "w": pb["draw"]["w"] if pb["draw"] else pb["w"], "h": pb["draw"]["h"] if pb["draw"] else pb["h"]}, "handles": True, "rulerLines": False, "badge": pb["hex"] if show_hex else f"{int(round(pb['draw']['w'] if pb['draw'] else pb['w']))} × {int(round(pb['draw']['h'] if pb['draw'] else pb['h']))}"}]
        yield from self._move_to(c, (pb["x"] + pb["w"], pb["y"] + pb["h"]), speed=1.1, drag=True, bend=0.0, on_step=lambda: pb.__setitem__("draw", {"w": max(0.0, c["x"] - pb["x"]), "h": max(0.0, c["y"] - pb["y"])}))
        pb["draw"], pb["styled"], pb["flash"], pb["done"] = None, True, 1.0, True
        c["shape"] = "arrow"
        yield from self._wait(0.12)
        c["ov"] = None

    def _act_swatch(self, c: dict[str, Any], sw: dict[str, Any]):
        c["shape"], c["sampleColor"] = "eyedropper", sw["rgb"]
        yield from self._move_to(c, (sw["sampleX"], sw["sampleY"]), speed=1.15)
        yield from self._click(c)
        yield from self._wait(0.16)
        yield from self._move_to(c, (sw["x"] + sw["w"] * 0.5, sw["y"] + sw["h"] * 0.5), speed=1.15)
        yield from self._click(c)
        sw["vis"], sw["styled"], sw["done"] = True, True, True
        c["sampleColor"], c["shape"] = None, "arrow"
        c["ov"] = lambda: [{"t": "box", "color": "red", "b": {"x": sw["x"], "y": sw["y"], "w": sw["w"], "h": sw["h"]}, "handles": False, "rulerLines": False, "badge": sw["hex"]}]
        yield from self._wait(0.3)
        c["ov"] = None

    def _act_contour(self, c: dict[str, Any], ct: dict[str, Any]):
        c["shape"] = "pen-add"
        yield from self._move_to(c, ct["pts"][0], speed=1.2)
        yield from self._click(c)
        ct["edit"], ct["placed"], ct["owner"], c["shape"] = True, 1, c, "pen"
        for i in range(1, len(ct["pts"])):
            yield from self._move_to(c, ct["pts"][i], speed=1.38, bend=self.prng.rand(-0.025, 0.025))
            c["press"], ct["placed"] = 0.9, i + 1
            yield from self._wait(0.05)
        ct["owner"] = None
        yield from self._wait(0.16)
        ct["edit"], ct["done"] = False, True

    def _act_tile(self, c: dict[str, Any], tile: dict[str, Any], wave: str):
        c["shape"] = "cross"
        is_surge, is_finale = (wave == "B"), (wave == "C")
        yield from self._move_to(c, (tile["x"], tile["y"]), speed=2.2 if is_surge else (1.25 if is_finale else 1.5))
        c["press"], tile["vis"], tile["draw"] = 0.9, True, {"w": 0.0, "h": 0.0}
        show_badge = (tile["w"] >= 36.0) or (is_finale and (c["id"] % 6 == 0))
        c["ov"] = lambda: [{"t": "box", "color": "gold" if is_finale else "pine", "b": {"x": tile["x"], "y": tile["y"], "w": tile["draw"]["w"] if tile["draw"] else tile["w"], "h": tile["draw"]["h"] if tile["draw"] else tile["h"]}, "handles": tile["w"] >= 26.0, "rulerLines": tile["w"] >= 76.0, "badge": f"{int(round(tile['draw']['w'] if tile['draw'] else tile['w']))} × {int(round(tile['draw']['h'] if tile['draw'] else tile['h']))}" if show_badge else None}]
        yield from self._move_to(c, (tile["x"] + tile["w"], tile["y"] + tile["h"]), speed=1.9 if is_surge else (1.05 if is_finale else 1.3), drag=True, bend=0.0, on_step=lambda: tile.__setitem__("draw", {"w": max(0.0, c["x"] - tile["x"]), "h": max(0.0, c["y"] - tile["y"])}))
        tile["draw"], tile["styled"], tile["flash"], c["shape"] = None, True, (1.0 if is_finale else 0.55), "arrow"
        yield from self._wait(0.08 if is_surge else (0.16 if is_finale else 0.12))
        c["ov"], tile["done"] = None, True

    def _act_zoom_card(self, c: dict[str, Any], zc: dict[str, Any]):
        c["shape"] = "cross"
        yield from self._move_to(c, (zc["tx"], zc["ty"]), speed=1.6)
        yield from self._click(c)
        yield from self._move_to(c, (zc["x"] + zc["w"] * 0.5, zc["y"] + zc["h"] * 0.5), speed=1.4, drag=True)
        zc["vis"], zc["popP"], c["shape"] = True, 0.01, "arrow"
        yield from self._wait(0.35)

    def _act_grade(self, c: dict[str, Any]):
        P = self.layout["photo"]
        c["shape"] = "ew"
        yield from self._move_to(c, (P["x"], P["y"] + P["h"] * 0.45), speed=1.2)
        c["press"], self.grade_sweep["active"], self.grade_sweep["progress"] = 1.0, True, 0.0
        c["ov"] = lambda: [{"t": "box", "color": "gold", "b": {"x": P["x"], "y": P["y"], "w": P["w"] * self.grade_sweep["progress"], "h": P["h"]}, "handles": False, "rulerLines": False, "badge": f"STARLIGHT · {int(round(self.grade_sweep['progress'] * 100))}%"}]

        def on_s() -> None:
            prog = clamp((c["x"] - P["x"]) / max(1.0, P["w"]), 0.0, 1.0)
            self.grade_sweep["progress"] = prog
            self.final_blend = prog

        yield from self._move_to(c, (P["x"] + P["w"], P["y"] + P["h"] * 0.45), speed=0.56, drag=True, bend=0.0, on_step=on_s)
        self.grade_sweep["progress"], self.final_blend, self.grade_sweep["done"], c["shape"] = 1.0, 1.0, True, "arrow"
        yield from self._wait(0.18)
        self.grade_sweep["active"], c["ov"] = False, None

    def _act_text(self, c: dict[str, Any], it: dict[str, Any]):
        c["shape"] = "cross"
        yield from self._move_to(c, (it["x"], it["y"]), speed=1.3)
        yield from self._click(c)
        it["vis"], it["editing"], it["shown"], c["shape"] = True, True, 0, "ibeam"
        yield from self._move_to(c, (it["x"] + 26.0, it["y"] + 16.0), speed=1.45)
        n_ch, budget, i = len(it["text"]), 0.0, 0
        while i < n_ch:
            budget += (yield) * self.phase_tempo
            while i < n_ch and budget > 0.0:
                budget -= self.prng.rand(0.024, 0.056) + (0.018 if it["text"][i] == " " else 0.0)
                i += 1
            it["shown"] = i
        yield from self._wait(0.12)
        it["editing"], it["done"], c["shape"] = False, True, "arrow"

    # ------------------------------------------------------------------ Holiday Atmosphere & Frame Rendering

    def _jagged_polygon_px(self, amp: float) -> list[tuple[float, float]]:
        P, d = self.layout["photo"], self.dpr
        if amp <= 0.01:
            return [(P["x"] * d, P["y"] * d), ((P["x"] + P["w"]) * d, P["y"] * d), ((P["x"] + P["w"]) * d, (P["y"] + P["h"]) * d), (P["x"] * d, (P["y"] + P["h"]) * d)]
        return [
            ((P["x"] + (clamp(jx, 0.0, 1.0) + (jx - clamp(jx, 0.0, 1.0)) * amp) * P["w"]) * d,
             (P["y"] + (clamp(jy, 0.0, 1.0) + (jy - clamp(jy, 0.0, 1.0)) * amp) * P["h"]) * d)
            for jx, jy in self.analysis["jagged"]
        ]

    def _render_bg_layer(self, frame: np.ndarray) -> None:
        # 1. Soft drifting fairy-light bokeh orbs (gently toned on light cream/tartan paper)
        t = self.time
        style = self.theme.get("bgStyle", "cream")
        b_scale = float(self.theme.get("bokehScale", 0.35))
        for orb in self.bokeh_orbs:
            ox = orb["x0"] + math.sin(t * orb["speed"] * 0.5 + orb["phase"]) * orb["amp_x"]
            oy = orb["y0"] + math.cos(t * orb["speed"] * 0.4 + orb["phase"]) * orb["amp_y"]
            twinkle = orb["base_a"] * b_scale * (0.72 + 0.28 * math.sin(t * 2.4 + orb["phase"]))
            if twinkle > 0.015:
                glow = self.stamps.radial_glow(orb["col"], orb["r"])
                _add_glow_onto_rgb(frame, glow, int(round(ox - glow.shape[1] * 0.5)), int(round(oy - glow.shape[0] * 0.5)), twinkle)

        # 2. Animated Style-Specific Background Layer (cream/tartan static patterns already baked into bg_gradient!)
        W_px, H_px = self.vid_w, self.vid_h
        if style == "midnight":
            col = self.grid_col_blended
            vx = (self.W * 0.5 + math.sin(t * 0.45) * 14.0) * self.dpr
            vy = (self.H * 0.46 + math.cos(t * 0.35) * 10.0) * self.dpr
            if HAS_CV2:
                th = max(1, int(round(1.05 * self.dpr)))
                ivx, ivy = int(round(vx)), int(round(vy))
                for i in range(11):
                    x = int(round((i / 10.0) * W_px))
                    cv2.line(frame, (ivx, ivy), (x, 0), col, th, cv2.LINE_AA)
                    cv2.line(frame, (ivx, ivy), (x, H_px), col, th, cv2.LINE_AA)
                for j in range(1, 14):
                    y = int(round((j / 14.0) * H_px))
                    cv2.line(frame, (ivx, ivy), (0, y), col, th, cv2.LINE_AA)
                    cv2.line(frame, (ivx, ivy), (W_px, y), col, th, cv2.LINE_AA)
                drift = (t * 0.14) % 1.0
                for k in range(9):
                    frac = ((k + drift) / 9.0) ** 1.65
                    rx0, ry0 = int(round(vx - vx * frac)), int(round(vy - vy * frac))
                    cv2.rectangle(frame, (rx0, ry0), (int(round(rx0 + W_px * frac)), int(round(ry0 + H_px * frac))), col, th, cv2.LINE_AA)
        elif style == "aurora":
            col = self.grid_col_blended
            step = max(84, int(round(132 * min(W_px, H_px) / 1080.0)))
            shift = int(round((t * 14.0) % step))
            if HAS_CV2:
                for k in range(-H_px, W_px + H_px, step):
                    cv2.line(frame, (k + shift, 0), (k + shift + H_px, H_px), col, 1, cv2.LINE_AA)
                    cv2.line(frame, (k - shift, H_px), (k - shift + H_px, 0), col, 1, cv2.LINE_AA)
        elif style == "bokeh":
            for k in range(10):
                sx = 88 + (k * 103) % max(100, W_px - 176)
                sy = 180 + (k * 179) % max(100, H_px - 340)
                if 120 < sx < W_px - 120 and 290 < sy < H_px - 340:
                    sx = 56 if k % 2 == 0 else W_px - 56
                pulse = 0.45 + 0.55 * abs(math.sin(t * 2.6 + k * 1.1))
                _draw_vector_sparkle(frame, sx, sy, 9.0 + 4.0 * pulse, (255, 232, 168), 0.72 * pulse)

        # 3. Falling 3D Parallax Snowflakes behind poster (crisp crystals at opening -> soft optical snow bokeh during rack-focus!)
        snow_pri = self.theme.get("snowPrimary", WHITE)
        snow_sec = self.theme.get("snowSecondary", WHITE)
        is_light_bg = bool(self.theme.get("textDark", False))
        blur_t = clamp(self.bg_blur_t, 0.0, 1.0)
        for sf in self.snowflakes:
            sx = (sf["x0"] + math.sin(t * sf["sway_f"] + sf["phase"]) * sf["sway_a"]) % self.vid_w
            sy = (sf["y0"] + t * sf["vy"]) % self.vid_h
            scol = snow_sec if (sf["phase"] > 3.14) else snow_pri
            al_mult = 1.12 if is_light_bg else 1.0
            if blur_t < 0.35:
                # Sharp optical focus on background snowflakes during opening before foreground emerges
                sharp_a = min(0.95, sf["alpha"] * al_mult * (1.0 - blur_t * 0.45))
                if sf["crystal"]:
                    _draw_vector_snowflake(frame, sx, sy, sf["size"], t * sf["rot_v"] + sf["phase"], scol, 1.6 if is_light_bg else 1.5, sharp_a)
                else:
                    _draw_circle_aa(frame, sx, sy, sf["size"], scol, None, 1.0, sharp_a * 0.88)
            else:
                # Silky out-of-focus snow bokeh discs behind the razor-sharp foreground poster!
                bokeh_r = max(5, int(round(sf["size"] * (0.68 + 0.38 * blur_t))))
                if is_light_bg:
                    # Soft pastel translucent bokeh disc on light cream/tartan paper
                    _draw_circle_aa(frame, sx, sy, bokeh_r * 0.62, scol, None, 1.0, sf["alpha"] * 0.30 * (1.0 - 0.15 * blur_t))
                    _draw_circle_aa(frame, sx, sy, bokeh_r * 0.34, scol, None, 1.0, sf["alpha"] * 0.24)
                else:
                    glow = self.stamps.radial_glow(scol, bokeh_r)
                    _add_glow_onto_rgb(frame, glow, int(round(sx - glow.shape[1] * 0.5)), int(round(sy - glow.shape[0] * 0.5)), sf["alpha"] * 0.48)

    def _render_fg_holiday_decor(self, frame: np.ndarray, fg_dx: int = 0, fg_dy: int = 0, yaw_deg: float = 0.0) -> None:
        """Render Foreground Parallax Layer: top pine garland, glowing bulbs, swaying bauble, corner stickers & margin snow."""
        t = self.time
        scale_ref = min(self.vid_w, self.vid_h) / 1080.0
        beat_pulse = real_beat_pulse(t, decay=0.18)
        top_y = max(-int(round(10 * scale_ref)), fg_dy // 2)

        _blend_rgba_onto_rgb(frame, self.pine_garland, fg_dx, top_y)
        glow_r = max(24, int(round(42 * scale_ref)))
        bulb_r = 9.5 * scale_ref
        for b in self.garland_bulbs:
            tw = 0.56 + 0.44 * math.sin(t * 4.5 + b["phase"]) * (0.68 + 0.32 * beat_pulse)
            glow = self.stamps.radial_glow(b["col"], glow_r)
            gx, gy = b["x"] + fg_dx, b["y"] + 6.0 * scale_ref + top_y
            _add_glow_onto_rgb(frame, glow, int(round(gx - glow.shape[1] * 0.5)), int(round(gy - glow.shape[0] * 0.5)), 0.94 * tw)
            _draw_circle_aa(frame, gx, gy, bulb_r, b["col"], WHITE, 1.3 * scale_ref, 0.98)
            _draw_circle_aa(frame, gx - 3.0 * scale_ref, gy - 3.0 * scale_ref, 2.8 * scale_ref, WHITE, None, 1.0, 0.85)

        bx_anchor = int(round(self.vid_w * 0.91)) + fg_dx
        by_anchor = int(round(62 * scale_ref)) + top_y
        sway_dx = math.sin(t * 1.55) * 9.0 * scale_ref + yaw_deg * 1.1 * scale_ref
        bx_ball = bx_anchor + sway_dx
        by_ball = int(round(178 * scale_ref)) + fg_dy // 2
        _draw_line_aa(frame, (bx_anchor, by_anchor), (bx_ball, by_ball - self.bauble_sticker.shape[0] * 0.38), GOLD_BRIGHT, 2.2 * scale_ref, 0.90)
        _blend_rgba_onto_rgb(frame, self.bauble_sticker, int(round(bx_ball - self.bauble_sticker.shape[1] * 0.5)), int(round(by_ball - self.bauble_sticker.shape[0] * 0.5)))

        if self.vid_h >= self.vid_w:
            tree_y = self.vid_h - self.tree_sticker.shape[0] - int(round(12 * scale_ref)) + fg_dy // 2
            tree_x = int(round(10 * scale_ref)) + fg_dx
            _blend_rgba_onto_rgb(frame, self.tree_sticker, tree_x, tree_y)
            star_glow = self.stamps.radial_glow(GOLD_BRIGHT, max(22, int(round(36 * scale_ref))))
            _add_glow_onto_rgb(frame, star_glow, tree_x + self.tree_sticker.shape[1] // 2 - star_glow.shape[1] // 2, tree_y + int(self.tree_sticker.shape[0] * 0.14) - star_glow.shape[0] // 2, 0.55 + 0.38 * beat_pulse)

            gift_x = self.vid_w - self.gift_sticker.shape[1] - int(round(10 * scale_ref)) + fg_dx
            gift_y = self.vid_h - self.gift_sticker.shape[0] - int(round(14 * scale_ref)) + fg_dy // 2
            _blend_rgba_onto_rgb(frame, self.gift_sticker, gift_x, gift_y)

        fg_pri = self.theme.get("snowPrimary", WHITE)
        fg_sec = self.theme.get("snowSecondary", WHITE)
        for idx_fg, sf in enumerate(self.fg_snow):
            sx = (sf["x0"] + math.sin(t * sf["sway_f"] + sf["phase"]) * sf["sway_a"] + fg_dx * 1.15) % self.vid_w
            sy = (sf["y0"] + t * sf["vy"] + fg_dy * 0.6) % self.vid_h
            _draw_vector_snowflake(frame, sx, sy, sf["size"], t * sf["rot_v"] + sf["phase"], fg_sec if (idx_fg % 3 == 0) else fg_pri, 1.8, 0.78)

    def _draw_confetti_burst(self, frame: np.ndarray, dt_burst: float) -> None:
        if dt_burst <= 0.0:
            return
        # Cleanly fade out confetti before the final ~0.85s hold so ending frame is 100% unobstructed!
        fade = clamp(1.0 - max(0.0, dt_burst - 1.15) / 0.65, 0.0, 1.0)
        if fade <= 0.02:
            return
        h, w = frame.shape[:2]
        for p in self.confetti:
            drag_int = (1.0 - math.exp(-p["drag"] * dt_burst)) / p["drag"]
            x = p["x0"] + p["vx"] * drag_int + math.sin(dt_burst * 4.5 + p["phase"]) * p["sway"] * min(1.0, dt_burst * 0.8)
            y = p["y0"] + p["vy"] * drag_int + 0.5 * p["g"] * (dt_burst ** 1.72)
            if x < -32 or x > w + 32 or y < -32 or y > h + 32:
                continue
            rot = p["rot0"] + p["rot_v"] * dt_burst
            flip = abs(math.cos(p["flip_v"] * dt_burst + p["phase"]))
            rw = p["w"] * 0.5
            rh = max(1.8, p["h"] * 0.5 * (0.24 + 0.76 * flip))
            ca, sa = math.cos(rot), math.sin(rot)
            glint = 0.78 + 0.34 * flip
            col = tuple(int(clamp(c * glint, 0, 255)) for c in p["col"])
            if HAS_CV2:
                pts = np.array([[int(round(x + dx * ca - dy * sa)), int(round(y + dx * sa + dy * ca))] for dx, dy in ((-rw, -rh), (rw, -rh), (rw, rh), (-rw, rh))], dtype=np.int32)
                if fade >= 0.96:
                    cv2.fillConvexPoly(frame, pts, col, cv2.LINE_AA)
                else:
                    x0, y0 = max(0, int(pts[:, 0].min()) - 1), max(0, int(pts[:, 1].min()) - 1)
                    x1, y1 = min(w, int(pts[:, 0].max()) + 2), min(h, int(pts[:, 1].max()) + 2)
                    if x1 > x0 and y1 > y0:
                        patch = frame[y0:y1, x0:x1].copy()
                        cv2.fillConvexPoly(patch, pts - np.array([[x0, y0]], dtype=np.int32), col, cv2.LINE_AA)
                        frame[y0:y1, x0:x1] = cv2.addWeighted(patch, fade, frame[y0:y1, x0:x1], 1.0 - fade, 0)
            else:
                _draw_circle_aa(frame, x, y, max(2.0, rw * 0.65), col, None, 1.0, fade)

    def _blend_shadow_borders(self, frame: np.ndarray) -> None:
        sh_arr, sh_pad = self.shadow_photo
        sx, sy = self.px_px - sh_pad, self.py_px - sh_pad
        sh_h, sh_w = sh_arr.shape[:2]
        _blend_rgba_onto_rgb(frame, sh_arr[:sh_pad, :, :], sx, sy)
        bot_start = sh_pad + self.ph_px
        if bot_start < sh_h:
            _blend_rgba_onto_rgb(frame, sh_arr[bot_start:, :, :], sx, sy + bot_start)
        mid_end = min(sh_h, bot_start)
        _blend_rgba_onto_rgb(frame, sh_arr[sh_pad:mid_end, :sh_pad, :], sx, sy + sh_pad)
        r_start = sh_pad + self.pw_px
        if r_start < sh_w:
            _blend_rgba_onto_rgb(frame, sh_arr[sh_pad:mid_end, r_start:, :], sx + r_start, sy + sh_pad)

    def render_frame(self) -> np.ndarray:
        bw = clamp(self.bg_blur_t, 0.0, 1.0)
        if bw <= 0.005:
            frame = self.bg_gradient.copy()
        elif bw >= 0.995:
            frame = self.bg_gradient_blur.copy()
        elif HAS_CV2:
            frame = cv2.addWeighted(self.bg_gradient_blur, bw, self.bg_gradient, 1.0 - bw, 0)
        else:
            frame = np.clip(self.bg_gradient_blur.astype(np.float32) * bw + self.bg_gradient.astype(np.float32) * (1.0 - bw), 0.0, 255.0).astype(np.uint8)
        motion_mode = str(self.cfg.get("motion", "3d") or "3d").strip().lower()
        self._render_bg_layer(frame)
        if motion_mode == "flat":
            self._render_fg_holiday_decor(frame, 0, 0, 0.0)

        L, P, C, d = self.layout, self.layout["photo"], self.layout["card"], self.dpr
        mode, theme = self.cfg.get("mode", "xmas"), self.theme

        # 1. Top Holiday Telemetry Bar (sits cleanly below pine garland with generous 3D tilt margin)
        if self.artboard["vis"]:
            pct = int(round((self.done_count / float(len(self.tasks))) * 100)) if self.tasks else 0
            mm, ss = int(self.time // 60), self.time % 60.0
            ty = max(RULER + 74.0, P["y"] - 54.0)
            p_bg = theme["pillBg"]
            p_fg = theme["pillFg"]
            pill = self.stamps.render_pill(
                self.phase_code, (*p_bg, 255), p_fg, "mono",
                int(round(8.8 * d)), int(round(7 * d)), int(round(16 * d)), int(round(3 * d)),
                border_rgba=(*GOLD_BRIGHT, 200) if p_bg == HOLLY_RED else None,
            )
            _blend_rgba_onto_rgb(frame, pill, int(round(P["x"] * d)), int(round((ty - 8.0) * d)))

            txt_col = (20, 22, 29, 255) if theme["textDark"] else (255, 240, 204, 255)
            t_stamp = self.stamps.render_text_stamp(f"{pct}% · {mm:02d}:{ss:04.1f}", txt_col, "mono", int(round(8.8 * d)))
            _blend_rgba_onto_rgb(frame, t_stamp, int(round((P["x"] + P["w"]) * d)) - t_stamp.shape[1], int(round(ty * d)) - t_stamp.shape[0] // 2)

        overlay_keep = clamp(1.0 - ease_out(self.final_blend) * 1.15, 0.0, 1.0)
        jagged_amp = clamp(1.0 - ease_out(self.final_blend), 0.0, 1.0)

        # 2. Artboard Shadow & Base
        if self.artboard["vis"]:
            if mode == "polaroid":
                b = self.artboard["draw"] or C
                _draw_rect_alpha(frame, int(round(b["x"] * d)), int(round(b["y"] * d)), int(round(b["w"] * d)), int(round(b["h"] * d)), (252, 247, 238), 1.0 if self.artboard["styled"] else 0.35)
                if self.artboard["styled"]:
                    _draw_rect_alpha(frame, self.px_px, self.py_px, self.pw_px, self.ph_px, (24, 20, 26), 1.0)
            else:
                if self.artboard["styled"]:
                    self._blend_shadow_borders(frame)
                else:
                    b = self.artboard["draw"] or P
                    draft_bg = self.theme.get("artboardDraftBg", (24, 18, 22))
                    draft_al = float(self.theme.get("artboardDraftAlpha", 0.45))
                    _draw_rect_alpha(frame, int(round(b["x"] * d)), int(round(b["y"] * d)), int(round(b["w"] * d)), int(round(b["h"] * d)), draft_bg, draft_al)

        # 3. Photo Reconstruction Stage
        if self.artboard["styled"]:
            sx0, sy0, sx1, sy1 = self.stage_sx0, self.stage_sy0, self.stage_sx1, self.stage_sy1
            ox, oy = self.stage_ox, self.stage_oy
            stage = np.full((sy1 - sy0, sx1 - sx0, 3), (22, 18, 24), dtype=np.uint8)

            gap = 0.0 if self.final_blend > 0.05 else 1.0
            for pb in self.pixel_blocks:
                if not pb["vis"]:
                    continue
                w = pb["draw"]["w"] if pb["draw"] else pb["w"]
                h = pb["draw"]["h"] if pb["draw"] else pb["h"]
                lx, ly = (pb["x"] - P["x"]) * d + ox, (pb["y"] - P["y"]) * d + oy
                if pb["styled"]:
                    sc = 0.88 + 0.12 * ease_out(pb["popP"])
                    rw, rh = max(1.0, (w - gap) * d * sc), max(1.0, (h - gap) * d * sc)
                    rx0, ry0 = int(round(lx + w * d * 0.5 - rw * 0.5)), int(round(ly + h * d * 0.5 - rh * 0.5))
                    _draw_rect_alpha(stage, rx0, ry0, int(round(rw)), int(round(rh)), pb["rgb"], 1.0)
                    if pb["flash"] > 0.02:
                        _draw_rect_stroke(stage, rx0 + 1, ry0 + 1, max(1, int(round(rw)) - 2), max(1, int(round(rh)) - 2), GOLD_BRIGHT, max(1, int(round(1.6 * d))), pb["flash"] * 0.9)
                else:
                    _draw_rect_alpha(stage, int(round(lx)), int(round(ly)), max(1, int(round(w * d))), max(1, int(round(h * d))), GOLD, 0.18)

            if np.any(self.reveal_mask):
                stage[oy : oy + self.ph_px, ox : ox + self.pw_px][self.reveal_mask] = self.reveal_buf[self.reveal_mask]

            for tile in self.tiles:
                if not tile["vis"] or tile["committed"]:
                    continue
                w = tile["draw"]["w"] if tile["draw"] else tile["w"]
                h = tile["draw"]["h"] if tile["draw"] else tile["h"]
                lx, ly = int(round(tile["lx"] * d)), int(round(tile["ly"] * d))
                _draw_rect_alpha(stage, ox + lx, oy + ly, max(1, int(round(w * d))), max(1, int(round(h * d))), tile["rgb"], (0.5 * (1.0 - tile["revealP"])) if tile["styled"] else 0.4)
                if tile["styled"] and tile["revealP"] > 0.0:
                    rh_px = max(1, int(round(tile["h"] * ease_out(tile["revealP"]) * d)))
                    tx0, ty0 = max(0, lx), max(0, ly)
                    tx1, ty1 = min(self.pw_px, lx + int(round(tile["w"] * d)) + 1), min(self.ph_px, ly + rh_px + 1)
                    if tx1 > tx0 and ty1 > ty0:
                        stage[oy + ty0 : oy + ty1, ox + tx0 : ox + tx1] = self.photo_px[ty0:ty1, tx0:tx1]
                if tile["flash"] > 0.05:
                    _draw_rect_stroke(stage, ox + lx, oy + ly, max(1, int(round(tile["w"] * d))), max(1, int(round(tile["h"] * d))), GOLD_BRIGHT if tile["isFocus"] else HOLLY_RED, max(1, int(round(1.1 * d))), tile["flash"] * 0.78)

            # Act 3 Starlight Horizontal Pulse
            if self.vector_scan["active"] and self.vector_scan["alpha"] > 0.01:
                sy_line = oy + int(round(clamp(self.vector_scan["y"], 0.0, 1.0) * self.ph_px))
                y_top = max(oy, sy_line - int(round(28 * d)))
                if sy_line > y_top:
                    ramp = np.linspace(0.0, 0.36 * self.vector_scan["alpha"], sy_line - y_top, dtype=np.float32)[:, None, None]
                    roi = stage[y_top:sy_line, ox : ox + self.pw_px].astype(np.float32)
                    gold_v = np.array(GOLD_BRIGHT, dtype=np.float32)
                    stage[y_top:sy_line, ox : ox + self.pw_px] = np.clip(gold_v * ramp + roi * (1.0 - ramp), 0.0, 255.0).astype(np.uint8)
                _draw_line_aa(stage, (ox, sy_line), (ox + self.pw_px, sy_line), GOLD_BRIGHT, 1.6 * d, self.vector_scan["alpha"] * 0.85)

            # Act 3 Tinsel Vector Contours + Twinkling Miniature Fairy-Light Anchor Bulbs!
            bulb_cycle = [GOLD_BRIGHT, HOLLY_RED, WHITE, (72, 238, 168)]
            for ct_i, ct in enumerate(self.contours):
                if ct["placed"] < 1 or ct["fade"] <= 0.01:
                    continue
                alpha_c = 0.98 if ct["edit"] else ct["fade"] * 0.92
                pts_sub = [((px - P["x"]) * d + ox, (py - P["y"]) * d + oy) for px, py in ct["pts"][: ct["placed"]]]
                if ct["owner"] is not None:
                    pts_sub.append(((ct["owner"]["x"] - P["x"]) * d + ox, (ct["owner"]["y"] - P["y"]) * d + oy))
                if len(pts_sub) >= 2:
                    _draw_polyline_aa(stage, pts_sub, GOLD_BRIGHT if ct["edit"] else ct["color"], (1.8 if ct["edit"] else 1.35) * d, alpha_c)
                if ct["edit"] or ct["fade"] > 0.55:
                    for pt_i, (px, py) in enumerate(pts_sub[: ct["placed"]]):
                        bcol = bulb_cycle[(ct_i + pt_i) % len(bulb_cycle)]
                        fglow = self.stamps.radial_glow(bcol, 13)
                        _add_glow_onto_rgb(stage, fglow, int(round(px - fglow.shape[1] * 0.5)), int(round(py - fglow.shape[0] * 0.5)), alpha_c * 0.85)
                        _draw_circle_aa(stage, px, py, (3.2 if ct["edit"] else 2.4) * d, bcol, WHITE, 1.2 * d, alpha_c)

            # Festive Tracking Constellation Skeleton + Micro Pills
            if self.track_alpha > 0.02 and self.final_blend < 0.99 and len(self.analysis["trackNodes"]) >= 3:
                nodes = [(ox + n["nx"] * self.pw_px, oy + n["ny"] * self.ph_px, n["label"]) for n in self.analysis["trackNodes"]]
                for i in range(1, len(nodes)):
                    _draw_line_aa(stage, (nodes[0][0], nodes[0][1]), (nodes[i][0], nodes[i][1]), HOLLY_RED, 1.2 * d, self.track_alpha)
                    if i < len(nodes) - 1:
                        _draw_line_aa(stage, (nodes[i][0], nodes[i][1]), (nodes[i + 1][0], nodes[i + 1][1]), GOLD, 1.0 * d, self.track_alpha * 0.85)
                for i, (nx, ny, lbl) in enumerate(nodes):
                    _draw_circle_aa(stage, nx, ny, 3.0 * d, WHITE, GOLD if i == 0 else HOLLY_RED, 1.4 * d, self.track_alpha)
                    if i < 4:
                        pill = self.stamps.render_pill(lbl, (206, 28, 42, 238), WHITE, "mono", int(round(7.8 * d)), int(round(4 * d)), int(round(13 * d)), int(round(2.5 * d)), border_rgba=(*GOLD_BRIGHT, 180))
                        px_p = int(clamp(nx + 7 * d, ox + 4 * d, ox + self.pw_px - pill.shape[1] - 4 * d))
                        py_p = int(clamp(ny - 7 * d, oy + 4 * d, oy + self.ph_px - pill.shape[0] - 4 * d))
                        _blend_rgba_onto_rgb(stage, pill, px_p, py_p, self.track_alpha)

            # Act 5 Golden-White Starlight Clarity Sweep -> 100% Complete Original Photo!
            if self.final_blend > 0.0:
                sw_px = int(round(self.pw_px * clamp(self.final_blend, 0.0, 1.0)))
                if sw_px > 0:
                    stage[oy : oy + self.ph_px, ox : ox + min(self.pw_px, sw_px)] = self.photo_px[:, : min(self.pw_px, sw_px)]
                if self.grade_sweep["active"] and self.final_blend < 0.995:
                    scan_x = ox + sw_px
                    gx0, gx1 = max(ox, scan_x - int(round(46 * d))), min(ox + self.pw_px, scan_x + int(round(12 * d)))
                    if gx1 > gx0:
                        xs = np.linspace(0.0, 1.0, gx1 - gx0, dtype=np.float32)
                        alpha_g = np.where(xs < 0.72, (xs / 0.72) * 0.30, 0.30 + ((xs - 0.72) / 0.28) * 0.65)[None, :, None]
                        roi = stage[oy : oy + self.ph_px, gx0:gx1].astype(np.float32)
                        gold_v = np.array(GOLD_BRIGHT, dtype=np.float32)
                        stage[oy : oy + self.ph_px, gx0:gx1] = np.clip(gold_v * alpha_g + roi * (1.0 - alpha_g), 0.0, 255.0).astype(np.uint8)
                    _draw_line_aa(stage, (scan_x, oy), (scan_x, oy + self.ph_px), GOLD, 6.0 * d, 0.45)
                    _draw_line_aa(stage, (scan_x, oy), (scan_x, oy + self.ph_px), WHITE, 2.2 * d, 0.98)
                    # Twinkling starlight sparkles along the clarity scan edge
                    for k in range(6):
                        sy_sp = oy + ((k + 0.5) / 6.0 + 0.06 * math.sin(self.time * 5.0 + k)) * self.ph_px
                        _draw_vector_sparkle(stage, scan_x - 3 * d, sy_sp, (7.0 + 3.5 * math.sin(self.time * 9.0 + k * 1.7)) * d, WHITE, 0.92)

            if mode != "polaroid" and jagged_amp > 0.01:
                poly_full = self.jagged_poly_1 if jagged_amp >= 0.995 else self._jagged_polygon_px(jagged_amp)
                mask_bool = self.jagged_mask_1 if jagged_amp >= 0.995 else self._build_stage_mask(poly_full)
                frame[sy0:sy1, sx0:sx1][mask_bool] = stage[mask_bool]
            else:
                poly_full = self._jagged_polygon_px(0.0)
                frame[self.py_px : self.py_px + self.ph_px, self.px_px : self.px_px + self.pw_px] = stage[oy : oy + self.ph_px, ox : ox + self.pw_px]

            # Festive Candy-Cane Frame Rim (Acts 1-4) -> Luxe Champagne-Gold Gallery Rim (Acts 5-6) + Snow Cap + Crown Bow + Holly Corner!
            if mode != "polaroid":
                if self.final_blend > 0.92:
                    # Clean luxe double champagne-gold & frosted-white gallery border on pristine final photo
                    _draw_rect_stroke(frame, self.px_px - 6, self.py_px - 6, self.pw_px + 12, self.ph_px + 12, GOLD_BRIGHT, 4, 0.95)
                    _draw_rect_stroke(frame, self.px_px - 2, self.py_px - 2, self.pw_px + 4, self.ph_px + 4, WHITE, 2, 0.90)
                else:
                    # Crisp Candy-Cane Striped Rim fading gracefully into gold during Act 5 Clarity Scan
                    cc_alpha = clamp(1.0 - ease_out(self.final_blend) * 1.1, 0.0, 1.0)
                    if cc_alpha > 0.05:
                        _blend_rgba_onto_rgb(frame, self.candycane_border, self.px_px - self.candycane_rim_px, self.py_px - self.candycane_rim_px, cc_alpha * 0.92)
                    b_col = (27, 28, 34) if theme["textDark"] else GOLD_BRIGHT
                    _draw_polyline_aa(frame, poly_full, b_col, 1.8 * d, 0.94, closed=True)

                # Sculpted white snow frosting resting cleanly OUTSIDE the top edge of the photo frame
                _blend_rgba_onto_rgb(frame, self.snow_cap, self.px_px - 10, self.py_px - self.snow_cap.shape[0] + 4, 0.95)

                # Glossy Holly & Berries die-cut corner sprig on upper-left outer corner (zero face overlap)
                _blend_rgba_onto_rgb(frame, self.holly_sprig, self.px_px - int(self.holly_sprig.shape[1] * 0.45), self.py_px - int(self.holly_sprig.shape[0] * 0.48))

                # Big Crimson-Velvet & Gold Gift-Wrap Crown Bow perched cleanly on top snow edge (zero photo overlap)
                bow_x = self.px_px + self.pw_px // 2 - self.crown_bow.shape[1] // 2
                bow_y = self.py_px - int(self.crown_bow.shape[0] * 0.74)
                _blend_rgba_onto_rgb(frame, self.crown_bow, bow_x, bow_y)

                if overlay_keep > 0.01:
                    for nd in self.outer_nodes:
                        if nd["side"] == "top":
                            ex, ey, nx, ny = P["x"] + nd["t"] * P["w"], P["y"], P["x"] + nd["t"] * P["w"], P["y"] + nd["off"]
                        elif nd["side"] == "left":
                            ex, ey, nx, ny = P["x"], P["y"] + nd["t"] * P["h"], P["x"] + nd["off"], P["y"] + nd["t"] * P["h"]
                        else:
                            ex, ey, nx, ny = P["x"] + P["w"], P["y"] + nd["t"] * P["h"], P["x"] + P["w"] + nd["off"], P["y"] + nd["t"] * P["h"]
                        _draw_line_aa(frame, (ex * d, ey * d), (nx * d, ny * d), GOLD, 1.2 * d, overlay_keep)
                        # Tiny golden ornament cap at top of each bauble
                        _draw_rect_alpha(frame, int(round((nx - 2.6) * d)), int(round((ny - 11.2) * d)), int(round(5.2 * d)), int(round(2.8 * d)), GOLD, overlay_keep)
                        _draw_circle_aa(frame, nx * d, ny * d, 9.2 * d, WHITE, HOLLY_RED, 1.5 * d, overlay_keep)
                        if nd["kind"] == "text":
                            st_t = self.stamps.render_text_stamp(nd["label"], (*HOLLY_DARK, 255), "mono", int(round(7.6 * d)))
                            _blend_rgba_onto_rgb(frame, st_t, int(round(nx * d)) - st_t.shape[1] // 2, int(round(ny * d)) - st_t.shape[0] // 2, overlay_keep)
                        elif nd["kind"] == "star":
                            _draw_vector_star5(frame, nx * d, ny * d, 5.2 * d, GOLD, overlay_keep)
                        elif nd["kind"] == "snow":
                            _draw_vector_snowflake(frame, nx * d, ny * d, 5.4 * d, self.time * 0.5, PINE_GREEN, 1.3 * d, overlay_keep)
                        else:
                            _draw_vector_sparkle(frame, nx * d, ny * d, 5.2 * d, HOLLY_RED, overlay_keep)

        # 4. Dual Red-and-Gold Double-Bordered Macro Zoom Callout Cards
        if overlay_keep > 0.01:
            for idx, zc in enumerate(self.zoom_cards):
                if not zc["vis"] or zc["popP"] <= 0.01:
                    continue
                sc = ease_out_back(zc["popP"]) * (0.9 + 0.1 * overlay_keep)
                cx, cy = (zc["x"] + zc["w"] * 0.5) * d, (zc["y"] + zc["h"] * 0.5) * d
                tx, ty = zc["tx"] * d, zc["ty"] * d

                _draw_line_aa(frame, (cx, cy), (tx, ty), GOLD_BRIGHT, 1.5 * d, overlay_keep)
                _draw_circle_aa(frame, tx, ty, 3.4 * d, WHITE, HOLLY_RED, 1.4 * d, overlay_keep)

                zw_px, zh_px = max(4, int(round(zc["w"] * d * sc))), max(4, int(round(zc["h"] * d * sc)))
                zx0, zy0 = int(round(cx - zw_px * 0.5)), int(round(cy - zh_px * 0.5))
                _draw_rect_alpha(frame, zx0 + int(3 * d), zy0 + int(6 * d), zw_px, zh_px, (0, 0, 0), 0.28 * overlay_keep)

                crop = self.zoom_crops[idx]
                crop_s = np.asarray(Image.fromarray(crop).resize((zw_px, zh_px), Image.Resampling.BILINEAR), dtype=np.uint8) if (crop.shape[0] != zh_px or crop.shape[1] != zw_px) else crop
                fx0, fy0, fx1, fy1 = max(0, zx0), max(0, zy0), min(self.vid_w, zx0 + zw_px), min(self.vid_h, zy0 + zh_px)
                if fx1 > fx0 and fy1 > fy0:
                    cs = crop_s[fy0 - zy0 : fy1 - zy0, fx0 - zx0 : fx1 - zx0].astype(np.float32)
                    if overlay_keep >= 0.99:
                        frame[fy0:fy1, fx0:fx1] = cs.astype(np.uint8)
                    else:
                        roi = frame[fy0:fy1, fx0:fx1].astype(np.float32)
                        frame[fy0:fy1, fx0:fx1] = np.clip(cs * overlay_keep + roi * (1.0 - overlay_keep), 0.0, 255.0).astype(np.uint8)

                _draw_line_aa(frame, (cx - 10 * d * sc, cy), (cx + 10 * d * sc, cy), GOLD_BRIGHT, 1.2 * d, 0.72 * overlay_keep)
                _draw_line_aa(frame, (cx, cy - 10 * d * sc), (cx, cy + 10 * d * sc), GOLD_BRIGHT, 1.2 * d, 0.72 * overlay_keep)
                # Double holiday border: outer crimson + inner champagne gold hairline
                card_col = HOLLY_RED if idx == 0 else PINE_GREEN
                _draw_rect_stroke(frame, zx0, zy0, zw_px, zh_px, card_col, max(2, int(round(2.5 * d))), overlay_keep)
                _draw_rect_stroke(frame, zx0 + int(2.5 * d), zy0 + int(2.5 * d), max(2, zw_px - int(5 * d)), max(2, zh_px - int(5 * d)), GOLD_BRIGHT, max(1, int(round(1.0 * d))), overlay_keep * 0.9)
                tag_st = self.stamps.render_pill(zc["tag"], (*card_col, 255), WHITE, "mono", int(round(8.0 * d)), int(round(5 * d)), int(round(14 * d)), 0, border_rgba=(*GOLD_BRIGHT, 210))
                _blend_rgba_onto_rgb(frame, tag_st, zx0 - int(round(1 * d)), zy0 - tag_st.shape[0], overlay_keep)

        # 5. Real 5-Color Swatches + Tiny Festive Gold Star Accent
        for idx, sw in enumerate(self.swatches):
            if not sw["vis"]:
                continue
            _blend_rgba_onto_rgb(frame, self.swatch_stamps[idx], int(round(sw["x"] * d)), int(round(sw["y"] * d)))
        if self.swatches and self.swatches[0]["vis"]:
            _draw_vector_star5(frame, (self.swatches[0]["x"] - 11.0) * d, (self.swatches[0]["y"] + 7.5) * d, 5.0 * d, GOLD, 0.95)

        # 6. Typewriter Festive Captions
        for it in self.texts:
            if not it["vis"]:
                continue
            shown_str = it["text"][: it["shown"]]
            tw_px = 0
            if shown_str:
                ts = self.stamps.render_text_stamp(shown_str, it["color"], it["family"], int(round(it["size"] * d)))
                _blend_rgba_onto_rgb(frame, ts, int(round(it["x"] * d)), int(round(it["y"] * d)))
                tw_px = ts.shape[1]
            if it["editing"] and (int(self.time * 2.8) % 2 == 0):
                _draw_rect_alpha(frame, int(round(it["x"] * d)) + tw_px + int(2 * d), int(round((it["y"] - 1) * d)), int(2 * d), int(14 * d), GOLD_BRIGHT, 1.0)

        # 7. Festive Guides + Rotating Gold/Crimson NOEL LOCK Reticle
        for g in self.guides:
            if not g["vis"] or g["op"] <= 0.01:
                continue
            gw = (1.0 + g["flash"] * 1.1) * d
            if g["axis"] == "x":
                _draw_line_aa(frame, (g["cur"] * d, 0), (g["cur"] * d, self.vid_h), GOLD, gw, g["op"] * 0.78)
            else:
                _draw_line_aa(frame, (0, g["cur"] * d), (self.vid_w, g["cur"] * d), GOLD, gw, g["op"] * 0.78)

        if len(self.guides) == 2 and self.guides[0]["vis"] and self.guides[1]["vis"] and self.guides[0]["op"] > 0.15:
            op = min(self.guides[0]["op"], self.guides[1]["op"]) * 0.95
            fx, fy = L["focalX"] * d, L["focalY"] * d
            r_px, rot0 = 17.0 * d, self.time * 1.1
            for k in range(12):
                a0 = rot0 + (k * math.tau / 12.0)
                a1 = a0 + (math.tau / 22.0)
                _draw_line_aa(frame, (fx + math.cos(a0) * r_px, fy + math.sin(a0) * r_px), (fx + math.cos(a1) * r_px, fy + math.sin(a1) * r_px), GOLD_BRIGHT if (k % 2 == 0) else HOLLY_RED, 1.6 * d, op)
            _draw_circle_aa(frame, fx, fy, 2.8 * d, GOLD_BRIGHT, HOLLY_RED, 1.0 * d, op)
            fl_pill = self.stamps.render_pill("NOEL LOCK", (*HOLLY_RED, 255), WHITE, "mono", int(round(8.5 * d)), int(round(6 * d)), int(round(16 * d)), int(round(3 * d)), border_rgba=(*GOLD_BRIGHT, 210))
            _blend_rgba_onto_rgb(frame, fl_pill, int(round(fx + 21 * d)), int(round(fy - 8 * d)), op)

        # 8. Live Selection Boxes & Dimension/HEX Badges
        ruler_hi_x, ruler_hi_y = [], []
        badge_budget = 5
        for c in self.cursors:
            if not c["ov"]:
                continue
            for v in c["ov"]():
                if v.get("t") != "box":
                    continue
                b = v["b"]
                c_key = v.get("color", "gold")
                col = GOLD if c_key == "gold" else (HOLLY_RED if c_key == "red" else PINE_GREEN)
                bx, by, bw, bh = b["x"] * d, b["y"] * d, b["w"] * d, b["h"] * d
                if v.get("rulerLines") and self.rulers["t"] > 0.08 and b["w"] > 10 and b["h"] > 10:
                    _draw_dashed_line_aa(frame, (RULER * d, by + bh * 0.5), (bx, by + bh * 0.5), col, 1.0 * d, self.rulers["t"] * 0.52)
                    _draw_dashed_line_aa(frame, (bx + bw * 0.5, RULER * d), (bx + bw * 0.5, by), col, 1.0 * d, self.rulers["t"] * 0.52)
                    ruler_hi_x.append((b["x"], b["w"]))
                    ruler_hi_y.append((b["y"], b["h"]))
                _draw_rect_stroke(frame, int(round(bx)), int(round(by)), max(1, int(round(bw))), max(1, int(round(bh))), col, max(1, int(round(1.1 * d))), 1.0)
                if v.get("handles"):
                    hs = int(round(5.6 * d))
                    hh = hs // 2
                    for hx, hy in ((bx, by), (bx + bw, by), (bx, by + bh), (bx + bw, by + bh)):
                        _draw_rect_alpha(frame, int(round(hx)) - hh, int(round(hy)) - hh, hs, hs, WHITE, 1.0)
                        _draw_rect_stroke(frame, int(round(hx)) - hh, int(round(hy)) - hh, hs, hs, col, max(1, int(round(1.1 * d))), 1.0)
                if v.get("badge") and b["w"] > 8 and badge_budget > 0:
                    badge_budget -= 1
                    fg_c = INK if col == GOLD else WHITE
                    bp = self.stamps.render_pill(str(v["badge"]), (*col, 255), fg_c, "mono", int(round(9.5 * d)), int(round(5 * d)), int(round(16 * d)), int(round(3 * d)))
                    px_b = int(clamp(bx + bw * 0.5 - bp.shape[1] * 0.5, (RULER + 4) * d, self.vid_w - bp.shape[1] - 4 * d))
                    py_b = int(clamp(by + bh + 7 * d, (RULER + 4) * d, self.vid_h - bp.shape[0] - 4 * d))
                    _blend_rgba_onto_rgb(frame, bp, px_b, py_b)

        # 9. Animated 20px Canvas Rulers
        if self.rulers["t"] > 0.01:
            self._render_rulers(frame, ruler_hi_x, ruler_hi_y)

        # 10. Festive Cursors + Trails + Star Sparkles
        show_names = bool(self.cfg.get("show_names", True))
        for c in self.cursors:
            self._render_cursor(frame, c, show_names)

        # 11. 3D Pop-Up Card Perspective Stage + Foreground Parallax + Mid Macro Push-In + Climax Beat-Drop Confetti!
        if motion_mode == "flat":
            return frame

        t = self.time
        spd = max(0.5, float(self.cfg.get("speed", 1.28)))
        dur_cfg = float(self.cfg.get("duration", 16.0))
        climax_t = min(dur_cfg - 1.6, 17.1 / spd)
        # Snap climax_t to exact 90-BPM Bar 6 downbeat (13.37s) when near default 16s / 1.28x timing
        if abs(climax_t - 13.37) < 0.35:
            climax_t = 13.37

        bp = real_beat_pulse(t, decay=0.14)
        scale_ref = min(self.vid_w, self.vid_h) / 1080.0

        # A. 3D Perspective Card Flip-Slam Hook -> Continuous Gimbal Parallax -> Climax Spring Pop
        if t < 0.85:
            p = t / 0.85
            env = math.exp(-p * 5.4)
            yaw = -21.0 * env * math.cos(p * math.pi * 1.8)
            pitch = 10.5 * env * math.cos(p * math.pi * 1.5)
            roll = -5.2 * env * math.cos(p * math.pi * 1.5)
            card_sc = 1.045 + env * 0.28 * math.cos(p * math.pi * 2.0)
        else:
            yaw = 6.6 * math.sin((t - 0.85) * 1.15)
            pitch = 3.5 * math.cos((t - 0.85) * 0.90)
            roll = 1.5 * math.sin((t - 0.85) * 0.78)
            card_sc = 1.045 + bp * 0.026
            if t >= climax_t:
                dt_c = t - climax_t
                env_c = math.exp(-dt_c * 4.8)
                card_sc += env_c * 0.088 * math.cos(dt_c * math.pi * 1.9)
                damp = 0.28 + 0.72 * math.exp(-dt_c * 1.05)
                yaw *= damp
                pitch *= damp
                roll *= damp

        safe_sc = max(card_sc, 1.045 + abs(yaw) * 0.0074 + abs(pitch) * 0.0078 + abs(roll) * 0.013)
        ty_3d = 6.0 * scale_ref  # Keeps top status pill & bottom subtitle comfortably clear during 3D tilt!
        src_q, dst_q = _compute_3d_homography(self.vid_w, self.vid_h, yaw, pitch, roll, safe_sc, tx=0.0, ty=ty_3d, focal_mult=1.58)
        frame = _warp_perspective_safe(frame, src_q, dst_q)

        # B. Layer 2 Foreground Parallax Decor (Pine Garland, Swaying Bauble, Tree & Gift Stickers, Outer Snow)
        fg_dx = int(round(yaw * 2.3 * scale_ref))
        fg_dy = int(round(pitch * 1.6 * scale_ref))
        self._render_fg_holiday_decor(frame, fg_dx, fg_dy, yaw)

        # C. Climax Beat Drop: Glossy Specular Card Sheen + Perimeter 3D Metallic Confetti + Warm Golden Flash
        flash = bp * 0.020
        if t >= climax_t:
            dt_c = t - climax_t
            _draw_glossy_sheen(frame, self.px_px, self.py_px, self.pw_px, self.ph_px, dt_c / 1.15)
            self._draw_confetti_burst(frame, dt_c)
            if dt_c < 0.24:
                flash = max(flash, 0.36 * (1.0 - dt_c / 0.24))

        # D. Mid-Section Silky Cinema Macro Push-In toward Subject Focal Point (Act 4A -> 4B Surge)
        t_in0, t_in1, t_hold, t_out1 = climax_t * 0.50, climax_t * 0.65, climax_t * 0.73, climax_t * 0.85
        if t_in0 <= t <= t_out1:
            if t < t_in1:
                e_m = ease_in_out((t - t_in0) / max(0.05, t_in1 - t_in0))
            elif t < t_hold:
                e_m = 1.0
            else:
                e_m = 1.0 - ease_in_out((t - t_hold) / max(0.05, t_out1 - t_hold))
            z_mid = 1.0 + 0.44 * e_m
            face_nx = (P["x"] + self.analysis["focal"]["nx"] * P["w"]) / self.W
            face_ny = (P["y"] + self.analysis["focal"]["ny"] * P["h"]) / self.H
            cx_m = 0.5 + (face_nx - 0.5) * 0.72 * e_m
            cy_m = 0.5 + (face_ny - 0.5) * 0.65 * e_m
            frame = _apply_camera_zoom(frame, z_mid, cx_m, cy_m)

        _apply_warm_flash(frame, flash)
        return frame

    def _render_rulers(self, frame: np.ndarray, hi_x: list[tuple[float, float]], hi_y: list[tuple[float, float]]) -> None:
        t, d = self.rulers["t"], self.dpr
        r_px = int(round(RULER * d))
        rb_r, rb_g, rb_b, rb_a = self.theme["rulerBg"]
        rb_col = (int(rb_r), int(rb_g), int(rb_b))
        tick_col = self.theme.get("rulerTick", GOLD_BRIGHT)
        txt_col = self.theme.get("rulerText", (255, 240, 200, 180))
        ty0, lx0 = int(round((t - 1.0) * r_px)), int(round((t - 1.0) * r_px))
        _draw_rect_alpha(frame, 0, ty0, self.vid_w, r_px, rb_col, rb_a)
        for rx, rw in hi_x:
            _draw_rect_alpha(frame, int(round(rx * d)), ty0, int(round(rw * d)), r_px, GOLD, 0.30)
        for x in range(0, int(self.W), 50):
            major = (x % 100 == 0)
            _draw_line_aa(frame, (x * d, ty0 + int(round((12 if major else 15) * d))), (x * d, ty0 + r_px), tick_col, 1.0, 0.42)
            if major and x >= RULER:
                ts = self.stamps.render_text_stamp(str(x), txt_col, "mono", int(round(8.0 * d)))
                _blend_rgba_onto_rgb(frame, ts, int(round((x + 3) * d)), ty0 + int(round(2 * d)))
        _draw_rect_alpha(frame, lx0, 0, r_px, self.vid_h, rb_col, rb_a)
        for ry, rh in hi_y:
            _draw_rect_alpha(frame, lx0, int(round(ry * d)), r_px, int(round(rh * d)), GOLD, 0.30)
        for y in range(0, int(self.H), 50):
            major = (y % 100 == 0)
            _draw_line_aa(frame, (lx0 + int(round((12 if major else 15) * d)), y * d), (lx0 + r_px, y * d), tick_col, 1.0, 0.42)
        _draw_rect_alpha(frame, 0, 0, r_px, r_px, rb_col, rb_a * t)

    def _render_cursor(self, frame: np.ndarray, c: dict[str, Any], show_names: bool) -> None:
        d, col = self.dpr, c["color"]
        if show_names and len(c["trail"]) >= 2:
            tr = c["trail"]
            n_tr = len(tr)
            for i in range(1, n_tr):
                x0, y0, x1, y1 = tr[i - 1][0], tr[i - 1][1], tr[i][0], tr[i][1]
                dist = math.hypot(x1 - x0, y1 - y0)
                if 0.8 <= dist <= 170.0:
                    f = i / float(n_tr)
                    _draw_line_aa(frame, (x0 * d, y0 * d), (x1 * d, y1 * d), col, (1.1 + f * 2.5) * d, f * f * 0.46)
            # Subtle festive star sparkle on briskly moving cursor trails
            if n_tr >= 4 and (c["id"] % 3 == 0):
                tx0, ty0 = tr[-3]
                if math.hypot(c["x"] - tx0, c["y"] - ty0) > 10.0:
                    _draw_vector_sparkle(frame, tx0 * d, ty0 * d, 4.2 * d, GOLD_BRIGHT, 0.72)

        sprite, hx, hy = self.stamps.cursor_sprite(c["shape"], col, c.get("sampleColor"), d)
        ang = c.get("angle", 0.0)
        sc = 1.0 - c.get("press", 0.0) * 0.13
        if abs(ang) > 1.5 or abs(sc - 1.0) > 0.03:
            im = Image.fromarray(sprite, mode="RGBA")
            if abs(sc - 1.0) > 0.03:
                im = im.resize((max(4, int(round(im.width * sc))), max(4, int(round(im.height * sc)))), Image.Resampling.BILINEAR)
                hx, hy = hx * sc, hy * sc
            if abs(ang) > 1.5:
                cx0, cy0 = im.width * 0.5, im.height * 0.5
                dx, dy, rad = hx - cx0, hy - cy0, math.radians(ang)
                im = im.rotate(-ang, resample=Image.Resampling.BILINEAR, expand=True)
                hx = im.width * 0.5 + dx * math.cos(rad) - dy * math.sin(rad)
                hy = im.height * 0.5 + dx * math.sin(rad) + dy * math.cos(rad)
            sprite = np.asarray(im, dtype=np.uint8)
        _blend_rgba_onto_rgb(frame, sprite, int(round(c["x"] * d - hx)), int(round(c["y"] * d - hy)))

        if show_names and c["showTag"] and not c["leaving"]:
            pill = self.stamps.render_pill(c["name"], (*col, 255), WHITE, "mono", int(round(9.5 * d)), int(round(5 * d)), int(round(15 * d)), int(round(4 * d)), shadow=True)
            _blend_rgba_onto_rgb(frame, pill, int(round((c["x"] + 13.0) * d)) - 6, int(round((c["y"] + 14.0) * d)) - 6)


def save_keyframes_qa_sheet(out_path: Path, captured: list[tuple[float, str, np.ndarray]]) -> None:
    if not captured:
        return
    cols = 3
    rows = (len(captured) + cols - 1) // cols
    thumb_w = 360
    sample_h, sample_w = captured[0][2].shape[:2]
    thumb_h = max(160, int(round(thumb_w * sample_h / float(max(1, sample_w)))))
    gap, header_h = 12, 28
    sheet = Image.new("RGB", (cols * thumb_w + (cols + 1) * gap, rows * (thumb_h + header_h) + (rows + 1) * gap), (24, 14, 18))
    draw = ImageDraw.Draw(sheet)
    for idx, (t_sec, phase, arr) in enumerate(captured):
        r, c = idx // cols, idx % cols
        x0, y0 = gap + c * (thumb_w + gap), gap + r * (thumb_h + header_h + gap)
        draw.text((x0 + 4, y0 + 6), f"t={t_sec:04.1f}s  {phase}", fill=(255, 232, 178))
        sheet.paste(Image.fromarray(arr, mode="RGB").resize((thumb_w, thumb_h), Image.Resampling.LANCZOS), (x0, y0 + header_h))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG", optimize=True)
