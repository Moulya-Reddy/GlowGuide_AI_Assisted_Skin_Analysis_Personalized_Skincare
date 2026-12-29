"""Where and how to apply each product. General cosmetic guidance; always follow the product label."""
PATCH = "Patch test first: dab a little behind the ear or on the inner forearm for 24-48 hours."
G = {
 "cleanser": dict(where="Whole face and neck.", amount="A coin-sized amount (about a 10p / dime).", how="Wet your face with lukewarm water, massage in small circles for 30-60 seconds, rinse well and pat dry with a clean towel.", wait="None.", avoid="Keep foam out of the eyes."),
 "niacinamide": dict(where="Whole face, after cleansing.", amount="3-4 drops (about a pea-sized amount).", how="Dot on forehead, cheeks, nose and chin, then press and smooth outward.", wait="About 1 minute before the next step.", avoid="Eye area if it stings."),
 "vitamin_c": dict(where="Whole face, morning only.", amount="3-4 drops.", how="Apply to clean, dry skin. Press in with palms. Follow with moisturizer, then sunscreen.", wait="1-2 minutes.", avoid="Eyelids and lips. Stop if stinging persists.", patch=True),
 "hyaluronic_acid": dict(where="Whole face.", amount="2-3 drops.", how="Apply to slightly damp skin, then seal with moisturizer so it does not pull water out of the skin.", wait="None.", avoid="Nothing special."),
 "retinol": dict(where="Whole face at night, starting with forehead, cheeks, chin and nose.", amount="One pea-sized amount for the entire face.", how="Wash, then wait until skin is completely dry (10-15 minutes). Dot it in 5 spots and spread thinly outward. Moisturize afterwards. If you are sensitive, apply moisturizer first, then retinol, then more moisturizer.", wait="Skin should be fully dry first.", avoid="Eyelids, lips, corners of the nose and mouth. Never in the morning.", patch=True),
 "retinal": dict(where="Whole face at night.", amount="A small pea-sized amount.", how="Same as retinol: dry skin, thin layer, moisturize after.", wait="Skin fully dry first.", avoid="Eyelids, lips, corners of the nose and mouth.", patch=True),
 "salicylic_acid": dict(where="Over the whole acne-prone zone (not just on the pimples), usually forehead, nose, chin and cheeks.", amount="A thin layer. Leave-on liquids: a few drops on fingers or a cotton pad.", how="Apply to clean, dry skin. Wash-off products: leave 30-60 seconds and rinse. Then moisturize.", wait="10-15 minutes before moisturizer if the label says so.", avoid="Eyes, lips, irritated or broken skin.", patch=True),
 "azelaic_acid": dict(where="Over affected zones, or the whole face if marks are widespread.", amount="Pea-sized for the face.", how="Spread a thin layer on clean, dry skin, then moisturize. Can be used morning or night.", wait="1-2 minutes.", avoid="Eyes and lips. Mild tingling at first is common.", patch=True),
 "benzoyl_peroxide": dict(where="Directly on inflamed pimples, or a thin layer over the acne zone.", amount="A very thin layer.", how="Start every 2-3 days, then build up. Wash hands after. Keep away from hair, towels and pillowcases because it bleaches fabric.", wait="1-2 minutes.", avoid="Eyes, lips, hair, fabrics.", patch=True),
 "glycolic_acid": dict(where="Face, avoiding the eye area.", amount="A thin layer on fingers or a cotton pad.", how="Apply to clean, dry skin on exfoliation nights only. Follow label timing, then moisturize.", wait="10 minutes before moisturizer if the label says so.", avoid="Eye area, lips, broken skin. Do not use on the same night as retinol.", patch=True),
 "lactic_acid": dict(where="Face, avoiding the eye area.", amount="A thin layer.", how="Clean, dry skin, exfoliation nights only, then moisturize.", wait="Follow the label.", avoid="Eye area, lips. Not on retinol nights.", patch=True),
 "mandelic_acid": dict(where="Face, avoiding the eye area.", amount="A thin layer.", how="Clean, dry skin, exfoliation nights only, then moisturize.", wait="Follow the label.", avoid="Eye area, lips. Not on retinol nights.", patch=True),
 "pha": dict(where="Face, avoiding the eye area.", amount="A thin layer.", how="Clean, dry skin, then moisturize.", wait="Follow the label.", avoid="Eye area and lips.", patch=True),
 "tranexamic_acid": dict(where="Whole face, focusing on dark-mark areas.", amount="3-4 drops.", how="Apply to clean skin before moisturizer. Morning or night.", wait="1 minute.", avoid="Eyes.", patch=True),
 "alpha_arbutin": dict(where="Whole face, focusing on dark-mark areas.", amount="3-4 drops.", how="Apply to clean skin before moisturizer.", wait="1 minute.", avoid="Eyes."),
 "caffeine": dict(where="Under-eye area, on the bone just below the eye (not on the lash line).", amount="One small drop per eye.", how="Tap gently with your ring finger, working from the inner corner outward.", wait="1 minute.", avoid="Eyelids and the lash line."),
 "eye": dict(where="Under-eye area only.", amount="Rice-grain amount per eye.", how="Tap gently with your ring finger along the orbital bone.", wait="1 minute.", avoid="Lash line."),
 "serum": dict(where="Whole face.", amount="2-4 drops.", how="Apply to clean skin, before moisturizer.", wait="1 minute.", avoid="Eyes."),
 "moisturizer": dict(where="Face and neck.", amount="About a nickel-sized amount (a 5p / quarter).", how="Warm between palms and press in, then smooth upward and outward.", wait="None.", avoid="Nothing special."),
 "sunscreen": dict(where="Face, ears, neck and hairline. The last step of your morning routine.", amount="About 1/4 teaspoon for the face, or two finger-lengths.", how="Apply generously and evenly. Reapply every 2 hours outdoors and after sweating or swimming.", wait="Give it 10-15 minutes before sun exposure.", avoid="Keep out of the eyes."),
}
METRIC = {"salicylic_acid": "blemishes", "azelaic_acid": "blemishes", "benzoyl_peroxide": "blemishes", "niacinamide": "shine",
          "vitamin_c": "pigmentation", "alpha_arbutin": "pigmentation", "tranexamic_acid": "pigmentation", "caffeine": "dark_circles"}
LAYERING = {"am": "Cleanse, then serum (thinnest to thickest), eye product, moisturizer, sunscreen last.",
            "pm": "Cleanse, let skin dry, apply your treatment, then moisturizer. Wait 30-60 seconds between layers."}
def guide(key, category, analysis):
    g = dict(G.get(key) or G.get(category) or G["serum"]); target = ""
    m = METRIC.get(key)
    if m and analysis:
        zs = [z for z, v in analysis["zones"].items() if v.get(m, 0) >= 30 and (key == "caffeine" or not z.startswith("Under-eye"))]
        zs = sorted(set("Under-eyes" if z.startswith("Under-eye") else z for z in zs))
        if zs: target = "Your photo suggests extra attention on: " + ", ".join(zs) + "."
    return {"where": g["where"], "amount": g["amount"], "how": g["how"], "wait": g["wait"], "avoid": g["avoid"],
            "patch_test": PATCH if g.get("patch") else "", "focus": target}
