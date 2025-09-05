"""
一鍵執行示例：
- 生成兩檔資產的合成價格
- 構造 VIX 與季節性因子
- 跑 Pair Trading 與季節性策略
- 輸出績效與簡易 HTML 報表
"""
import os, numpy as np, pandas as pd
from pathlib import Path
from quantlab import BacktestEngine, SeasonalityStrategy, PairTradingStrategy, VIXFilterOverlay
from quantlab import perf_summary

np.random.seed(42)
n = 600
idx = pd.bdate_range("2018-01-01", periods=n)
# 產生兩檔資產價格（隨機漫步）
a = 100*np.exp(np.cumsum(np.random.normal(0, 0.01, n)))
b = 98*np.exp(np.cumsum(np.random.normal(0, 0.01, n)) * 0.9)
prices = pd.DataFrame({"A": a, "B": b}, index=idx)

# 合成 VIX 與季節性
vix = pd.Series(20 + 10*np.sin(np.linspace(0, 20, n)) + np.random.normal(0,2,n), index=idx, name="VIX")

# 策略：Pair Trading
pair = PairTradingStrategy("A", "B", win=60, entry=1.5, exit=0.3)
pair_out = pair.generate(prices.assign(VIX=vix))
engine = BacktestEngine(initial_capital=1_000_000, fee_bps=1.0, slippage_bps=0.5)
res_pair = engine.run(prices[["A","B"]], pair_out["weights"])

# 策略：季節性（單資產A）
season = SeasonalityStrategy(long_months=(11,12,1), short_months=())
season_out = season.generate(prices.assign(VIX=vix))
sig = season_out["signal"]
res_season = engine.run_signals(prices[["A"]], sig, leverage=1.0)

# 輸出
outdir = Path("outputs"); outdir.mkdir(exist_ok=True, parents=True)
res_pair.trades.to_csv(outdir/"pair_trades.csv")
res_season.trades.to_csv(outdir/"season_trades.csv")

# 生成簡易 HTML 報告
html = f"""
<html><head><meta charset='utf-8'><title>回測報告</title></head>
<body>
<h2>Pair Trading 績效</h2>
<pre>{res_pair.metrics}</pre>
<h2>Seasonality 績效</h2>
<pre>{res_season.metrics}</pre>
</body></html>
"""
(open(outdir/"report.html","w",encoding="utf-8")).write(html)
print("回測完成，輸出於 outputs/")
