"""The same alert can not be saved twice (so a notification is never doubled)."""
import os, sys, tempfile
os.environ["DATA_DIR"] = tempfile.mkdtemp(); os.environ["OLYMP_ACCESS_TOKEN"] = "t"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fastapi.testclient import TestClient
import app as A
c = TestClient(A.app)
RULE = {"steps": [{"color": "red", "wopen_max": 0.5, "mult": 1}]}
def body(**kw):
    d = {"symbol": "BTCUSDT", "kind": "candle", "target": 0, "pattern": "custom", "timeframe": "5m", "window_min": 60, "note": "", "name": "", "repeat": True, "rule": RULE}
    d.update(kw); return d
r = c.post("/api/alerts", json=body()); assert r.status_code == 200, r.text
r = c.post("/api/alerts", json=body(name="other name", note="x", repeat=False)); assert r.status_code == 409 and "already have" in r.json()["detail"], r.text   # label / repeat do not make it different
assert c.post("/api/alerts", json=body(rule={"steps": [{"color": "red", "wopen_max": 0.6, "mult": 1}]})).status_code == 200   # one number differs
assert c.post("/api/alerts", json=body(timeframe="15m")).status_code == 200
assert c.post("/api/alerts", json=body(symbol="ETHUSDT")).status_code == 200
rows = c.get("/api/alerts").json(); ids = [x["id"] for x in rows]
first = min(ids)
# editing an alert and saving it unchanged is fine; changing it into a copy of another is refused
assert c.put(f"/api/alerts/{first}", json=body(name="renamed")).status_code == 200
other = [x for x in rows if x["id"] != first and x["symbol"] == "BTCUSDT" and x["timeframe"] == "5m"][0]["id"]
assert c.put(f"/api/alerts/{other}", json=body()).status_code == 409
# price alerts
p = {"symbol": "BTCUSDT", "kind": "above", "target": 70000, "pattern": "", "timeframe": "", "window_min": 60, "note": "", "name": "", "repeat": False}
print(c.post("/api/alerts", json=p).status_code, c.post("/api/alerts", json=p).status_code)
print("ok")
