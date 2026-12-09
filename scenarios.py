"""Illustrative equity cash-flow scenarios, not forecasts."""
import numpy as np

def equity_value(fcf,growth,discount,terminal,years=5):
    if not all(np.isfinite([fcf,growth,discount,terminal])) or fcf<=0 or discount<=terminal or growth<=-1 or discount<=0 or terminal<=-1 or years<1:
        return np.nan
    flows=fcf*(1+growth)**np.arange(1,years+1)
    return float(sum(flows/(1+discount)**np.arange(1,years+1))+flows[-1]*(1+terminal)/(discount-terminal)/(1+discount)**years)

def implied_growth(fcf,target,discount,terminal,years=5):
    lo,hi=-.95,2.
    a,b=equity_value(fcf,lo,discount,terminal,years),equity_value(fcf,hi,discount,terminal,years)
    if not np.isfinite([a,b,target]).all() or not a<=target<=b: return np.nan
    for _ in range(80):
        mid=(lo+hi)/2
        if equity_value(fcf,mid,discount,terminal,years)<target: lo=mid
        else: hi=mid
    return (lo+hi)/2
