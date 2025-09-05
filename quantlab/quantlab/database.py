import sqlite3, os
import pandas as pd
from typing import Optional

SCHEMA = """
CREATE TABLE IF NOT EXISTS symbols(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  symbol TEXT UNIQUE,
  asset_class TEXT,
  exchange TEXT
);
CREATE TABLE IF NOT EXISTS prices(
  symbol TEXT,
  dt TEXT,
  close REAL,
  UNIQUE(symbol, dt)
);
CREATE TABLE IF NOT EXISTS features(
  symbol TEXT,
  dt TEXT,
  name TEXT,
  value REAL,
  UNIQUE(symbol, dt, name)
);
"""

class MarketDB:
    def __init__(self, path: str = "market.db"):
        self.path = path
        self.conn = sqlite3.connect(path)
        self.conn.executescript(SCHEMA)

    def upsert_prices(self, symbol: str, df: pd.DataFrame):
        cur = self.conn.cursor()
        for dt, row in df.iterrows():
            cur.execute("INSERT OR REPLACE INTO prices(symbol, dt, close) VALUES(?,?,?)",
                        (symbol, str(dt), float(row["close"])))
        self.conn.commit()

    def upsert_feature(self, symbol: str, name: str, ser: pd.Series):
        cur = self.conn.cursor()
        for dt, v in ser.items():
            cur.execute("INSERT OR REPLACE INTO features(symbol, dt, name, value) VALUES(?,?,?,?)",
                        (symbol, str(dt), name, float(v)))
        self.conn.commit()

    def load_prices(self, symbol: str) -> pd.DataFrame:
        df = pd.read_sql_query("SELECT dt, close FROM prices WHERE symbol=? ORDER BY dt", self.conn, params=[symbol])
        df["dt"] = pd.to_datetime(df["dt"])
        df = df.set_index("dt")
        return df

    def load_features(self, symbol: str) -> pd.DataFrame:
        df = pd.read_sql_query("SELECT dt, name, value FROM features WHERE symbol=? ORDER BY dt", self.conn, params=[symbol])
        if df.empty: return pd.DataFrame(index=pd.DatetimeIndex([]))
        df["dt"] = pd.to_datetime(df["dt"])
        pivot = df.pivot(index="dt", columns="name", values="value").sort_index()
        return pivot
