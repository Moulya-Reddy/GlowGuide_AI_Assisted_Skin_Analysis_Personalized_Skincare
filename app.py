import io, logging, time, uuid
from collections import defaultdict, deque
from flask import Flask, request, jsonify, render_template, make_response
from PIL import Image, UnidentifiedImageError
from core import skin_analysis, routine_generator, product_engine, ingredient_engine, db
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s"); log = logging.getLogger("glowguide")
app = Flask(__name__); app.config["MAX_CONTENT_LENGTH"] = 12 * 1024 * 1024
ALLOWED = {"jpg", "jpeg", "png", "webp"}; HITS = defaultdict(deque)
Image.MAX_IMAGE_PIXELS = 40_000_000
def err(msg, code, status=400): return jsonify({"error": msg, "code": code}), status
@app.before_request
def limit():
    if request.path.startswith("/api/"):
        q = HITS[request.remote_addr]; now = time.time()
        while q and now - q[0] > 60: q.popleft()
        if len(q) >= 30: return err("Too many requests. Wait a minute and try again.", "rate_limited", 429)
        q.append(now)
@app.errorhandler(413)
def too_big(_): return err("Photo is larger than 12 MB.", "too_large", 413)
@app.errorhandler(Exception)
def boom(e):
    if hasattr(e, "code") and isinstance(e.code, int): return err(getattr(e, "description", "Error"), "http_error", e.code)
    log.exception("Unhandled error"); return err("Something went wrong on the server. Please try again.", "server_error", 500)
def read_photo(f):
    ext = (f.filename or "").rsplit(".", 1)[-1].lower()
    if ext not in ALLOWED: raise ValueError("Please upload a JPG, PNG or WebP photo.")
    data = f.read()
    try:
        im = Image.open(io.BytesIO(data)); im.verify(); im = Image.open(io.BytesIO(data))
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError): raise ValueError("That file could not be read as an image.")
    if min(im.size) < 200: raise ValueError("Photo is too small. Use at least 200 x 200 pixels.")
    return data
def device_id():
    return request.cookies.get("gg_device") or uuid.uuid4().hex
def with_cookie(resp, dev):
    r = make_response(resp); r.set_cookie("gg_device", dev, max_age=31536000, httponly=True, samesite="Lax"); return r
@app.get("/")
def home(): return render_template("index.html", countries=product_engine.COUNTRIES)
@app.post("/api/analyze")
def analyze():
    a = {k: v for k, v in request.form.items() if k != "concerns"}; a["concerns"] = request.form.getlist("concerns")
    res = None; f = request.files.get("photo")
    if f and f.filename:
        if a.get("consent") != "on": return err("Please tick the consent box to analyse a photo.", "consent_required")
        try: data = read_photo(f)
        except ValueError as e: return err(str(e), "bad_image")
        res = skin_analysis.analyze(data)
        if "error" in res: return jsonify(res), 422
    plan = routine_generator.build_plan(a, res)
    dev = device_id(); return with_cookie(jsonify({"analysis": res, "plan": plan}), dev)
@app.post("/api/label")
def label(): return jsonify(ingredient_engine.scan_label((request.get_json(silent=True) or {}).get("text", "")))
@app.post("/api/save")
def save():
    j = request.get_json(silent=True) or {}
    if not j.get("consent"): return err("Saving needs your consent. Only scores are stored, never photos.", "consent_required")
    if not j.get("overall"): return err("Nothing to save. Run an analysis with a photo first.", "no_data")
    dev = device_id(); db.save(dev, j["overall"], j.get("brightness"), j.get("quality", []), j.get("routine", {}))
    return with_cookie(jsonify({"ok": True, "history": db.history(dev)}), dev)
@app.get("/api/history")
def history(): return jsonify(db.history(device_id()))
@app.delete("/api/history")
def wipe(): db.delete_all(device_id()); return jsonify({"ok": True})
if __name__ == "__main__": app.run(debug=False, port=5000)
