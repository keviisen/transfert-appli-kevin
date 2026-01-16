from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from config.config import get_config

config = get_config()
db = SQLAlchemy()

class User(db.Model):
    """Modèle utilisateur"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    role = db.Column(db.String(20), default='user')  # user, admin
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relations
    transactions = db.relationship('Transaction', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'role': self.role,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

class Transaction(db.Model):
    """Modèle transaction"""
    __tablename__ = 'transactions'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Informations de base
    amount_requested = db.Column(db.Float, nullable=False)
    fees = db.Column(db.Float, nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    net_amount = db.Column(db.Float, nullable=False)

    # Informations de réception
    country = db.Column(db.String(50), nullable=False)
    reception_mode = db.Column(db.String(20), nullable=False)  # phone, bank
    phone_number = db.Column(db.String(20))
    service_name = db.Column(db.String(50))  # Wave, Orange Money, etc.
    iban = db.Column(db.String(34))
    account_holder = db.Column(db.String(100))

    # Statut et dates
    status = db.Column(db.String(20), default='pending')  # pending, processing, completed, failed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = db.Column(db.DateTime)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'amount_requested': self.amount_requested,
            'fees': self.fees,
            'total_amount': self.total_amount,
            'net_amount': self.net_amount,
            'country': self.country,
            'reception_mode': self.reception_mode,
            'phone_number': self.phone_number,
            'service_name': self.service_name,
            'iban': self.iban,
            'account_holder': self.account_holder,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }

class Visitor(db.Model):
    """Modèle visiteur pour analytics"""
    __tablename__ = 'visitors'

    id = db.Column(db.Integer, primary_key=True)
    ip_address = db.Column(db.String(45), nullable=False)
    user_agent = db.Column(db.Text)
    page = db.Column(db.String(200))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'ip_address': self.ip_address,
            'user_agent': self.user_agent,
            'page': self.page,
            'timestamp': self.timestamp.isoformat()
        }

class Event(db.Model):
    """Modèle événement pour tracking"""
    __tablename__ = 'events'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    ip_address = db.Column(db.String(45), nullable=False)
    event_type = db.Column(db.String(50), nullable=False)
    event_data = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'ip_address': self.ip_address,
            'event_type': self.event_type,
            'event_data': self.event_data,
            'timestamp': self.timestamp.isoformat()
        }

class Country(db.Model):
    """Modèle pays avec modes de réception disponibles"""
    __tablename__ = 'countries'

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(3), unique=True, nullable=False)  # FRA, SEN, CMR
    name = db.Column(db.String(100), nullable=False)
    flag_emoji = db.Column(db.String(10))
    available_modes = db.Column(db.Text, nullable=False)  # JSON: ["phone", "bank"]
    is_active = db.Column(db.Boolean, default=True)

    def to_dict(self):
        import json
        return {
            'id': self.id,
            'code': self.code,
            'name': self.name,
            'flag_emoji': self.flag_emoji,
            'available_modes': json.loads(self.available_modes) if self.available_modes else [],
            'is_active': self.is_active
        }

class MobileService(db.Model):
    """Modèle services mobiles par pays"""
    __tablename__ = 'mobile_services'

    id = db.Column(db.Integer, primary_key=True)
    country_code = db.Column(db.String(3), db.ForeignKey('countries.code'), nullable=False)
    name = db.Column(db.String(50), nullable=False)
    is_active = db.Column(db.Boolean, default=True)

    def to_dict(self):
        return {
            'id': self.id,
            'country_code': self.country_code,
            'name': self.name,
            'is_active': self.is_active
        }