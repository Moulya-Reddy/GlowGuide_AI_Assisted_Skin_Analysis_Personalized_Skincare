from itertools import combinations
from .knowledge import ING, EXFOLIANTS
RULES = [
 ({"retinoid"}, {"bp"}, "avoid", "Retinoids and benzoyl peroxide irritate and can inactivate each other. Use at different times."),
 ({"retinoid"}, EXFOLIANTS, "avoid", "A retinoid and an exfoliating acid on the same night raises irritation risk. Alternate nights."),
 ({"retinoid"}, {"vitc"}, "caution", "Use vitamin C in the morning and the retinoid at night."),
 ({"aha", "pha"}, {"bha"}, "caution", "Two exfoliating acids: pick one, or alternate nights."),
 ({"vitc"}, EXFOLIANTS, "caution", "Vitamin C with exfoliating acids can sting. Separate morning and night."),
 ({"bp"}, {"vitc"}, "caution", "Benzoyl peroxide can oxidise vitamin C. Use at different times."),
 ({"retinoid"}, {"azelaic"}, "caution", "Both can irritate. Start on separate nights."),
 ({"bp"}, EXFOLIANTS, "caution", "Benzoyl peroxide with exfoliating acids can over-dry. Alternate days."),
]
def check(ids):
    ids = [i for i in dict.fromkeys(ids) if i in ING]; out = []
    for a, b in combinations(ids, 2):
        ga, gb = ING[a]["group"], ING[b]["group"]
        if ga == gb and ga in ("retinoid", "aha", "bha", "pha", "bp"):
            out.append({"level": "avoid", "items": [ING[a]["name"], ING[b]["name"]], "msg": "Two products of the same type duplicate each other. Use only one."}); continue
        for A, B, lvl, msg in RULES:
            if (ga in A and gb in B) or (gb in A and ga in B):
                out.append({"level": lvl, "items": [ING[a]["name"], ING[b]["name"]], "msg": msg}); break
    if sum(ING[i]["group"] in EXFOLIANTS for i in ids) >= 3:
        out.append({"level": "avoid", "items": [], "msg": "Three or more exfoliants is excessive. Keep one."})
    return out
def max_actives(a):
    return 1 if (a.get("sensitive") == "yes" or a.get("experience") == "beginner") else 2
