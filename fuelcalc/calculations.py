def calculate_fuel(car, base_consumption, extra_load_kg, distance_km, price_per_l):
    """
    Oblicza spalanie i koszt dla konkretnego auta.
    base_consumption – spalanie bazowe zależne od profilu jazdy (miasto/trasa/mieszane)
    """

    base = float(base_consumption)
    weight_kg = float(car.weight_kg)
    factor = float(car.mass_correction_factor)

    extra_load_kg = float(extra_load_kg)
    distance_km = float(distance_km)
    price_per_l = float(price_per_l)

    # zwiększenie spalania zależne od auta
    extra_consumption = (extra_load_kg / 100.0) * factor

    # efektywne spalanie
    effective = base + extra_consumption

    # zużycie paliwa
    fuel_used = effective * distance_km / 100.0

    # koszt
    cost = fuel_used * price_per_l

    return {
        'effective': round(effective, 2),
        'fuel_used': round(fuel_used, 2),
        'cost': round(cost, 2)
    }
