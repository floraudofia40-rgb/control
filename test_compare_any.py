import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import candles as c
def mk(rows):
    out=[];t=1_700_000_100-1_700_000_100%60
    for i,(o,cl,h,l) in enumerate(rows): out.append([t+60*i,o,h,l,cl,1])
    return out
base=[(100+(i%2)*0.1,100+((i+1)%2)*0.1,100.3,99.9) for i in range(40)]
# candle1 height 4 (body 3), candle2 height 1, candle3 height 1.2
cs=mk(base+[(100,103,104,100),(103,103.5,104,103),(103.5,104,104.2,103.5)])
def rule(cmp,mx):
    st3={"range_prev_x_max":mx}
    if cmp: st3["compare"]=cmp
    return c.clean_rule({"steps":[{},{},st3]})
print(c.custom_match(cs,rule(None,0.5),False))   # vs candle2 (height .. ) 
print(c.custom_match(cs,rule(1,0.5),False))
print(c.custom_match(cs,rule("all",0.5),False))
print(c.custom_match(cs,rule("all",2),False))
try: c.clean_rule({"steps":[{},{"compare":2}]})
except ValueError as e: print("ERR",e)
