"""
generate_eyes.py
Generates the elegant car-eye overlay frames (open, half-blink, closed).
Outputs PNG files to assets/eyes/
Uses only Pillow — no external dependencies beyond that.
"""

import math
import os
from PIL import Image, ImageDraw, ImageFilter

from config import VIDEO_WIDTH, VIDEO_HEIGHT, EYE_STYLE

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "assets", "eyes")


def _draw_almond_eye(
    draw: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    w: int,
    h: int,
    openness: float,   # 0.0 = fully closed, 1.0 = fully open
    style: dict,
) -> None:
    """Draw one almond-shaped eye centred at (cx, cy)."""
    effective_h = max(2, int(h * openness))
    half_w = w // 2
    half_h = effective_h // 2

    # --- outer glow ---
    glow_r = style["glow_radius"]
    glow_bbox = [
        cx - half_w - glow_r, cy - half_h - glow_r,
        cx + half_w + glow_r, cy + half_h + glow_r,
    ]
    for i in range(glow_r, 0, -1):
        alpha = int(80 * (i / glow_r) ** 2)
        gc = style["glow_color"] + (alpha,)
        draw.ellipse(
            [cx - half_w - i, cy - half_h - i,
             cx + half_w + i, cy + half_h + i],
            fill=gc,
        )

    # --- white of the eye (sclera) ---
    bbox = [cx - half_w, cy - half_h, cx + half_w, cy + half_h]
    draw.ellipse(bbox, fill=style["fill_color"] + (255,))

    # --- pupil ---
    pupil_r = int(half_h * 0.55)
    pdraw_bbox = [cx - pupil_r, cy - pupil_r, cx + pupil_r, cy + pupil_r]
    draw.ellipse(pdraw_bbox, fill=style["pupil_color"] + (255,))

    # --- specular highlight ---
    hl_r = max(2, pupil_r // 3)
    hl_x = cx - pupil_r // 3
    hl_y = cy - pupil_r // 3
    draw.ellipse(
        [hl_x - hl_r, hl_y - hl_r, hl_x + hl_r, hl_y + hl_r],
        fill=(255, 255, 255, 200),
    )


def create_eye_frame(openness: float, filename: str) -> str:
    """
    Render a transparent RGBA frame with both eyes at the given openness level.
    Returns the path of the saved PNG.
    """
    img = Image.new("RGBA", (VIDEO_WIDTH, VIDEO_HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    style = EYE_STYLE
    w = style["width"]
    h = style["height"]
    gap = style["gap"]
    cy = int(VIDEO_HEIGHT * style["y_offset"])
    cx_center = VIDEO_WIDTH // 2

    # Left eye
    _draw_almond_eye(draw, cx_center - gap // 2 - w // 2, cy, w, h, openness, style)
    # Right eye
    _draw_almond_eye(draw, cx_center + gap // 2 + w // 2, cy, w, h, openness, style)

    # Soft blur to blend with video underneath
    img = img.filter(ImageFilter.GaussianBlur(radius=1.2))

    path = os.path.join(OUTPUT_DIR, filename)
    img.save(path)
    return path


def generate_blink_sequence(fps: int = 30) -> list[str]:
    """
    Generate a full blink animation (open → close → open).
    Returns a list of file paths in order.
    """
    # openness curve: 1 → 0 → 1 over ~12 frames (0.4s at 30fps)
    total_frames = 12
    half = total_frames // 2
    frames = []
    for i in range(half):
        openness = 1.0 - (i / half)
        path = create_eye_frame(openness, f"blink_{i:03d}.png")
        frames.append(path)
    for i in range(half):
        openness = i / half
        path = create_eye_frame(openness, f"blink_{half + i:03d}.png")
        frames.append(path)
    return frames


def generate_static_eyes() -> dict[str, str]:
    """
    Generate the three key static states.
    Returns a dict: {state: filepath}
    """
    states = {
        "open":      1.00,
        "half_open": 0.50,
        "closed":    0.05,
    }
    paths = {}
    for name, openness in states.items():
        path = create_eye_frame(openness, f"eye_{name}.png")
        paths[name] = path
        print(f"  [eyes] {name:>10} → {path}")
    return paths


if __name__ == "__main__":
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print("Generating static eye states...")
    static = generate_static_eyes()

    print("Generating blink sequence...")
    blink_frames = generate_blink_sequence()
    print(f"  [eyes] blink sequence: {len(blink_frames)} frames → {OUTPUT_DIR}")

    print("Done. Eye assets ready.")
