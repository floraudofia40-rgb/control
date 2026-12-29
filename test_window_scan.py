import json, os, sys, tempfile, time, base64, random
os.environ.setdefault("DATA_DIR", tempfile.mkdtemp()); os.environ.setdefault("OLYMP_ACCESS_TOKEN", "t"); os.environ.setdefault("OLYMP_PAIRS", "AAA_OTC,BBB_OTC")
sys.path.insert(0, '.')
import app, candles as cdl
SENT=[]; IMG=[]
app.notify = lambda title, body, tags="", loud=True, image=None: (SENT.append((title, body)), IMG.append(image), True)[1]
o={'symbol':'ALLOLYMP','timeframe':'5m'}
rule=cdl.clean_rule({'window_min':30,'steps':[{'color':'green','mult':3,'wopen_max':0.5,'wclose_max':0.5,'inner_2':{'color':'green'},'inner_last':{'range_prev_x_max':0.85,'compare':'any'}}]})
def add(last):
    with app.db() as c:
        c.execute("DELETE FROM alerts")
        c.execute("INSERT INTO alerts(symbol,kind,target,window_min,repeat,note,created,pattern,timeframe,last_candle,rule,split) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                  (o['symbol'],"candle",0,60,1,"",0,"custom",o['timeframe'],last,json.dumps(rule),0))
def feed(t, three):
    random.seed(1); cs=[]; p=100
    for i in range(300,0,-1):
        op=p; cl=p+random.gauss(0,.05); cs.append((t-300*i,op,max(op,cl)+.02,min(op,cl)-.02,cl,5)); p=cl
    for k,(o_,c_,h,l) in enumerate(three): cs.append((t+300*k,o_,h,l,c_,5))
    return cs
def run(three, hourshift):
    SENT.clear(); IMG.clear()
    t=int((time.time()-2000)//1800*1800)+hourshift
    exp=t+600
    add(exp-300)
    cs=feed(t,three)
    app.scan_candles=lambda sym,tf,need=0: cs
    app.scan_all(exp+305)
    return len(SENT)
p=100.0
good=[(p,p+.5,p+.6,p-.1),(p+.5,p+2.5,p+2.6,p+.4),(p+2.5,p+2.6,p+2.6,p+2.5)]
p=100.0
good=[(p,p+.5,p+.6,p-.1),(p+.5,p+2.5,p+2.6,p+.4),(p+2.5,p+2.6,p+2.6,p+2.5)]
bad2red=[(p,p+3,p+3.1,p-.1),(p+3,p+2,p+3.0,p+1.9),(p+2,p+2.3,p+2.35,p+2.0)]
assert run(good,0)==2, "first 15m of the 30m must alert (ALLOLYMP, window + 15m candle)"
assert run(good,900)==0, "second half must not"
assert run(bad2red,0)==0
print("PASS window scan")
