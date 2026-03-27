"""
Lumio Video Generator
Genera videos MP4 con texto cinético para cada plataforma.
Usa Pillow para los frames y imageio-ffmpeg para el MP4.
"""

import os
import sys
import platform
import textwrap
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ── Colores (tema Lumio) ────────────────────────────────────

BG_COLOR    = (10,  15,  30)    # #0A0F1E
BG_CARD     = (20,  25,  41)    # #141929
BG_CARD2    = (26,  32,  52)    # #1a2034
ACCENT      = (245, 166, 35)    # #F5A623
ACCENT_DIM  = (40,  28,  5)     # versión oscura del acento
TEXT        = (232, 236, 240)   # #E8ECF0
TEXT_MUTED  = (100, 112, 135)   # #7A8499
WHITE       = (255, 255, 255)
BLACK       = (0,   0,   0)

# ── Specs por plataforma ────────────────────────────────────

PLATFORM_SPECS = {
    'TikTok':    {'width': 1080, 'height': 1920, 'fps': 24, 'duration': 45, 'orient': 'v'},
    'Instagram': {'width': 1080, 'height': 1920, 'fps': 24, 'duration': 30, 'orient': 'v'},
    'YouTube':   {'width': 1920, 'height': 1080, 'fps': 24, 'duration': 90, 'orient': 'h'},
    'LinkedIn':  {'width': 1920, 'height': 1080, 'fps': 24, 'duration': 60, 'orient': 'h'},
    'Facebook':  {'width': 1280, 'height': 720,  'fps': 24, 'duration': 60, 'orient': 'h'},
    'WhatsApp':  {'width': 720,  'height': 1280, 'fps': 24, 'duration': 30, 'orient': 'v'},
}
# imageio-ffmpeg requiere que width y height sean divisibles por macro_block_size=16
def _align(v, block=16): return (v + block - 1) // block * block

# ── Fuentes ─────────────────────────────────────────────────

_font_cache = {}

def get_font(size, bold=False):
    cache_key = (size, bold)
    if cache_key in _font_cache:
        return _font_cache[cache_key]

    font_paths = []
    sys_name = platform.system()

    if sys_name == 'Windows':
        fonts_dir = os.path.join(os.environ.get('WINDIR', 'C:/Windows'), 'Fonts')
        if bold:
            font_paths = [
                os.path.join(fonts_dir, 'arialbd.ttf'),
                os.path.join(fonts_dir, 'calibrib.ttf'),
                os.path.join(fonts_dir, 'segoeuib.ttf'),
            ]
        else:
            font_paths = [
                os.path.join(fonts_dir, 'arial.ttf'),
                os.path.join(fonts_dir, 'calibri.ttf'),
                os.path.join(fonts_dir, 'segoeui.ttf'),
            ]
    elif sys_name == 'Darwin':
        font_paths = [
            '/Library/Fonts/Arial Bold.ttf' if bold else '/Library/Fonts/Arial.ttf',
            '/System/Library/Fonts/Helvetica.ttc',
        ]
    else:
        font_paths = [
            f'/usr/share/fonts/truetype/dejavu/DejaVuSans{"Bold" if bold else ""}.ttf',
            f'/usr/share/fonts/truetype/liberation/LiberationSans-{"Bold" if bold else "Regular"}.ttf',
            f'/usr/share/fonts/truetype/freefont/Free{"SerifBold" if bold else "Serif"}.ttf',
        ]

    font = None
    for path in font_paths:
        if os.path.exists(path):
            try:
                font = ImageFont.truetype(path, size)
                break
            except Exception:
                continue

    if font is None:
        try:
            font = ImageFont.load_default(size=size)
        except TypeError:
            font = ImageFont.load_default()

    _font_cache[cache_key] = font
    return font


# ── Helpers de dibujo ───────────────────────────────────────

def text_size(draw, text, font):
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def draw_centered(draw, img_width, y, text, font, color):
    w, _ = text_size(draw, text, font)
    x = (img_width - w) // 2
    draw.text((x, y), text, font=font, fill=color)


