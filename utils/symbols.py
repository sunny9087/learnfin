# utils/symbols.py
def yahoo_symbol(sym: str) -> str:
    s = sym.strip().upper()
    # If already contains .NS/.BO etc, use as is
    if "." in s:
        return s
    # Default: assume NSE stock
    return f"{s}.NS"
# utils/symbols.py

def normalize_symbol(symbol: str, exchange: str = "NSE") -> str:
    """
    Normalize a stock symbol with the correct exchange suffix.
    - For NSE (India), add `.NS` if missing.
    - For BSE, use `.BO`.
    - Otherwise, return as-is.
    """
    symbol = symbol.strip().upper()

    if exchange == "NSE" and not symbol.endswith(".NS"):
        return f"{symbol}.NS"
    elif exchange == "BSE" and not symbol.endswith(".BO"):
        return f"{symbol}.BO"
    return symbol
