from typing import Dict, Any
import pandas as pd
from .strategy import BaseStrategy
from .utils import ensure_datetime_index

class CCASSStrategy(BaseStrategy):
    """CCASS 倉位變化策略（單資產示例）
    - df must contain a column with ccass_pct (fraction, e.g., 0.30 for 30%)
    - Entry when daily change > thresh (e.g., 0.0025 == +0.25 percentage point)
    - Exit when daily change < -thresh OR ccass_pct falls below rolling mean
    Returns: {'signal': pd.Series} with values in {0,1}
    """
    def __init__(self, ccass_col='ccass_pct', thresh=0.0025, ma_win=20):
        self.ccass_col = ccass_col
        self.thresh = float(thresh)
        self.ma_win = int(ma_win)

    def generate(self, df: pd.DataFrame) -> Dict[str, Any]:
        df = ensure_datetime_index(df.copy())
        if self.ccass_col not in df.columns:
            raise ValueError(f"CCASS column '{self.ccass_col}' not found in DataFrame")
        ccass = df[self.ccass_col].astype(float).ffill()
        ccass_chg = ccass.diff().fillna(0.0)
        ma = ccass.rolling(self.ma_win, min_periods=max(3, self.ma_win//2)).mean()

        sig = pd.Series(0, index=df.index, dtype=float)
        state = 0
        for i in range(len(df.index)):
            if state == 0 and ccass_chg.iloc[i] > self.thresh:
                state = 1
            elif state == 1 and (ccass_chg.iloc[i] < -self.thresh or ccass.iloc[i] < ma.iloc[i] if not pd.isna(ma.iloc[i]) else False):
                state = 0
            sig.iloc[i] = state
        return {"signal": sig}
