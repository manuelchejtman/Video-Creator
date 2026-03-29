import os
import json
from datetime import date
from flask import (Flask, render_template, redirect, url_for, flash,
                   request, jsonify, send_file)
from flask_login import LoginManager, login_required, current_user
from config import config
from models import db, User, VoiceProfile, GeneratedContent, Property, ChatMessage, ScheduledPost

login_manager = LoginManager()


def _migrate(app):
    """Agrega columnas nuevas a tablas existentes sin perder datos (SQLite safe)."""
    with app.app_context():
        from sqlalchemy import text, inspect
        insp = inspect(db.engine)

        def add_col(table, col, definition):
            try:
                cols = [c['name'] for c in insp.get_columns(table)]
                if col not in cols:
                    with db.engine.connect() as conn:
                        conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {col} {definition}"))
                        conn.commit()
            except Exception:
                pass

        add_col('users', 'logo_path',              'VARCHAR(512)')
        add_col('users', 'color_primario',         "VARCHAR(7) DEFAULT '#F5A623'")
        add_col('users', 'color_secundario',       "VARCHAR(7) DEFAULT '#0A0F1E'")
        add_col('users', 'onboarding_completado',  'BOOLEAN DEFAULT 0')
        add_col('generated_contents', 'edited_content', 'TEXT')
        add_col('generated_contents', 'user_rating',    'INTEGER DEFAULT 0')
        add_col('properties', 'status', "VARCHAR(20) DEFAULT 'activa'")


