import numpy as np
import pandas as pd

def apply_costs(returns: pd.Series, turnover: pd.Series, fee_bps: float = 1.0, slippage_bps: float = 0.0) -> pd.Series:
    total_bps = (fee_bps + slippage_bps) / 1e4
    return returns - turnover.fillna(0.0) * total_bps
