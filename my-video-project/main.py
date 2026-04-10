"""
main.py — Honda City Hatchback "Talking Car" Video Generator
=============================================================
Usage:
    python main.py                     # demo mode (no real footage needed)
    python main.py --clips path/       # use your own video clips folder

Clip naming convention (optional — put in assets/clips/):
    scene_1.mp4   →  frontal parked
    scene_2.mp4   →  close-up lights / interior
    scene_3.mp4   →  dynamic rolling shots
    scene_4.mp4   →  still, dark, elegant
    scene_5.mp4   →  frontal with light on

Output: assets/output/honda_city_talking.mp4
"""

import argparse
import os
import sys
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont

try:
    from moviepy.editor import (
        VideoFileClip,
        ImageClip,
        AudioFileClip,
        CompositeVideoClip,
        concatenate_videoclips,
        ColorClip,
    )
    from moviepy.video.fx.fadein import fadein
    from moviepy.video.fx.fadeout import fadeout
except ImportError:
    sys.exit(
        "moviepy not installed. Run: pip install moviepy"
    )

from config import (
    VIDEO_WIDTH, VIDEO_HEIGHT, FPS,
    COLORS, SCENES, TOTAL_DURATION,
    BRAND_TEXT, TAGLINE, EYE_STYLE,
)

