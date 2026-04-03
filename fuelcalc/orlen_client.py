import requests
import time

ORLEN_API_URL = "https://tool.orlen.pl/api/wholesalefuelprices"

_cache = None
_cache_time = 0
_CACHE_TTL = 3600  # 1h

def get_fuel_prices():
    global _cache, _cache_time

    if _cache and (time.time() - _cache_time < _CACHE_TTL):
        return _cache

    try:
        response = requests.get(ORLEN_API_URL, timeout=5)
        response.raise_for_status()
        data = response.json()

        prices = {}

        for item in data:
            name = item.get("productName", "").lower()
            value = item.get("value", 0) / 100  # grosze → zł

            if "95" in name:
                prices["petrol"] = value
            elif "on" in name and "arktyczny" not in name:
                prices["diesel"] = value
            elif "lpg" in name:
                prices["petrol_lpg"] = value

        # fallback
        prices.setdefault("petrol", 6.50)
        prices.setdefault("diesel", 6.20)
        prices.setdefault("petrol_lpg", 3.20)

        _cache = prices
        _cache_time = time.time()

        return prices

    except Exception:
        return {"petrol": 6.16, "diesel": 7.60, "petrol_lpg": 3.80}
