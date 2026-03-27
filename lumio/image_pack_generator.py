"""
Lumio — Image Pack Generator
Crea imágenes de marketing para cada plataforma a partir de fotos del agente
(o imágenes generadas con Imagen 3). Agrega watermark con el logo del agente.
"""

import os
import textwrap
import platform as _platform
from PIL import Image, ImageDraw, ImageFont

# ── Colores (mismo tema que video_generator) ────────────────

BG_COLOR   = (10,  15,  30)
ACCENT     = (245, 166, 35)
TEXT       = (232, 236, 240)
TEXT_MUTED = (156, 163, 175)

# ── Specs por plataforma ────────────────────────────────────

PACK_SPECS = {
    'Instagram_feed':    {'width': 1080, 'height': 1080, 'label': 'Instagram Feed',       'orient': 'square'},
    'Instagram_stories': {'width': 1080, 'height': 1920, 'label': 'Instagram Stories',    'orient': 'v'},
    'TikTok':            {'width': 1080, 'height': 1920, 'label': 'TikTok',                'orient': 'v'},
    'YouTube':           {'width': 1920, 'height': 1080, 'label': 'YouTube Thumbnail',    'orient': 'h'},
    'LinkedIn':          {'width': 1920, 'height': 1080, 'label': 'LinkedIn',              'orient': 'h'},
    'Facebook':          {'width': 1280, 'height': 720,  'label': 'Facebook',              'orient': 'h'},
    'WhatsApp':          {'width': 1080, 'height': 1920, 'label': 'WhatsApp Estado',       'orient': 'v'},
    'Zonaprop':          {'width': 1200, 'height': 900,  'label': 'Zonaprop/Argenprop',    'orient': 'h'},
}

# ── Fuentes ─────────────────────────────────────────────────

_font_cache: dict = {}

def _get_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    key = (size, bold)
    if key in _font_cache:
        return _font_cache[key]

    sys = _platform.system()
    if sys == 'Windows':
        d = os.path.join(os.environ.get('WINDIR', 'C:/Windows'), 'Fonts')
        paths = [os.path.join(d, 'arialbd.ttf' if bold else 'arial.ttf'),
                 os.path.join(d, 'calibrib.ttf' if bold else 'calibri.ttf')]
    elif sys == 'Darwin':
        paths = [f'/Library/Fonts/Arial{"Bold" if bold else ""}.ttf',
                 '/System/Library/Fonts/Helvetica.ttc']
    else:
        paths = [f'/usr/share/fonts/truetype/dejavu/DejaVuSans{"Bold" if bold else ""}.ttf',
                 f'/usr/share/fonts/truetype/liberation/LiberationSans-{"Bold" if bold else "Regular"}.ttf']

    font = None
    for p in paths:
        if os.path.exists(p):
            try:
                font = ImageFont.truetype(p, size)
                break
            except Exception:
                pass
    if font is None:
        try:
            font = ImageFont.load_default(size=size)
        except TypeError:
            font = ImageFont.load_default()

    _font_cache[key] = font
    return font


# ── Helpers ─────────────────────────────────────────────────

def _tsize(draw: ImageDraw.ImageDraw, text: str, font) -> tuple[int, int]:
    bb = draw.textbbox((0, 0), text, font=font)
    return bb[2] - bb[0], bb[3] - bb[1]


def _draw_wrapped(draw: ImageDraw.ImageDraw, x: int, y: int,
                  text: str, font, color, max_w: int, gap: float = 1.2) -> int:
    avg = _tsize(draw, 'M', font)[0] or 1
    lines = textwrap.wrap(text, width=max(1, int(max_w / avg)))
    _, lh = _tsize(draw, 'Ag', font)
    for line in lines:
        draw.text((x, y), line, font=font, fill=color)
        y += int(lh * gap)
    return y


def _resize_cover(img: Image.Image, w: int, h: int) -> Image.Image:
    pr = img.width / img.height
    tr = w / h
    if pr > tr:
        nw, nh = int(img.width * h / img.height), h
    else:
        nw, nh = w, int(img.height * w / img.width)
    img = img.resize((nw, nh), Image.LANCZOS)
    x, y = (nw - w) // 2, (nh - h) // 2
    return img.crop((x, y, x + w, y + h))


def _dark_overlay(img: Image.Image, alpha: float = 0.58) -> Image.Image:
    overlay = Image.new('RGBA', img.size, (BG_COLOR[0], BG_COLOR[1], BG_COLOR[2], int(255 * alpha)))
    base = img.convert('RGBA')
    return Image.alpha_composite(base, overlay).convert('RGB')


def _add_logo(img: Image.Image, logo_path: str,
              padding: int = 28, max_dim: int = 110) -> Image.Image:
    try:
        logo = Image.open(logo_path).convert('RGBA')
        ratio = min(max_dim / logo.width, max_dim / logo.height)
        logo = logo.resize((int(logo.width * ratio), int(logo.height * ratio)), Image.LANCZOS)
        # 75% opacity
        r, g, b, a = logo.split()
        logo.putalpha(a.point(lambda v: int(v * 0.78)))
        base = img.convert('RGBA')
        lw, lh = logo.size
        bw, bh = base.size
        base.paste(logo, (bw - lw - padding, bh - lh - padding), logo)
        return base.convert('RGB')
    except Exception:
        return img


