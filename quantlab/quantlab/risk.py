import numpy as np
import pandas as pd

def drawdown_curve(r: pd.Series):
    equity = (1 + r.fillna(0)).cumprod()
    peak = equity.cummax()
    dd = equity / peak - 1.0
    return dd

def sharpe(r: pd.Series, ann=252):
    mu = r.mean() * ann
    sd = r.std(ddof=0) * np.sqrt(ann)
    return mu / (sd + 1e-12)

def cagr(r: pd.Series, ann=252):
    equity = (1 + r.fillna(0)).cumprod()
    n = len(r)
    if n == 0: return 0.0
    return float(equity.iloc[-1]**(ann/max(n,1)) - 1.0)

def maxdd(r: pd.Series):
    dd = drawdown_curve(r)
    return float(dd.min())

def perf_summary(r: pd.Series, ann=252) -> dict:
    r = r.dropna()
    return {
        "CAGR": cagr(r, ann),
        "Sharpe": sharpe(r, ann),
        "MaxDD": maxdd(r),
        "WinRate": float((r > 0).mean()),
        "AvgDaily": float(r.mean()),
        "StdDaily": float(r.std(ddof=0)),
        "Trades": int((r != 0).sum())
    }
