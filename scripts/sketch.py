#!/usr/bin/env python3
"""
Pictures for the imagine skill. Everything runs on this Mac, nothing is sent anywhere.

  sketch.py start <screenshot.png> <page.html>        a starter page with the real screen behind it
  sketch.py shoot <page.html> <out.png> [--size WxH]  HTML to PNG (size from the page's <meta name="sketch" content="440x956">)
  sketch.py cut <in.png> <x> <y> <w> <h> <out.png>    cuts a piece out of a screenshot (pixels of the picture)
  sketch.py sheet <out.png> <a.png> <b.png> ...       many pictures on one sheet, each with its file name
  sketch.py light <folder> <a.png> <b.png> ...        small JPEG copies: the ones agents should open
  sketch.py fours <folder> <a.png> <b.png> ...        four on a sheet, light: <folder>/wall-1.jpg and up
  sketch.py card <out.png> <idea.png> [<today.png>|none] [label]   a card's picture: today's real screen next to the idea

Needs a Chromium: Playwright's headless shell, Chrome, Edge or Brave. Set SKETCH_BROWSER to use another one.
"""
import glob
import html
import os
import pathlib
import re
import subprocess
import sys
import tempfile


def browser():
    home = os.path.expanduser('~')
    found = [os.environ.get('SKETCH_BROWSER', '')]
    found += sorted(glob.glob(home + '/Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell'), reverse=True)
    found += ['/Applications/%s.app/Contents/MacOS/%s' % (n, n) for n in ('Google Chrome', 'Microsoft Edge', 'Brave Browser', 'Chromium')]
    for f in found:
        if f and os.path.exists(f):
            return f
    sys.exit('No Chromium found. Run "npx playwright install chromium-headless-shell", or set SKETCH_BROWSER.')


def size_of(png):
    out = subprocess.run(['sips', '-g', 'pixelWidth', '-g', 'pixelHeight', png], capture_output=True, text=True).stdout
    nums = re.findall(r'pixel(?:Width|Height): (\d+)', out)
    if len(nums) != 2:
        sys.exit('Cannot read the size of ' + png)
    return int(nums[0]), int(nums[1])


def shoot(page, out, size=None):
    page = os.path.abspath(page)
    if not size:
        m = re.search(r'<meta name="sketch" content="(\d+)x(\d+)"', open(page, encoding='utf-8').read())
        size = (int(m.group(1)), int(m.group(2))) if m else (440, 956)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    if os.path.exists(out):
        os.remove(out)
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run([browser(), '--headless', '--hide-scrollbars', '--allow-file-access-from-files', '--no-first-run',
                            '--user-data-dir=' + tmp, '--force-device-scale-factor=2', '--virtual-time-budget=3000',
                            '--window-size=%d,%d' % size, '--screenshot=' + os.path.abspath(out), pathlib.Path(page).as_uri()],
                           capture_output=True, text=True, timeout=90)
    if not os.path.exists(out):
        sys.exit('No picture came out:\n' + r.stderr[-800:])
    print('%s (%dx%d)' % ((out,) + size_of(out)))


START = '''<!doctype html>
<meta charset="utf-8">
<meta name="sketch" content="%(w)dx%(h)d">
<style>
  /* One screen is %(w)d x %(h)d. For two or three frames side by side: repeat .screen and widen the meta size above
     (for example %(w2)dx%(h)d with a 20px gap). Pixel art: keep image-rendering: pixelated on anything you scale up. */
  * { box-sizing: border-box; margin: 0 }
  body { display: flex; gap: 20px; background: #d9d9d9; font: 16px "SF Pro Text", -apple-system, sans-serif }
  .screen { position: relative; flex: none; width: %(w)dpx; height: %(h)dpx; overflow: hidden; background: url("%(src)s") 0 0 / 100%% 100%% }
  .screen > * { position: absolute }
</style>
<div class="screen">
</div>
'''


def start(shot, page):
    w, h = size_of(shot)
    scale = 3 if w > 1000 and h > w else 2 if w > 1600 else 1
    w, h = round(w / scale), round(h / scale)
    os.makedirs(os.path.dirname(os.path.abspath(page)), exist_ok=True)
    if os.path.exists(page):
        sys.exit(page + ' is already there.')
    open(page, 'w', encoding='utf-8').write(START % {'w': w, 'h': h, 'w2': w * 2 + 20, 'src': pathlib.Path(os.path.abspath(shot)).as_uri()})
    print('%s: a %dx%d page with %s behind it' % (page, w, h, os.path.basename(shot)))


