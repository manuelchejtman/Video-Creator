"""
Lumio — Imagen 3 integration (Google Gemini API)
Genera imágenes de marketing para propiedades inmobiliarias.
"""

import io
from PIL import Image


ASPECT_RATIOS = {
    'v':      '9:16',
    'h':      '16:9',
    'square': '1:1',
}


def _build_prompts(property_data: dict) -> list[str]:
    tipo        = property_data.get('tipo', 'propiedad')
    ubicacion   = property_data.get('ubicacion', 'zona premium')
    caract      = property_data.get('caracteristicas', '')
    metros      = property_data.get('metros_cuadrados', '')
    precio      = property_data.get('precio', '')

    base = f"Professional real estate photography, {tipo}"
    if ubicacion:
        base += f" in {ubicacion}"
    if metros:
        base += f", {metros} square meters"
    if caract:
        base += f", {caract}"

    return [
        (base + ", modern luxury interior design, warm natural golden hour lighting, "
         "high-end architecture, clean minimalist style, photo-realistic, 8k quality"),
        (f"Luxury real estate lifestyle photo, upscale {tipo}, "
         "bright open space, floor-to-ceiling windows, modern furniture, "
         "natural light, premium property, professional photography, photo-realistic"),
        (f"Aerial or wide establishing shot of premium residential property in {ubicacion}, "
         "golden hour sunset lighting, upscale neighborhood, lush surroundings, "
         "drone photography style, photo-realistic"),
    ]


def generate_marketing_images(
    api_key: str,
    model: str,
    property_data: dict,
    n: int = 2,
    orient: str = 'v',
) -> list[Image.Image]:
    """
    Genera n imágenes de marketing con Imagen 3.
    Devuelve lista de PIL.Image. Si falla, devuelve lista vacía.
    orient: 'v' | 'h' | 'square'
    """
    if not api_key:
        return []

    try:
        from google import genai
        from google.genai import types as gtypes
    except ImportError:
        return []

    try:
        client = genai.Client(api_key=api_key)
        prompts = _build_prompts(property_data)
        aspect  = ASPECT_RATIOS.get(orient, '9:16')

        images = []
        for i, prompt in enumerate(prompts[:n]):
            try:
                response = client.models.generate_images(
                    model=model,
                    prompt=prompt,
                    config=gtypes.GenerateImagesConfig(
                        number_of_images=1,
                        aspect_ratio=aspect,
                        safety_filter_level='block_only_high',
                        person_generation='dont_allow',
                    ),
                )
                for gi in response.generated_images:
                    pil = Image.open(io.BytesIO(gi.image.image_bytes)).convert('RGB')
                    images.append(pil)
            except Exception:
                continue

        return images

    except Exception:
        return []