def draw_wrapped_centered(draw, img_width, y, text, font, color, max_width, line_gap=1.3):
    """Dibuja texto centrado con wrap automático. Devuelve y final."""
    avg_w = text_size(draw, 'M', font)[0]
    chars = max(1, int(max_width / avg_w))
    lines = textwrap.wrap(text, width=chars)
    _, lh = text_size(draw, 'Ag', font)
    cy = y
    for line in lines:
        lw, _ = text_size(draw, line, font)
        x = (img_width - lw) // 2
        draw.text((x, cy), line, font=font, fill=color)
        cy += int(lh * line_gap)
    return cy


def draw_rounded_rect(draw, x1, y1, x2, y2, radius, fill, outline=None, outline_width=2):
    try:
        draw.rounded_rectangle([x1, y1, x2, y2], radius=radius, fill=fill,
                                outline=outline, width=outline_width)
    except Exception:
        draw.rectangle([x1, y1, x2, y2], fill=fill, outline=outline, width=outline_width)


def apply_fade(frame: np.ndarray, alpha: float, bg: tuple = BG_COLOR) -> np.ndarray:
    """Blend frame con el fondo según alpha (0=fondo, 1=frame completo)"""
    if alpha >= 1.0:
        return frame
    if alpha <= 0.0:
        return np.full_like(frame, bg)
    bg_arr = np.array(bg, dtype=np.float32)
    f = frame.astype(np.float32)
    result = bg_arr + (f - bg_arr) * alpha
    return result.clip(0, 255).astype(np.uint8)


# ── Fondo base ──────────────────────────────────────────────

def create_bg(width, height):
    img = Image.new('RGB', (width, height), BG_COLOR)
    draw = ImageDraw.Draw(img)

    # Degradado sutil vertical
    for y in range(0, height, 4):
        t = y / height
        r = int(BG_COLOR[0] + (22 - BG_COLOR[0]) * t * 0.3)
        g = int(BG_COLOR[1] + (28 - BG_COLOR[1]) * t * 0.3)
        b = int(BG_COLOR[2] + (45 - BG_COLOR[2]) * t * 0.3)
        draw.rectangle([0, y, width, y + 4], fill=(r, g, b))

    # Borde dorado superior
    draw.rectangle([0, 0, width, 6], fill=ACCENT)
    return img


def create_photo_bg(width, height, photo_path):
    """Fondo a partir de una foto del agente con overlay oscuro para legibilidad."""
    try:
        photo = Image.open(photo_path).convert('RGB')

        # Resize to cover (mantener ratio, recortar centro)
        pr = photo.width / photo.height
        tr = width / height
        if pr > tr:
            new_h = height
            new_w = int(photo.width * height / photo.height)
        else:
            new_w = width
            new_h = int(photo.height * width / photo.width)
        photo = photo.resize((new_w, new_h), Image.LANCZOS)
        x = (new_w - width) // 2
        y = (new_h - height) // 2
        photo = photo.crop((x, y, x + width, y + height))

        # Overlay oscuro semitransparente
        overlay = Image.new('RGB', (width, height), BG_COLOR)
        img = Image.blend(photo, overlay, 0.60)

        # Borde dorado superior
        ImageDraw.Draw(img).rectangle([0, 0, width, 6], fill=ACCENT)
        return img
    except Exception:
        return create_bg(width, height)


# ── Escenas ─────────────────────────────────────────────────

def render_hook(img: Image.Image, scene: dict, spec: dict):
    """Escena de gancho: texto grande centrado verticalmente"""
    draw = ImageDraw.Draw(img)
    w, h = spec['width'], spec['height']
    is_v = spec['orient'] == 'v'

    fs_title = 88 if is_v else 76
    fs_sub   = 52 if is_v else 44
    pad      = 90 if is_v else 140
    max_w    = w - pad * 2

    headline = scene.get('headline', '')
    subtext  = scene.get('subtext', '')

    font_title = get_font(fs_title, bold=True)
    font_sub   = get_font(fs_sub,   bold=False)

    # Estimar altura total para centrar
    _, th = text_size(draw, 'Ag', font_title)
    lines = textwrap.wrap(headline, width=max(1, int(max_w / text_size(draw, 'M', font_title)[0])))
    total_h = len(lines) * int(th * 1.25) + 16 + (52 if subtext else 0)
    start_y = (h - total_h) // 2 - 40

    # Línea dorada
    bar_w = w // 3
    bar_x = (w - bar_w) // 2
    draw.rectangle([bar_x, start_y - 30, bar_x + bar_w, start_y - 24], fill=ACCENT)

    # Headline
    cy = draw_wrapped_centered(draw, w, start_y, headline, font_title, TEXT, max_w, line_gap=1.2)

    # Subtext
    if subtext:
        cy += 24
        draw_wrapped_centered(draw, w, cy, subtext, font_sub, TEXT_MUTED, max_w)


