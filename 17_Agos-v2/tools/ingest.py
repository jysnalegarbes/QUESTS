"""Turn the ChatGPT images into the page's webp slots.

  ~/.claude/tools/psd-venv/Scripts/python.exe -I tools/ingest.py <folder-with-pngs> [--only name ...]

Reads tools/image-map.json: { "<slot>": { "file": "<name in folder>", "fx": 0.5, "fy": 0.5 } }
(fx / fy = where the crop should keep the subject, 0..1; default centre).
Writes assets/img/<slot>.webp at each slot's final size (same sizes as
tools/make-placeholders.py), so index.html needs no change.
"""
import json, sys
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parent.parent
sizes = {}
for line in (root / 'tools/make-placeholders.py').read_text(encoding='utf8').splitlines():
    line = line.strip()
    if line.startswith("('") and line.endswith("),"):
        n, w, h, _ = eval(line.rstrip(','))
        sizes[n] = (w, h)

src = Path(sys.argv[1])
only = set(sys.argv[sys.argv.index('--only') + 1:]) if '--only' in sys.argv else None
mapping = json.loads((root / 'tools/image-map.json').read_text(encoding='utf8'))

for slot, cfg in mapping.items():
    if only and slot not in only: continue
    W, H = sizes[slot]
    im = Image.open(src / cfg['file']).convert('RGB')
    s = max(W / im.width, H / im.height)
    nw, nh = round(im.width * s), round(im.height * s)
    im = im.resize((nw, nh), Image.LANCZOS)
    x = round((nw - W) * cfg.get('fx', 0.5)); y = round((nh - H) * cfg.get('fy', 0.5))
    im.crop((x, y, x + W, y + H)).save(root / f'assets/img/{slot}.webp', 'WEBP', quality=cfg.get('q', 82), method=6)
    print(slot, (W, H), 'from', cfg['file'])
