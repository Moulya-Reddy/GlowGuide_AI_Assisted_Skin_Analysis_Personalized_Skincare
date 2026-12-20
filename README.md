# GlowGuide (local, CPU-only, free tools)
```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt      # mediapipe is pinned to 0.10.14 (newer builds removed the FaceMesh API)
python app.py                        # http://127.0.0.1:5000
python -m pytest                     # run the tests
```
Layout: `app.py` (API), `core/` (skin_analysis, skin_profile, ingredient_engine, compatibility, routine_generator, product_engine, application_guide, climate, db), `data/` (ingredients.json, products.json), `tests/`.
Optional acne model: put your checkpoint (*.pt or *.pth) in `models/acne_classifier/` and `pip install torch torchvision`.
Photos are processed in memory and never saved. Saved progress stores scores only, with consent. Cosmetic guidance only; not a diagnosis.
