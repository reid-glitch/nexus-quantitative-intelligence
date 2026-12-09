"""One-component sensitivity for the fixed live model, with independent gates."""
import math

WEIGHTS={'Economic Value':.45,'Business Quality':.35,'Fundamental Improvement':.2,'Earnings Illusion':.45,'Financial Pressure':.35,'Cash Disconnection':.2}
BUY_NAMES=tuple(WEIGHTS)[:3]
SELL_NAMES=tuple(WEIGHTS)[3:]


def scenario(r,name,new,b,s,q):
    if name not in WEIGHTS or not math.isfinite(new) or not 0<=new<=100:
        raise ValueError('Component score must be between 0 and 100.')
    original=float(r[name]); w=WEIGHTS[name]
    buy=float(r['BUY score'])+(new-original)*w if name in BUY_NAMES else float(r['BUY score'])
    sell=float(r['SELL score'])+(new-original)*w if name in SELL_NAMES else float(r['SELL score'])
    quality=new if name=='Business Quality' else float(r['Business Quality'])
    passes=buy>=b and quality>=q; risk=sell>=s
    return dict(buy=buy,sell=sell,quality=quality,buy_pass=passes,sell_pass=risk,
                verdict='Value trap warning' if passes and risk else 'BUY candidate' if passes else 'SELL warning' if risk else 'Neutral')


def boundaries(r,b,s,q):
    out=[]
    for name,w in WEIGHTS.items():
        current=float(r[name]); is_buy=name in BUY_NAMES
        score=float(r['BUY score' if is_buy else 'SELL score'])
        cutoff=b if is_buy else s
        boundary=current+(cutoff-score)/w
        if name=='Business Quality': boundary=max(boundary,q)
        blocked=is_buy and name!='Business Quality' and r['Business Quality']<q
        reachable=not blocked and 0<boundary<=100
        out.append(dict(component=name,current=current,boundary=boundary,reachable=reachable,blocked=blocked,
                        state='blocked' if blocked else 'reachable' if reachable else 'always_pass' if boundary<=0 else 'always_fail'))
    return out
