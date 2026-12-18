"""python -I tools/ingest.py <folder-with-pngs>  -> assets/img/<slot>.webp at the existing slot sizes (reads tools/image-map.json)."""
import json, sys
from pathlib import Path
from PIL import Image
root = Path(__file__).resolve().parent.parent
src = Path(sys.argv[1])
for slot, cfg in json.loads((root/'tools/image-map.json').read_text(encoding='utf8')).items():
    out = root/f'assets/img/{slot}.webp'
    W, H = Image.open(out).size
    im = Image.open(src/cfg['file']).convert('RGB')
    s = max(W/im.width, H/im.height)
    nw, nh = round(im.width*s), round(im.height*s)
    im = im.resize((nw, nh), Image.LANCZOS)
    x = round((nw-W)*cfg.get('fx',.5)); y = round((nh-H)*cfg.get('fy',.5))
    im.crop((x,y,x+W,y+H)).save(out,'WEBP',quality=cfg.get('q',82),method=6)
    print(slot,(W,H),cfg['file'])
