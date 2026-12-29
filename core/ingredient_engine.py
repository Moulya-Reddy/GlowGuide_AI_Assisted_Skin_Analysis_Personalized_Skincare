import re
from .knowledge import ING, EXFOLIANTS
from .compatibility import check, max_actives
def select(a, prof):
    preg = a.get("pregnant") == "yes"; sens = prof["sensitive"]; st = prof["type"]; ranked = []
    for k, g in ING.items():
        act = g["strength"] == "active"
        if preg and (g["pregnancy"] == "avoid" or (act and g["pregnancy"] == "ask")): continue
        if sens and g["irritation"] == "high": continue
        if st == "dry" and k in ("salicylic_acid", "benzoyl_peroxide"): continue
        if k == "caffeine" and "dark_circles" not in prof["concerns"]: continue
        sc, why = 0., []
        for c, w in g["concerns"].items():
            cc = prof["concerns"].get(c)
            if cc: sc += w * cc["score"]; why.append(c.replace("_", " ") + (" (reported)" if cc["user"] else " (photo)"))
        if st == "dry" and g["group"] in ("humectant", "barrier"): sc += 1.5; why.append("dry skin type")
        if (sens or "dryness" in prof["concerns"]) and g["group"] in ("barrier", "soothing"): sc += 1; why.append("barrier support")
        if st == "oily" and k == "niacinamide": sc += 1; why.append("oily skin type")
        if sc > 0: ranked.append((sc, k, why))
    ranked.sort(reverse=True); acts, sup, n_exf = [], [], 0
    for sc, k, why in ranked:
        g = ING[k]
        if g["strength"] == "active":
            ex = g["group"] in EXFOLIANTS
            if len(acts) >= max_actives(a) or (ex and n_exf) or check([k] + acts and [k] + acts) and any(i["level"] == "avoid" for i in check([k] + acts)): continue
            acts.append(k); n_exf += ex
        elif len(sup) < 4: sup.append(k)
    reasons = {k: why for _, k, why in ranked}
    if acts and not any(ING[k]["group"] in ("barrier", "humectant", "soothing") for k in sup):
        sup.insert(0, "ceramides"); reasons["ceramides"] = ["barrier support while using actives"]
    return acts, sup, reasons
def card(k, reasons):
    g = ING[k]; return {"id": k, "name": g["name"], "benefit": g["benefit"], "active": g["strength"] == "active", "why": reasons.get(k, []),
                        "conc": g["typical_conc"], "frequency": g["frequency"], "caution": g["caution"], "evidence": g["evidence"],
                        "pregnancy": g["pregnancy"], "irritation": g["irritation"]}
def scan_label(text):
    t = (text or "").lower(); ids = [k for k, g in ING.items() if any(al in t for al in g["alias"])]
    return {"ids": ids, "ingredients": [card(k, {}) for k in ids], "issues": check(ids),
            "unrecognised_note": "Only ingredients in the GlowGuide knowledge base are recognised." if t.strip() else ""}
