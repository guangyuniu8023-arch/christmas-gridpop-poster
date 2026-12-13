#!/usr/bin/env python3
"""High-craft 4x supersampled die-cut Christmas graphic stickers & garland builder.

Pure Pillow + NumPy offline procedural illustration module (zero external image files):
- Lush layered evergreen pine garland with holly berries & golden ribbon bows
- Glossy die-cut Pop-Editorial Christmas Tree sticker (star topper, tinsel, ornaments)
- Glossy die-cut Wrapped Gift Box + Striped Candy Cane sticker
- Big Red-Velvet & Champagne-Gold Gift-Wrap Bow for the photo frame crown
- Holly Leaves & Crimson Berries corner sprig sticker
- Faceted Glossy Hanging Ornament Bauble (swaying from top garland)
- Sculpted Snow Frosting Cap for top of photo card
- Mini Santa Hat sprite helper for festive collaborative cursors
"""
from __future__ import annotations

import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def _add_diecut_sticker_finish(im: Image.Image, outline_px: int = 8, shadow_blur: int = 7) -> np.ndarray:
    """Wrap any RGBA illustration in a crisp glossy white die-cut sticker outline + soft drop shadow."""
    pad = outline_px + shadow_blur * 2 + 6
    w, h = im.size
    canvas = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))

    # Extract dilated silhouette alpha for die-cut white border
    alpha = im.split()[3]
    alpha_pad = Image.new("L", canvas.size, 0)
    alpha_pad.paste(alpha, (pad, pad))

    # Dilate cleanly using MaxFilter (odd kernel size)
    k = max(3, (outline_px * 2) | 1)
    dilated = alpha_pad.filter(ImageFilter.MaxFilter(size=k))
    # Smooth die-cut edge slightly
    dilated = dilated.filter(ImageFilter.GaussianBlur(radius=1.0))
    d_arr = np.asarray(dilated, dtype=np.uint8)
    d_arr = np.where(d_arr > 90, 255, (d_arr.astype(np.uint16) * 255 // 90).astype(np.uint8))
    dilated_clean = Image.fromarray(d_arr, mode="L")

    # Drop shadow under die-cut border
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sh_alpha = dilated_clean.point(lambda p: int(p * 0.34))
    sh.paste((12, 6, 12, 255), (0, 4), sh_alpha)
    sh = sh.filter(ImageFilter.GaussianBlur(radius=shadow_blur))
    canvas.alpha_composite(sh)

    # Crisp white sticker backing
    white_layer = Image.new("RGBA", canvas.size, (255, 252, 246, 255))
    canvas.paste(white_layer, (0, 0), dilated_clean)

    # Original illustration on top
    canvas.alpha_composite(im, (pad, pad))
    return np.asarray(canvas, dtype=np.uint8)


def _draw_star5(draw: ImageDraw.ImageDraw, cx: float, cy: float, r_out: float, fill: tuple[int, ...], outline: tuple[int, ...] | None = None, width: int = 2) -> None:
    r_in = r_out * 0.44
    pts = []
    for i in range(10):
        ang = -math.pi * 0.5 + i * (math.pi / 5.0)
        rr = r_out if (i % 2 == 0) else r_in
        pts.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr))
    draw.polygon(pts, fill=fill)
    if outline:
        draw.line(pts + [pts[0]], fill=outline, width=width, joint="curve")


