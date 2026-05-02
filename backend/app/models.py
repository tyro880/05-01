from datetime import datetime
from app import db
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'student' or 'admin'
    name = db.Column(db.String(64), nullable=False)
    student_id = db.Column(db.String(20), unique=True)  # only for students
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    reservations = db.relationship('Reservation', backref='user', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'role': self.role,
            'name': self.name,
            'student_id': self.student_id
        }

class Device(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False)
    model = db.Column(db.String(64))
    location = db.Column(db.String(128))
    status = db.Column(db.String(20), default='available')  # available, unavailable
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    reservations = db.relationship('Reservation', backref='device', lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'model': self.model,
            'location': self.location,
            'status': self.status
        }

class Reservation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    device_id = db.Column(db.Integer, db.ForeignKey('device.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    time_slot = db.Column(db.String(50), nullable=False)  # e.g., '09:00-10:00'
    status = db.Column(db.String(20), default='pending')  # pending, approved, cancelled
    purpose = db.Column(db.String(256))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'user_name': self.user.name if self.user and hasattr(self.user, 'name') else None,
            'device_id': self.device_id,
            'device_name': self.device.name if self.device and hasattr(self.device, 'name') else None,
            'reservation_date': self.date.strftime('%Y-%m-%d') if self.date else None,
            'time_slot': self.time_slot,
            'status': self.status,
            'purpose': self.purpose
        }
