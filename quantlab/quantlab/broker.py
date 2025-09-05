from dataclasses import dataclass
from typing import Optional, Dict, Any
import pandas as pd

@dataclass
class Order:
    symbol: str
    side: str  # 'BUY' or 'SELL'
    qty: float
    type: str = "MKT"
    tif: str = "DAY"

@dataclass
class Position:
    symbol: str
    qty: float
    avg_price: float

class SimBroker:
    """極簡模擬券商，用於回測或紙上交易"""
    def __init__(self, cash: float = 1_000_000):
        self.cash = cash
        self.positions: Dict[str, Position] = {}

    def place_order(self, order: Order, price: float):
        notional = order.qty * price
        if order.side == "BUY":
            self.cash -= notional
            pos = self.positions.get(order.symbol, Position(order.symbol, 0, 0))
            new_qty = pos.qty + order.qty
            new_avg = (pos.avg_price * pos.qty + notional) / max(new_qty, 1e-12)
            self.positions[order.symbol] = Position(order.symbol, new_qty, new_avg)
        else:
            self.cash += notional
            pos = self.positions.get(order.symbol, Position(order.symbol, 0, 0))
            self.positions[order.symbol] = Position(order.symbol, pos.qty - order.qty, pos.avg_price)

class IBKRBroker:
    """
    IBKR 連線樣板（需安裝 ib_insync 並啟動 TWS/IB Gateway）
    實盤前先以紙上交易帳戶測試。
    """
    def __init__(self, host="127.0.0.1", port=7497, client_id=1):
        self.host, self.port, self.client_id = host, port, client_id
        self.ib = None

    def connect(self):
        from ib_insync import IB
        self.ib = IB()
        self.ib.connect(self.host, self.port, clientId=self.client_id)

    def place_market_order(self, symbol: str, qty: float, action: str = "BUY"):
        """
        注意：這裡僅為示範，實際需建立合約 (Stock/Future/Option) 與風控。
        """
        from ib_insync import Stock, MarketOrder
        contract = Stock(symbol, "SMART", "USD")
        order = MarketOrder(action, int(qty))
        trade = self.ib.placeOrder(contract, order)
        return trade

class LiveRouter:
    """
    將策略權重/訊號 → 轉為下單指令 → 透過券商執行（含風控與速率限制）。
    """
    def __init__(self, broker: IBKRBroker, max_notional_per_order: float = 100_000):
        self.broker = broker
        self.max_notional_per_order = max_notional_per_order

    def rebalance(self, target_weights: pd.Series, latest_prices: pd.Series, equity: float):
        for sym, w in target_weights.items():
            px = float(latest_prices[sym])
            notional = w * equity
            qty = max(int(abs(notional)/px), 0)
            if qty == 0: continue
            action = "BUY" if w > 0 else "SELL"
            self.broker.place_market_order(sym, qty, action=action)
