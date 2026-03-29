from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(db.Model, UserMixin):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    logo_path = db.Column(db.String(512), nullable=True)
    color_primario = db.Column(db.String(7), default='#F5A623')
    color_secundario = db.Column(db.String(7), default='#0A0F1E')
    onboarding_completado = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    voice_profile = db.relationship('VoiceProfile', backref='user', uselist=False, lazy=True)
    properties = db.relationship('Property', backref='user', lazy=True)
    generated_contents = db.relationship('GeneratedContent', backref='user', lazy=True)
    chat_messages = db.relationship('ChatMessage', backref='user', lazy=True)
    scheduled_posts = db.relationship('ScheduledPost', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def has_voice_profile(self):
        return self.voice_profile is not None and self.voice_profile.completado

    @property
    def generations_count(self):
        return len(self.generated_contents)

    @property
    def active_properties_count(self):
        return Property.query.filter_by(user_id=self.id, status='activa').count()


class VoiceProfile(db.Model):
    __tablename__ = 'voice_profiles'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    nombre_agencia = db.Column(db.String(200))
    anos_experiencia = db.Column(db.String(50))
    ciudad_principal = db.Column(db.String(100))
    zona_especialidad = db.Column(db.String(200))
    tipo_propiedades = db.Column(db.String(200))
    rango_precios = db.Column(db.String(100))
    cliente_ideal = db.Column(db.Text)
    diferenciador = db.Column(db.Text)
    tono = db.Column(db.String(100))
    uso_emojis = db.Column(db.String(20))
    historia_personal = db.Column(db.Text)
    logros_destacados = db.Column(db.Text)
    objeciones_comunes = db.Column(db.Text)
    llamada_accion = db.Column(db.String(200))
    plataforma_principal = db.Column(db.String(50))

    completado = db.Column(db.Boolean, default=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_prompt_context(self):
        parts = []
        if self.nombre_agencia:
            parts.append(f"Nombre/Agencia: {self.nombre_agencia}")
        if self.anos_experiencia:
            parts.append(f"Años de experiencia: {self.anos_experiencia}")
        if self.ciudad_principal:
            parts.append(f"Ciudad principal: {self.ciudad_principal}")
        if self.zona_especialidad:
            parts.append(f"Zona de especialidad: {self.zona_especialidad}")
        if self.tipo_propiedades:
            parts.append(f"Tipos de propiedades que trabaja: {self.tipo_propiedades}")
        if self.rango_precios:
            parts.append(f"Rango de precios habitual: {self.rango_precios}")
        if self.cliente_ideal:
            parts.append(f"Cliente ideal: {self.cliente_ideal}")
        if self.diferenciador:
            parts.append(f"Diferencial como agente: {self.diferenciador}")
        if self.tono:
            parts.append(f"Tono de comunicación: {self.tono}")
        if self.uso_emojis:
            parts.append(f"Uso de emojis: {self.uso_emojis}")
        if self.historia_personal:
            parts.append(f"Historia personal: {self.historia_personal}")
        if self.logros_destacados:
            parts.append(f"Logros destacados: {self.logros_destacados}")
        if self.llamada_accion:
            parts.append(f"Llamada a la acción preferida: {self.llamada_accion}")
        return "\n".join(parts) if parts else "Perfil de voz no configurado."

    def completeness_pct(self):
        fields = [
            self.nombre_agencia, self.anos_experiencia, self.ciudad_principal,
            self.zona_especialidad, self.tipo_propiedades, self.rango_precios,
            self.cliente_ideal, self.diferenciador, self.tono, self.uso_emojis,
            self.historia_personal, self.logros_destacados, self.objeciones_comunes,
            self.llamada_accion, self.plataforma_principal
        ]
        filled = sum(1 for f in fields if f)
        return int((filled / len(fields)) * 100)


class Property(db.Model):
    __tablename__ = 'properties'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    tipo = db.Column(db.String(50))
    precio = db.Column(db.String(100))
    ubicacion = db.Column(db.String(200))
    metros_cuadrados = db.Column(db.String(50))
    recamaras = db.Column(db.Integer)
    banos = db.Column(db.Integer)
    caracteristicas = db.Column(db.Text)
    estado = db.Column(db.String(50))          # condición: "a estrenar", "usado", etc.
    status = db.Column(db.String(20), default='activa')  # CRM: activa/vendida/pausada/en_negociacion

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    contents = db.relationship('GeneratedContent', backref='property', lazy=True)
    photos = db.relationship('PropertyPhoto', backref='property', lazy=True,
                             order_by='PropertyPhoto.order', cascade='all, delete-orphan')
    scheduled_posts = db.relationship('ScheduledPost', backref='property', lazy=True)

    def photo_paths(self):
        return [p.filepath for p in self.photos]

    def cover_photo(self):
        """Returns the relative filepath of the first photo, or None."""
        return self.photos[0].filepath if self.photos else None

    @property
    def status_label(self):
        return {
            'activa': 'Activa', 'vendida': 'Vendida',
            'pausada': 'Pausada', 'en_negociacion': 'En negociación',
        }.get(self.status, self.status)

    @property
    def status_color(self):
        return {
            'activa': 'success', 'vendida': 'accent',
            'pausada': 'muted', 'en_negociacion': 'warning',
        }.get(self.status, 'muted')


class PropertyPhoto(db.Model):
    __tablename__ = 'property_photos'

    id = db.Column(db.Integer, primary_key=True)
    property_id = db.Column(db.Integer, db.ForeignKey('properties.id'), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    filepath = db.Column(db.String(512), nullable=False)
    order = db.Column(db.Integer, default=0)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)


class GeneratedContent(db.Model):
    __tablename__ = 'generated_contents'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    property_id = db.Column(db.Integer, db.ForeignKey('properties.id'), nullable=True)

    content_type = db.Column(db.String(50))   # 'propiedad' | 'marca_personal'
    platform = db.Column(db.String(50))
    topic = db.Column(db.String(200), nullable=True)

    content = db.Column(db.Text)
    edited_content = db.Column(db.Text, nullable=True)   # Versión editada por el agente
    user_rating = db.Column(db.Integer, default=0)       # 1=like, -1=dislike, 0=neutral
    is_favorite = db.Column(db.Boolean, default=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def display_content(self):
        """Returns edited version if exists, otherwise original."""
        return self.edited_content if self.edited_content else self.content

    def short_preview(self, length=120):
        text = self.display_content() or ''
        return text[:length] + '...' if len(text) > length else text


class ChatMessage(db.Model):
    __tablename__ = 'chat_messages'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    property_id = db.Column(db.Integer, db.ForeignKey('properties.id'), nullable=True)
    role = db.Column(db.String(10))    # 'user' | 'assistant'
    content = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class ScheduledPost(db.Model):
    __tablename__ = 'scheduled_posts'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    property_id = db.Column(db.Integer, db.ForeignKey('properties.id'), nullable=True)
    content_id = db.Column(db.Integer, db.ForeignKey('generated_contents.id'), nullable=True)

    platform = db.Column(db.String(50))
    scheduled_date = db.Column(db.String(10))   # YYYY-MM-DD
    scheduled_time = db.Column(db.String(5), default='09:00')
    notes = db.Column(db.Text, nullable=True)
    color = db.Column(db.String(7), default='#F5A623')

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    content = db.relationship('GeneratedContent', foreign_keys=[content_id])