def build_christmas_tree_sticker(target_h: int = 230) -> np.ndarray:
    """Glossy 3-tier pop-editorial Christmas tree die-cut sticker."""
    ss = 2
    w, h = int(target_h * 0.84) * ss, target_h * ss
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = w * 0.5

    # Trunk
    tw, th = w * 0.16, h * 0.14
    d.rounded_rectangle([cx - tw * 0.5, h * 0.82, cx + tw * 0.5, h * 0.96], radius=int(6 * ss), fill=(118, 66, 38, 255), outline=(74, 38, 20, 255), width=2 * ss)

    # 3 lush layered emerald pine tiers (bottom -> top)
    tiers = [
        (h * 0.44, h * 0.84, w * 0.44, (14, 128, 84, 255), (8, 92, 60, 255)),
        (h * 0.28, h * 0.64, w * 0.36, (18, 152, 98, 255), (10, 110, 72, 255)),
        (h * 0.14, h * 0.44, w * 0.26, (26, 174, 112, 255), (14, 128, 82, 255)),
    ]
    for y_top, y_bot, half_w, col_main, col_dark in tiers:
        poly = [
            (cx, y_top),
            (cx + half_w * 0.72, y_top + (y_bot - y_top) * 0.58),
            (cx + half_w, y_bot - 6 * ss),
            (cx + half_w * 0.55, y_bot + 5 * ss),
            (cx, y_bot - 2 * ss),
            (cx - half_w * 0.55, y_bot + 5 * ss),
            (cx - half_w, y_bot - 6 * ss),
            (cx - half_w * 0.72, y_top + (y_bot - y_top) * 0.58),
        ]
        d.polygon(poly, fill=col_main)
        # Right half subtle depth shadow
        right_sh = [(cx, y_top), (cx + half_w * 0.72, y_top + (y_bot - y_top) * 0.58), (cx + half_w, y_bot - 6 * ss), (cx + half_w * 0.55, y_bot + 5 * ss), (cx, y_bot - 2 * ss)]
        d.polygon(right_sh, fill=(*col_dark[:3], 90))
        d.line(poly + [poly[0]], fill=(8, 72, 48, 255), width=2 * ss, joint="curve")
        # Snow-frosted branch highlights
        d.line([(cx - half_w * 0.82, y_bot - 9 * ss), (cx - half_w * 0.45, y_bot + 1 * ss)], fill=(242, 250, 255, 220), width=4 * ss)
        d.line([(cx + half_w * 0.45, y_bot + 1 * ss), (cx + half_w * 0.82, y_bot - 9 * ss)], fill=(242, 250, 255, 220), width=4 * ss)

    # Diagonal golden tinsel garlands across tiers
    for y0, y1, hw in ((h * 0.36, h * 0.42, w * 0.18), (h * 0.53, h * 0.61, w * 0.27), (h * 0.70, h * 0.79, w * 0.35)):
        pts = [(cx - hw + (i / 10.0) * (hw * 2.0), y0 + (y1 - y0) * (i / 10.0) + math.sin((i / 10.0) * math.pi) * 8 * ss) for i in range(11)]
        d.line(pts, fill=(255, 218, 108, 245), width=4 * ss, joint="curve")

    # Glossy colorful round ornaments
    ornaments = [
        (cx - w * 0.10, h * 0.36, 8.5 * ss, (232, 38, 54, 255)),
        (cx + w * 0.12, h * 0.41, 8.0 * ss, (255, 212, 84, 255)),
        (cx - w * 0.18, h * 0.54, 9.5 * ss, (255, 212, 84, 255)),
        (cx + w * 0.04, h * 0.56, 9.0 * ss, (232, 38, 54, 255)),
        (cx + w * 0.20, h * 0.60, 8.5 * ss, (78, 214, 255, 255)),
        (cx - w * 0.24, h * 0.73, 10.0 * ss, (232, 38, 54, 255)),
        (cx - w * 0.03, h * 0.75, 9.5 * ss, (255, 118, 152, 255)),
        (cx + w * 0.17, h * 0.72, 10.0 * ss, (255, 212, 84, 255)),
        (cx + w * 0.28, h * 0.78, 8.5 * ss, (232, 38, 54, 255)),
    ]
    for ox, oy, r, col in ornaments:
        d.ellipse([ox - r, oy - r, ox + r, oy + r], fill=col, outline=(255, 255, 255, 180), width=1 * ss)
        # Glossy specular dot
        sr = r * 0.32
        d.ellipse([ox - r * 0.45, oy - r * 0.45, ox - r * 0.45 + sr, oy - r * 0.45 + sr], fill=(255, 255, 255, 235))

    # Glowing Golden 5-Point Star Topper
    _draw_star5(d, cx, h * 0.13, w * 0.14, fill=(255, 218, 86, 255), outline=(212, 138, 16, 255), width=2 * ss)
    _draw_star5(d, cx, h * 0.13, w * 0.08, fill=(255, 248, 198, 255))

    down = im.resize((w // ss, h // ss), Image.Resampling.LANCZOS)
    return _add_diecut_sticker_finish(down, outline_px=6, shadow_blur=6)


def build_gift_and_candycane_sticker(target_h: int = 195) -> np.ndarray:
    """Glossy wrapped Christmas gift box + leaning striped candy cane die-cut sticker."""
    ss = 2
    w, h = int(target_h * 1.12) * ss, target_h * ss
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # 1. Leaning Candy Cane behind right side of gift box
    cane = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cane)
    cx_c = w * 0.72
    cane_w = 18 * ss
    # Straight stem + curved hook
    cd.line([(cx_c, h * 0.86), (cx_c, h * 0.28)], fill=(255, 250, 246, 255), width=cane_w)
    hook_r = 22 * ss
    cd.arc([cx_c - hook_r * 2, h * 0.28 - hook_r, cx_c, h * 0.28 + hook_r], start=180, end=360, fill=(255, 250, 246, 255), width=cane_w)
    cd.ellipse([cx_c - cane_w * 0.5, h * 0.86 - cane_w * 0.5, cx_c + cane_w * 0.5, h * 0.86 + cane_w * 0.5], fill=(255, 250, 246, 255))
    cd.ellipse([cx_c - hook_r * 2 - cane_w * 0.5, h * 0.28 - cane_w * 0.5, cx_c - hook_r * 2 + cane_w * 0.5, h * 0.28 + cane_w * 0.5], fill=(255, 250, 246, 255))
    # Red diagonal stripes clipped to cane alpha
    c_alpha = cane.split()[3]
    stripes = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stripes)
    for y_s in range(-w, h + w, 26 * ss):
        sd.line([(0, y_s), (w, y_s - int(w * 0.6))], fill=(224, 34, 48, 255), width=11 * ss)
    cane.paste(stripes, (0, 0), c_alpha)
    cane_rot = cane.rotate(-16, resample=Image.Resampling.BICUBIC, center=(cx_c, h * 0.65))
    im.alpha_composite(cane_rot)

    # 2. Crimson Wrapped Gift Box (front-left)
    bx0, by0, bx1, by1 = w * 0.12, h * 0.42, w * 0.72, h * 0.92
    bw, bh = bx1 - bx0, by1 - by0
    # Box body
    d.rounded_rectangle([bx0, by0 + bh * 0.16, bx1, by1], radius=8 * ss, fill=(214, 30, 46, 255), outline=(146, 16, 28, 255), width=2 * ss)
    # Lid overhang
    d.rounded_rectangle([bx0 - 6 * ss, by0, bx1 + 6 * ss, by0 + bh * 0.24], radius=7 * ss, fill=(234, 44, 60, 255), outline=(146, 16, 28, 255), width=2 * ss)
    # Champagne gold cross ribbons
    rw = bw * 0.19
    rmx = (bx0 + bx1) * 0.5
    rmy = by0 + bh * 0.58
    d.rectangle([rmx - rw * 0.5, by0, rmx + rw * 0.5, by1], fill=(250, 206, 86, 255), outline=(196, 140, 22, 255), width=1 * ss)
    d.rectangle([bx0, rmy - rw * 0.42, bx1, rmy + rw * 0.42], fill=(250, 206, 86, 255), outline=(196, 140, 22, 255), width=1 * ss)
    # Glossy ribbon highlight
    d.rectangle([rmx - rw * 0.22, by0 + 2 * ss, rmx - rw * 0.04, by1 - 2 * ss], fill=(255, 240, 178, 220))

    # Big silky golden gift bow on lid
    bow_y = by0 - 2 * ss
    left_loop = [(rmx, bow_y), (rmx - 42 * ss, bow_y - 34 * ss), (rmx - 52 * ss, bow_y - 4 * ss), (rmx - 16 * ss, bow_y + 6 * ss)]
    right_loop = [(rmx, bow_y), (rmx + 42 * ss, bow_y - 34 * ss), (rmx + 52 * ss, bow_y - 4 * ss), (rmx + 16 * ss, bow_y + 6 * ss)]
    d.polygon(left_loop, fill=(255, 214, 96, 255), outline=(188, 130, 18, 255))
    d.polygon(right_loop, fill=(255, 214, 96, 255), outline=(188, 130, 18, 255))
    d.line(left_loop + [left_loop[0]], fill=(188, 130, 18, 255), width=2 * ss, joint="curve")
    d.line(right_loop + [right_loop[0]], fill=(188, 130, 18, 255), width=2 * ss, joint="curve")
    d.ellipse([rmx - 12 * ss, bow_y - 10 * ss, rmx + 12 * ss, bow_y + 10 * ss], fill=(255, 234, 146, 255), outline=(188, 130, 18, 255), width=2 * ss)

    down = im.resize((w // ss, h // ss), Image.Resampling.LANCZOS)
    return _add_diecut_sticker_finish(down, outline_px=6, shadow_blur=6)


def build_frame_crown_bow(target_w: int = 190) -> np.ndarray:
    """Big glossy crimson-velvet & gold holiday bow tied at the top center of the photo frame."""
    ss = 2
    w, h = target_w * ss, int(target_w * 0.62) * ss
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = w * 0.5, h * 0.44

    # Flowing crimson tails with notched ribbon ends
    tail_l = [(cx - 6 * ss, cy + 4 * ss), (cx - 46 * ss, h * 0.92), (cx - 28 * ss, h * 0.84), (cx - 18 * ss, h * 0.96), (cx + 2 * ss, cy + 12 * ss)]
    tail_r = [(cx + 6 * ss, cy + 4 * ss), (cx + 46 * ss, h * 0.92), (cx + 28 * ss, h * 0.84), (cx + 18 * ss, h * 0.96), (cx - 2 * ss, cy + 12 * ss)]
    for tl in (tail_l, tail_r):
        d.polygon(tl, fill=(198, 22, 38, 255))
        d.line(tl + [tl[0]], fill=(255, 214, 102, 230), width=2 * ss, joint="curve")

    # Wide glossy crimson bow loops
    loop_l = [(cx, cy), (cx - 58 * ss, cy - 38 * ss), (cx - 78 * ss, cy - 2 * ss), (cx - 52 * ss, cy + 28 * ss)]
    loop_r = [(cx, cy), (cx + 58 * ss, cy - 38 * ss), (cx + 78 * ss, cy - 2 * ss), (cx + 52 * ss, cy + 28 * ss)]
    for lp in (loop_l, loop_r):
        d.polygon(lp, fill=(228, 34, 50, 255))
        d.line(lp + [lp[0]], fill=(255, 220, 118, 240), width=2 * ss, joint="curve")
    # Inner fold shading
    d.polygon([(cx - 4 * ss, cy), (cx - 46 * ss, cy - 12 * ss), (cx - 42 * ss, cy + 12 * ss)], fill=(166, 16, 30, 180))
    d.polygon([(cx + 4 * ss, cy), (cx + 46 * ss, cy - 12 * ss), (cx + 42 * ss, cy + 12 * ss)], fill=(166, 16, 30, 180))

    # Golden center knot
    d.rounded_rectangle([cx - 16 * ss, cy - 14 * ss, cx + 16 * ss, cy + 14 * ss], radius=7 * ss, fill=(252, 208, 88, 255), outline=(182, 122, 16, 255), width=2 * ss)
    d.ellipse([cx - 7 * ss, cy - 7 * ss, cx + 1 * ss, cy + 1 * ss], fill=(255, 246, 198, 220))

    down = im.resize((w // ss, h // ss), Image.Resampling.LANCZOS)
    return _add_diecut_sticker_finish(down, outline_px=5, shadow_blur=5)


def build_holly_sprig_sticker(target_w: int = 128) -> np.ndarray:
    """Glossy emerald holly leaves + 3 crimson berries die-cut sticker for photo corner."""
    ss = 2
    w, h = target_w * ss, int(target_w * 0.85) * ss
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = w * 0.5, h * 0.52

    def leaf(ang_deg: float, length: float, width: float, col: tuple[int, ...]) -> None:
        rad = math.radians(ang_deg)
        ca, sa = math.cos(rad), math.sin(rad)
        nx, ny = -sa, ca
        pts_raw = [
            (0.0, 0.0), (0.28, -0.45), (0.48, -0.32), (0.70, -0.52), (0.85, -0.22),
            (1.0, 0.0),
            (0.85, 0.22), (0.70, 0.52), (0.48, 0.32), (0.28, 0.45),
        ]
        pts = [(cx + (u * length) * ca + (v * width) * nx, cy + (u * length) * sa + (v * width) * ny) for u, v in pts_raw]
        d.polygon(pts, fill=col)
        d.line(pts + [pts[0]], fill=(8, 76, 48, 255), width=2 * ss, joint="curve")
        # Midrib vein
        d.line([(cx, cy), (cx + length * 0.85 * ca, cy + length * 0.85 * sa)], fill=(120, 232, 172, 175), width=2 * ss)

    leaf(-150, w * 0.44, h * 0.34, (16, 148, 92, 255))
    leaf(-35, w * 0.42, h * 0.32, (22, 170, 108, 255))
    leaf(105, w * 0.36, h * 0.28, (12, 128, 78, 255))

    # 3 glossy holly berries
    for bx, by in ((cx - 10 * ss, cy + 4 * ss), (cx + 10 * ss, cy + 4 * ss), (cx, cy - 10 * ss)):
        r = 12 * ss
        d.ellipse([bx - r, by - r, bx + r, by + r], fill=(228, 30, 44, 255), outline=(142, 14, 24, 255), width=2 * ss)
        d.ellipse([bx - r * 0.45, by - r * 0.5, bx - r * 0.05, by - r * 0.1], fill=(255, 224, 228, 235))

    down = im.resize((w // ss, h // ss), Image.Resampling.LANCZOS)
    return _add_diecut_sticker_finish(down, outline_px=5, shadow_blur=4)


def build_hanging_ornament_bauble(diameter: int = 84) -> np.ndarray:
    """Glossy faceted crimson & gold glass ornament bauble hanging on a gold thread."""
    ss = 2
    r = (diameter // 2) * ss
    w = diameter * ss + 24 * ss
    h = diameter * ss + 44 * ss
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = w * 0.5, h - r - 10 * ss

    # Gold crown cap & ring
    d.ellipse([cx - 8 * ss, cy - r - 24 * ss, cx + 8 * ss, cy - r - 8 * ss], outline=(255, 218, 104, 255), width=3 * ss)
    d.rounded_rectangle([cx - 14 * ss, cy - r - 12 * ss, cx + 14 * ss, cy - r + 4 * ss], radius=4 * ss, fill=(246, 198, 76, 255), outline=(176, 118, 16, 255), width=2 * ss)

    # Crimson sphere
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(214, 26, 42, 255), outline=(255, 220, 120, 240), width=2 * ss)
    # Festive gold equatorial zigzag band
    z_pts = []
    for i in range(9):
        u = -0.92 + (i / 8.0) * 1.84
        z_pts.append((cx + u * r, cy + ((-12 if i % 2 == 0 else 12) * ss)))
    d.line(z_pts, fill=(255, 222, 112, 245), width=5 * ss, joint="curve")
    # Small gold dots above/below zigzag
    for u in (-0.55, 0.0, 0.55):
        d.ellipse([cx + u * r - 4 * ss, cy - 26 * ss, cx + u * r + 4 * ss, cy - 18 * ss], fill=(255, 242, 186, 240))
        d.ellipse([cx + u * r - 4 * ss, cy + 18 * ss, cx + u * r + 4 * ss, cy + 26 * ss], fill=(255, 242, 186, 240))
    # Specular glass sheen
    d.ellipse([cx - r * 0.55, cy - r * 0.62, cx - r * 0.15, cy - r * 0.25], fill=(255, 255, 255, 165))

    down = im.resize((w // ss, h // ss), Image.Resampling.LANCZOS)
    return _add_diecut_sticker_finish(down, outline_px=3, shadow_blur=4)


def build_top_pine_garland(vid_w: int) -> tuple[np.ndarray, list[tuple[float, float, tuple[int, int, int]]]]:
    """Lush layered twin-swag pine-needle garland across top of frame + bulb coordinates."""
    gh = 152
    im = Image.new("RGBA", (vid_w, gh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Twin festive swag curve across width (dips gently left & right, lifted slightly center)
    def swag_y(u: float) -> float:
        return 30.0 + abs(math.sin(u * math.pi * 2.0)) * 42.0 + math.sin(u * math.pi) * 14.0

    # 1. Deep pine shadow foliage base
    n_tufts = 72
    for i in range(n_tufts):
        u = i / float(n_tufts - 1)
        x = u * vid_w
        y = swag_y(u)
        # Pine needle radiating sprays
        for k in range(-3, 4):
            ang = math.pi * 0.5 + k * 0.42 + ((i % 3) - 1) * 0.12
            length = 28.0 + (i % 4) * 5.0
            col = (10, 76, 48, 245) if (k % 2 == 0) else (16, 114, 72, 240)
            d.line([(x, y - 6), (x + math.cos(ang) * length, y + math.sin(ang) * length)], fill=col, width=7)
        # Lighter emerald top highlight needles
        for k in (-2, 0, 2):
            ang = math.pi * 0.5 + k * 0.36
            d.line([(x, y - 8), (x + math.cos(ang) * 20.0, y + math.sin(ang) * 20.0)], fill=(34, 158, 102, 225), width=4)

    # 2. Golden ribbon twisted through the garland
    rib_pts = [(u * vid_w, swag_y(u) + math.sin(u * math.tau * 6.0) * 10.0) for u in np.linspace(0.0, 1.0, 90)]
    d.line(rib_pts, fill=(248, 204, 84, 225), width=5, joint="curve")

    # 3. Clusters of bright red holly berries along garland
    for i in range(1, 14):
        u = i / 14.0
        bx, by = u * vid_w, swag_y(u) + 4.0
        for dx, dy in ((-6, -3), (6, -2), (0, 6)):
            d.ellipse([bx + dx - 5, by + dy - 5, bx + dx + 5, by + dy + 5], fill=(228, 30, 44, 255), outline=(120, 12, 22, 220), width=1)
            d.ellipse([bx + dx - 3, by + dy - 3, bx + dx - 1, by + dy - 1], fill=(255, 220, 220, 230))

    # 4. Big glowing vintage bulb positions hanging just beneath the pine swag
    bulb_colors = [(255, 218, 96), (255, 62, 76), (255, 250, 226), (56, 228, 158), (96, 216, 255)]
    bulbs: list[tuple[float, float, tuple[int, int, int]]] = []
    n_bulbs = 11
    for i in range(n_bulbs):
        u = (i + 0.5) / float(n_bulbs)
        bx = u * vid_w
        by = swag_y(u) + 28.0
        # Brass bulb socket
        d.rectangle([bx - 5, by - 14, bx + 5, by - 5], fill=(214, 170, 62, 255), outline=(92, 66, 18, 255), width=1)
        bulbs.append((bx, by, bulb_colors[i % len(bulb_colors)]))

    # Soft shadow beneath garland
    sh = Image.new("RGBA", (vid_w, gh), (0, 0, 0, 0))
    sh.paste((8, 4, 8, 255), (0, 6), im.split()[3].point(lambda p: int(p * 0.35)))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=6))
    out = Image.new("RGBA", (vid_w, gh), (0, 0, 0, 0))
    out.alpha_composite(sh)
    out.alpha_composite(im)
    return np.asarray(out, dtype=np.uint8), bulbs


def build_candycane_frame_border(pw_px: int, ph_px: int, rim_px: int = 12) -> np.ndarray:
    """Crisp red-and-white diagonal candy-cane striped rectangular rim around photo card."""
    w = pw_px + rim_px * 2
    h = ph_px + rim_px * 2
    yy, xx = np.mgrid[0:h, 0:w]
    stripe = ((xx + yy) // 18) % 2
    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    # Red & snowy cream alternating stripes
    is_red = stripe == 0
    rgba[is_red, 0] = 224
    rgba[is_red, 1] = 34
    rgba[is_red, 2] = 48
    rgba[~is_red, 0] = 255
    rgba[~is_red, 1] = 250
    rgba[~is_red, 2] = 242
    rgba[:, :, 3] = 255
    # Punch transparent hole for photo interior
    rgba[rim_px : rim_px + ph_px, rim_px : rim_px + pw_px, 3] = 0
    # Crisp 2px champagne-gold outer & inner hairlines
    gold = np.array([252, 212, 102, 255], dtype=np.uint8)
    rgba[:2, :] = gold
    rgba[-2:, :] = gold
    rgba[:, :2] = gold
    rgba[:, -2:] = gold
    return rgba


def build_snow_frosting_cap(pw_px: int) -> np.ndarray:
    """Fluffy sculpted white snow mounds resting gently along the top frame edge."""
    h = 34
    w = pw_px + 20
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    n_puffs = max(10, pw_px // 52)
    for i in range(n_puffs):
        u = (i + 0.5) / float(n_puffs)
        cx = 10 + u * pw_px
        rx = (pw_px / float(n_puffs)) * 0.72
        ry = 12.0 + (i % 3) * 3.5
        d.ellipse([cx - rx, h - ry * 1.45, cx + rx, h + ry * 0.45], fill=(252, 254, 255, 245))
    # Subtle icy blue lower shading along bottom edge of snow
    d.rectangle([10, h - 4, w - 10, h], fill=(214, 234, 252, 190))
    return np.asarray(im, dtype=np.uint8)


def draw_mini_santa_hat(draw: ImageDraw.ImageDraw, pt_fn, s: float) -> None:
    """Draw a cute tilted red-velvet Santa hat with white fur brim & pom-pom onto a cursor canvas."""
    # Red curved triangular cap perched above the cursor arrow (around logical x=7..20, y=-5..6)
    cap = [pt_fn(5.0, 4.0), pt_fn(12.0, -5.5), pt_fn(19.5, -2.5), pt_fn(22.0, 1.5), pt_fn(15.5, 6.0)]
    draw.polygon(cap, fill=(224, 28, 44, 255))
    draw.line(cap + [cap[0]], fill=(255, 255, 255, 240), width=max(1, int(round(1.1 * s))), joint="curve")
    # Fluffy white fur cuff along hat brim
    brim_a = pt_fn(4.2, 4.2)
    brim_b = pt_fn(16.2, 6.2)
    draw.line([brim_a, brim_b], fill=(255, 255, 255, 255), width=max(2, int(round(4.0 * s))))
    for ux, uy in ((4.2, 4.2), (10.2, 5.2), (16.2, 6.2)):
        px, py = pt_fn(ux, uy)
        rr = 2.1 * s
        draw.ellipse([px - rr, py - rr, px + rr, py + rr], fill=(255, 255, 255, 255))
    # Cute dangling white pom-pom at hat tip
    px, py = pt_fn(22.2, 1.8)
    pr = 2.6 * s
    draw.ellipse([px - pr, py - pr, px + pr, py + pr], fill=(255, 255, 255, 255), outline=(225, 232, 242, 255), width=max(1, int(round(0.7 * s))))
