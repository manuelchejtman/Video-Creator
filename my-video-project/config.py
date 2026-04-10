# Video configuration for Honda City Hatchback "Talking Car" ad
# Resolution and framerate
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920   # 9:16 vertical (Instagram Reels / TikTok)
FPS = 30

# Color palette — dark, elegant, minimal
COLORS = {
    "black":      (0,   0,   0),
    "dark_gray":  (15,  15,  20),
    "honda_red":  (195, 0,   0),
    "white":      (255, 255, 255),
    "silver":     (180, 180, 190),
}

# Scenes: each entry defines timing, text, and style
SCENES = [
    {
        "id": 1,
        "start": 0.0,
        "end": 3.0,
        "label": "Plano frontal — ojos en parabrisas",
        "voice_line": "Hola…",
        "bg_color": (10, 10, 15),
        "eyes": True,
        "eye_blink_at": 1.5,       # seconds into scene
    },
    {
        "id": 2,
        "start": 3.0,
        "end": 7.0,
        "label": "Close-up luces / volante / interior",
        "voice_line": "Soy el auto que probaste hoy…",
        "bg_color": (8, 8, 12),
        "eyes": False,
    },
    {
        "id": 3,
        "start": 7.0,
        "end": 12.0,
        "label": "Tomas dinámicas — rodando / llantas / interior",
        "voice_line": "Solo te quería decir algo…",
        "bg_color": (12, 12, 18),
        "eyes": False,
    },
    {
        "id": 4,
        "start": 12.0,
        "end": 17.0,
        "label": "Auto quieto — oscuro / elegante",
        "voice_line": "No todos vuelven por mí…",
        "bg_color": (5, 5, 8),
        "eyes": True,
        "eye_blink_at": 3.0,
    },
    {
        "id": 5,
        "start": 17.0,
        "end": 20.0,
        "label": "Luz prendida — plano frontal fuerte",
        "voice_line": "Pero los que lo hacen… no se arrepienten.",
        "bg_color": (20, 20, 28),
        "eyes": True,
        "eye_blink_at": None,
    },
]

TOTAL_DURATION = 20.0

# Logo / watermark
BRAND_TEXT = "Honda City Hatchback"
TAGLINE    = "Tu próxima decisión ya te está esperando."

# Voice settings (gTTS / pyttsx3)
VOICE_LANG   = "es"     # Spanish
VOICE_SLOW   = True     # slower, more dramatic delivery
VOICE_GENDER = "male"   # conceptual — change TTS engine per preference

# Eye overlay style
EYE_STYLE = {
    "shape":        "almond",     # almond-shaped — elegant, not cartoonish
    "fill_color":   (255, 255, 255),
    "pupil_color":  (30,  30,  50),
    "glow_color":   (200, 220, 255),
    "glow_radius":  18,
    "width":        260,
    "height":       90,
    "gap":          80,           # horizontal gap between eyes
    "y_offset":     0.38,         # vertical position (fraction of frame height)
}
