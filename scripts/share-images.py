"""Share images for the food entry pages: python scripts/share-images.py (Pillow).

Each entry in src/data/food.json gets public/share/food-<id>.jpg, 1200 x 630, the size link
previews use (WhatsApp, iMessage, X, ...). It is a triptych of the entry's first three
photographs, cropped to their centres, with thin dark gutters. Photographs only: no text is
drawn on it, the title and score travel in the page's own metadata.
"""
import json
from pathlib import Path
from PIL import Image, ImageOps

root = Path(__file__).resolve().parents[1]
public = root / 'public'
W, H, GUTTER = 1200, 630, 6
BACKDROP = (12, 27, 23)  # jungle-deep

for entry in json.loads((root / 'src/data/food.json').read_text()):
    listed = [p['src'] for p in entry.get('photos', []) if not p['src'].startswith('http')]
    hero = entry.get('image')
    if hero and not hero.startswith('http'):
        listed = [hero, *[s for s in listed if s != hero]]
    shots = listed[:3]
    if not shots:
        continue
    card = Image.new('RGB', (W, H), BACKDROP)
    panel = (W - GUTTER * (len(shots) - 1)) / len(shots)
    for n, src in enumerate(shots):
        left = round(n * (panel + GUTTER))
        right = W if n == len(shots) - 1 else round(left + panel)
        with Image.open(public / src) as original:
            image = ImageOps.exif_transpose(original).convert('RGB')
            card.paste(ImageOps.fit(image, (right - left, H), Image.Resampling.LANCZOS, centering=(0.5, 0.5)), (left, 0))
    output = public / 'share' / f"food-{entry['id']}.jpg"
    output.parent.mkdir(parents=True, exist_ok=True)
    card.save(output, 'JPEG', quality=84, optimize=True, progressive=True)
    print(output.relative_to(root))
