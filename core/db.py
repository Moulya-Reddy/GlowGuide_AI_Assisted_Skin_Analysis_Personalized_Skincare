import sqlite3, json, time
from . import BASE
DB = BASE / "glowguide.db"
def _c():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    c.execute("CREATE TABLE IF NOT EXISTS progress(id INTEGER PRIMARY KEY, device TEXT, ts REAL, overall TEXT, brightness INTEGER, quality TEXT, routine TEXT)")
    return c
def save(device, overall, brightness, quality, routine):
    with _c() as c: c.execute("INSERT INTO progress(device,ts,overall,brightness,quality,routine) VALUES(?,?,?,?,?,?)", (device, time.time(), json.dumps(overall), brightness, json.dumps(quality), json.dumps(routine)))
def history(device):
    with _c() as c: rows = c.execute("SELECT * FROM progress WHERE device=? ORDER BY ts", (device,)).fetchall()
    out = [{"id": r["id"], "date": time.strftime("%Y-%m-%d", time.localtime(r["ts"])), "overall": json.loads(r["overall"]), "brightness": r["brightness"], "quality": json.loads(r["quality"])} for r in rows]
    for prev, cur in zip(out, out[1:]):
        cur["delta"] = {k: cur["overall"][k] - prev["overall"].get(k, 0) for k in cur["overall"]}
        cur["comparable"] = abs((cur["brightness"] or 0) - (prev["brightness"] or 0)) < 25 and not cur["quality"] and not prev["quality"]
    return out
def delete_all(device):
    with _c() as c: c.execute("DELETE FROM progress WHERE device=?", (device,))
