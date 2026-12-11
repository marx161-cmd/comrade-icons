#!/usr/bin/env python3
"""Trace generated icons for comrade-icons (scope.md 2026-10-28).

cache/<pkg>.png  = the app's launcher icon (RGBA, from Lawnchair's app_icons.db `icon`)
cache/<pkg>.mono = its monochrome layer (raw A8, 156x156, app_icons.db `mono_icon`)
sources.txt says which one each app uses. Output: generated/<drawable>.svg, white on a 48x48
viewBox like Arcticons' icons/white/, plus generated/map.txt (package -> drawable).
Thin shapes stay FILLED (they already read as line art); solid blobs are traced as OUTLINES
(fill none, white stroke) so they match Arcticons' line style.
"""
import os, re, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent
UP = 4                     # upscale before tracing (smoother curves)
BOX = 38.0                 # content size inside the 48 box (Arcticons' icons sit at ~2..46 with stroke)


def mask_for(pkg, src):
    if src == 'mono':
        raw = (ROOT / 'cache' / f'{pkg}.mono').read_bytes()
        n = int(len(raw) ** 0.5)
        return Image.frombytes('L', (n, n), raw)
    im = Image.open(ROOT / 'cache' / f'{pkg}.png').convert('RGBA')
    r, g, b, a = im.split()
    # coloured strokes on a transparent/dark ground: ink = brightness x alpha
    mx = Image.merge('RGB', (r, g, b)).convert('L').point(lambda v: 255 if v > 70 else 0)
    return Image.composite(mx, Image.new('L', im.size, 0), a.point(lambda v: 255 if v > 100 else 0))


def is_thick(m):
    """True if the shape survives a few erosions (a solid blob, not a line drawing)."""
    bb = m.getbbox()
    if not bb:
        return False
    c = m.crop(bb).point(lambda v: 255 if v > 127 else 0)
    area0 = c.histogram()[255]
    k = max(2, int(round(max(c.size) * 0.035)))           # ~3.5 % of the icon = an Arcticons line x2
    e = c
    for _ in range(k):
        e = e.filter(ImageFilter.MinFilter(3))
    return e.histogram()[255] > 0.25 * area0


def trace(m, outline):
    bb = m.getbbox()
    c = m.crop(bb)
    w, h = c.size
    big = c.resize((w * UP, h * UP), Image.LANCZOS).point(lambda v: 0 if v > 127 else 255).convert('1')
    with tempfile.TemporaryDirectory() as td:
        pbm = os.path.join(td, 'm.pbm'); out = os.path.join(td, 'm.svg')
        big.save(pbm)
        subprocess.run(['potrace', pbm, '-s', '-o', out, '--flat', '-t', '8', '-a', '1.0', '-O', '0.4'], check=True)
        svg = Path(out).read_text()
    g = re.search(r'<g transform="([^"]+)"[^>]*>(.*?)</g>', svg, re.S)
    inner_tf, body = g.group(1), g.group(2)
    paths = re.findall(r'\sd="([^"]+)"', body)
    s = BOX / max(w * UP, h * UP)
    tx = 24 - s * w * UP / 2
    ty = 24 - s * h * UP / 2
    k = float(re.search(r'scale\(([-0-9.]+)', inner_tf).group(1))     # potrace's own scale (0.1)
    sw = 1.0 / (s * abs(k))                                             # = 1 unit of the 48 box (Arcticons)
    style = (f'fill="none" stroke="#fff" stroke-width="{sw:.2f}" stroke-linejoin="round"' if outline
             else 'fill="#fff"')
    ps = ''.join(f'<path d="{d}" {style}/>' for d in paths)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">'
            f'<g transform="translate({tx:.3f},{ty:.3f}) scale({s:.5f})"><g transform="{inner_tf}">{ps}</g></g></svg>\n')


def main():
    out = ROOT / 'generated'; out.mkdir(exist_ok=True)
    rows = []
    for line in (ROOT / 'sources.txt').read_text().splitlines():
        line = line.split('#')[0].split()
        if len(line) != 2:
            continue
        pkg, src = line
        m = mask_for(pkg, src)
        thick = is_thick(m)
        name = 'cmd_' + re.sub(r'[^a-z0-9]+', '_', pkg.lower())
        (out / f'{name}.svg').write_text(trace(m, thick))
        rows.append(f'{pkg} {name}')
        print(f'{pkg:36s} {src:4s} {"outline" if thick else "filled"} -> {name}')
    (out / 'map.txt').write_text('\n'.join(rows) + '\n')


if __name__ == '__main__':
    main()
