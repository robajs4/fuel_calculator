from flask import Flask, redirect, url_for
import os

from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime

from fuelcalc.models import db, FuelPrice
from fuelcalc.scraper import fetch_avg_prices_autocentrum


def update_fuel_prices():
    # pobieramy średnie ceny z AutoCentrum
    prices = fetch_avg_prices_autocentrum()

    if not prices:
        print("Brak danych z AutoCentrum — pomijam aktualizację.")
        return

    for fuel, price in prices.items():
        record = FuelPrice.query.filter_by(
            station_name="Orlen",
            location="Brzeg Dolny",
            fuel_type=fuel
        ).first()

        if record:
            record.price_per_l = price
            record.updated_at = datetime.utcnow()

    db.session.commit()
    print("Ceny paliw zaktualizowane.")


def start_scheduler(app):
    scheduler = BackgroundScheduler()

    @scheduler.scheduled_job('interval', hours=1)
    def scheduled_job():
        with app.app_context():
            update_fuel_prices()

    scheduler.start()


def create_app():
    app = Flask(__name__, instance_relative_config=True)

    os.makedirs(app.instance_path, exist_ok=True)
    app.config.from_pyfile("config.py", silent=False)

    db.init_app(app)

    from fuelcalc.auth import bp as auth_bp
    from fuelcalc.views import bp as views_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(views_bp)

    @app.route("/")
    def index():
        return redirect(url_for("views.index"))

    start_scheduler(app)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
