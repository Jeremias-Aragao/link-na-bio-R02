from datetime import datetime
from werkzeug.security import check_password_hash, generate_password_hash
from .extensions import db

class TimestampMixin:
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

class User(TimestampMixin, db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, index=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

class BannerConfig(TimestampMixin, db.Model):
    __tablename__ = "banner_config"
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.String(140), default="Fale comigo no WhatsApp 👇", nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)

class LinkButton(TimestampMixin, db.Model):
    __tablename__ = "link_buttons"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(80), nullable=False)
    description = db.Column(db.String(140), nullable=True)
    url = db.Column(db.String(2048), nullable=False)
    category = db.Column(db.String(40), nullable=False, default="contatos")
    order = db.Column(db.Integer, nullable=False, default=0)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    is_featured = db.Column(db.Boolean, default=False, nullable=False)

class Visit(TimestampMixin, db.Model):
    __tablename__ = "visits"
    id = db.Column(db.Integer, primary_key=True)
    ip_hash = db.Column(db.String(64), nullable=False, index=True)
    user_agent = db.Column(db.String(512), nullable=True)
    referer = db.Column(db.String(2048), nullable=True)
    utm_source = db.Column(db.String(80), nullable=True)
    utm_medium = db.Column(db.String(80), nullable=True)
    utm_campaign = db.Column(db.String(120), nullable=True)
    utm_content = db.Column(db.String(120), nullable=True)
    utm_term = db.Column(db.String(120), nullable=True)

class Click(TimestampMixin, db.Model):
    __tablename__ = "clicks"
    id = db.Column(db.Integer, primary_key=True)
    link_id = db.Column(db.Integer, db.ForeignKey("link_buttons.id"), nullable=False, index=True)
    ip_hash = db.Column(db.String(64), nullable=False, index=True)
    user_agent = db.Column(db.String(512), nullable=True)
    referer = db.Column(db.String(2048), nullable=True)
    utm_source = db.Column(db.String(80), nullable=True)
    utm_medium = db.Column(db.String(80), nullable=True)
    utm_campaign = db.Column(db.String(120), nullable=True)
    utm_content = db.Column(db.String(120), nullable=True)
    utm_term = db.Column(db.String(120), nullable=True)
    link = db.relationship("LinkButton", backref=db.backref("clicks", lazy=True))

class Lead(TimestampMixin, db.Model):
    __tablename__ = "leads"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    whatsapp = db.Column(db.String(40), nullable=False)
    email = db.Column(db.String(255), nullable=False, index=True)