def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Iniciá sesión para continuar.'
    login_manager.login_message_category = 'warning'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register blueprints
    from auth import auth as auth_blueprint
    from generator import generator as generator_blueprint
    app.register_blueprint(auth_blueprint)
    app.register_blueprint(generator_blueprint)

    # ── Core routes ──────────────────────────────────────────────

    @app.route('/')
    def index():
        return render_template('index.html')

    @app.route('/dashboard')
    @login_required
    def dashboard():
        recent = (GeneratedContent.query
                  .filter_by(user_id=current_user.id)
                  .order_by(GeneratedContent.created_at.desc())
                  .limit(6).all())
        props  = Property.query.filter_by(user_id=current_user.id).order_by(Property.created_at.desc()).all()
        total_gen   = GeneratedContent.query.filter_by(user_id=current_user.id).count()
        total_props = len(props)
        activas     = sum(1 for p in props if p.status == 'activa')
        vendidas    = sum(1 for p in props if p.status == 'vendida')
        return render_template('dashboard.html', recent=recent, props=props,
                               total_gen=total_gen, total_props=total_props,
                               activas=activas, vendidas=vendidas)

    # ── Onboarding ────────────────────────────────────────────────

    @app.route('/onboarding', methods=['GET', 'POST'])
    @login_required
    def onboarding():
        if current_user.onboarding_completado:
            return redirect(url_for('dashboard'))

        perfil_path = os.path.join(app.root_path, 'nicho_packs', 'inmobiliario', 'perfil.json')
        with open(perfil_path, 'r', encoding='utf-8') as f:
            preguntas = json.load(f)['preguntas']

        profile = current_user.voice_profile
        if profile is None:
            profile = VoiceProfile(user_id=current_user.id)
            db.session.add(profile)
            db.session.commit()

        step = request.args.get('step', '1')

        if request.method == 'POST':
            action = request.form.get('action', '')

            if action == 'perfil':
                profile.nombre_agencia     = request.form.get('nombre_agencia', '').strip()
                profile.anos_experiencia   = request.form.get('anos_experiencia', '').strip()
                profile.ciudad_principal   = request.form.get('ciudad_principal', '').strip()
                profile.zona_especialidad  = request.form.get('zona_especialidad', '').strip()
                profile.tipo_propiedades   = request.form.get('tipo_propiedades', '').strip()
                profile.rango_precios      = request.form.get('rango_precios', '').strip()
                profile.cliente_ideal      = request.form.get('cliente_ideal', '').strip()
                profile.diferenciador      = request.form.get('diferenciador', '').strip()
                profile.tono               = request.form.get('tono', '').strip()
                profile.uso_emojis         = request.form.get('uso_emojis', '').strip()
                profile.plataforma_principal = request.form.get('plataforma_principal', '').strip()
                profile.completado = bool(profile.nombre_agencia and profile.ciudad_principal and profile.tono)
                db.session.commit()
                return redirect(url_for('onboarding', step='2'))

            elif action == 'logo':
                import uuid
                from werkzeug.utils import secure_filename
                logo_file = request.files.get('logo')
                if logo_file and logo_file.filename:
                    ext = logo_file.filename.rsplit('.', 1)[-1].lower()
                    if ext in {'png', 'jpg', 'jpeg', 'webp', 'svg'}:
                        logo_dir = os.path.join(app.root_path, 'static', 'uploads', str(current_user.id))
                        os.makedirs(logo_dir, exist_ok=True)
                        fname = f"logo_{uuid.uuid4().hex[:8]}.{ext}"
                        logo_file.save(os.path.join(logo_dir, fname))
                        current_user.logo_path = f"uploads/{current_user.id}/{fname}"
                color_p = request.form.get('color_primario', '').strip()
                color_s = request.form.get('color_secundario', '').strip()
                if color_p: current_user.color_primario = color_p
                if color_s: current_user.color_secundario = color_s
                db.session.commit()
                return redirect(url_for('onboarding', step='3'))

            elif action == 'finish':
                current_user.onboarding_completado = True
                db.session.commit()
                flash('¡Bienvenido a Lumio! Tu perfil está listo.', 'success')
                return redirect(url_for('dashboard'))

        return render_template('onboarding.html', step=step, profile=profile, preguntas=preguntas)

    # ── Perfil ────────────────────────────────────────────────────

    @app.route('/perfil', methods=['GET', 'POST'])
    @login_required
    def perfil():
        profile = current_user.voice_profile
        if profile is None:
            profile = VoiceProfile(user_id=current_user.id)
            db.session.add(profile)
            db.session.commit()

        perfil_path = os.path.join(app.root_path, 'nicho_packs', 'inmobiliario', 'perfil.json')
        with open(perfil_path, 'r', encoding='utf-8') as f:
            preguntas = json.load(f)['preguntas']

        if request.method == 'POST':
            import uuid
            from werkzeug.utils import secure_filename
            logo_file = request.files.get('logo')
            if logo_file and logo_file.filename:
                ext = logo_file.filename.rsplit('.', 1)[-1].lower()
                if ext in {'png', 'jpg', 'jpeg', 'webp', 'svg'}:
                    logo_dir = os.path.join(app.root_path, 'static', 'uploads', str(current_user.id))
                    os.makedirs(logo_dir, exist_ok=True)
                    fname = f"logo_{uuid.uuid4().hex[:8]}.{ext}"
                    logo_file.save(os.path.join(logo_dir, fname))
                    current_user.logo_path = f"uploads/{current_user.id}/{fname}"

            color_p = request.form.get('color_primario', '').strip()
            color_s = request.form.get('color_secundario', '').strip()
            if color_p: current_user.color_primario = color_p
            if color_s: current_user.color_secundario = color_s

            profile.nombre_agencia     = request.form.get('nombre_agencia', '').strip()
            profile.anos_experiencia   = request.form.get('anos_experiencia', '').strip()
            profile.ciudad_principal   = request.form.get('ciudad_principal', '').strip()
            profile.zona_especialidad  = request.form.get('zona_especialidad', '').strip()
            profile.tipo_propiedades   = request.form.get('tipo_propiedades', '').strip()
            profile.rango_precios      = request.form.get('rango_precios', '').strip()
            profile.cliente_ideal      = request.form.get('cliente_ideal', '').strip()
            profile.diferenciador      = request.form.get('diferenciador', '').strip()
            profile.tono               = request.form.get('tono', '').strip()
            profile.uso_emojis         = request.form.get('uso_emojis', '').strip()
            profile.historia_personal  = request.form.get('historia_personal', '').strip()
            profile.logros_destacados  = request.form.get('logros_destacados', '').strip()
            profile.objeciones_comunes = request.form.get('objeciones_comunes', '').strip()
            profile.llamada_accion     = request.form.get('llamada_accion', '').strip()
            profile.plataforma_principal = request.form.get('plataforma_principal', '').strip()

            profile.completado = all([profile.nombre_agencia, profile.ciudad_principal,
                                      profile.tipo_propiedades, profile.tono])
            db.session.commit()

            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return jsonify({'ok': True, 'pct': profile.completeness_pct()})

            flash('Perfil guardado correctamente.', 'success')
            return redirect(url_for('perfil'))

        return render_template('perfil.html', profile=profile, preguntas=preguntas)

    # ── Biblioteca de propiedades ─────────────────────────────────

    @app.route('/propiedades')
    @login_required
    def propiedades():
        status_filter = request.args.get('status', '')
        q = Property.query.filter_by(user_id=current_user.id)
        if status_filter:
            q = q.filter_by(status=status_filter)
        props = q.order_by(Property.created_at.desc()).all()
        return render_template('propiedades.html', props=props, status_filter=status_filter)

    @app.route('/propiedades/<int:prop_id>/status', methods=['POST'])
    @login_required
    def update_property_status(prop_id):
        prop = Property.query.filter_by(id=prop_id, user_id=current_user.id).first_or_404()
        new_status = request.get_json(force=True).get('status', 'activa')
        if new_status in ('activa', 'vendida', 'pausada', 'en_negociacion'):
            prop.status = new_status
            db.session.commit()
        return jsonify({'ok': True, 'status': prop.status, 'label': prop.status_label})

    @app.route('/propiedades/<int:prop_id>/delete', methods=['POST'])
    @login_required
    def delete_property(prop_id):
        prop = Property.query.filter_by(id=prop_id, user_id=current_user.id).first_or_404()
        db.session.delete(prop)
        db.session.commit()
        return jsonify({'ok': True})

    # ── Biblia ────────────────────────────────────────────────────

    @app.route('/biblia')
    @login_required
    def biblia():
        biblia_path = os.path.join(app.root_path, 'nicho_packs', 'inmobiliario', 'biblia.json')
        hooks_path  = os.path.join(app.root_path, 'nicho_packs', 'inmobiliario', 'ganchos.json')
        with open(biblia_path, 'r', encoding='utf-8') as f:
            biblia_data = json.load(f)
        with open(hooks_path, 'r', encoding='utf-8') as f:
            ganchos_data = json.load(f)
        return render_template('biblia.html', modulos=biblia_data['modulos'], ganchos_json=ganchos_data)

    # ── Historial ─────────────────────────────────────────────────

    @app.route('/historial')
    @login_required
    def historial():
        page = request.args.get('page', 1, type=int)
        platform_filter = request.args.get('platform', '')
        rating_filter   = request.args.get('rating', '')
        q = GeneratedContent.query.filter_by(user_id=current_user.id)
        if platform_filter:
            q = q.filter_by(platform=platform_filter)
        if rating_filter == 'liked':
            q = q.filter(GeneratedContent.user_rating == 1)
        elif rating_filter == 'favorites':
            q = q.filter_by(is_favorite=True)
        contents = q.order_by(GeneratedContent.created_at.desc()).paginate(page=page, per_page=12)
        return render_template('historial.html', contents=contents,
                               platform_filter=platform_filter, rating_filter=rating_filter)

    # ── Content actions ───────────────────────────────────────────

    @app.route('/contenido/<int:content_id>/favorito', methods=['POST'])
    @login_required
    def toggle_favorite(content_id):
        c = GeneratedContent.query.filter_by(id=content_id, user_id=current_user.id).first_or_404()
        c.is_favorite = not c.is_favorite
        db.session.commit()
        return jsonify({'favorite': c.is_favorite})

    @app.route('/contenido/<int:content_id>/delete', methods=['POST'])
    @login_required
    def delete_content(content_id):
        c = GeneratedContent.query.filter_by(id=content_id, user_id=current_user.id).first_or_404()
        db.session.delete(c)
        db.session.commit()
        return jsonify({'ok': True})

    @app.route('/contenido/<int:content_id>/rating', methods=['POST'])
    @login_required
    def rate_content(content_id):
        c = GeneratedContent.query.filter_by(id=content_id, user_id=current_user.id).first_or_404()
        rating = request.get_json(force=True).get('rating', 0)
        c.user_rating = int(rating) if int(rating) in (1, -1, 0) else 0
        db.session.commit()
        return jsonify({'ok': True, 'rating': c.user_rating})

    @app.route('/contenido/<int:content_id>/edit', methods=['POST'])
    @login_required
    def edit_content(content_id):
        c = GeneratedContent.query.filter_by(id=content_id, user_id=current_user.id).first_or_404()
        new_text = request.get_json(force=True).get('content', '').strip()
        if new_text:
            c.edited_content = new_text
            db.session.commit()
        return jsonify({'ok': True})

    # ── Chat ─────────────────────────────────────────────────────

    @app.route('/chat')
    @login_required
    def chat():
        prop_id = request.args.get('prop_id', type=int)
        prop = Property.query.filter_by(id=prop_id, user_id=current_user.id).first() if prop_id else None
        props = Property.query.filter_by(user_id=current_user.id, status='activa').order_by(Property.created_at.desc()).all()
        history = (ChatMessage.query
                   .filter_by(user_id=current_user.id, property_id=prop_id)
                   .order_by(ChatMessage.created_at.asc())
                   .limit(50).all())
        return render_template('chat.html', prop=prop, props=props, history=history)

    @app.route('/chat/message', methods=['POST'])
    @login_required
    def chat_message():
        from generator import build_system_prompt, call_claude
        data    = request.get_json(force=True) or {}
        message = data.get('message', '').strip()
        prop_id = data.get('prop_id')

        if not message:
            return jsonify({'error': 'Mensaje vacío'}), 400

        prop = Property.query.filter_by(id=prop_id, user_id=current_user.id).first() if prop_id else None

        # Build context
        system = build_system_prompt(current_user)
        system += "\n\nEres el asistente de marketing personal del agente. Respondés en español rioplatense, de forma concisa y accionable. Podés ayudar a mejorar posts, sugerir ideas, analizar estrategias y optimizar contenido para redes sociales."
        if prop:
            system += f"\n\nPROPIEDAD EN CONTEXTO:\n- Tipo: {prop.tipo}\n- Precio: {prop.precio}\n- Ubicación: {prop.ubicacion}\n- Características: {prop.caracteristicas}"

        # Include recent history
        history = (ChatMessage.query
                   .filter_by(user_id=current_user.id, property_id=prop_id)
                   .order_by(ChatMessage.created_at.asc()).limit(20).all())
        messages = [{'role': m.role, 'content': m.content} for m in history]
        messages.append({'role': 'user', 'content': message})

        try:
            import anthropic
            client = anthropic.Anthropic(api_key=app.config['ANTHROPIC_API_KEY'])
            resp = client.messages.create(
                model=app.config['CLAUDE_MODEL'],
                max_tokens=1024,
                system=system,
                messages=messages,
            )
            reply = resp.content[0].text
        except Exception as e:
            return jsonify({'error': str(e)}), 500

        # Save both messages
        db.session.add(ChatMessage(user_id=current_user.id, property_id=prop_id,
                                   role='user', content=message))
        db.session.add(ChatMessage(user_id=current_user.id, property_id=prop_id,
                                   role='assistant', content=reply))
        db.session.commit()

        return jsonify({'reply': reply})

    @app.route('/chat/clear', methods=['POST'])
    @login_required
    def chat_clear():
        prop_id = request.get_json(force=True).get('prop_id')
        ChatMessage.query.filter_by(user_id=current_user.id, property_id=prop_id).delete()
        db.session.commit()
        return jsonify({'ok': True})

    # ── Analytics ─────────────────────────────────────────────────

    @app.route('/analytics')
    @login_required
    def analytics():
        contents = GeneratedContent.query.filter_by(user_id=current_user.id).all()
        props    = Property.query.filter_by(user_id=current_user.id).all()

        by_platform = {}
        by_type     = {'propiedad': 0, 'marca_personal': 0}
        liked = disliked = favorites = 0

        for c in contents:
            by_platform[c.platform] = by_platform.get(c.platform, 0) + 1
            by_type[c.content_type] = by_type.get(c.content_type, 0) + 1
            if c.user_rating == 1:  liked += 1
            elif c.user_rating == -1: disliked += 1
            if c.is_favorite: favorites += 1

        by_status = {'activa': 0, 'vendida': 0, 'pausada': 0, 'en_negociacion': 0}
        for p in props:
            by_status[p.status] = by_status.get(p.status, 0) + 1

        return render_template('analytics.html',
                               total_contenido=len(contents),
                               total_props=len(props),
                               liked=liked, disliked=disliked, favorites=favorites,
                               by_platform=by_platform,
                               by_type=by_type,
                               by_status=by_status)

    # ── Calendario ────────────────────────────────────────────────

    @app.route('/calendario')
    @login_required
    def calendario():
        props    = Property.query.filter_by(user_id=current_user.id, status='activa').all()
        contents = (GeneratedContent.query.filter_by(user_id=current_user.id)
                    .order_by(GeneratedContent.created_at.desc()).limit(50).all())
        scheduled = ScheduledPost.query.filter_by(user_id=current_user.id).all()
        events = [{
            'id': s.id,
            'title': f"{s.platform} — {s.notes[:30] if s.notes else 'Post'}",
            'start': f"{s.scheduled_date}T{s.scheduled_time}",
            'color': s.color,
            'extendedProps': {
                'platform': s.platform,
                'notes': s.notes or '',
                'content_id': s.content_id,
            }
        } for s in scheduled]
        return render_template('calendario.html', props=props, contents=contents,
                               events_json=json.dumps(events))

    @app.route('/calendario/agendar', methods=['POST'])
    @login_required
    def agendar_post():
        data = request.get_json(force=True) or {}
        post = ScheduledPost(
            user_id=current_user.id,
            property_id=data.get('property_id'),
            content_id=data.get('content_id'),
            platform=data.get('platform', ''),
            scheduled_date=data.get('date', ''),
            scheduled_time=data.get('time', '09:00'),
            notes=data.get('notes', ''),
            color=data.get('color', '#F5A623'),
        )
        db.session.add(post)
        db.session.commit()
        return jsonify({'ok': True, 'id': post.id})

    @app.route('/calendario/post/<int:post_id>/delete', methods=['POST'])
    @login_required
    def delete_scheduled(post_id):
        post = ScheduledPost.query.filter_by(id=post_id, user_id=current_user.id).first_or_404()
        db.session.delete(post)
        db.session.commit()
        return jsonify({'ok': True})

    # ── DB init + migration ────────────────────────────────────────
    with app.app_context():
        db.create_all()
        _migrate(app)

    return app


app = create_app('production' if os.getenv('RAILWAY_ENVIRONMENT') else 'development')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
