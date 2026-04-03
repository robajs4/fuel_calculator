from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(120), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    calculations = db.relationship("Calculation", backref="user", lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class FuelType(db.Model):
    __tablename__ = "fuel_types"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)

    cars = db.relationship("Car", backref="fuel", lazy=True)


class Car(db.Model):
    __tablename__ = "cars"

    id = db.Column(db.Integer, primary_key=True)
    brand = db.Column(db.String(100), nullable=False)
    model = db.Column(db.String(100), nullable=False)
    body_type = db.Column(db.String(100), nullable=False)
    engine_code = db.Column(db.String(100), nullable=False)

    fuel_id = db.Column(db.Integer, db.ForeignKey("fuel_types.id"), nullable=False)

    power_hp = db.Column(db.Integer, nullable=False)
    weight_kg = db.Column(db.Integer, nullable=False)

    city_consumption_l_100km = db.Column(db.Numeric(4,2), nullable=False)
    highway_consumption_l_100km = db.Column(db.Numeric(4,2), nullable=False)
    mixed_consumption_l_100km = db.Column(db.Numeric(4,2), nullable=False)

    mass_correction_factor = db.Column(db.Numeric(4,2), nullable=True)


class FuelPrice(db.Model):
    __tablename__ = "fuel_prices"

    id = db.Column(db.Integer, primary_key=True)
    station_name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    fuel_type = db.Column(db.String(50), nullable=False)
    price_per_l = db.Column(db.Numeric(5,2), nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)


class Calculation(db.Model):
    __tablename__ = "calculations"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    car_id = db.Column(db.Integer, db.ForeignKey("cars.id"), nullable=False)

    distance_km = db.Column(db.Numeric(10,2), nullable=False)
    extra_load_kg = db.Column(db.Integer, default=0)
    fuel_variant = db.Column(db.String(20), nullable=False)

    result_cost = db.Column(db.Numeric(10,2), nullable=False)
    result_consumption_l = db.Column(db.Numeric(10,2), nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
