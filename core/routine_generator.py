from .knowledge import ING, EXFOLIANTS
from .skin_profile import build_profile
from .ingredient_engine import select, card, scan_label
from .compatibility import check
from .product_engine import find, rates, COUNTRIES
from .climate import climate
from .application_guide import guide, LAYERING
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
def weekly(acts, a):
    gentle = a.get("sensitive") == "yes" or a.get("experience") == "beginner"; s = {d: [] for d in DAYS}
    order = sorted(acts, key=lambda k: ING[k]["group"] != "retinoid")
    for k in order:
        g = ING[k]["group"]
        if g == "retinoid": days = ["Mon", "Thu"]
        elif g in EXFOLIANTS: days = ["Tue"] if gentle else ["Tue", "Fri"]
        elif g == "bp": days = ["Wed", "Sat"]
        else:
            free = [d for d in DAYS if not s[d]]; days = free[:3] if gentle else (free if len(acts) == 1 else free[:4])
        for d in days: s[d].append(k)
    return s
def build_plan(a, analysis):
    prof = build_profile(a, analysis); st = prof["type"]
    acts, sup, why = select(a, prof)
    lab = scan_label(a.get("current_labels", ""))
    cur = a.get("currency") or COUNTRIES.get(a.get("country", "US"), ("", "USD"))[1]
    sched = weekly(acts, a); notes = []
    def step(cat, title, how, why_, when, want=(), ing=None):
        f = find(cat, list(want), a, st, cur)
        if f["note"]: notes.append(f["note"])
        return {"apply": guide(ing or cat, cat, analysis), "step": title, "how": how, "why": why_, "when": when, "ingredient": ing, "product": f["chosen"], "options": f["options"], "note": f["note"]}
    am, pm = [], []
    am.append(step("cleanser", "Cleanser", "Massage on damp skin for 30 seconds and rinse with lukewarm water.", "Removes overnight oil without stripping the barrier.", "Daily", ["ceramides"] if st in ("dry", "normal") else ["niacinamide", "salicylic_acid"]))
    am_serum = next((k for k in ("vitamin_c", "alpha_arbutin", "niacinamide", "hyaluronic_acid", "centella") if k in sup), None)
    if am_serum: am.append(step("serum", ING[am_serum]["name"] + " serum", "A few drops on clean skin, before moisturizer.", ING[am_serum]["benefit"], "Daily", [am_serum], am_serum))
    if "caffeine" in sup: am.append(step("eye", "Eye product", "Dab gently under the eyes.", ING["caffeine"]["benefit"], "Daily", ["caffeine"], "caffeine"))
    am.append(step("moisturizer", "Moisturizer", "A pea-to-nickel amount over face and neck.", "Supports the barrier and locks in hydration.", "Daily", ["ceramides", "glycerin"]))
    am.append(step("sunscreen", "Broad-spectrum sunscreen", "Two finger-lengths; reapply every 2 hours outdoors.", "The most important step for tone, lines and every active you use.", "Daily"))
    pm.append(step("cleanser", "Cleanser", "Cleanse once, gently.", "Clears sunscreen and the day's dirt.", "Daily", ["ceramides"]))
    for k in acts:
        days = [d for d in DAYS if k in sched[d]]
        extra = " If there is no irritation after 2 weeks, add one night every 2 weeks, up to 3-4 nights." if ING[k]["group"] == "retinoid" else ""
        pm.append(step("treatment", ING[k]["name"], "Thin layer on dry skin, avoiding eyes and lips. Moisturize after." + extra, ING[k]["benefit"] + " " + ING[k]["caution"], ", ".join(days) if len(days) < 7 else "Nightly", [k], k))
    pm.append(step("moisturizer", "Moisturizer", "Apply after any treatment.", "Reduces dryness and irritation from actives.", "Daily", ["ceramides", "glycerin"]))
    steps = am + pm
    for s in steps:
        if s["ingredient"] and not s["product"] and not s["note"]: s["note"] = "No product for this ingredient in your country yet."
    issues = check(acts) + [dict(i, msg=i["msg"] + " (involves products you already use)") for i in lab["issues"]] + [dict(i, msg=i["msg"] + " (with your current products)") for i in check(list(dict.fromkeys(lab["ids"] + acts))) if i not in check(acts) and i not in lab["issues"]]
    cost = lambda: sum(s["product"]["price_n"] for s in steps if s["product"]) / 2
    est = round(cost()); mb = a.get("monthly_budget"); bud = {"monthly_est": est, "currency": cur, "assumption": "Estimated assuming each product lasts about 2 months.", "msg": ""}
    try:
        mb = float(mb) if mb else None
    except ValueError: mb = None
    if mb:
        if est > mb:
            for s in steps:
                alts = list(s["options"].values()) + ([s["product"]] if s["product"] else [])
                if alts: s["product"] = min(alts, key=lambda p: p["price_n"])
            est2 = round(cost()); bud.update(monthly_est=est2, msg=("Swapped to the cheapest options we know." + (" Still above your monthly budget." if est2 > mb else " Now within your monthly budget.")))
        else: bud["msg"] = "Within your monthly budget."
    if not prof["concerns"] and not acts: notes.append("Your skin looks well balanced. A simple routine may be all you need.")
    notes += ["Add one new active at a time and wait 2 weeks before adding another.", "Prices are converted estimates and have not been verified in stores. Check the brand site before buying.", "These are cosmetic suggestions, not a diagnosis."]
    if any(ING[k]["group"] in ("retinoid", "aha", "bha", "pha") for k in acts): notes.append("You use acids or retinoids: daily sunscreen is not optional.")
    return {"profile": prof, "ingredients": [card(k, why) for k in acts + sup], "issues": issues, "weekly": {d: [ING[k]["name"] for k in v] for d, v in sched.items()},
            "routine": {"am": am, "pm": pm}, "budget": bud, "climate": climate(a.get("city")), "currency": cur, "rates_live": rates()["live"],
            "see_doctor": a.get("severe") == "yes", "layering": LAYERING, "notes": notes}
