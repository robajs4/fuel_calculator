from flask import Blueprint, render_template, request
from fuelcalc.models import Car, FuelPrice
from fuelcalc.calculations import calculate_fuel

bp = Blueprint('views', __name__)

@bp.route('/')
def index():
    return render_template('index.html')


@bp.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    cars = Car.query.all()

    # pobieramy ceny paliw z Orlenu w Brzegu Dolnym
    prices_db = FuelPrice.query.filter_by(
        station_name="Orlen",
        location="Brzeg Dolny"
    ).all()

    # konwersja cen do słownika { "Benzyna 95": 6.52, ... }
    price_map = {p.fuel_type: float(p.price_per_l) for p in prices_db}

    result = None

    if request.method == 'POST':
        car_id = int(request.form['car_id'])
        distance = float(request.form['distance'])
        extra_load = float(request.form['extra_load'])
        profile = request.form['profile']

        car = Car.query.get(car_id)

        # wybór spalania bazowego wg profilu jazdy
        if profile == "miasto":
            base_consumption = float(car.city_consumption_l_100km)
        elif profile == "trasa":
            base_consumption = float(car.highway_consumption_l_100km)
        else:
            base_consumption = float(car.mixed_consumption_l_100km)

        # wybór ceny paliwa z bazy
        petrol_price = price_map.get("Benzyna 95", 6.50)
        diesel_price = price_map.get("Diesel", 6.80)
        lpg_price = price_map.get("LPG", 3.20)

        # wybór ceny zależnie od paliwa auta
        if car.fuel.name.lower() == "diesel":
            selected_price = diesel_price
        else:
            selected_price = petrol_price

        # obliczenia benzyny/diesla
        petrol = calculate_fuel(
            car=car,
            base_consumption=base_consumption,
            extra_load_kg=extra_load,
            distance_km=distance,
            price_per_l=selected_price
        )

        # obliczenia LPG tylko jeśli auto ma LPG
        lpg = None
        if car.fuel.name.lower() == "benzyna + lpg":
            lpg = calculate_fuel(
                car=car,
                base_consumption=base_consumption * 1.15,  # LPG pali ~15% więcej
                extra_load_kg=extra_load,
                distance_km=distance,
                price_per_l=lpg_price
            )

        result = {
            "car": car,
            "petrol": petrol,
            "lpg": lpg,
            "prices": {
                "petrol": selected_price,
                "diesel": diesel_price,
                "lpg": lpg_price
            }
        }

    return render_template(
        'dashboard.html',
        cars=cars,
        result=result,
        prices_db=prices_db
    )