BASE_DIR   = os.path.dirname(__file__)
CLIPS_DIR  = os.path.join(BASE_DIR, "assets", "clips")
AUDIO_DIR  = os.path.join(BASE_DIR, "assets", "audio")
EYE_DIR    = os.path.join(BASE_DIR, "assets", "eyes")
OUTPUT_DIR = os.path.join(BASE_DIR, "assets", "output")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_demo_frame(scene: dict, t: float) -> np.ndarray:
    """
    Procedural placeholder frame when no real footage is available.
    Dark gradient + scene label + subtle light animation.
    """
    img = Image.new("RGB", (VIDEO_WIDTH, VIDEO_HEIGHT), scene["bg_color"])
    draw = ImageDraw.Draw(img)

    # Pulsing light (simulates car light breath)
    pulse = 0.5 + 0.5 * math.sin(t * math.pi * 1.5)
    radius = int(VIDEO_WIDTH * 0.35 * (0.85 + 0.15 * pulse))
    glow_alpha = int(60 * pulse)
    overlay = Image.new("RGBA", (VIDEO_WIDTH, VIDEO_HEIGHT), (0, 0, 0, 0))
    ov_draw = ImageDraw.Draw(overlay)
    cx, cy = VIDEO_WIDTH // 2, VIDEO_HEIGHT // 2
    ov_draw.ellipse(
        [cx - radius, cy - radius, cx + radius, cy + radius],
        fill=(195, 195, 220, glow_alpha),
    )
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(img)

    # Scene label (top)
    try:
        font_label = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 28)
        font_line  = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 52)
    except OSError:
        font_label = ImageFont.load_default()
        font_line  = font_label

    draw.text(
        (60, 80), f"ESCENA {scene['id']}  •  {scene['label']}",
        fill=(120, 120, 140), font=font_label,
    )

    # Voice line (bottom third)
    line = scene["voice_line"]
    bbox = draw.textbbox((0, 0), line, font=font_line)
    text_w = bbox[2] - bbox[0]
    draw.text(
        ((VIDEO_WIDTH - text_w) // 2, int(VIDEO_HEIGHT * 0.72)),
        line, fill=(235, 235, 245), font=font_line,
    )

    return np.array(img)


def _load_or_demo_clip(scene: dict) -> "VideoFileClip | ColorClip":
    """Return real clip if available, else a procedural demo clip."""
    duration = scene["end"] - scene["start"]
    path = os.path.join(CLIPS_DIR, f"scene_{scene['id']}.mp4")

    if os.path.exists(path):
        clip = VideoFileClip(path).subclip(0, duration)
        # Resize to target resolution
        clip = clip.resize((VIDEO_WIDTH, VIDEO_HEIGHT))
        print(f"  [clip] scene {scene['id']} ← {path}")
        return clip
    else:
        # Demo mode: generate procedural frame sequence
        print(f"  [clip] scene {scene['id']} ← DEMO (no footage found at {path})")
        from moviepy.video.VideoClip import VideoClip
        clip = VideoClip(
            lambda t: _make_demo_frame(scene, t),
            duration=duration,
        ).set_fps(FPS)
        return clip


def _build_eye_overlay(scene: dict) -> "ImageClip | None":
    """Composite the eye PNG (open state) over the scene duration."""
    if not scene.get("eyes"):
        return None

    eye_path = os.path.join(EYE_DIR, "eye_open.png")
    if not os.path.exists(eye_path):
        print(f"  [eyes] {eye_path} not found — run generate_eyes.py first")
        return None

    duration = scene["end"] - scene["start"]
    blink_at = scene.get("eye_blink_at")

    blink_frames_dir = EYE_DIR
    blink_files = sorted(
        f for f in os.listdir(blink_frames_dir) if f.startswith("blink_") and f.endswith(".png")
    )

    if blink_at is not None and blink_files:
        # Build a clip that's open, blinks, then open again
        from moviepy.video.VideoClip import VideoClip

        blink_duration = len(blink_files) / FPS
        blink_images = [
            np.array(Image.open(os.path.join(blink_frames_dir, f)))
            for f in blink_files
        ]
        open_img = np.array(Image.open(eye_path))

        def eye_frame(t):
            elapsed = t
            if blink_at <= elapsed < blink_at + blink_duration:
                frame_idx = int((elapsed - blink_at) * FPS)
                frame_idx = min(frame_idx, len(blink_images) - 1)
                return blink_images[frame_idx]
            return open_img

        overlay = VideoClip(eye_frame, duration=duration).set_fps(FPS)
    else:
        overlay = ImageClip(eye_path).set_duration(duration)

    return overlay.set_pos("center").set_opacity(0.88)


def _build_scene_clip(scene: dict) -> "CompositeVideoClip":
    """Assemble base footage + eye overlay + audio for one scene."""
    base = _load_or_demo_clip(scene)
    duration = scene["end"] - scene["start"]

    layers = [base]

    eye_overlay = _build_eye_overlay(scene)
    if eye_overlay:
        layers.append(eye_overlay)

    composite = CompositeVideoClip(layers, size=(VIDEO_WIDTH, VIDEO_HEIGHT))
    composite = composite.set_duration(duration)

    # Attach scene audio if available
    audio_candidates = [
        os.path.join(AUDIO_DIR, f"scene_{scene['id']}.mp3"),
        os.path.join(AUDIO_DIR, f"scene_{scene['id']}.wav"),
    ]
    for ap in audio_candidates:
        if os.path.exists(ap):
            audio = AudioFileClip(ap).subclip(0, min(AudioFileClip(ap).duration, duration))
            composite = composite.set_audio(audio)
            print(f"  [audio] scene {scene['id']} ← {ap}")
            break

    return composite


def _build_outro() -> "CompositeVideoClip":
    """Final 2s black card with brand text + tagline."""
    duration = 2.0

    bg = ColorClip((VIDEO_WIDTH, VIDEO_HEIGHT), color=COLORS["black"], duration=duration)

    brand_img  = Image.new("RGBA", (VIDEO_WIDTH, VIDEO_HEIGHT), (0, 0, 0, 0))
    brand_draw = ImageDraw.Draw(brand_img)

    try:
        font_brand   = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 64)
        font_tagline = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 30)
    except OSError:
        font_brand = font_tagline = ImageFont.load_default()

    # Honda red bar
    brand_draw.rectangle([0, VIDEO_HEIGHT // 2 - 4, VIDEO_WIDTH, VIDEO_HEIGHT // 2 + 4],
                         fill=(195, 0, 0, 255))

    # Brand name
    bb = brand_draw.textbbox((0, 0), BRAND_TEXT, font=font_brand)
    bw = bb[2] - bb[0]
    brand_draw.text(
        ((VIDEO_WIDTH - bw) // 2, VIDEO_HEIGHT // 2 - 90),
        BRAND_TEXT, fill=(255, 255, 255, 255), font=font_brand,
    )

    # Tagline
    tb = brand_draw.textbbox((0, 0), TAGLINE, font=font_tagline)
    tw = tb[2] - tb[0]
    brand_draw.text(
        ((VIDEO_WIDTH - tw) // 2, VIDEO_HEIGHT // 2 + 30),
        TAGLINE, fill=(180, 180, 190, 220), font=font_tagline,
    )

    brand_layer = ImageClip(np.array(brand_img)).set_duration(duration)
    return CompositeVideoClip([bg, brand_layer], size=(VIDEO_WIDTH, VIDEO_HEIGHT))


def build_video(use_merged_audio: bool = True) -> str:
    """
    Assemble all scenes + outro into the final video.
    Returns the output path.
    """
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("\n== Building scene clips ==")
    scene_clips = [_build_scene_clip(s) for s in SCENES]

    print("\n== Building outro ==")
    outro = _build_outro()

    print("\n== Concatenating ==")
    all_clips = scene_clips + [outro]

    # Cross-fade between scenes for elegance
    faded = []
    for i, clip in enumerate(all_clips):
        c = clip
        if i > 0:
            c = fadein(c, 0.4)
        if i < len(all_clips) - 1:
            c = fadeout(c, 0.4)
        faded.append(c)

    final = concatenate_videoclips(faded, method="compose")

    # Optionally overlay merged full audio track
    merged_audio_path = os.path.join(AUDIO_DIR, "full_audio.mp3")
    if use_merged_audio and os.path.exists(merged_audio_path):
        print(f"  [audio] using merged track: {merged_audio_path}")
        full_audio = AudioFileClip(merged_audio_path)
        final = final.set_audio(full_audio)

    output_path = os.path.join(OUTPUT_DIR, "honda_city_talking.mp4")
    print(f"\n== Exporting → {output_path} ==")
    final.write_videofile(
        output_path,
        fps=FPS,
        codec="libx264",
        audio_codec="aac",
        bitrate="8000k",
        threads=4,
        preset="slow",
        ffmpeg_params=["-crf", "18"],
    )

    print(f"\nDone! Video saved to: {output_path}")
    return output_path


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Honda City Talking Car Video Generator")
    parser.add_argument(
        "--clips", default=None,
        help="Path to folder with scene_N.mp4 footage (default: assets/clips/)",
    )
    parser.add_argument(
        "--no-merged-audio", action="store_true",
        help="Use per-scene audio instead of merged full track",
    )
    args = parser.parse_args()

    if args.clips:
        CLIPS_DIR = args.clips

    build_video(use_merged_audio=not args.no_merged_audio)
