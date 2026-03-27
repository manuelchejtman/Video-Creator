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
    logo_path = db.Column(db.String(512), nullable=True)   # ruta relativa desde static/
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    voice_profile = db.relationship('VoiceProfile', backref='user', uselist=False, lazy=True)
    properties = db.relationship('Property', backref='user', lazy=True)
    generated_contents = db.relationship('GeneratedContent', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def has_voice_profile(self):
        return self.voice_profile is not None and self.voice_profile.completado

    @property
    def generations_count(self):
        return len(self.generated_contents)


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
    estado = db.Column(db.String(50))

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    contents = db.relationship('GeneratedContent', backref='property', lazy=True)
    photos = db.relationship('PropertyPhoto', backref='property', lazy=True,
                             order_by='PropertyPhoto.order', cascade='all, delete-orphan')

    def photo_paths(self):
        return [p.filepath for p in self.photos]


class PropertyPhoto(db.Model):
    __tablename__ = 'property_photos'

    id = db.Column(db.Integer, primary_key=True)
    property_id = db.Column(db.Integer, db.ForeignKey('properties.id'), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    filepath = db.Column(db.String(512), nullable=False)   # ruta relativa desde static/
    order = db.Column(db.Integer, default=0)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)


class GeneratedContent(db.Model):
    __tablename__ = 'generated_contents'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    property_id = db.Column(db.Integer, db.ForeignKey('properties.id'), nullable=True)

    content_type = db.Column(db.String(50))   # 'propiedad' | 'marca_personal'
    platform = db.Column(db.String(50))
    topic = db.Column(db.String(200), nullable=True)  # for personal brand posts

    content = db.Column(db.Text)
    is_favorite = db.Column(db.Boolean, default=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def short_preview(self, length=120):
        if self.content and len(self.content) > length:
            return self.content[:length] + '...'
        return self.content or ''
