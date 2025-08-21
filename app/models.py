from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from app import db, bcrypt

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='user')  # user, admin
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    animals = db.relationship('Animal', backref='owner', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
    
    def check_password(self, password):
        return bcrypt.check_password_hash(self.password_hash, password)
    
    @property
    def is_admin(self):
        return self.role == 'admin'
    
    def __repr__(self):
        return f'<User {self.username}>'

class Species(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    icon = db.Column(db.String(50), default='🐄')
    
    # Relationships
    animals = db.relationship('Animal', backref='species', lazy=True)
    
    def __repr__(self):
        return f'<Species {self.name}>'

class Location(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    
    # Relationships
    animals = db.relationship('Animal', backref='location', lazy=True)
    
    def __repr__(self):
        return f'<Location {self.name}>'

class Animal(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    tag = db.Column(db.String(50), unique=True, nullable=False)  # e.g., COW-001, PIG-001
    
    # Basic info
    species_id = db.Column(db.Integer, db.ForeignKey('species.id'), nullable=False)
    breed = db.Column(db.String(100))
    gender = db.Column(db.String(10), nullable=False)  # Macho, Hembra
    birth_date = db.Column(db.Date)
    weight = db.Column(db.Float)
    
    # Status
    health_status = db.Column(db.String(20), nullable=False, default='Saludable')  # Saludable, Enfermo, Preñada
    location_id = db.Column(db.Integer, db.ForeignKey('location.id'))
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Owner
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Notes
    notes = db.Column(db.Text)
    
    # Relationships
    health_records = db.relationship('HealthRecord', backref='animal', lazy=True, cascade='all, delete-orphan')
    
    @property
    def age_months(self):
        if self.birth_date:
            today = datetime.now().date()
            months = (today.year - self.birth_date.year) * 12 + (today.month - self.birth_date.month)
            return max(0, months)
        return None
    
    @property
    def age_years(self):
        months = self.age_months
        if months:
            return months // 12
        return None
    
    def __repr__(self):
        return f'<Animal {self.name} ({self.tag})>'

class HealthRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    animal_id = db.Column(db.Integer, db.ForeignKey('animal.id'), nullable=False)
    record_type = db.Column(db.String(50), nullable=False)  # Vacuna, Tratamiento, Revisión
    description = db.Column(db.Text, nullable=False)
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    veterinarian = db.Column(db.String(100))
    cost = db.Column(db.Float)
    next_date = db.Column(db.Date)  # For follow-ups
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    def __repr__(self):
        return f'<HealthRecord {self.record_type} for {self.animal.name}>'