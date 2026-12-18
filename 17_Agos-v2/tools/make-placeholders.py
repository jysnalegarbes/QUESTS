"""Labelled placeholder images, one per image slot, at the slot's final size.

  ~/.claude/tools/psd-venv/Scripts/python.exe -I tools/make-placeholders.py

Replaced by the real ChatGPT images through tools/ingest.py (same file names).
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import random

out = Path(__file__).resolve().parent.parent / 'assets/img'
out.mkdir(parents=True, exist_ok=True)

# name, width, height (about 1.5x the on-page size), label
SLOTS = [
  ('hero', 2130, 915, '01 HERO'),
  ('about-main', 720, 908, '02 ABOUT MAIN'),
  ('about-detail', 440, 440, '03 ABOUT DETAIL'),
  ('step-survey', 610, 756, '04 STEP 01 SURVEY'),
  ('step-install', 610, 756, '05 STEP 02 INSTALL'),
  ('step-commission', 610, 756, '06 STEP 03 COMMISSION'),
  ('svc-plumbing', 605, 398, '07 SERVICE PLUMBING'),
  ('svc-sprinklers', 605, 398, '08 SERVICE SPRINKLERS'),
  ('svc-alarm', 605, 398, '09 SERVICE ALARM'),
  ('svc-pumps', 605, 398, '10 SERVICE PUMPS'),
  ('code-flow', 520, 520, '11 CODE FLOW TEST'),
  ('code-handover', 520, 520, '12 CODE HANDOVER'),
  ('code-joint', 520, 520, '13 CODE JOINT'),
  ('code-building', 520, 520, '14 CODE BUILDING'),
  ('faq-plan', 400, 400, '15 FAQ PLAN'),
  ('faq-van', 400, 400, '16 FAQ VAN'),
  ('faq-riser', 450, 600, '17 FAQ RISER'),
  ('note-test', 600, 488, '18 NOTE TEST'),
  ('note-ceiling', 600, 488, '19 NOTE CEILING'),
  ('note-handover', 600, 488, '20 NOTE HANDOVER'),
]

def font(size):
    for f in ('C:/Windows/Fonts/arialbd.ttf', 'C:/Windows/Fonts/arial.ttf'):
        try: return ImageFont.truetype(f, size)
        except OSError: pass
    return ImageFont.load_default()

random.seed(7)
for name, w, h, label in SLOTS:
    im = Image.new('RGB', (w, h))
    px = im.load()
    t0, t1 = (15, 92, 90), (10, 46, 45)
    for y in range(h):
        k = y / h
        row = tuple(round(t0[i] + (t1[i] - t0[i]) * k) for i in range(3))
        for x in range(w): px[x, y] = row
    d = ImageDraw.Draw(im)
    # a copper "waterline" so the WebGL reveal and crops are easy to judge
    for i in range(0, w, 4):
        y = round(h * 0.62 + 10 * __import__('math').sin(i / w * 14))
        d.line([(i, y), (i + 3, y)], fill=(200, 105, 31), width=3)
    f = font(max(22, w // 22))
    d.text((w * 0.06, h * 0.08), label, fill=(255, 255, 255), font=f)
    d.text((w * 0.06, h * 0.08 + f.size * 1.5), f'{w} x {h}', fill=(243, 235, 221), font=font(max(16, w // 34)))
    im.save(out / f'{name}.webp', 'WEBP', quality=70)
    print(name, w, h)
