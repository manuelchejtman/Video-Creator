# Honda City Hatchback — "Talking Car" Video Generator

Video publicitario de 20 segundos donde el Honda City Hatchback habla como personaje.
Estilo: **elegante · minimalista · inquietante** (inspirado en Cars, pero premium).

---

## Estructura del proyecto

```
my-video-project/
├── config.py           # Tiempos, colores, escenas, estilos
├── generate_eyes.py    # Genera PNGs de los ojos (abierto / parpadeo / cerrado)
├── generate_audio.py   # Genera el audio de cada escena con TTS
├── main.py             # Ensambla el video final con moviepy
├── requirements.txt
└── assets/
    ├── clips/          # ← Poné acá tus videos: scene_1.mp4 … scene_5.mp4
    ├── eyes/           # Frames de ojos generados automáticamente
    ├── audio/          # Audios TTS por escena
    └── output/         # Video final exportado
```

---

## Guión completo

| Escena | Tiempo | Plano | Voz |
|--------|--------|-------|-----|
| 1 | 0–3s | Frontal estacionado + ojos en parabrisas | *"Hola…"* |
| 2 | 3–7s | Close-up luces / volante / interior | *"Soy el auto que probaste hoy…"* |
| 3 | 7–12s | Tomas dinámicas — rodando / llantas | *"Solo te quería decir algo…"* |
| 4 | 12–17s | Auto quieto, oscuro, elegante | *"No todos vuelven por mí…"* |
| 5 | 17–20s | Luz prendida, plano fuerte frontal | *"Pero los que lo hacen… no se arrepienten."* |
| Outro | 20–22s | Pantalla negra + logo Honda | — |

---

## Instalación

```bash
# 1. Crear entorno virtual
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Instalar FFmpeg (requerido por moviepy)
# Ubuntu/Debian:
sudo apt install ffmpeg
# macOS:
brew install ffmpeg
# Windows: https://ffmpeg.org/download.html
```

---

## Uso

### Paso 1 — Generar los ojos

```bash
python generate_eyes.py
```

Genera en `assets/eyes/`:
- `eye_open.png` — ojos abiertos (sobre el parabrisas)
- `eye_half_open.png` — medio cerrados
- `eye_closed.png` — cerrados
- `blink_000.png … blink_011.png` — secuencia de parpadeo (12 frames)

### Paso 2 — Generar el audio

```bash
python generate_audio.py
```

- Usa **gTTS** (requiere internet) para voz española lenta y dramática.
- Fallback offline: **pyttsx3**.
- Genera `assets/audio/scene_N.mp3` + `full_audio.mp3` mezclado.

> **Tip:** Para una voz más cinematográfica usá ElevenLabs, Murf.ai o grabá la voz real.
> Solo reemplazá los archivos en `assets/audio/` con el mismo nombre.

### Paso 3 — Agregar tu footage (opcional)

Copiá tus clips del Honda City a `assets/clips/` con estos nombres:

```
scene_1.mp4   →  Auto estacionado de frente
scene_2.mp4   →  Close-up: luces, volante, interior
scene_3.mp4   →  Tomas dinámicas (rodando, llantas)
scene_4.mp4   →  Auto quieto, iluminación oscura
scene_5.mp4   →  Plano frontal con luz encendida
```

Si no tenés footage, el script genera **escenas demo** procedurales automáticamente.

### Paso 4 — Ensamblar el video

```bash
# Con footage propio
python main.py --clips assets/clips/

# Modo demo (sin footage)
python main.py
```

Salida: `assets/output/honda_city_talking.mp4`

---

## Personalización clave

### Cambiar el estilo de los ojos (`config.py`)

```python
EYE_STYLE = {
    "shape":       "almond",       # forma elegante, no caricaturesca
    "width":       260,            # más angosto = más misterioso
    "height":      90,
    "glow_color":  (200, 220, 255), # tono azulado frío
    "y_offset":    0.38,           # posición vertical (fracción del frame)
}
```

### Cambiar la voz

- **Masculina suave** (confianza + misterio): `VOICE_SLOW = True` + hombre
- **Femenina calmada** (rompe expectativa): cambiar en tu TTS a voz femenina ES

### Ajustar tiempos

Editá el array `SCENES` en `config.py`. Cada escena tiene `start` y `end` en segundos.

---

## Stack técnico

| Herramienta | Uso |
|-------------|-----|
| `moviepy` | Edición y ensamblado de video |
| `Pillow` | Generación de overlays de ojos |
| `gTTS` | Text-to-speech en español |
| `pydub` | Mezcla de pistas de audio |
| `FFmpeg` | Codec backend |

---

## Tips para hacerlo viral

- NO lo hagas infantil — mantené la paleta oscura y elegante
- El silencio antes de *"No todos vuelven por mí…"* es lo que engancha
- Los ojos **parpadean una sola vez** por escena — si parpadean mucho, pierden magia
- Terminá siempre en negro con el logo — el corte limpio da más peso a la frase final
