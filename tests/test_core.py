import io, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np, cv2, pytest
from core.compatibility import check
from core.product_engine import find
from core.skin_profile import build_profile
from core.routine_generator import build_plan
from core.ingredient_engine import scan_label
import app as appmod

def test_retinol_with_bp_avoid(): assert any(i["level"] == "avoid" for i in check(["retinol", "benzoyl_peroxide"]))
def test_retinol_vitc_caution(): assert check(["retinol", "vitamin_c"])[0]["level"] == "caution"
def test_no_silent_budget_fallback():
    r = find("treatment", ["salicylic_acid"], {"country": "US", "budget": "budget"}, "oily", "USD")
    assert r["chosen"] is None and "above your budget" in r["note"]
def test_user_type_wins(): assert build_profile({"skin_type": "dry"}, None)["type"] == "dry"
def test_pregnancy_excludes_retinol():
    p = build_plan({"country": "US", "concerns": ["fine_lines"], "pregnant": "yes"}, None)
    assert "Retinol" not in [i["name"] for i in p["ingredients"]]
def test_one_active_for_sensitive():
    p = build_plan({"country": "US", "concerns": ["acne", "pigmentation", "texture"], "sensitive": "yes"}, None)
    assert sum(i["active"] for i in p["ingredients"]) <= 1
def test_label_scan(): assert "niacinamide" in scan_label("Aqua, Glycerin, Niacinamide")["ids"]
@pytest.fixture
def client(): return appmod.app.test_client()
def _img(): return cv2.imencode(".jpg", np.full((400, 400, 3), 150, np.uint8))[1].tobytes()
def test_questionnaire_only(client): assert client.post("/api/analyze", data={"country": "IN", "budget": "budget"}).status_code == 200
def test_bad_extension(client):
    r = client.post("/api/analyze", data={"consent": "on", "photo": (io.BytesIO(b"x"), "a.exe")}, content_type="multipart/form-data"); assert r.status_code == 400
def test_consent_required(client):
    r = client.post("/api/analyze", data={"photo": (io.BytesIO(_img()), "a.jpg")}, content_type="multipart/form-data"); assert r.json["code"] == "consent_required"
def test_no_face(client):
    r = client.post("/api/analyze", data={"consent": "on", "photo": (io.BytesIO(_img()), "a.jpg")}, content_type="multipart/form-data"); assert r.status_code == 422
def test_plan_has_application_guidance():
    p = build_plan({"country": "US", "concerns": ["acne"]}, None)
    assert all("where" in s["apply"] and "how" in s["apply"] for s in p["routine"]["am"] + p["routine"]["pm"])
def test_acne_face_gets_barrier_support():
    p = build_plan({"country": "US", "concerns": ["acne"], "experience": "some"}, None)
    from core.knowledge import ING
    assert any(ING[i["id"]]["group"] in ("barrier", "humectant", "soothing") for i in p["ingredients"])
def test_index_renders(client): assert client.get("/").status_code == 200
