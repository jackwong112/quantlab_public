"""
請遵守 investing.com 的服務條款。本示例不包含任何爬蟲。
你可以從合法來源（官方導出、授權API、或你本地CSV/Parquet）讀取，以下以 CSV/Parquet 代理。
"""
import pandas as pd

def read_symbol_from_csv(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=[0])
    df = df.set_index(df.columns[0])
    df.index = pd.to_datetime(df.index)
    return df
