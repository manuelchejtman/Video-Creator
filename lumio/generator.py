import json
import os
import re
import time
import random
import uuid
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, current_app, send_from_directory
from flask_login import login_required, current_user
from models import db, Property, PropertyPhoto, GeneratedContent
from werkzeug.utils import secure_filename
import anthropic

ALLOWED_PHOTO_EXTENSIONS = {'jpg', 'jpeg', 'png', 'webp'}

def _allowed_photo(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_PHOTO_EXTENSIONS


def _save_property_photos(files, user_id, prop_id):
    """Guarda las fotos subidas y devuelve lista de PropertyPhoto (sin agregar a la sesión)."""
    upload_dir = os.path.join(current_app.root_path, 'static', 'uploads',
                              str(user_id), str(prop_id))
    os.makedirs(upload_dir, exist_ok=True)

    photos = []
    for order, f in enumerate(files):
        if not f or not f.filename or not _allowed_photo(f.filename):
            continue
        ext = f.filename.rsplit('.', 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{ext}"
        f.save(os.path.join(upload_dir, filename))
        rel_path = f"uploads/{user_id}/{prop_id}/{filename}"
        photos.append(PropertyPhoto(
            property_id=prop_id,
            filename=filename,
            filepath=rel_path,
            order=order,
        ))
    return photos

generator = Blueprint('generator', __name__, url_prefix='/generar')

PLATFORMS = ['Instagram', 'TikTok', 'YouTube', 'LinkedIn', 'Facebook', 'WhatsApp', 'Zonaprop/Argenprop']


def get_anthropic_client():
    return anthropic.Anthropic(api_key=current_app.config['ANTHROPIC_API_KEY'])


def load_hooks():
    path = os.path.join(current_app.root_path, 'nicho_packs', 'inmobiliario', 'ganchos.json')
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def load_prompts():
    from nicho_packs.inmobiliario import prompts
    return prompts


def build_system_prompt(user):
    p = load_prompts()
    voice_context = ''
    if user.voice_profile:
        voice_context = user.voice_profile.to_prompt_context()
    return p.BASE_SYSTEM_PROMPT.format(voice_profile_context=voice_context or 'Agente inmobiliario profesional.')


def call_claude(system_prompt, user_message):
    client = get_anthropic_client()
    message = client.messages.create(
        model=current_app.config['CLAUDE_MODEL'],
        max_tokens=2048,
        system=system_prompt,
        messages=[{'role': 'user', 'content': user_message}]
    )
    return message.content[0].text


# ── NIVEL 1: Contenido por propiedad ────────────────────────────

@generator.route('/propiedad', methods=['GET', 'POST'])
@login_required
def propiedad():
    platforms = PLATFORMS
    result = None
    prop = None
    selected_platforms = []

    if request.method == 'POST':
        tipo = request.form.get('tipo', '').strip()
        precio = request.form.get('precio', '').strip()
        ubicacion = request.form.get('ubicacion', '').strip()
        metros = request.form.get('metros_cuadrados', '').strip()
        recamaras = request.form.get('recamaras', type=int)
        banos = request.form.get('banos', type=int)
        caracteristicas = request.form.get('caracteristicas', '').strip()
        estado = request.form.get('estado', '').strip()
        selected_platforms = request.form.getlist('platforms')

        if not ubicacion or not tipo:
            flash('La ubicación y el tipo de propiedad son requeridos.', 'danger')
            return render_template('propiedad.html', platforms=platforms)

        if not selected_platforms:
            flash('Seleccioná al menos una plataforma.', 'danger')
            return render_template('propiedad.html', platforms=platforms)

        prop = Property(
            user_id=current_user.id,
            tipo=tipo,
            precio=precio,
            ubicacion=ubicacion,
            metros_cuadrados=metros,
            recamaras=recamaras,
            banos=banos,
            caracteristicas=caracteristicas,
            estado=estado,
        )
        db.session.add(prop)
        db.session.flush()  # get prop.id before saving photos

        # Handle photo uploads
        fotos = request.files.getlist('fotos')
        for photo in _save_property_photos(fotos, current_user.id, prop.id):
            db.session.add(photo)

        prompts_mod = load_prompts()
        hooks = load_hooks()
        system_prompt = build_system_prompt(current_user)

        result = {}
        for platform in selected_platforms:
            hook_suggestion = random.choice(hooks.get('propiedad', ['']))
            platform_rules = prompts_mod.PLATFORM_RULES.get(platform, '')
            user_message = prompts_mod.PROPERTY_POST_TEMPLATE.format(
                platform=platform,
                tipo=tipo,
                precio=precio or 'A consultar',
                ubicacion=ubicacion,
                metros_cuadrados=metros or 'N/D',
                recamaras=recamaras or 'N/D',
                banos=banos or 'N/D',
                caracteristicas=caracteristicas or 'Sin detalles adicionales',
                estado=estado or 'N/D',
                hook_suggestion=hook_suggestion,
                platform_rules=platform_rules,
            )
            try:
                content_text = call_claude(system_prompt, user_message)
            except Exception as e:
                content_text = f'Error al generar contenido: {str(e)}'

            gc = GeneratedContent(
                user_id=current_user.id,
                property_id=prop.id,
                content_type='propiedad',
                platform=platform,
                content=content_text,
            )
            db.session.add(gc)
            result[platform] = {'content': content_text, 'id': None}

        db.session.commit()

        # Update result with actual DB ids
        saved = (GeneratedContent.query
                 .filter_by(property_id=prop.id)
                 .all())
        for item in saved:
            if item.platform in result:
                result[item.platform]['id'] = item.id

        flash('¡Contenido generado con éxito!', 'success')

    return render_template(
        'propiedad.html',
        platforms=platforms,
        result=result,
        prop=prop,
        selected_platforms=selected_platforms,
    )


# ── NIVEL 2: Marca personal ──────────────────────────────────────

@generator.route('/marca-personal', methods=['GET', 'POST'])
@login_required
def marca_personal():
    platforms = PLATFORMS
    result = None

    TOPICS = [
        'Análisis del mercado local',
        'Consejos para compradores primerizos',
        'Errores frecuentes al vender una propiedad',
        'Tendencias del mercado inmobiliario',
        'Cómo elegir al agente correcto',
        'Behind the scenes de mi trabajo',
        'Por qué ahora es buen momento para comprar',
        'Cómo preparar tu propiedad para vender rápido',
        'Mitos sobre las hipotecas',
        'Mi historia como agente inmobiliario',
    ]

    if request.method == 'POST':
        topic = request.form.get('topic', '').strip()
        platform = request.form.get('platform', '').strip()
        tone = request.form.get('tone', 'profesional').strip()

        if not topic or not platform:
            flash('El tema y la plataforma son requeridos.', 'danger')
            return render_template('marca_personal.html', platforms=platforms, topics=TOPICS)

        prompts_mod = load_prompts()
        hooks = load_hooks()
        system_prompt = build_system_prompt(current_user)
        hook_suggestion = random.choice(hooks.get('marca_personal', ['']))
        platform_rules = prompts_mod.PLATFORM_RULES.get(platform, '')

        user_message = prompts_mod.BRAND_POST_TEMPLATE.format(
            platform=platform,
            topic=topic,
            tone=tone,
            hook_suggestion=hook_suggestion,
            platform_rules=platform_rules,
        )

        try:
            content_text = call_claude(system_prompt, user_message)
        except Exception as e:
            content_text = f'Error al generar contenido: {str(e)}'

        gc = GeneratedContent(
            user_id=current_user.id,
            content_type='marca_personal',
            platform=platform,
            topic=topic,
            content=content_text,
        )
        db.session.add(gc)
        db.session.commit()

        result = {'content': content_text, 'platform': platform, 'topic': topic, 'id': gc.id}
        flash('¡Contenido de marca generado!', 'success')

    return render_template('marca_personal.html', platforms=platforms, topics=TOPICS, result=result)


# ── GENERADOR DE VIDEO ───────────────────────────────────────

VIDEO_PLATFORMS = ['TikTok', 'Instagram', 'YouTube', 'LinkedIn', 'Facebook', 'WhatsApp']

VIDEO_DURATIONS = {
    'TikTok': 45, 'Instagram': 30, 'YouTube': 90,
    'LinkedIn': 60, 'Facebook': 60, 'WhatsApp': 30,
}
VIDEO_ORIENTATIONS = {
    'TikTok': 'vertical (9:16)', 'Instagram': 'vertical (9:16)',
    'YouTube': 'horizontal (16:9)', 'LinkedIn': 'horizontal (16:9)',
    'Facebook': 'horizontal (16:9)', 'WhatsApp': 'vertical (9:16)',
}


def _parse_json_from_claude(raw: str) -> dict:
    """Extrae JSON válido del texto de Claude."""
    # Buscar bloque ```json ... ``` o solo el JSON crudo
    match = re.search(r'```(?:json)?\s*([\s\S]*?)```', raw)
    if match:
        raw = match.group(1)
    # Buscar primer { hasta el último }
    start = raw.find('{')
    end   = raw.rfind('}')
    if start == -1 or end == -1:
        raise ValueError("No se encontró JSON en la respuesta de Claude")
    return json.loads(raw[start:end + 1])


@generator.route('/video', methods=['POST'])
@login_required
def generate_video():
    """
    Endpoint AJAX. Recibe JSON con {platform, content_type, property_id?, topic?, tone?}
    Devuelve {video_url, caption, voiceover, error?}
    """
    from video_generator import generate_video as make_video, PLATFORM_SPECS

    data         = request.get_json(force=True) or {}
    platform     = data.get('platform', 'TikTok')
    content_type = data.get('content_type', 'propiedad')

    if platform not in VIDEO_PLATFORMS:
        return jsonify({'error': f'Plataforma no soportada para video: {platform}'}), 400

    duration    = VIDEO_DURATIONS.get(platform, 45)
    orientation = VIDEO_ORIENTATIONS.get(platform, 'vertical')

    prompts_mod = load_prompts()
    system_prompt = build_system_prompt(current_user)

    # ── Construir mensaje para Claude ──
    if content_type == 'propiedad':
        prop_id = data.get('property_id')
        prop = Property.query.filter_by(id=prop_id, user_id=current_user.id).first() if prop_id else None

        user_message = prompts_mod.VIDEO_SCRIPT_PROPERTY.format(
            platform=platform,
            tipo=data.get('tipo') or (prop.tipo if prop else 'Propiedad'),
            precio=data.get('precio') or (prop.precio if prop else 'A consultar'),
            ubicacion=data.get('ubicacion') or (prop.ubicacion if prop else ''),
            metros_cuadrados=data.get('metros') or (prop.metros_cuadrados if prop else 'N/D'),
            recamaras=data.get('recamaras') or (prop.recamaras if prop else 'N/D'),
            banos=data.get('banos') or (prop.banos if prop else 'N/D'),
            caracteristicas=data.get('caracteristicas') or (prop.caracteristicas if prop else ''),
            estado=data.get('estado') or (prop.estado if prop else ''),
            duration=duration,
            orientation=orientation,
        )
    else:
        user_message = prompts_mod.VIDEO_SCRIPT_BRAND.format(
            platform=platform,
            topic=data.get('topic', 'Marketing inmobiliario'),
            tone=data.get('tone', 'profesional'),
            duration=duration,
            orientation=orientation,
        )

    # ── Llamar a Claude ──
    try:
        raw = call_claude(system_prompt, user_message)
        script_data = _parse_json_from_claude(raw)
    except Exception as e:
        return jsonify({'error': f'Error al generar guión: {str(e)}'}), 500

    # ── Resolución de fotos de la propiedad ──
    photo_paths = []
    if content_type == 'propiedad':
        prop_id = data.get('property_id')
        if prop_id:
            prop_obj = Property.query.filter_by(id=prop_id, user_id=current_user.id).first()
            if prop_obj and prop_obj.photos:
                photo_paths = [
                    os.path.join(current_app.root_path, 'static', p.filepath)
                    for p in prop_obj.photos
                    if os.path.exists(os.path.join(current_app.root_path, 'static', p.filepath))
                ]

    # ── Generar video ──
    videos_dir = os.path.join(current_app.root_path, 'static', 'videos')
    os.makedirs(videos_dir, exist_ok=True)
    filename   = f"{current_user.id}_{int(time.time())}_{platform.lower().replace('/', '-')}.mp4"
    output_path = os.path.join(videos_dir, filename)

    try:
        make_video(script_data, output_path, platform, photo_paths=photo_paths or None)
    except Exception as e:
        return jsonify({'error': f'Error al renderizar video: {str(e)}'}), 500

    video_url = url_for('static', filename=f'videos/{filename}')
    caption   = script_data.get('caption', '')
    voiceover = script_data.get('voiceover', '')

    return jsonify({
        'video_url': video_url,
        'caption':   caption,
        'voiceover': voiceover,
        'platform':  platform,
        'filename':  filename,
    })


# ── GUIÓN DE FILMACIÓN ───────────────────────────────────────

@generator.route('/guion-filmacion', methods=['POST'])
@login_required
def guion_filmacion():
    """
    Endpoint AJAX. Genera guión de filmación escena a escena para el agente.
    Recibe JSON con datos de la propiedad. Devuelve {guion: [...], consejos: str}
    """
    data = request.get_json(force=True) or {}

    prompts_mod   = load_prompts()
    system_prompt = build_system_prompt(current_user)

    user_message = prompts_mod.FILMING_SCRIPT_TEMPLATE.format(
        tipo=data.get('tipo', 'Propiedad'),
        precio=data.get('precio', 'A consultar'),
        ubicacion=data.get('ubicacion', ''),
        metros_cuadrados=data.get('metros', 'N/D'),
        recamaras=data.get('recamaras', 'N/D'),
        banos=data.get('banos', 'N/D'),
        caracteristicas=data.get('caracteristicas', ''),
        estado=data.get('estado', ''),
    )

    try:
        raw = call_claude(system_prompt, user_message)
        guion_data = _parse_json_from_claude(raw)
    except Exception as e:
        return jsonify({'error': f'Error al generar guión: {str(e)}'}), 500

    return jsonify(guion_data)


# ── PACK DE IMÁGENES ─────────────────────────────────────────

@generator.route('/pack/<int:prop_id>', methods=['POST'])
@login_required
def generate_pack(prop_id):
    """
    Genera el pack completo de imágenes para una propiedad.
    Usa las fotos subidas por el agente + Imagen 3 (si hay API key).
    Devuelve JSON con URLs de las imágenes generadas.
    """
    from image_pack_generator import generate_image_pack
    from imagen_generator import generate_marketing_images

    prop = Property.query.filter_by(id=prop_id, user_id=current_user.id).first_or_404()

    # Fotos subidas por el agente
    photo_paths = [
        os.path.join(current_app.root_path, 'static', p.filepath)
        for p in prop.photos
        if os.path.exists(os.path.join(current_app.root_path, 'static', p.filepath))
    ]

    # Logo del agente
    logo_path = None
    if current_user.logo_path:
        candidate = os.path.join(current_app.root_path, 'static', current_user.logo_path)
        if os.path.exists(candidate):
            logo_path = candidate

    # Generar imágenes con Imagen 3 (si hay key)
    ai_images = []
    google_key = current_app.config.get('GOOGLE_API_KEY', '')
    if google_key:
        prop_data = {
            'tipo': prop.tipo, 'ubicacion': prop.ubicacion,
            'metros_cuadrados': prop.metros_cuadrados,
            'caracteristicas': prop.caracteristicas,
        }
        ai_images = generate_marketing_images(
            api_key=google_key,
            model=current_app.config.get('IMAGEN_MODEL', 'imagen-3.0-generate-001'),
            property_data=prop_data,
            n=2,
            orient='v',
        )

    # Directorio de salida
    pack_dir = os.path.join(current_app.root_path, 'static', 'packs',
                            str(current_user.id), str(prop_id))

    prop_data_full = {
        'tipo': prop.tipo, 'precio': prop.precio,
        'ubicacion': prop.ubicacion, 'metros_cuadrados': prop.metros_cuadrados,
        'recamaras': prop.recamaras, 'banos': prop.banos,
        'caracteristicas': prop.caracteristicas,
    }

    try:
        results = generate_image_pack(
            property_data=prop_data_full,
            photo_paths=photo_paths,
            output_dir=pack_dir,
            logo_path=logo_path,
            extra_images=ai_images or None,
        )
    except Exception as e:
        return jsonify({'error': f'Error al generar imágenes: {str(e)}'}), 500

    # Construir URLs
    output = []
    for r in results:
        rel = f"packs/{current_user.id}/{prop_id}/{r['filename']}"
        output.append({
            'key':      r['key'],
            'label':    r['label'],
            'url':      url_for('static', filename=rel),
            'filename': r['filename'],
        })

    used_ai = len(ai_images) > 0
    return jsonify({'images': output, 'used_ai': used_ai, 'property_id': prop_id})


@generator.route('/pack/<int:prop_id>/download')
@login_required
def download_pack(prop_id):
    """
    Descarga un ZIP con todas las imágenes del pack + videos generados.
    """
    import zipfile
    import io as _io

    prop = Property.query.filter_by(id=prop_id, user_id=current_user.id).first_or_404()

    pack_dir = os.path.join(current_app.root_path, 'static', 'packs',
                            str(current_user.id), str(prop_id))
    videos_dir = os.path.join(current_app.root_path, 'static', 'videos')

    zip_buffer = _io.BytesIO()
    folder_name = f"lumio_{prop.tipo or 'propiedad'}_{prop_id}".replace(' ', '_')

    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zf:
        # Imágenes del pack
        if os.path.isdir(pack_dir):
            for fname in os.listdir(pack_dir):
                if fname.endswith('.jpg'):
                    key = fname.replace('.jpg', '')
                    # Nombre de carpeta por plataforma
                    from image_pack_generator import PACK_SPECS
                    plat = PACK_SPECS.get(key, {}).get('label', key)
                    arcname = f"{folder_name}/imagenes/{plat}/{fname}"
                    zf.write(os.path.join(pack_dir, fname), arcname)

        # Videos generados para esta propiedad
        prefix = f"{current_user.id}_"
        if os.path.isdir(videos_dir):
            for fname in os.listdir(videos_dir):
                if fname.startswith(prefix) and fname.endswith('.mp4'):
                    platform_part = fname.rsplit('_', 1)[-1].replace('.mp4', '').capitalize()
                    arcname = f"{folder_name}/videos/{platform_part}/{fname}"
                    zf.write(os.path.join(videos_dir, fname), arcname)

    zip_buffer.seek(0)

    from flask import send_file
    return send_file(
        zip_buffer,
        mimetype='application/zip',
        as_attachment=True,
        download_name=f"{folder_name}.zip",
    )
