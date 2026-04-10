"""
generate_audio.py
Generates one MP3/WAV per scene using gTTS (Google TTS).
Falls back to pyttsx3 (offline) if no internet is available.

Output: assets/audio/scene_N.mp3
"""

import os
import sys
import time

from config import SCENES, VOICE_LANG, VOICE_SLOW

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "assets", "audio")


def _generate_with_gtts(text: str, path: str) -> bool:
    """Try gTTS. Returns True on success."""
    try:
        from gtts import gTTS
        tts = gTTS(text=text, lang=VOICE_LANG, slow=VOICE_SLOW)
        tts.save(path)
        return True
    except Exception as e:
        print(f"  [gtts] failed: {e}")
        return False


def _generate_with_pyttsx3(text: str, path: str) -> bool:
    """Offline fallback with pyttsx3. Returns True on success."""
    try:
        import pyttsx3
        engine = pyttsx3.init()

        # Try to pick a Spanish voice
        voices = engine.getProperty("voices")
        es_voice = next(
            (v for v in voices if "es" in (v.languages[0] if v.languages else "")),
            None,
        )
        if es_voice:
            engine.setProperty("voice", es_voice.id)

        engine.setProperty("rate", 130)   # slow & dramatic
        engine.setProperty("volume", 0.9)
        engine.save_to_file(text, path)
        engine.runAndWait()
        return os.path.exists(path)
    except Exception as e:
        print(f"  [pyttsx3] failed: {e}")
        return False


def generate_scene_audio(scene: dict) -> str | None:
    """Generate audio for a single scene. Returns output path or None."""
    n = scene["id"]
    text = scene["voice_line"]
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    path_mp3 = os.path.join(OUTPUT_DIR, f"scene_{n}.mp3")

    print(f"  Scene {n}: \"{text}\"")

    if _generate_with_gtts(text, path_mp3):
        print(f"    → {path_mp3}  [gTTS]")
        return path_mp3

    # Fallback: pyttsx3 saves as wav
    path_wav = os.path.join(OUTPUT_DIR, f"scene_{n}.wav")
    if _generate_with_pyttsx3(text, path_wav):
        print(f"    → {path_wav}  [pyttsx3 offline]")
        return path_wav

    print(f"    [WARNING] Could not generate audio for scene {n}. Add scene_{n}.mp3 manually.")
    return None


def generate_all_audio() -> dict[int, str | None]:
    """Generate audio for every scene. Returns {scene_id: path}."""
    print("Generating scene audio...")
    results = {}
    for scene in SCENES:
        results[scene["id"]] = generate_scene_audio(scene)
        time.sleep(0.3)   # be gentle with Google TTS rate limits
    return results


def merge_audio_with_silence(
    scene_paths: dict[int, str | None],
    output_path: str,
    total_duration: float,
) -> str:
    """
    Place each scene's audio at the right timestamp and export a single track.
    Uses pydub. Gaps are filled with silence.
    """
    try:
        from pydub import AudioSegment

        master = AudioSegment.silent(duration=int(total_duration * 1000))

        for scene in SCENES:
            sid = scene["id"]
            path = scene_paths.get(sid)
            if not path or not os.path.exists(path):
                continue

            start_ms = int(scene["start"] * 1000)
            clip = AudioSegment.from_file(path)

            # Trim or pad to fit within the scene window
            max_ms = int((scene["end"] - scene["start"]) * 1000)
            clip = clip[:max_ms]

            # Fade in/out for elegance
            clip = clip.fade_in(200).fade_out(300)
            master = master.overlay(clip, position=start_ms)

        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        master.export(output_path, format="mp3")
        print(f"  [audio] merged → {output_path}")
        return output_path

    except ImportError:
        print("  [audio] pydub not installed — skipping merge. Install: pip install pydub")
        return None


if __name__ == "__main__":
    from config import TOTAL_DURATION

    scene_paths = generate_all_audio()
    merged = merge_audio_with_silence(
        scene_paths,
        os.path.join(OUTPUT_DIR, "full_audio.mp3"),
        TOTAL_DURATION,
    )
    if merged:
        print(f"\nFull audio track ready: {merged}")
    else:
        print("\nIndividual scene files ready in:", OUTPUT_DIR)