def cut(src, x, y, w, h, out):
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    x, y, w, h = int(x), int(y), int(w), int(h)
    fw, fh = size_of(src)
    if x < 0 or y < 0 or w < 1 or h < 1 or x + w > fw or y + h > fh:
        sys.exit('The piece is outside the picture (%dx%d).' % (fw, fh))
    with tempfile.TemporaryDirectory() as tmp:                  # sips cuts wrongly along an edge (0 0 gives the middle): put a border of 1 pixel round it first
        wide = os.path.join(tmp, 'wide.png')
        subprocess.run(['sips', '--padToHeightWidth', str(fh + 2), str(fw + 2), src, '--out', wide], capture_output=True)
        subprocess.run(['sips', '--cropToHeightWidth', str(h), str(w), '--cropOffset', str(y + 1), str(x + 1), wide, '--out', out], capture_output=True)
    if not os.path.exists(out) or size_of(out) != (w, h):
        sys.exit('The cut failed.')
    print(out)


def light(folder, pics, side=1400):
    """Small JPEG copies for agents to look at. An agent that opens 25 full PNGs sends 15 MB with every step and hangs."""
    os.makedirs(folder, exist_ok=True)
    for p in pics:
        out = os.path.join(folder, os.path.splitext(os.path.basename(p))[0] + '.jpg')
        if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(p):
            continue
        big = max(size_of(p)) > side
        subprocess.run(['sips'] + (['-Z', str(side)] if big else []) + ['-s', 'format', 'jpeg', '-s', 'formatOptions', '80', p, '--out', out], capture_output=True)
        if not os.path.exists(out):
            sys.exit('No light copy of ' + p)
    print('%s: %d light pictures' % (folder, len(pics)))


def sheet(out, pics, cols=0, w=250, h=440):
    cols = cols or min(5, len(pics))
    rows = -(-len(pics) // cols)
    cells = ''.join('<figure><div><img src="%s"></div><figcaption>%s</figcaption></figure>' % (
        pathlib.Path(os.path.abspath(p)).as_uri(), html.escape(os.path.splitext(os.path.basename(p))[0])) for p in pics)
    page = '''<!doctype html><meta charset="utf-8"><style>*{margin:0;box-sizing:border-box}body{background:#eee;font:600 15px -apple-system;
      display:grid;grid-template-columns:repeat(%d,%dpx);gap:14px;padding:14px}figure{height:%dpx;display:flex;flex-direction:column;gap:6px}
      figure div{flex:1;min-height:0;display:flex;align-items:center;justify-content:center}img{max-width:100%%;max-height:100%%}
      figcaption{text-align:center}</style>%s''' % (cols, w, h, cells)
    with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8') as f:
        f.write(page)
    shoot(f.name, out, (cols * (w + 14) + 14, rows * (h + 14) + 14))
    os.remove(f.name)


def card(out, idea, today=None, first='Today'):
    """The picture of a card: the real screen, then the idea, equally high."""
    def panel(p, label):
        w, h = size_of(p)
        return '<figure><figcaption>%s</figcaption><img src="%s" style="width:%dpx;height:620px"></figure>' % (
            html.escape(label), pathlib.Path(os.path.abspath(p)).as_uri(), round(620 * w / h)), round(620 * w / h)
    cells = [panel(today, first)] if today else []
    cells.append(panel(idea, 'The idea' if today else 'The idea, new'))
    page = '''<!doctype html><meta charset="utf-8"><style>*{margin:0;box-sizing:border-box}body{background:#f4f1ea;display:flex;gap:36px;padding:20px 24px 24px}
      figcaption{font:600 22px -apple-system,sans-serif;color:#2b2733;height:40px}img{display:block;border-radius:6px}</style>%s''' % ''.join(c for c, _ in cells)
    with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8') as f:
        f.write(page)
    shoot(f.name, out, (sum(w for _, w in cells) + 36 * (len(cells) - 1) + 48, 704))
    os.remove(f.name)


def main():
    a = sys.argv[1:]
    try:
        if a[0] == 'start' and len(a) == 3:
            return start(a[1], a[2])
        if a[0] == 'shoot':
            size = None
            if '--size' in a:
                i = a.index('--size')
                size = tuple(int(n) for n in a[i + 1].split('x'))
                del a[i:i + 2]
            return shoot(a[1], a[2], size)
        if a[0] == 'cut' and len(a) == 7:
            return cut(*a[1:])
        if a[0] == 'sheet' and len(a) > 2:
            return sheet(a[1], a[2:])
        if a[0] == 'fours' and len(a) > 2:                      # <folder>/wall-1.jpg ...: four big ones on each sheet
            for n in range(0, len(a) - 2, 4):
                with tempfile.TemporaryDirectory() as tmp:
                    png = os.path.join(tmp, 'wall-%d.png' % (n // 4 + 1))
                    sheet(png, a[2:][n:n + 4], min(2, len(a[2:][n:n + 4])), 450, 370)
                    light(a[1], [png], 1840)
            return
        if a[0] == 'card' and len(a) in (3, 4, 5):
            return card(a[1], a[2], *(a[3:] if a[3:] != ['none'] else []))
        if a[0] == 'light' and len(a) > 2:
            return light(a[1], a[2:])
    except (IndexError, ValueError):
        pass
    sys.exit(__doc__.strip())


if __name__ == '__main__':
    main()
