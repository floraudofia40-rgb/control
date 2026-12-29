import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import candles as c
t0 = 1_700_000_000 - 1_700_000_000 % 900
def run(rows, rule):
    cs = [[t0 - 300 * 240 + 300 * i, 100 + (i % 2) * .1, 100.3, 99.9, 100 + ((i + 1) % 2) * .1, 1] for i in range(240)]
    for n, (o, cl, h, l) in enumerate(rows):
        cs.append([t0 + 300 * n, o, h, l, cl, 1])
    return c.custom_match(cs, c.clean_rule(rule), False)
rule = {"steps": [{"color": "green", "mult": 3, "inner_2": {"color": "green"}, "inner_last": {"range_prev_x_max": 0.15, "compare": "all"}}]}
ok = [(100, 100.5, 100.6, 99.9), (100.5, 102.5, 102.6, 100.4), (102.5, 102.6, 102.6, 102.5)]
bad = [(100, 100.5, 100.6, 99.9), (100.5, 102.5, 102.6, 100.4), (102.5, 102.9, 103, 102.5)]
assert run(ok, rule), "should match"
assert not run(bad, rule), "too tall"
small_first = [(100, 100.02, 100.03, 100), (100.02, 102.5, 102.6, 100.0), (102.5, 102.6, 102.6, 102.5)]  # last is shorter than 2nd but not 15% of 1st? first is tiny
print("first tiny:", bool(run(small_first, rule)))
assert not run(small_first, rule)
print("ok", run(ok, rule))
# "any": last <= 0.85 of at least one earlier lower candle
anyr = {"steps": [{"mult": 3, "inner_last": {"range_prev_x_max": 0.85, "compare": "any"}}]}
allr = {"steps": [{"mult": 3, "inner_last": {"range_prev_x_max": 0.85, "compare": "all"}}]}
# heights: first 2.0, second 0.5, last 1.0 -> last <= .85*first only
a = [(100, 102, 102, 100), (102, 102.5, 102.5, 102), (102.5, 103.5, 103.5, 102.5)]
assert run(a, anyr) and not run(a, allr)
b = [(100, 100.5, 100.5, 100), (100.5, 102.5, 102.5, 100.5), (102.5, 103.5, 103.5, 102.5)]  # first .5, second 2, last 1
assert run(b, anyr) and not run(b, allr)
d = [(100, 101, 101, 100), (101, 102, 102, 101), (102, 103, 103, 102)]  # equal heights: not <=.85 of either
assert not run(d, anyr)
print("any ok")
