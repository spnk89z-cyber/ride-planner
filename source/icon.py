"""Ride Planner icon: adaptive layers (432px = 108dp @ xxxhdpi), monochrome, legacy and store icons."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SS = 4  # supersampling


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(len(a)))


def background(px=432):
    S = px * SS
    y, x = np.mgrid[0:S, 0:S].astype(np.float32) / S
    t = np.clip((x * 0.55 + (1 - y) * 0.45), 0, 1)
    c0, c1, c2 = np.array([8, 22, 72]), np.array([22, 62, 196]), np.array([66, 120, 255])
    t3 = t[..., None]
    rgb = np.where(t3 < 0.6, c0 + (c1 - c0) * (t3 / 0.6), c1 + (c2 - c1) * ((t3 - 0.6) / 0.4))
    # warm glow from the horizon point
    gx, gy = 0.5, 0.36
    d = np.sqrt((x - gx) ** 2 + (y - gy) ** 2)
    glow = np.clip(1 - d / 0.55, 0, 1) ** 2
    rgb = rgb + glow[..., None] * np.array([70, 50, 10]) * 0.55
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
    # topographic contour lines
    ov = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(ov)
    for k in range(9):
        r = S * (0.18 + k * 0.11)
        pts = []
        for a in range(0, 361, 4):
            ang = math.radians(a)
            rr = r * (1 + 0.07 * math.sin(3 * ang + k) + 0.04 * math.cos(5 * ang - k))
            pts.append((S * 0.78 + rr * math.cos(ang), S * 0.86 + rr * 0.8 * math.sin(ang)))
        d2.line(pts, fill=(255, 255, 255, 18), width=int(S * 0.006))
    img = Image.alpha_composite(img, ov)
    return img.resize((px, px), Image.LANCZOS)


def road_shapes(S):
    """Return polygons for the winding road (in supersampled coordinates)."""
    hx, hy = S * 0.5, S * 0.40   # vanishing point near the pin
    left, right, dash = [], [], []
    n = 60
    for i in range(n + 1):
        t = i / n                       # 0 = bottom, 1 = horizon
        y = S * 0.86 - (S * 0.86 - hy) * (t ** 0.85)
        sway = math.sin(t * math.pi * 1.25) * S * 0.12 * (1 - t)
        cx = hx + sway - (1 - t) * S * 0.03
        w = S * 0.30 * (1 - t) ** 1.15 + S * 0.012
        left.append((cx - w / 2, y)); right.append((cx + w / 2, y))
        dash.append((cx, y, w))
    return left, right, dash


def foreground(px=432, mono=False):
    S = px * SS
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    white = (255, 255, 255, 255)
    left, right, dash = road_shapes(S)
    # road shadow
    sh = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon(left + right[::-1], fill=(0, 0, 0, 0 if mono else 90))
    sh = sh.filter(ImageFilter.GaussianBlur(S * 0.012))
    img = Image.alpha_composite(img, sh.transform(sh.size, Image.AFFINE, (1, 0, -S * 0.01, 0, 1, -S * 0.012)))
    d = ImageDraw.Draw(img)
    d.polygon(left + right[::-1], fill=white if mono else (244, 247, 255, 255))
    # centre dashes
    if not mono:
        for i in range(0, len(dash) - 8, 6):
            a, b = dash[i], dash[i + 3]
            d.line([(a[0], a[1]), (b[0], b[1])], fill=(31, 79, 216, 255), width=max(2, int(a[2] * 0.07)))
    else:
        for i in range(0, len(dash) - 8, 6):
            a, b = dash[i], dash[i + 3]
            d.line([(a[0], a[1]), (b[0], b[1])], fill=(0, 0, 0, 0), width=max(2, int(a[2] * 0.07)))
    # location pin
    cx, cy, r = S * 0.5, S * 0.33, S * 0.115
    tip = (cx, cy + r * 2.05)
    pin = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pin)
    pts = []
    for a in range(0, 361, 3):
        ang = math.radians(a)
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    # teardrop: circle + triangle to tip
    pd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=white)
    k = 0.72
    pd.polygon([(cx - r * k, cy + r * 0.68), (cx + r * k, cy + r * 0.68), tip], fill=white)
    if not mono:
        # orange gradient fill
        y, x = np.mgrid[0:S, 0:S].astype(np.float32) / S
        g = np.clip((y - (cy - r) / S) / (2.9 * r / S), 0, 1)[..., None]
        col = np.array([255, 138, 30]) + (np.array([246, 64, 28]) - np.array([255, 138, 30])) * g
        mask = np.array(pin)[..., 3]
        arr = np.dstack([col.astype(np.uint8), mask])
        pin = Image.fromarray(arr, 'RGBA')
        # pin shadow
        psh = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        ImageDraw.Draw(psh).ellipse([cx - r * 0.7, tip[1] - r * 0.12, cx + r * 0.7, tip[1] + r * 0.22], fill=(0, 0, 0, 110))
        img = Image.alpha_composite(img, psh.filter(ImageFilter.GaussianBlur(S * 0.01)))
        # glossy highlight
        hl = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        ImageDraw.Draw(hl).ellipse([cx - r * 0.75, cy - r * 0.92, cx + r * 0.35, cy - r * 0.15], fill=(255, 255, 255, 60))
        pin = Image.alpha_composite(pin, Image.fromarray(np.dstack([np.array(hl)[..., :3], np.minimum(np.array(hl)[..., 3], mask)]), 'RGBA'))
    img = Image.alpha_composite(img, pin)
    d = ImageDraw.Draw(img)
    ri = r * 0.46
    if mono:
        d.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], fill=(0, 0, 0, 0))
    else:
        d.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], fill=white)
        rr = ri * 0.52
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(31, 79, 216, 255))
    return img.resize((px, px), Image.LANCZOS)


def legacy(px=192, bg=None, fg=None):
    bg = bg or background(432); fg = fg or foreground(432)
    comp = Image.alpha_composite(bg, fg)
    m = int(432 * (18 / 108))
    comp = comp.crop((m, m, 432 - m, 432 - m)).resize((px * SS, px * SS), Image.LANCZOS)
    mask = Image.new('L', (px * SS, px * SS), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, px * SS - 1, px * SS - 1], radius=int(px * SS * 0.23), fill=255)
    out = Image.new('RGBA', comp.size, (0, 0, 0, 0)); out.paste(comp, (0, 0), mask)
    return out.resize((px, px), Image.LANCZOS)


if __name__ == '__main__':
    import argparse, os
    from pathlib import Path
    parser=argparse.ArgumentParser();parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parent/'icons');o=parser.parse_args().output;os.makedirs(o, exist_ok=True)
    bg, fg, mono = background(), foreground(), foreground(mono=True)
    bg.save(f'{o}/ic_bg.png'); fg.save(f'{o}/ic_fg.png'); mono.save(f'{o}/ic_mono.png')
    legacy(192, bg, fg).save(f'{o}/ic_legacy.png')
    big = legacy(512, background(864).resize((432, 432)), fg); big.save(f'{o}/icon-512.png')
    # preview: adaptive circle + squircle + themed
    prev = Image.new('RGBA', (1000, 360), (238, 241, 247, 255))
    comp = Image.alpha_composite(bg, fg)
    for i, shape in enumerate(['circle', 'squircle', 'themed']):
        tile = comp if shape != 'themed' else Image.alpha_composite(Image.new('RGBA', (432, 432), (208, 228, 255, 255)), Image.fromarray(np.dstack([np.full((432, 432, 3), [20, 50, 110], np.uint8), np.array(mono)[..., 3]]), 'RGBA'))
        t = tile.crop((72, 72, 360, 360)).resize((260, 260), Image.LANCZOS)
        mk = Image.new('L', (260, 260), 0); md = ImageDraw.Draw(mk)
        (md.ellipse if shape != 'squircle' else lambda b, fill: md.rounded_rectangle(b, radius=70, fill=fill))([0, 0, 259, 259], fill=255)
        prev.paste(t, (50 + i * 320, 50), mk)
    prev.save(f'{o}/preview.png')
    print('icons written')
