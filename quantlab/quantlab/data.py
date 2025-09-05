import pandas as pd
import numpy as np
from typing import Dict, List, Optional

def load_price_dataframe(path: str, tz: Optional[str] = None) -> pd.DataFrame:
    """
    支援 CSV/Parquet，要求第一列為 Datetime 或有 'date' 欄位。
    """
    if path.lower().endswith(".parquet"):
        df = pd.read_parquet(path)
    else:
        df = pd.read_csv(path)
    if "date" in df.columns:
        idx = pd.to_datetime(df["date"])
        df = df.drop(columns=["date"])
        df.index = idx
    if tz:
        df.index = df.index.tz_localize("UTC").tz_convert(tz).tz_localize(None)
    return df.sort_index()

def align_features(price_df: pd.DataFrame, feature_dict: Dict[str, pd.Series]) -> pd.DataFrame:
    """
    將多個非價格特徵對齊到 price_df 的索引。
    """
    out = price_df.copy()
    for name, ser in feature_dict.items():
        out[name] = ser.reindex(out.index).ffill()
    return out
