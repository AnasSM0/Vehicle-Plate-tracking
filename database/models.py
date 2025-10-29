from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin

Base = declarative_base()

class DetectedVehicle(Base):
    __tablename__ = 'detected_vehicles'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    plate_number = Column(String(20), nullable=False, index=True)
    image_path = Column(String(255))
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    status = Column(String(20), nullable=False)
    
    def __repr__(self):
        return f"<DetectedVehicle(plate_number='{self.plate_number}', status='{self.status}', timestamp='{self.timestamp}')>"
    
    def to_dict(self):
        return {
            'id': self.id,
            'plate_number': self.plate_number,
            'image_path': self.image_path,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'status': self.status
        }

class VehicleInfo(Base):
    __tablename__ = 'vehicle_info'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    plate_number = Column(String(20), unique=True, nullable=False, index=True)
    owner_name = Column(String(100))
    model = Column(String(100))
    registration_date = Column(String(50))
    chassis_number = Column(String(50))
    
    def __repr__(self):
        return f"<VehicleInfo(plate_number='{self.plate_number}', owner='{self.owner_name}')>"
    
    def to_dict(self):
        return {
            'id': self.id,
            'plate_number': self.plate_number,
            'owner_name': self.owner_name,
            'model': self.model,
            'registration_date': self.registration_date,
            'chassis_number': self.chassis_number
        }

class ResidentVehicle(Base):
    __tablename__ = 'resident_vehicles'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    plate_number = Column(String(20), unique=True, nullable=False, index=True)
    resident_name = Column(String(100), nullable=False)
    apartment_no = Column(String(20), nullable=False)
    
    def __repr__(self):
        return f"<ResidentVehicle(plate_number='{self.plate_number}', resident='{self.resident_name}', apartment='{self.apartment_no}')>"
    
    def to_dict(self):
        return {
            'id': self.id,
            'plate_number': self.plate_number,
            'resident_name': self.resident_name,
            'apartment_no': self.apartment_no
        }

class AccessLog(Base):
    __tablename__ = 'access_logs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    vehicle_id = Column(Integer, ForeignKey('detected_vehicles.id'))
    entry_time = Column(DateTime, default=datetime.utcnow, nullable=False)
    exit_time = Column(DateTime)
    status = Column(String(20), nullable=False)
    
    vehicle = relationship('DetectedVehicle')
    
    def __repr__(self):
        return f"<AccessLog(vehicle_id={self.vehicle_id}, entry_time='{self.entry_time}', status='{self.status}')>"
    
    def to_dict(self):
        return {
            'id': self.id,
            'vehicle_id': self.vehicle_id,
            'entry_time': self.entry_time.isoformat() if self.entry_time else None,
            'exit_time': self.exit_time.isoformat() if self.exit_time else None,
            'status': self.status
        }

class User(UserMixin, Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default='security_guard')
    phone = Column(String(20))
    sms_notifications = Column(Boolean, default=False)
    email_notifications = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    is_active = Column(Boolean, default=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f"<User(username='{self.username}', role='{self.role}')>"
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'phone': self.phone,
            'sms_notifications': self.sms_notifications,
            'email_notifications': self.email_notifications,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'is_active': self.is_active
        }

class AlertLog(Base):
    __tablename__ = 'alert_logs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    detection_id = Column(Integer, ForeignKey('detected_vehicles.id'))
    alert_type = Column(String(20), nullable=False)
    recipient = Column(String(100), nullable=False)
    message = Column(String(500))
    sent_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    status = Column(String(20), nullable=False)
    
    detection = relationship('DetectedVehicle')
    
    def to_dict(self):
        return {
            'id': self.id,
            'detection_id': self.detection_id,
            'alert_type': self.alert_type,
            'recipient': self.recipient,
            'message': self.message,
            'sent_at': self.sent_at.isoformat() if self.sent_at else None,
            'status': self.status
        }
