"""Recorta los productos de El Rincón Chiapaneco (quita el fondo) y genera las imágenes web.

Uso: python3 scripts/recortar-taqueria.py   (requiere: pip install rembg pillow)
Entrada: fotos-originales/rincon-chiapaneco/  ·  Salida: public/rincon-chiapaneco/img/
"""
from pathlib import Path
from PIL import Image, ImageFilter
from rembg import remove, new_session

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'fotos-originales' / 'rincon-chiapaneco'
OUT = ROOT / 'public' / 'rincon-chiapaneco' / 'img'
OUT.mkdir(parents=True, exist_ok=True)

# nombre de salida: (foto, recorte en fracciones x0,y0,x1,y1)
CUTOUTS = {
    'queka':          ('queka-sola.jpg', (0.14, 0.05, 0.90, 0.86)),
    'queka-verdura':  ('gringas-y-queka-con-verdura.jpg', (0.0, 0.52, 0.95, 1.0)),
    'gringas':        ('gringas.jpg', (0.0, 0.18, 1.0, 0.84)),
    'gringas-verdura':('gringas-y-queka-con-verdura.jpg', (0.11, 0.04, 0.98, 0.46)),
    'tortas':         ('tortas.jpg', (0.0, 0.0, 1.0, 1.0)),
}

CLOSE = {'queka': 41, 'queka-verdura': 15, 'gringas': 9, 'gringas-verdura': 9}

session = new_session('isnet-general-use')

for name, (file, (x0, y0, x1, y1)) in CUTOUTS.items():
    im = Image.open(SRC / file).convert('RGB')
    w, h = im.size
    crop = im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))
    crop.thumbnail((1400, 1400), Image.LANCZOS)
    cut = remove(crop, session=session, post_process_mask=True)
    alpha = cut.getchannel('A')
    if name in CLOSE:  # cierra huecos entre tortilla y relleno
        k = CLOSE[name]
        alpha = alpha.filter(ImageFilter.MaxFilter(k)).filter(ImageFilter.MinFilter(k))
    alpha = alpha.filter(ImageFilter.GaussianBlur(0.8))
    cut = crop.convert('RGBA')  # color original + máscara limpia
    cut.putalpha(alpha)
    cut = cut.crop(cut.getbbox())
    cut.save(OUT / f'{name}.webp', 'WEBP', quality=86, method=6)
    print(name, cut.size)

# fotos de ambiente (sin recorte)
for name, file, size in [('carne-plancha', 'carne-plancha.jpg', 1600), ('puesto', 'puesto.jpg', 1600),
                         ('mesas-noche', 'mesas-noche.jpg', 1280), ('logo', 'logo.jpg', 700)]:
    im = Image.open(SRC / file).convert('RGB')
    im.thumbnail((size, size), Image.LANCZOS)
    im.save(OUT / f'{name}.webp', 'WEBP', quality=82, method=6)
    im.save(OUT / f'{name}.jpg', quality=84, optimize=True, progressive=True)
    print(name, im.size)
