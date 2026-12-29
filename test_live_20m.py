"""The live chart has 20m (with 10m as its half), and 20m is a size in the form."""
import os, sys, tempfile
os.environ["DATA_DIR"] = tempfile.mkdtemp(); os.environ["OLYMP_ACCESS_TOKEN"] = "t"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fastapi.testclient import TestClient
import app as A, olymp
olymp.enabled = lambda: True
seen = []
olymp.live = lambda asset, size, n=40: seen.append(size) or {"candles": [[0, 1, 1, 1, 1, 1]], "forming": None}
c = TestClient(A.app)
r = c.get("/api/chart", params={"symbol": "OLYMP:EURUSD_OTC", "big": "20m"})
assert r.status_code == 200 and r.json()["big"]["sec"] == 1200 and r.json()["half"]["sec"] == 600, r.text
assert seen[:2] == [1200, 600]
page = c.get("/").text
assert '<option value="20m">20 minutes</option>' in page and '<option value="20m">20m and 10m</option>' in page
# a 20-minute candle alert with 10m and 5m inside can be saved on every Olymp pair
assert "20m" in A.ALL_OLYMP_TFS and A.TIMEFRAMES["20m"] == 1200
print("ok")
