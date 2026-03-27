import os
import json
from flask import Flask, render_template, redirect, url_for, flash, request, jsonify
from flask_login import LoginManager, login_required, current_user
from config import config
from models import db, User, VoiceProfile, GeneratedContent

login_manager = LoginManager()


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
        return render_template('dashboard.html', recent=recent)

    @app.route('/perfil', methods=['GET', 'POST'])
    @login_required
    def perfil():
        profile = current_user.voice_profile
        if profile is None:
            profile = VoiceProfile(user_id=current_user.id)
            db.session.add(profile)
            db.session.commit()

        # Load questions definition
        perfil_path = os.path.join(app.root_path, 'nicho_packs', 'inmobiliario', 'perfil.json')
        with open(perfil_path, 'r', encoding='utf-8') as f:
            preguntas = json.load(f)['preguntas']

        if request.method == 'POST':
            # Logo upload
            logo_file = request.files.get('logo')
            if logo_file and logo_file.filename:
                import uuid
                from werkzeug.utils import secure_filename
                ext = logo_file.filename.rsplit('.', 1)[-1].lower()
                if ext in {'png', 'jpg', 'jpeg', 'webp', 'svg'}:
                    logo_dir = os.path.join(app.root_path, 'static', 'uploads',
                                            str(current_user.id))
                    os.makedirs(logo_dir, exist_ok=True)
                    fname = f"logo_{uuid.uuid4().hex[:8]}.{ext}"
                    logo_file.save(os.path.join(logo_dir, fname))
                    current_user.logo_path = f"uploads/{current_user.id}/{fname}"

            profile.nombre_agencia = request.form.get('nombre_agencia', '').strip()
            profile.anos_experiencia = request.form.get('anos_experiencia', '').strip()
            profile.ciudad_principal = request.form.get('ciudad_principal', '').strip()
            profile.zona_especialidad = request.form.get('zona_especialidad', '').strip()
            profile.tipo_propiedades = request.form.get('tipo_propiedades', '').strip()
            profile.rango_precios = request.form.get('rango_precios', '').strip()
            profile.cliente_ideal = request.form.get('cliente_ideal', '').strip()
            profile.diferenciador = request.form.get('diferenciador', '').strip()
            profile.tono = request.form.get('tono', '').strip()
            profile.uso_emojis = request.form.get('uso_emojis', '').strip()
            profile.historia_personal = request.form.get('historia_personal', '').strip()
            profile.logros_destacados = request.form.get('logros_destacados', '').strip()
            profile.objeciones_comunes = request.form.get('objeciones_comunes', '').strip()
            profile.llamada_accion = request.form.get('llamada_accion', '').strip()
            profile.plataforma_principal = request.form.get('plataforma_principal', '').strip()

            required_fields = [
                profile.nombre_agencia, profile.ciudad_principal,
                profile.tipo_propiedades, profile.tono
            ]
            profile.completado = all(required_fields)
            db.session.commit()

            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return jsonify({'ok': True, 'pct': profile.completeness_pct()})

            flash('Perfil guardado correctamente.', 'success')
            return redirect(url_for('perfil'))

        return render_template('perfil.html', profile=profile, preguntas=preguntas)

    @app.route('/biblia')
    @login_required
    def biblia():
        biblia_path = os.path.join(app.root_path, 'nicho_packs', 'inmobiliario', 'biblia.json')
        hooks_path  = os.path.join(app.root_path, 'nicho_packs', 'inmobiliario', 'ganchos.json')
        with open(biblia_path, 'r', encoding='utf-8') as f:
            biblia_data = json.load(f)
        with open(hooks_path, 'r', encoding='utf-8') as f:
            ganchos_data = json.load(f)
        return render_template(
            'biblia.html',
            modulos=biblia_data['modulos'],
            ganchos_json=ganchos_data,
        )

    @app.route('/historial')
    @login_required
    def historial():
        page = request.args.get('page', 1, type=int)
        contents = (GeneratedContent.query
                    .filter_by(user_id=current_user.id)
                    .order_by(GeneratedContent.created_at.desc())
                    .paginate(page=page, per_page=12))
        return render_template('historial.html', contents=contents)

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

    # ── DB init ───────────────────────────────────────────────────
    with app.app_context():
        db.create_all()

    return app


app = create_app('production' if os.getenv('RAILWAY_ENVIRONMENT') else 'development')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
