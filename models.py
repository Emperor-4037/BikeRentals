"""
Database models for the bike rental service.
Defines User, Station, Bike, Rental, and Edge models.
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(db.Model):
    """User model for authentication and rental tracking."""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    rentals = db.relationship('Rental', backref='user', lazy=True)
    
    def set_password(self, password):
        """Hash and set the user's password."""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify the user's password."""
        return check_password_hash(self.password_hash, password)
    
    @property
    def is_authenticated(self):
        return True
    
    @property
    def is_active(self):
        return True
    
    @property
    def is_anonymous(self):
        return False
    
    def get_id(self):
        return str(self.id)
    
    def __repr__(self):
        return f'<User {self.email}>'


class Station(db.Model):
    """Docking station model - nodes in the station graph."""
    __tablename__ = 'stations'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    
    bikes = db.relationship('Bike', backref='station', lazy=True)
    
    def available_bikes_count(self, bike_type=None):
        """Count available bikes at this station, optionally filtered by type."""
        query = Bike.query.filter_by(station_id=self.id, status='available')
        if bike_type:
            query = query.filter_by(type=bike_type)
        return query.count()
    
    def to_dict(self):
        """Convert station to dictionary for API responses."""
        return {
            'id': self.id,
            'name': self.name,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'capacity': self.capacity,
            'available_normal': self.available_bikes_count('normal'),
            'available_electric': self.available_bikes_count('electric')
        }
    
    def __repr__(self):
        return f'<Station {self.name}>'


class Bike(db.Model):
    """Bike model - can be electric or normal."""
    __tablename__ = 'bikes'
    
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(20), nullable=False)  # 'electric' or 'normal'
    status = db.Column(db.String(20), nullable=False, default='available')  # 'available', 'rented', 'maintenance'
    station_id = db.Column(db.Integer, db.ForeignKey('stations.id'), nullable=True)
    
    rentals = db.relationship('Rental', backref='bike', lazy=True)
    
    def to_dict(self):
        """Convert bike to dictionary for API responses."""
        return {
            'id': self.id,
            'type': self.type,
            'status': self.status,
            'station_id': self.station_id
        }
    
    def __repr__(self):
        return f'<Bike {self.id} ({self.type})>'


class Rental(db.Model):
    """Rental model - tracks bike rentals from start to return."""
    __tablename__ = 'rentals'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    bike_id = db.Column(db.Integer, db.ForeignKey('bikes.id'), nullable=False)
    start_station_id = db.Column(db.Integer, db.ForeignKey('stations.id'), nullable=False)
    end_station_id = db.Column(db.Integer, db.ForeignKey('stations.id'), nullable=True)
    start_time = db.Column(db.DateTime, default=datetime.utcnow)
    end_time = db.Column(db.DateTime, nullable=True)
    distance_km = db.Column(db.Float, nullable=True)
    price = db.Column(db.Float, nullable=True)
    payment_status = db.Column(db.String(20), default='pending')  # 'pending', 'completed'
    
    start_station = db.relationship('Station', foreign_keys=[start_station_id])
    end_station = db.relationship('Station', foreign_keys=[end_station_id])
    
    def to_dict(self):
        """Convert rental to dictionary for API responses."""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'bike_id': self.bike_id,
            'bike_type': self.bike.type if self.bike else None,
            'start_station': self.start_station.name if self.start_station else None,
            'end_station': self.end_station.name if self.end_station else None,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'distance_km': self.distance_km,
            'price': self.price,
            'payment_status': self.payment_status,
            'status': 'active' if not self.end_time else 'completed'
        }
    
    def __repr__(self):
        return f'<Rental {self.id}>'


class Edge(db.Model):
    """Edge model - represents connections between stations in the graph."""
    __tablename__ = 'edges'
    
    id = db.Column(db.Integer, primary_key=True)
    station_a_id = db.Column(db.Integer, db.ForeignKey('stations.id'), nullable=False)
    station_b_id = db.Column(db.Integer, db.ForeignKey('stations.id'), nullable=False)
    distance_km = db.Column(db.Float, nullable=False)
    travel_time_minutes = db.Column(db.Integer, nullable=False)
    
    station_a = db.relationship('Station', foreign_keys=[station_a_id])
    station_b = db.relationship('Station', foreign_keys=[station_b_id])
    
    def __repr__(self):
        return f'<Edge {self.station_a_id} <-> {self.station_b_id}>'