# ── Core renderer ────────────────────────────────────────────

def _render_platform_image(bg: Image.Image, prop: dict,
                            spec: dict, logo_path: str | None) -> Image.Image:
    w, h = spec['width'], spec['height']
    is_v = spec['orient'] == 'v'
    is_sq = spec['orient'] == 'square'

    img = _resize_cover(bg, w, h)
    img = _dark_overlay(img, 0.58)
    draw = ImageDraw.Draw(img)

    # Gold top bar
    draw.rectangle([0, 0, w, 8], fill=ACCENT)

    pad = 56 if is_v else (60 if is_sq else 80)
    max_w = w - pad * 2

    tipo     = prop.get('tipo', '')
    precio   = prop.get('precio', '')
    ubicacion = prop.get('ubicacion', '')
    metros   = prop.get('metros_cuadrados', '')
    recamaras = prop.get('recamaras', '')
    banos    = prop.get('banos', '')

    # Font sizes
    fs_badge = 30 if is_v else (26 if is_sq else 24)
    fs_price = 68 if is_v else (58 if is_sq else 50)
    fs_loc   = 34 if is_v else (30 if is_sq else 27)
    fs_stat  = 28 if is_v else (24 if is_sq else 22)

    fb  = _get_font(fs_badge, bold=True)
    fp  = _get_font(fs_price, bold=True)
    fl  = _get_font(fs_loc)
    fs  = _get_font(fs_stat)

    # Content in lower ~45% of frame
    cy = int(h * 0.52)

    # Tipo badge
    if tipo:
        bw_t, bh_t = _tsize(draw, tipo.upper(), fb)
        rx1, ry1 = pad - 14, cy - 10
        rx2, ry2 = pad + bw_t + 14, cy + bh_t + 10
        try:
            draw.rounded_rectangle([rx1, ry1, rx2, ry2], radius=8,
                                   fill=(40, 28, 5), outline=ACCENT, width=2)
        except Exception:
            draw.rectangle([rx1, ry1, rx2, ry2], fill=(40, 28, 5), outline=ACCENT, width=2)
        draw.text((pad, cy), tipo.upper(), font=fb, fill=ACCENT)
        cy += bh_t + 22

    # Precio
    if precio:
        cy = _draw_wrapped(draw, pad, cy, precio, fp, TEXT, max_w, 1.1)
        cy += 10

    # Ubicación
    if ubicacion:
        cy = _draw_wrapped(draw, pad, cy, ubicacion, fl, TEXT_MUTED, max_w, 1.1)
        cy += 10

    # Stats
    stats_parts = []
    if metros:    stats_parts.append(f"{metros} m²")
    if recamaras: stats_parts.append(f"{recamaras} amb.")
    if banos:     stats_parts.append(f"{banos} baños")
    if stats_parts:
        draw.text((pad, cy), "  ·  ".join(stats_parts), font=fs, fill=TEXT_MUTED)

    # Logo watermark
    if logo_path and os.path.exists(logo_path):
        img = _add_logo(img, logo_path)

    return img


# ── Public API ───────────────────────────────────────────────

def generate_image_pack(
    property_data: dict,
    photo_paths: list[str],
    output_dir: str,
    logo_path: str | None = None,
    extra_images: list[Image.Image] | None = None,
) -> list[dict]:
    """
    Genera imágenes de marketing para todas las plataformas.

    property_data: dict con tipo, precio, ubicacion, metros_cuadrados, recamaras, banos
    photo_paths:   rutas absolutas a fotos subidas por el agente
    output_dir:    directorio donde guardar los JPGs
    logo_path:     ruta absoluta al logo del agente (o None)
    extra_images:  imágenes PIL extra (de Imagen 3, opcional)

    Devuelve lista de dicts: {key, label, filename, filepath, url_path}
    """
    os.makedirs(output_dir, exist_ok=True)

    # Pool de imágenes de fondo: fotos propias + imágenes IA
    bg_pool: list[Image.Image] = []
    for p in photo_paths:
        try:
            bg_pool.append(Image.open(p).convert('RGB'))
        except Exception:
            pass
    if extra_images:
        bg_pool.extend(extra_images)

    # Fallback: fondo sólido Lumio
    if not bg_pool:
        fallback = Image.new('RGB', (1080, 1080), BG_COLOR)
        bg_pool.append(fallback)

    results = []
    for i, (key, spec) in enumerate(PACK_SPECS.items()):
        bg = bg_pool[i % len(bg_pool)]
        img = _render_platform_image(bg, property_data, spec, logo_path)
        filename = f"{key}.jpg"
        filepath = os.path.join(output_dir, filename)
        img.save(filepath, 'JPEG', quality=92)
        results.append({
            'key':      key,
            'label':    spec['label'],
            'filename': filename,
            'filepath': filepath,
        })

    return results
