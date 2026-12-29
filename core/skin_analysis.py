"""Classical computer-vision skin observations. CPU only. Cosmetic observations, NOT diagnosis."""
import base64, io, logging, math
from . import BASE
log = logging.getLogger("glowguide")
import cv2, numpy as np
from PIL import Image, ImageOps
try:
    import mediapipe as mp
    _mesh = mp.solutions.face_mesh.FaceMesh(static_image_mode=True, max_num_faces=1, refine_landmarks=False)
except Exception:
    mp = None; _mesh = None

ZONES = {  # MediaPipe FaceMesh indices; convex hull is taken of each set
 "Forehead":[54,103,67,109,10,338,297,332,284,300,293,334,296,336,9,107,66,105,63,70],
 "Nose":[6,197,195,5,4,98,327,129,358,48,278],
 "Left cheek":[234,116,117,118,129,61,58,132],
 "Right cheek":[454,345,346,347,358,291,288,361],
 "Chin":[18,200,199,175,152,148,176,377,400,149,378]}
OVAL=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
LIPS=[61,185,40,39,37,0,267,269,270,409,291,375,321,405,314,17,84,181,91,146]
EYES=[[33,246,161,160,159,158,157,173,133,155,154,153,145,144,163,7],[362,398,384,385,386,387,388,466,263,249,390,373,374,380,381,382]]
LID_L=[33,7,163,144,145,153,154,155,133]; LID_R=[362,382,381,380,374,373,390,249,263]

def load(file_bytes, max_side=900):
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(file_bytes))).convert("RGB")
    im.thumbnail((max_side, max_side))
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)

def _poly(mask, pts): cv2.fillConvexPoly(mask, cv2.convexHull(pts.astype(np.int32)), 255)

