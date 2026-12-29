"""Any lower candle inside a candle can be described: first, 2nd, 3rd, 4th, 5th, last."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import candles as cdl, candle_preview as cp
BASE = 300
T0 = 1_700_000_000 - (1_700_000_000 % 1200) - 1200 * 30
def series(last4):
    cs = [(T0 + BASE * i, 100.0, 100.4, 99.6, 100.0 + (0.1 if i % 2 else -0.1), 5.0) for i in range(116)]
    return cs + [(T0 + BASE * (116 + i),) + x + (5.0,) for i, x in enumerate(last4)]
# four lower candles: red, green, red (taller), green
L4 = [(100.0, 100.2, 98.8, 99.0), (99.0, 99.9, 98.9, 99.7), (99.7, 99.8, 97.9, 98.0), (98.0, 100.4, 97.9, 100.3)]
def hit(cs, **rule):
    return cdl.custom_match(cs, cdl.clean_rule({"steps": [dict(mult=4, **rule)]}), False)
cs = series(L4)
assert hit(cs, inner_2={"color": "green"}), "2nd is green"
assert not hit(cs, inner_2={"color": "red"}), "2nd is not red"
assert hit(cs, inner_3={"color": "red"}) and not hit(cs, inner_3={"color": "green"})
assert hit(cs, inner_first={"color": "red"}, inner_2={"color": "green"}, inner_3={"color": "red", "range_prev_x_min": 1.5}, inner_last={"color": "green"})
assert not hit(cs, inner_2={"color": "green"}, inner_3={"color": "red", "range_prev_x_min": 3})
# the 3rd is 1.9 high, the 2nd 1.0: ratio 1.9 passes 1.5 above; the first wick limits work in the middle too
assert hit(cs, inner_3={"wopen_max": 0.2}) and not hit(cs, inner_3={"wopen_min": 1})
# a candle that holds 4 lower candles has no 5th
try:
    cdl.clean_rule({"steps": [{"mult": 4, "inner_5": {"color": "red"}}]}); raise SystemExit("no error")
except ValueError as e:
    assert "5th" in str(e), e
# invert flips the middle ones too
inv = cdl.invert_rule(cdl.clean_rule({"steps": [{"mult": 4, "inner_2": {"color": "green", "wlo_max": 0.3}}]}))
assert inv["inner_2"] == {"color": "red", "wup_max": 0.3}, inv
# the description in words names them
d = cdl.custom_match(cs, cdl.clean_rule({"steps": [{"mult": 4, "inner_3": {"color": "red"}, "inner_last": {"color": "green"}}]}), False)
assert "3rd 5m candle inside: red" in d and "last 5m candle inside: green" in d, d
# the drawing puts a candle where you described it
r = cp.preview({"steps": [{"mult": 4, "color": "red", "inner_2": {"mult": 1, "color": "green", "wlo_max": 0.3}, "inner_3": {"mult": 1, "color": "red", "range_prev_x_min": 1.5}}]})
assert r["ok"] and not r["skipped"]
ins = r["candles"][0]["inner"]
assert [x["n"] for x in ins] == [1, 2, 3, 4]
assert ins[1]["pins"] and ins[2]["pins"] and not ins[0]["pins"] and not ins[3]["pins"]
assert ins[1]["c"] > ins[1]["o"] and ins[2]["c"] < ins[2]["o"]
print("ok")
# the alarm picture is made for a middle candle too
import alert_image
cs = series(L4)
png = alert_image.render(cs, cdl.clean_rule({"steps": [{"mult": 4, "inner_2": {"color": "green"}, "inner_3": {"color": "red", "range_prev_x_min": 1.5}}]}), "EURUSD 5m")
assert png[:4] == b"\x89PNG"
print("ok picture")
