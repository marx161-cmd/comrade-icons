#!/usr/bin/env python3
"""Build comrade-icons (scope.md 2026-10-28) from the Arcticons source in ../arcticons-src.

1. restore the Arcticons files we patch (git), copy generated/*.svg into icons/white/
2. Arcticons' own helper: SVG -> vector drawables for the dayNight flavour (+ appfilter merge)
3. colours: icon_color = GREEN, new icon_color_red = RED (all dayNight value dirs)
4. red copies: <drawable>_red.xml (tint @color/icon_color_red) for every app in red.txt
5. appfilter: uncovered apps -> mapping.txt / generated/map.txt; red apps -> their _red drawable;
   keep.txt apps get NO entry at all (their own icon stays)
6. package com.comrade.icons(.daynight), name "Comrade Icons", assembleDayNightRelease
Usage: build.py [--skip-svg]   (reuse the converted drawables when only lists/colours changed)
Components come from launcher.txt (refresh: `adb shell cmd package query-activities --brief
-a android.intent.action.MAIN -c android.intent.category.LAUNCHER`).
"""
import re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / 'arcticons-src'
GREEN, RED = '#66FFE8', '#FF0062'          # the user's hand-picked teal / red packs' icon_color
DRAW = SRC / 'app/src/dayNight/res/drawable-anydpi'
PATCHED = ['app/build.gradle', 'app/src/main/assets/appfilter.xml', 'app/src/main/res/xml/appfilter.xml',
           'app/src/dayNight/res/values/colors.xml', 'app/src/dayNight/res/values-night/colors.xml',
           'app/src/dayNight/res/values-v31/colors.xml', 'app/src/dayNight/res/values-night-v31/colors.xml']


def lines(p):
    return [l.split('#')[0].split() for l in Path(p).read_text().splitlines() if l.split('#')[0].strip()]


def run(cmd):
    print('$', ' '.join(cmd), flush=True)
    subprocess.run(cmd, cwd=SRC, check=True)


def main():
    skip = '--skip-svg' in sys.argv
    run(['git', 'checkout', '--', *PATCHED])
    for f in (SRC / 'icons/white').glob('cmd_*.svg'):
        f.unlink()
    for f in (HERE / 'generated').glob('*.svg'):
        shutil.copy(f, SRC / 'icons/white' / f.name)
    if not skip:
        run(['./gradlew', '-q', ':preparehelper:rundayNight'])

    # ---- colours ----
    for p in PATCHED[3:]:
        f = SRC / p
        s = f.read_text()
        s = re.sub(r'(<color name="icon_color">)[^<]*(</color>)', r'\g<1>' + GREEN + r'\g<2>', s)
        if 'icon_color_red' not in s:
            s = s.replace('</resources>', f'    <color name="icon_color_red">{RED}</color>\n</resources>')
        f.write_text(s)

    # ---- who gets what ----
    launch = [l.strip() for l in (HERE / 'launcher.txt').read_text().splitlines() if '/' in l]
    comps = {}
    for l in launch:
        p, a = l.split('/', 1)
        comps.setdefault(p, []).append(a if not a.startswith('.') else p + a)
    red = {l[0] for l in lines(HERE / 'red.txt')}
    extra = {p: d for p, d in lines(HERE / 'mapping.txt')}
    extra.update({p: d for p, d in lines(HERE / 'generated/map.txt')})      # traced icons win

    af_paths = [SRC / PATCHED[1], SRC / PATCHED[2]]
    af = af_paths[0].read_text(encoding='utf-8')
    by_pkg = {}
    for m in re.finditer(r'component="ComponentInfo\{([^/}]+)/[^}]+\}"\s+drawable="([^"]+)"', af):
        by_pkg.setdefault(m.group(1), m.group(2))

    reds = set()
    def red_name(d):
        reds.add(d)
        return d + '_red'

    # red apps already in Arcticons: point all their entries at the red copy
    def recolour(m):
        pkg, d = m.group(1), m.group(3)
        return m.group(0) if pkg not in red else m.group(0).replace(f'drawable="{d}"', f'drawable="{red_name(d)}"')
    pat = re.compile(r'component="ComponentInfo\{([^/}]+)/([^}]+)\}"\s+drawable="([^"]+)"')
    new_items = []
    for pkg, d in extra.items():
        for a in comps.get(pkg, []):
            dd = red_name(d) if pkg in red else d
            new_items.append(f'    <item component="ComponentInfo{{{pkg}/{a}}}" drawable="{dd}" />')
    # red apps covered only by package name elsewhere (not in extra): add their launcher activities
    for pkg in red:
        if pkg in extra or pkg not in by_pkg:
            continue
        for a in comps.get(pkg, []):
            if f'ComponentInfo{{{pkg}/{a}}}' not in af:
                new_items.append(f'    <item component="ComponentInfo{{{pkg}/{a}}}" drawable="{red_name(by_pkg[pkg])}" />')
    # launcher activities of KNOWN packages that Arcticons lists under another activity (aliases like
    # Acode's MainActivityIconDefault): add them with the package's icon (user 10-28: "we missed a few apps")
    for pkg, acts in comps.items():
        if pkg in extra or pkg not in by_pkg:
            continue
        for a in acts:
            if f'ComponentInfo{{{pkg}/{a}}}' not in af and not any(f'ComponentInfo{{{pkg}/{a}}}' in i for i in new_items):
                d = by_pkg[pkg]
                new_items.append(f'    <item component="ComponentInfo{{{pkg}/{a}}}" drawable="{red_name(d) if pkg in red else d}" />')
    keep = {l[0] for l in lines(HERE / 'keep.txt')}
    new_items = [i for i in new_items if not any(f'ComponentInfo{{{k}/' in i for k in keep)]
    drop = re.compile(r'[ \t]*<item component="ComponentInfo\{(' + '|'.join(map(re.escape, keep)) + r')/[^}]*\}"[^>]*/>[ \t]*\n?')
    for f in af_paths:
        s = drop.sub('', pat.sub(recolour, f.read_text(encoding='utf-8')))
        s = s.replace('</resources>', '    <!-- comrade-icons (scope.md 2026-10-28) -->\n' + '\n'.join(new_items) + '\n</resources>', 1)
        f.write_text(s, encoding='utf-8')

    # ---- red drawable copies ----
    missing = []
    for d in sorted(reds):
        src = DRAW / f'{d}.xml'
        if not src.exists():
            missing.append(d); continue
        (DRAW / f'{d}_red.xml').write_text(src.read_text().replace('@color/icon_color', '@color/icon_color_red'))
    uncovered_red = sorted(p for p in red if p in comps and p not in extra and p not in by_pkg)
    print(f'red drawables {len(reds)}, missing {missing}, red apps still without an icon {uncovered_red}')

    # ---- identity ----
    g = SRC / PATCHED[0]
    s = g.read_text()
    s = s.replace('applicationId = "com.donnnno.arcticons"', 'applicationId = "com.comrade.icons"')
    s = s.replace('resValue "string", "app_name", "Arcticons Day & Night"', 'resValue "string", "app_name", "Comrade Icons"')
    g.write_text(s)
    run(['./gradlew', '-q', 'assembleDayNightRelease', '-x', ':preparehelper:rundayNight'])
    apk = next((SRC / 'app/build/outputs/apk/dayNight/release').glob('*.apk'))
    out = HERE / 'out'; out.mkdir(exist_ok=True)
    shutil.copy(apk, out / 'comrade-icons.apk')
    print('->', out / 'comrade-icons.apk')


if __name__ == '__main__':
    main()
