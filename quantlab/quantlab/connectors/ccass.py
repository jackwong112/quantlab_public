import pandas as pd
from typing import Optional

def read_ccass_from_csv(path: str, date_col: Optional[str] = None, value_col: str = 'ccass_pct', tz: Optional[str]=None) -> pd.Series:
    """Read CCASS holdings CSV/Parquet and return a pd.Series indexed by date.
    Expected: CSV with a date column and a column with percent holdings (e.g., 0.3025 for 30.25%).
    If date_col is None, the function will try to infer the first datetime-like column.
    """
    if path.lower().endswith('.parquet'):
        df = pd.read_parquet(path)
    else:
        df = pd.read_csv(path)
    # infer date column if not provided
    if date_col is None:
        for c in df.columns:
            try:
                _ = pd.to_datetime(df[c])
                date_col = c
                break
            except Exception:
                continue
    if date_col is None:
        raise ValueError('Could not find a date column; please specify date_col')
    df[date_col] = pd.to_datetime(df[date_col])
    ser = df.set_index(date_col)[value_col].sort_index()
    if tz:
        ser.index = ser.index.tz_localize("UTC").tz_convert(tz).tz_localize(None)
    return ser.astype(float)
