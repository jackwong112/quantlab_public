from ..broker import IBKRBroker

def build_ibkr(host="127.0.0.1", port=7497, client_id=1) -> IBKRBroker:
    broker = IBKRBroker(host, port, client_id)
    return broker
