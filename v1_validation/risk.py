from math import isfinite
from statistics import stdev

def summarize(values):
    if len(values)<2 or any(not isfinite(v) or v<=0 for v in values):
        raise ValueError('Need at least two finite positive observations')
    returns=[b/a-1 for a,b in zip(values,values[1:])]
    peak=values[0]; drawdown=0
    for v in values:
        peak=max(peak,v); drawdown=max(drawdown,1-v/peak)
    return {'total_return':values[-1]/values[0]-1,'max_drawdown':drawdown,'period_volatility':stdev(returns) if len(returns)>1 else None}

def recovery(loss):
    if not 0<=loss<1: raise ValueError('Loss must be in [0,1)')
    return loss/(1-loss)
