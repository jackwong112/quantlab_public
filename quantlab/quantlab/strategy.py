from abc import ABC, abstractmethod
import numpy as np
import pandas as pd
from typing import Dict, Any, List
from .utils import zscore

class BaseStrategy(ABC):
    """
    所有策略需實作 generate_weights() 或 generate_signals()
    - 回傳權重矩陣（多資產）或訊號序列（單資產）。
    """
    @abstractmethod
    def generate(self, df: pd.DataFrame) -> Dict[str, Any]:
        ...

class SeasonalityStrategy(BaseStrategy):
    """簡易季節性：例如每年特定月份做多/做空"""
    def __init__(self, long_months=(11,12,1), short_months=()):
        self.long_months = set(long_months)
        self.short_months = set(short_months)
    def generate(self, df: pd.DataFrame) -> Dict[str, Any]:
        idx = df.index
        months = pd.Series(idx.month, index=idx)
        sig = months.isin(self.long_months).astype(int) - months.isin(self.short_months).astype(int)
        return {"signal": sig}

class VIXFilterOverlay(BaseStrategy):
    """VIX 濾網：當 VIX 高於門檻時降低風險部位"""
    def __init__(self, vix_col="VIX", threshold=25.0, base_leverage=1.0):
        self.vix_col = vix_col
        self.threshold = threshold
        self.base_leverage = base_leverage
    def generate(self, df: pd.DataFrame) -> Dict[str, Any]:
        lev = pd.Series(self.base_leverage, index=df.index)
        if self.vix_col in df.columns:
            lev[df[self.vix_col] > self.threshold] = 0.2 * self.base_leverage
        return {"leverage": lev}

class PairTradingStrategy(BaseStrategy):
    """Pair Trading：使用價差 z-score 做多/做空"""
    def __init__(self, col_a: str, col_b: str, win=60, entry=1.5, exit=0.3):
        self.col_a, self.col_b = col_a, col_b
        self.win, self.entry, self.exit = win, entry, exit
    def generate(self, df: pd.DataFrame) -> Dict[str, Any]:
        spread = np.log(df[self.col_a]) - np.log(df[self.col_b])
        z = (spread - spread.rolling(self.win).mean()) / (spread.rolling(self.win).std(ddof=0)+1e-12)
        pos = pd.Series(0.0, index=df.index)
        long = z < -self.entry
        short = z > self.entry
        flat = z.abs() < self.exit
        state = 0
        for i, t in enumerate(df.index):
            if long.iloc[i]: state = 1
            elif short.iloc[i]: state = -1
            elif flat.iloc[i]: state = 0
            pos.iloc[i] = state
        weights = pd.DataFrame(0.0, index=df.index, columns=[self.col_a, self.col_b])
        weights[self.col_a] = pos
        weights[self.col_b] = -pos
        return {"weights": weights}