def render_property(img: Image.Image, scene: dict, spec: dict):
    """Tipo + ubicación"""
    draw = ImageDraw.Draw(img)
    w, h = spec['width'], spec['height']
    is_v = spec['orient'] == 'v'

    fs_badge  = 44 if is_v else 36
    fs_title  = 80 if is_v else 68
    fs_sub    = 52 if is_v else 44
    pad = 90 if is_v else 140
    max_w = w - pad * 2

    tipo     = scene.get('tipo', '')
    headline = scene.get('headline', '')
    subtext  = scene.get('subtext', '')

    # Badge de tipo
    font_badge = get_font(fs_badge, bold=True)
    if tipo:
        bw, bh = text_size(draw, tipo.upper(), font_badge)
        bx = (w - bw - 40) // 2
        by = h // 4
        draw_rounded_rect(draw, bx - 20, by - 12, bx + bw + 20, by + bh + 12,
                          radius=12, fill=ACCENT_DIM, outline=ACCENT, outline_width=3)
        draw.text((bx, by), tipo.upper(), font=font_badge, fill=ACCENT)
        title_y = by + bh + 50
    else:
        title_y = h // 4 + 20

    font_title = get_font(fs_title, bold=True)
    font_sub   = get_font(fs_sub)

    cy = draw_wrapped_centered(draw, w, title_y, headline, font_title, TEXT, max_w, 1.2)
    if subtext:
        cy += 28
        draw_wrapped_centered(draw, w, cy, subtext, font_sub, TEXT_MUTED, max_w)


