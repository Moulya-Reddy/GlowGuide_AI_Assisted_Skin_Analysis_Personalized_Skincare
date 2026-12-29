import json
from . import DATA
ING = json.load(open(DATA / "ingredients.json", encoding="utf-8"))
PRODUCTS = json.load(open(DATA / "products.json", encoding="utf-8"))
EXFOLIANTS = {"aha", "bha", "pha"}
