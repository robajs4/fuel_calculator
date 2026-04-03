import requests
from bs4 import BeautifulSoup

AUTOCENTRUM_URL = "https://www.autocentrum.pl/paliwa/ceny-paliw/dolnoslaskie/"


def fetch_avg_prices_autocentrum():
    """
    Pobiera średnie ceny paliw dla woj. dolnośląskiego z AutoCentrum.
    Zwraca słownik:
    {
        "Benzyna 95": 6.70,
        "Diesel": 8.61,
        "LPG": 3.73
    }
    """
    resp = requests.get(AUTOCENTRUM_URL, timeout=10)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")

    prices = {}

    # Każdy rodzaj paliwa jest w <a class="station-detail-wrapper ...">
    fuel_boxes = soup.select("a.station-detail-wrapper")

    for box in fuel_boxes:
        fuel_type = box.select_one("h3.fuel-header").get_text(strip=True)
        price_text = box.select_one("div.price").get_text(strip=True)

        # Konwersja "6,70" → 6.70
        price_text = price_text.replace(",", ".").replace("zł", "").strip()

        try:
            price = float(price_text)
        except ValueError:
            continue

        # Mapowanie nazw AutoCentrum → nasze nazwy w bazie
        if fuel_type == "95":
            prices["Benzyna 95"] = price
        elif fuel_type == "ON":
            prices["Diesel"] = price
        elif fuel_type == "LPG":
            prices["LPG"] = price

    return prices
