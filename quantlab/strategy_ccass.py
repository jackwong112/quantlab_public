
import pandas as pd
from typing import Dict, Any

class CCASSStrategy:
    """
    CCASS 倉位變化策略
    入場：當日 CCASS 變動 > +0.25 個百分點
    出場：當日 CCASS 變動 < -0.25 個百分點 或 CCASS < 20日均線
    """
    def __init__(self, ccass_col: str = "ccass_pct", thresh: float = 0.0025, ma_win: int = 20):
        self.ccass_col = ccass_col
        self.thresh = thresh
        self.ma_win = ma_win

    def generate(self, df: pd.DataFrame) -> Dict[str, Any]:
        ccass = df[self.ccass_col].astype(float).ffill()
        ccass_chg = ccass.diff().fillna(0.0)
        ma = ccass.rolling(self.ma_win, min_periods=5).mean()

        sig = pd.Series(0, index=df.index, dtype=float)
        state = 0
        for i, t in enumerate(df.index):
            if state == 0 and ccass_chg.iloc[i] > self.thresh:
                state = 1
            elif state == 1 and (ccass_chg.iloc[i] < -self.thresh or ccass.iloc[i] < ma.iloc[i]):
                state = 0
            sig.iloc[i] = state

        return {"signal": sig, "ccass_change": ccass_chg}
