PHOTO_MAP = {"acne": "blemishes", "redness": "redness", "pigmentation": "pigmentation", "texture": "texture",
             "fine_lines": "fine_lines", "dark_circles": "dark_circles", "oiliness": "shine", "pores": "texture", "dryness": None}
def _obs(v):
    return "Not clearly visible" if v < 25 else "Possible" if v < 50 else "Some detected" if v < 75 else "More noticeable"
def estimate_type(a, analysis):
    s = {"dry": 0., "oily": 0., "combination": 0., "normal": 0.}; ev = []
    t = a.get("skin_type")
    if t in s: s[t] += 3; ev.append(f"You described your skin as {t}.")
    if a.get("tight") == "yes": s["dry"] += 1.5; ev.append("Skin feels tight after cleansing.")
    sh = a.get("shine")
    if sh == "all": s["oily"] += 2; ev.append("Shine across the whole face by midday.")
    elif sh == "tzone": s["combination"] += 2; ev.append("Shine mainly on forehead and nose.")
    elif sh == "none": s["normal"] += 1; s["dry"] += .5; ev.append("No midday shine.")
    if a.get("cheek_dry") == "yes": s["dry"] += 1; s["combination"] += (1 if sh == "tzone" else 0); ev.append("Dry or flaky cheeks reported.")
    if a.get("seasonal") == "yes": ev.append("Your skin changes with the seasons, so this estimate may shift.")
    if analysis:
        z = analysis["zones"]; t_sh = [z[k].get("shine", 0) for k in ("Forehead", "Nose") if k in z]; c_sh = [z[k].get("shine", 0) for k in z if "cheek" in k]
        if t_sh and c_sh:
            if min(t_sh) > 40 and max(c_sh) < 25: s["combination"] += .5; ev.append("Photo: more visible shine on forehead and nose than cheeks (low-weight hint).")
            elif sum(t_sh + c_sh)/len(t_sh + c_sh) > 55: s["oily"] += .5; ev.append("Photo: shine visible across the face (low-weight hint).")
    best = sorted(s.items(), key=lambda kv: -kv[1]); top, second = best[0], best[1]
    if top[1] <= 0: return "normal", "low", ev + ["Not enough information. Using gentle, balanced defaults."]
    margin = top[1] - second[1]
    return top[0], ("high" if margin >= 2 else "medium" if margin >= 1 else "low"), ev
def build_profile(a, analysis):
    st, conf, ev = estimate_type(a, analysis)
    pconf = analysis["confidence"] if analysis else 0
    user = set(a.get("concerns", [])); cons = {}
    for c, k in PHOTO_MAP.items():
        pv = None
        if analysis and k: 
            pv = analysis["overall"].get(k, 0) * (0.7 if c == "pores" else 1)
        sc = (1.0 if c in user else 0) + ((pv or 0) / 100 * pconf)
        if sc > .3 or c in user:
            cons[c] = {"user": c in user, "photo": None if pv is None else round(pv),
                       "observation": ("Reported by you" if c in user and pv is None else _obs(pv) if pv is not None else "Not assessed by photo"),
                       "score": round(sc, 2), "priority": "High" if sc >= .9 else "Medium" if sc >= .45 else "Low"}
    sens = a.get("sensitive") == "yes"; pr = []
    if sens or st == "dry" or "dryness" in cons or a.get("tight") == "yes": pr.append("Support the skin barrier")
    if st in ("dry", "combination", "normal") or sens: pr.append("Maintain balanced hydration")
    if sens or a.get("experience") == "beginner": pr.append("Avoid aggressive exfoliation; add one active at a time")
    top = sorted(cons.items(), key=lambda kv: -kv[1]["score"])[:2]
    pr += [f"Target {c.replace('_', ' ')}" for c, _ in top]
    lim = (analysis["limitations"] if analysis else ["No photo was analysed, so this profile uses your answers only."])
    if analysis and analysis["quality_notes"]: lim = lim + ["Photo quality issues reduced the weight given to photo findings."]
    return {"type": st, "type_confidence": conf, "evidence": ev, "sensitive": sens, "concerns": cons, "priorities": pr[:5], "limitations": lim}