def render_stats(img: Image.Image, scene: dict, spec: dict):
    """3 stats en tarjetas"""
    draw = ImageDraw.Draw(img)
    w, h = spec['width'], spec['height']
    is_v = spec['orient'] == 'v'

    stats    = scene.get('stats', [])
    headline = scene.get('headline', '')
    subtext  = scene.get('subtext', '')

    fs_hl    = 60 if is_v else 50
    fs_val   = 100 if is_v else 84
    fs_label = 40 if is_v else 34
    fs_sub   = 48 if is_v else 40

    font_hl    = get_font(fs_hl)
    font_val   = get_font(fs_val, bold=True)
    font_label = get_font(fs_label)
    font_sub   = get_font(fs_sub)

    pad = 80 if is_v else 120
    max_w = w - pad * 2

    cy = h // 5
    if headline:
        cy = draw_wrapped_centered(draw, w, cy, headline, font_hl, TEXT_MUTED, max_w)
        cy += 40

    # Cards
    if stats:
        n = len(stats[:3])
        card_w = (w - pad * 2 - (n - 1) * 24) // n
        card_h = int(card_w * (0.8 if is_v else 0.55))
        start_x = pad

        for i, stat in enumerate(stats[:3]):
            cx = start_x + i * (card_w + 24)
            draw_rounded_rect(draw, cx, cy, cx + card_w, cy + card_h,
                              radius=20, fill=BG_CARD2, outline=(40, 52, 80), outline_width=2)

            val_str = str(stat.get('value', ''))
            vw, vh = text_size(draw, val_str, font_val)
            draw.text((cx + (card_w - vw) // 2, cy + 24), val_str, font=font_val, fill=ACCENT)

            lbl = str(stat.get('label', ''))
            lw, lh = text_size(draw, lbl, font_label)
            draw.text((cx + (card_w - lw) // 2, cy + vh + 36), lbl, font=font_label, fill=TEXT_MUTED)

        cy += card_h + 40

    if subtext:
        draw_wrapped_centered(draw, w, cy, subtext, font_sub, TEXT, max_w)


def render_features(img: Image.Image, scene: dict, spec: dict):
    """Lista de características con bullets dorados"""
    draw = ImageDraw.Draw(img)
    w, h = spec['width'], spec['height']
    is_v = spec['orient'] == 'v'

    headline = scene.get('headline', '')
    bullets  = scene.get('bullets', [])
    subtext  = scene.get('subtext', '')

    fs_hl   = 68 if is_v else 56
    fs_item = 54 if is_v else 44
    fs_sub  = 44 if is_v else 36
    pad = 90 if is_v else 140
    max_w = w - pad * 2

    font_hl   = get_font(fs_hl, bold=True)
    font_item = get_font(fs_item)
    font_sub  = get_font(fs_sub)

    _, hl_h = text_size(draw, 'Ag', font_hl)
    _, it_h = text_size(draw, 'Ag', font_item)
    total = hl_h + 40 + len(bullets) * int(it_h * 1.5) + (it_h if subtext else 0)
    cy = max(h // 6, (h - total) // 2 - 20)

    if headline:
        cy = draw_wrapped_centered(draw, w, cy, headline, font_hl, TEXT, max_w, 1.15)
        cy += 40

    for bullet in bullets[:5]:
        bullet_x = pad
        # Dot dorado
        dot_size = 16
        dot_y    = cy + (it_h - dot_size) // 2
        draw.ellipse([bullet_x, dot_y, bullet_x + dot_size, dot_y + dot_size], fill=ACCENT)
        draw.text((bullet_x + dot_size + 20, cy), str(bullet), font=font_item, fill=TEXT)
        cy += int(it_h * 1.55)

    if subtext:
        cy += 16
        draw_wrapped_centered(draw, w, cy, subtext, font_sub, TEXT_MUTED, max_w)


def render_price(img: Image.Image, scene: dict, spec: dict):
    """Precio grande en dorado"""
    draw = ImageDraw.Draw(img)
    w, h = spec['width'], spec['height']
    is_v = spec['orient'] == 'v'

    headline = scene.get('headline', '')
    subtext  = scene.get('subtext', '')
    label    = scene.get('label', 'Precio')

    fs_label = 52 if is_v else 44
    fs_price = 120 if is_v else 96
    fs_sub   = 48 if is_v else 40
    pad = 90

    font_label = get_font(fs_label)
    font_price = get_font(fs_price, bold=True)
    font_sub   = get_font(fs_sub)

    _, ph = text_size(draw, headline, font_price)
    cy = (h - ph) // 2 - 60

    if label:
        draw_centered(draw, w, cy - fs_label - 16, label.upper(), font_label, TEXT_MUTED)

    # Precio en dorado
    pw, _ = text_size(draw, headline, font_price)
    draw.text(((w - pw) // 2, cy), headline, font=font_price, fill=ACCENT)

    if subtext:
        draw_wrapped_centered(draw, w, cy + ph + 28, subtext, font_sub, TEXT_MUTED, w - pad * 2)


def render_cta(img: Image.Image, scene: dict, spec: dict):
    """Llamada a la acción"""
    draw = ImageDraw.Draw(img)
    w, h = spec['width'], spec['height']
    is_v = spec['orient'] == 'v'

    headline = scene.get('headline', '')
    subtext  = scene.get('subtext', '')
    contact  = scene.get('contact', '')

    fs_hl  = 84 if is_v else 70
    fs_sub = 52 if is_v else 44
    fs_ct  = 50 if is_v else 42
    pad = 90 if is_v else 140
    max_w = w - pad * 2

    font_hl  = get_font(fs_hl, bold=True)
    font_sub = get_font(fs_sub)
    font_ct  = get_font(fs_ct, bold=True)

    _, hl_h = text_size(draw, 'Ag', font_hl)
    cy = (h // 2) - hl_h - 60

    # Línea dorada
    bar_w = w // 4
    bar_x = (w - bar_w) // 2
    draw.rectangle([bar_x, cy - 36, bar_x + bar_w, cy - 30], fill=ACCENT)

    cy = draw_wrapped_centered(draw, w, cy, headline, font_hl, TEXT, max_w, 1.2)

    if subtext:
        cy += 28
        cy = draw_wrapped_centered(draw, w, cy, subtext, font_sub, TEXT_MUTED, max_w)

    if contact:
        cy += 50
        cw, ch = text_size(draw, contact, font_ct)
        bx = (w - cw - 60) // 2
        draw_rounded_rect(draw, bx, cy, bx + cw + 60, cy + ch + 28,
                          radius=14, fill=ACCENT_DIM, outline=ACCENT, outline_width=3)
        draw.text((bx + 30, cy + 14), contact, font=font_ct, fill=ACCENT)


def render_scene(scene: dict, spec: dict, bg_image: Image.Image = None) -> np.ndarray:
    """Renderiza un frame estático para la escena."""
    w, h = spec['width'], spec['height']
    img = bg_image.copy() if bg_image is not None else create_bg(w, h)

    scene_type = scene.get('type', 'content')

    if   scene_type == 'hook':     render_hook(img, scene, spec)
    elif scene_type == 'property': render_property(img, scene, spec)
    elif scene_type == 'stats':    render_stats(img, scene, spec)
    elif scene_type == 'features': render_features(img, scene, spec)
    elif scene_type == 'price':    render_price(img, scene, spec)
    elif scene_type == 'cta':      render_cta(img, scene, spec)
    else:
        # Escena genérica: headline + subtext
        draw = ImageDraw.Draw(img)
        fs_t = 72 if spec['orient'] == 'v' else 60
        fs_s = 48 if spec['orient'] == 'v' else 40
        pad = 90
        max_w = w - pad * 2
        font_t = get_font(fs_t, bold=True)
        font_s = get_font(fs_s)
        _, th = text_size(draw, 'Ag', font_t)
        cy = h // 3
        cy = draw_wrapped_centered(draw, w, cy, scene.get('headline', ''), font_t, TEXT, max_w, 1.2)
        if scene.get('subtext'):
            cy += 28
            draw_wrapped_centered(draw, w, cy, scene.get('subtext', ''), font_s, TEXT_MUTED, max_w)

    # Barra de progreso (placeholder — se sobreescribe por escena)
    return np.array(img)


# ── Generador principal ─────────────────────────────────────

def generate_video(script_data: dict, output_path: str, platform: str,
                   photo_paths: list = None) -> str:
    """
    Genera el video MP4.
    script_data: dict con clave 'scenes' (lista de escenas)
    output_path: ruta completa de salida (.mp4)
    photo_paths: lista de rutas absolutas a fotos del agente (opcional)
    Devuelve output_path.
    """
    try:
        import imageio
    except ImportError:
        raise RuntimeError("imageio no está instalado. Ejecutá: pip install imageio imageio-ffmpeg")

    spec = PLATFORM_SPECS.get(platform, PLATFORM_SPECS['TikTok'])
    fps  = spec['fps']
    w, h = _align(spec['width']), _align(spec['height'])

    scenes = script_data.get('scenes', [])
    if not scenes:
        raise ValueError("El script no contiene escenas")

    total_scenes = len(scenes)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    fade_frames = max(4, fps // 4)  # ~0.25s de fade

    writer = imageio.get_writer(
        output_path,
        fps=fps,
        codec='libx264',
        quality=8,
        output_params=['-pix_fmt', 'yuv420p'],
    )

    # Pre-cargar fondos de fotos (una por escena, ciclando)
    photo_bgs = []
    if photo_paths:
        for i in range(len(scenes)):
            path = photo_paths[i % len(photo_paths)]
            photo_bgs.append(create_photo_bg(spec['width'], spec['height'], path))

    for scene_idx, scene in enumerate(scenes):
        duration   = max(2, int(scene.get('duration', 5)))
        n_frames   = duration * fps
        fade_f     = min(fade_frames, n_frames // 4)

        # Renderizar frame estático de la escena
        bg = photo_bgs[scene_idx] if photo_bgs else None
        static = render_scene(scene, spec, bg_image=bg)

        # Superponer barra de progreso base para este escena
        progress_end = (scene_idx + 1) / total_scenes
        prog_w = int(w * progress_end)

        for frame_idx in range(n_frames):
            # Calcular alpha de fade
            if frame_idx < fade_f:
                alpha = frame_idx / fade_f
            elif frame_idx > n_frames - fade_f:
                alpha = (n_frames - frame_idx) / fade_f
            else:
                alpha = 1.0

            frame = apply_fade(static, alpha)

            # Barra de progreso (actualizar por frame)
            current_prog = (scene_idx + frame_idx / n_frames) / total_scenes
            cpw = int(w * current_prog)
            frame[h - 6: h, :] = np.array(BG_COLOR)   # limpiar barra
            if cpw > 0:
                frame[h - 6: h, :cpw] = np.array(ACCENT)  # dibujar progreso

            writer.append_data(frame)

    writer.close()
    return output_path
