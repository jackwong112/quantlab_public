"""Example: run CCASS strategy using synthetic or real CCASS series.
Produces outputs/ccass_example.csv and report.html under current directory."""
import numpy as np, pandas as pd
from pathlib import Path
from quantlab import BacktestEngine, CCASSStrategy, align_features

np.random.seed(123)
n = 252
idx = pd.bdate_range('2023-01-01', periods=n)
price = 50 * np.exp(np.cumsum(np.random.normal(0.0002, 0.02, size=n)))
prices = pd.DataFrame({'0001.HK': price}, index=idx)

# synthetic CCASS (fraction)
base = 0.30 + 0.001 * np.cumsum(np.random.normal(0, 0.02, size=n))
for t in range(30, n, 40):
    base[t:t+3] += 0.01 * (np.random.choice([1,-1]))
ccass = pd.Series(base, index=idx, name='ccass_pct')

# align features
df = align_features(prices.copy(), {'ccass_pct': ccass})

strat = CCASSStrategy(ccass_col='ccass_pct', thresh=0.0025, ma_win=20)
out = strat.generate(df)
signal = out['signal']

engine = BacktestEngine(initial_capital=1_000_000, fee_bps=1.0, slippage_bps=0.5)
res = engine.run_signals(prices[['0001.HK']], signal, leverage=1.0)

out_df = res.trades.join(df, how='left')
outdir = Path('outputs'); outdir.mkdir(exist_ok=True)
out_df.to_csv(outdir/'ccass_example.csv')
html = f"""<html><body><h2>CCASS Example</h2><pre>{res.metrics}</pre>{out_df.tail(10).to_html()}</body></html>"""
(open(outdir/'report_ccass.html','w',encoding='utf-8')).write(html)
print('CCASS example finished. Outputs in outputs/ folder.')