def zones_from_mesh(img):
    h, w = img.shape[:2]
    res = _mesh.process(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    if not res.multi_face_landmarks: return None
    P = np.array([(l.x*w, l.y*h) for l in res.multi_face_landmarks[0].landmark])
    zones = {}
    for n, idx in ZONES.items():
        m = np.zeros((h, w), np.uint8); _poly(m, P[idx]); zones[n] = m
    for name, lid in (("Under-eye (left)", LID_L), ("Under-eye (right)", LID_R)):
        m = np.zeros((h, w), np.uint8)
        pts = P[lid]; ew = np.ptp(pts[:, 0])
        _poly(m, np.vstack([pts + [0, 0.12*ew], pts + [0, 0.40*ew]])); zones[name] = m
    skin = np.zeros((h, w), np.uint8); _poly(skin, P[OVAL])
    for idx in [LIPS]+EYES:
        hole = np.zeros((h, w), np.uint8); _poly(hole, P[idx]); skin[hole > 0] = 0
    return zones, skin, P

def zones_fallback(img):
    """No mediapipe: Haar face box + proportional ellipses (rougher)."""
    h, w = img.shape[:2]
    try:
        cas = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        f = cas.detectMultiScale(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), 1.1, 5, minSize=(w//5, h//5))
    except Exception:
        return None
    if len(f) == 0: return None
    x, y, fw, fh = max(f, key=lambda r: r[2]*r[3])
    def el(cx, cy, rx, ry):
        m = np.zeros((h, w), np.uint8)
        cv2.ellipse(m, (int(x+cx*fw), int(y+cy*fh)), (int(rx*fw), int(ry*fh)), 0, 0, 360, 255, -1); return m
    zones = {"Forehead": el(.5,.15,.30,.10), "Nose": el(.5,.55,.10,.16), "Left cheek": el(.22,.62,.14,.14),
             "Right cheek": el(.78,.62,.14,.14), "Chin": el(.5,.90,.18,.08), "Under-eye": el(.5,.40,.34,.04)}
    return zones, el(.5,.5,.45,.5), None

def quality(img, skin):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY); notes = []
    if cv2.Laplacian(g, cv2.CV_64F).var() < 60: notes.append("Photo looks blurry. Hold the camera steady.")
    b = g[skin > 0].mean()
    if b < 70: notes.append("Photo is dark. Face a window or soft light.")
    if b > 200: notes.append("Photo is overexposed. Avoid direct flash or strong sun.")
    if skin.sum()/255 < 0.08*img.shape[0]*img.shape[1]: notes.append("Face is small in the frame. Move closer.")
    return notes

def _clip(v): return float(np.clip(v, 0, 100))

def measure(img, zones, skin):
    """Scores are relative to the person's own face (skin-tone normalised) and capped at 100."""
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    L, A = lab[..., 0], lab[..., 1]
    spot_red = A - cv2.GaussianBlur(A, (0, 0), 10); spot_dark = cv2.GaussianBlur(L, (0, 0), 10) - L
    hp = gray.astype(np.float32) - cv2.GaussianBlur(gray.astype(np.float32), (0, 0), 2)
    edges = cv2.Canny(cv2.GaussianBlur(gray, (3, 3), 0), 40, 110)
    sk = skin > 0; face_a = np.median(A[sk]); face_v = np.median(hsv[..., 2][sk]); face_s = np.median(hsv[..., 1][sk])
    cheek = (zones["Left cheek"] > 0) | (zones["Right cheek"] > 0)
    out, marks = {}, []
    for n, zm in zones.items():
        ue = n.startswith("Under-eye"); m = (zm > 0) if ue else ((zm > 0) & sk)
        if m.sum() < 200: continue
        r = {}
        red_frac = ((spot_red > 4) & m).sum() / m.sum()
        r["redness"] = _clip((A[m].mean() - face_a) * 6 + red_frac * 250)
        blob = (((spot_red > 3.5) | (spot_dark > 6)) & m).astype(np.uint8)
        blob = cv2.morphologyEx(blob, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        cnts, _ = cv2.findContours(blob, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cnts = [c for c in cnts if 5 < cv2.contourArea(c) < 600]
        marks += [("blemish", c) for c in cnts]
        r["blemishes"] = _clip(len(cnts) * 5)
        r["pigmentation"] = _clip(((spot_dark > 9) & m).sum() / m.sum() * 250)
        r["texture"] = _clip((hp[m].std() - 1.5) * 12)
        r["shine"] = _clip(((hsv[..., 2] > face_v + 50) & (hsv[..., 1] < face_s * .6) & m).sum() / m.sum() * 300)
        if ue or n == "Forehead": r["fine_lines"] = _clip(edges[m].mean() / 255 * 250)
        if ue: r["dark_circles"] = _clip((L[cheek & sk].mean() - L[m].mean() - 6) * 3.5)
        out[n] = {k: round(v) for k, v in r.items()}
    return out, marks

def overlay(img, zones, marks):
    vis = img.copy(); colors = [(60,120,60),(120,170,200),(90,140,90),(90,140,90),(150,120,70),(160,90,140)]*2
    for (n, zm), col in zip(zones.items(), colors):
        cs, _ = cv2.findContours((zm > 0).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(vis, cs, -1, col, 2)
        x, y, w, h = cv2.boundingRect(max(cs, key=cv2.contourArea)) if cs else (0, 0, 0, 0)
        cv2.putText(vis, n, (x, max(14, y-4)), cv2.FONT_HERSHEY_SIMPLEX, .45, (255, 255, 255), 2); cv2.putText(vis, n, (x, max(14, y-4)), cv2.FONT_HERSHEY_SIMPLEX, .45, col, 1)
    for _, c in marks:
        (cx, cy), r = cv2.minEnclosingCircle(c); cv2.circle(vis, (int(cx), int(cy)), int(r)+4, (40, 40, 220), 1)
    ok, buf = cv2.imencode(".jpg", vis, [cv2.IMWRITE_JPEG_QUALITY, 85])
    return "data:image/jpeg;base64," + base64.b64encode(buf).decode()

def summarize(zone_scores):
    keys = ["redness", "blemishes", "pigmentation", "texture", "shine", "fine_lines", "dark_circles"]
    agg = {}
    for k in keys:
        v = sorted([z[k] for z in zone_scores.values() if k in z], reverse=True)
        if k == "blemishes": v = v[:3]            # acne is localised: average the worst zones
        if k == "dark_circles": v = v[-1:]        # both eyes must agree (take the lower)
        agg[k] = round(float(np.mean(v))) if v else 0
    return agg

def acne_severity(img):
    """Optional: your trained MobileNetV3-Small checkpoint (research baseline, not clinical)."""
    cdir = BASE / "models" / "acne_classifier"
    if not (list(cdir.glob("*.pt")) + list(cdir.glob("*.pth"))): return None
    try:
        import torch, torchvision
        from pathlib import Path
        p = sorted(list(cdir.glob("*.pt")) + list(cdir.glob("*.pth")))[0]
        m = torchvision.models.mobilenet_v3_small(); m.classifier[3] = torch.nn.Linear(m.classifier[3].in_features, 4)
        sd = torch.load(p, map_location="cpu"); sd = sd.get("model_state_dict", sd.get("state_dict", sd))
        m.load_state_dict(sd); m.eval()
        x = cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), (224, 224)).astype(np.float32) / 255
        x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
        with torch.no_grad(): pr = torch.softmax(m(torch.tensor(x.transpose(2, 0, 1), dtype=torch.float32)[None]), 1)[0]
        i = int(pr.argmax()); return {"level": ["Mild", "Moderate", "Severe", "Very severe"][i], "confidence": round(float(pr[i]), 2)}
    except ImportError:
        return None
    except Exception as e:
        log.warning("Acne model not used: %s", e)
        return {"error": "Acne model could not be loaded (see server log). Check the checkpoint format."}

def validate_face(P, w, h):
    xs, ys = P[:, 0], P[:, 1]
    if xs.min() < -.02*w or xs.max() > 1.02*w or ys.min() < -.02*h or ys.max() > 1.02*h: return "Your face is cut off by the edge of the photo. Step back a little."
    if np.ptp(xs)*np.ptp(ys) < .06*w*h: return "Your face is too small in the frame. Move closer."
    if abs(math.degrees(math.atan2(P[263][1]-P[33][1], P[263][0]-P[33][0]))) > 20: return "Your head is tilted. Keep your eyes level."
    d1, d2 = abs(P[1][0]-P[234][0]), abs(P[454][0]-P[1][0])
    if min(d1, d2)/max(d1, d2, 1e-6) < .6: return "Your face is turned to the side. Look straight at the camera."
    return None

def heatmap(img, skin):
    A = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)[..., 1]
    d = np.clip((A - cv2.GaussianBlur(A, (0, 0), 12)) / 12, 0, 1) * (skin > 0)
    d = np.clip(cv2.GaussianBlur(d, (0, 0), 6) * 2, 0, 1)
    col = cv2.applyColorMap((d*255).astype(np.uint8), cv2.COLORMAP_INFERNO)
    a = (d*.6)[..., None]; out = (img*(1-a) + col*a).astype(np.uint8)
    return "data:image/jpeg;base64," + base64.b64encode(cv2.imencode(".jpg", out)[1]).decode()

def analyze(file_bytes):
    img = load(file_bytes); h, w = img.shape[:2]
    z = zones_from_mesh(img) if _mesh else None
    method, conf = "MediaPipe FaceMesh", 1.0
    if z is None:
        z = zones_fallback(img); method, conf = "OpenCV face box (approximate zones)", .6
    if z is None: return {"error": "No face found. Use a clear, front-facing photo in even light.", "code": "no_face"}
    zones, skin, P = z
    if P is not None:
        msg = validate_face(P, w, h)
        if msg: return {"error": msg, "code": "bad_face"}
    if not (skin > 0).any(): return {"error": "Could not find skin in the photo.", "code": "no_skin"}
    notes = quality(img, skin); conf = max(.2, conf - .2*len(notes))
    scores, marks = measure(img, zones, skin)
    limits = ["Scores come from simple image measurements, not validated medical models.",
              "Photos cannot reliably show hydration, skin type, or the cause of redness."]
    if method != "MediaPipe FaceMesh": limits.append("Face landmarks were unavailable, so zones are approximate.")
    return {"method": method, "quality_notes": notes, "zones": scores, "overall": summarize(scores), "confidence": round(conf, 2),
            "brightness": round(float(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)[skin > 0].mean())), "limitations": limits,
            "overlay": overlay(img, zones, marks), "heatmap": heatmap(img, skin), "acne_model": acne_severity(img)}
