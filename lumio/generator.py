import json
import os
import random
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, current_app
from flask_login import login_required, current_user
from models import db, Property, GeneratedContent
import anthropic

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
        db.session.flush()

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
