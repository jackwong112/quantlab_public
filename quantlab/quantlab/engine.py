from dataclasses import dataclass
import numpy as np
import pandas as pd
from .execution import apply_costs
from .risk import perf_summary
from .utils import ensure_datetime_index

@dataclass
class BacktestResult:
    equity: pd.Series
    trades: pd.DataFrame
    metrics: dict
    daily: pd.DataFrame

class BacktestEngine:
    """
    高速向量化回測引擎
    - 支援：多資產權重、做多/做空、交易成本/滑點、持倉上限、現金與複利
    - 策略輸出：每期權重 weights[asset] 或 訊號 signal ∈ {-1,0,1} + 目標槓桿
    - 非價格特徵：DataFrame 中可包含任意 feature_* 欄位，策略自行使用。
    """
    def __init__(self, initial_capital: float = 1_000_000, fee_bps: float = 1.0, slippage_bps: float = 0.0):
        self.initial_capital = float(initial_capital)
        self.fee_bps = float(fee_bps)
        self.slippage_bps = float(slippage_bps)

    def run(self, prices: pd.DataFrame, weights: pd.DataFrame) -> BacktestResult:
        """
        prices: 僅收盤價（或可交易價格），多資產寬表，DatetimeIndex。
        weights: 與 prices 同索引，欄位為資產，取值為目標權重（可 ±，總和不限）。
        """
        prices = ensure_datetime_index(prices).astype(float)
        weights = ensure_datetime_index(weights).reindex(prices.index).fillna(0.0)

        # 以報酬向量化計算
        rets = prices.pct_change().fillna(0.0)
        target_w = weights.clip(-1.0, 1.0)  # 範例：限制單資產槓桿 ±1（可自行放寬）

        # 交易成本：根據權重變動量近似成交量
        dw = (target_w - target_w.shift(1).fillna(0.0)).abs()
        turn_over = dw.sum(axis=1)
        cost = turn_over * (self.fee_bps + self.slippage_bps) / 1e4

        port_ret_gross = (target_w.shift(1).fillna(0.0) * rets).sum(axis=1)
        port_ret_net = port_ret_gross - cost

        equity = (1.0 + port_ret_net).cumprod() * self.initial_capital

        trades = pd.DataFrame({
            "turnover": turn_over,
            "cost": cost,
            "gross": port_ret_gross,
            "net": port_ret_net,
            "equity": equity / self.initial_capital
        }, index=prices.index)

        daily = trades.copy()
        metrics = perf_summary(port_ret_net)

        return BacktestResult(equity=equity, trades=trades, metrics=metrics, daily=daily)

    def run_signals(self, prices: pd.DataFrame, signal: pd.Series, leverage: float = 1.0) -> BacktestResult:
        """
        單資產訊號回測：signal ∈ {-1, 0, 1}
        """
        w = signal.reindex(prices.index).fillna(0.0) * float(leverage)
        weights = pd.DataFrame({prices.columns[0]: w}, index=prices.index)
        return self.run(prices[[prices.columns[0]]], weights)
