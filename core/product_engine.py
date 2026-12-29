import time, requests
from .knowledge import ING, PRODUCTS
TIERS = {"budget": 0, "mid": 1, "premium": 2}
FALLBACK = {"USD": 1, "EUR": .92, "GBP": .79, "INR": 83.5, "CAD": 1.37, "AUD": 1.52}
COUNTRIES = {"US": ("United States", "USD"), "CA": ("Canada", "CAD"), "UK": ("United Kingdom", "GBP"), "EU": ("Europe (euro area)", "EUR"), "AU": ("Australia", "AUD"), "IN": ("India", "INR")}
_r = {"t": 0, "r": dict(FALLBACK), "live": False}
def rates():
    if time.time() - _r["t"] > 43200:
        try:
            d = requests.get("https://api.frankfurter.app/latest?from=USD", timeout=4).json()["rates"]; _r.update(r={**FALLBACK, **d, "USD": 1}, live=True)
        except Exception: _r["live"] = False
        _r["t"] = time.time()
    return _r
def _fmt(p, cur):
    n = round(p["price"] * rates()["r"].get(cur, 1))
    return {"id": p["product_id"], "name": p["name"], "brand": p["brand"], "url": p["url"], "tier": p["tier"], "price_n": n,
            "price": f"about {cur} {n:,}", "verified": p["verified"], "last_verified": p["last_verified"], "fragrance_free": p["fragrance_free"],
            "ingredients": [ING[i]["name"] for i in p["ingredients"] if i in ING]}
def _split(s): return {x.strip().lower() for x in (s or "").split(",") if x.strip()}
def find(cat, want, a, st, cur):
    region = a.get("country", "US"); avoid, pref = _split(a.get("avoid_brands")), _split(a.get("prefer_brands"))
    pool = [p for p in PRODUCTS if p["category"] == cat and region in p["regions"] and p["brand"].lower() not in avoid]
    if want and cat in ("treatment", "serum", "eye"): pool = [p for p in pool if set(p["ingredients"]) & set(want)]
    def sc(p): return 3*len(set(p["ingredients"]) & set(want)) + (2 if st in p["skin"] or "all" in p["skin"] else -1) + (2 if p["brand"].lower() in pref else 0) + (1 if a.get("fragrance_free") == "on" and p["fragrance_free"] else 0) - p["price"]/100
    opts = {}
    for t in TIERS:
        c = sorted([p for p in pool if p["tier"] == t], key=sc, reverse=True)
        if c: opts[t] = _fmt(c[0], cur)
    lim = TIERS.get(a.get("budget", "mid"), 1)
    ok = sorted([p for p in pool if TIERS[p["tier"]] <= lim], key=sc, reverse=True)
    if ok: return {"chosen": _fmt(ok[0], cur), "options": opts, "note": ""}
    if pool:
        cheap = min(pool, key=lambda p: p["price"])
        return {"chosen": None, "options": opts, "note": f"No {cat} in your budget for {COUNTRIES.get(region, (region,))[0]}. The cheapest we know is {cheap['brand']} {cheap['name']}, which is above your budget."}
    return {"chosen": None, "options": {}, "note": f"No {cat} in our catalogue for {COUNTRIES.get(region, (region,))[0]} yet."}
