"""
Input validators for order parameters.

All validation functions raise `ValueError` with a human-readable message
when the input does not meet expectations.
"""

from typing import Optional


# Supported trading symbols (extendable)
SUPPORTED_SYMBOLS = [
    "BTCUSDT", "ETHUSDT", "BNBUSDT", "XRPUSDT", "DOGEUSDT",
    "SOLUSDT", "ADAUSDT", "LTCUSDT", "LINKUSDT", "DOTUSDT",
]

VALID_SIDES = ("BUY", "SELL")
VALID_ORDER_TYPES = ("MARKET", "LIMIT", "STOP_LIMIT")


def validate_symbol(symbol: str) -> str:
    """Validate and normalise the trading symbol."""
    symbol = symbol.strip().upper()
    if not symbol:
        raise ValueError("Symbol cannot be empty.")
    if symbol not in SUPPORTED_SYMBOLS:
        raise ValueError(
            f"Unsupported symbol '{symbol}'. "
            f"Supported: {', '.join(SUPPORTED_SYMBOLS)}"
        )
    return symbol


def validate_side(side: str) -> str:
    """Validate order side (BUY / SELL)."""
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValueError(f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}")
    return side


def validate_order_type(order_type: str) -> str:
    """Validate the order type."""
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Invalid order type '{order_type}'. "
            f"Must be one of: {', '.join(VALID_ORDER_TYPES)}"
        )
    return order_type


def validate_quantity(quantity: float) -> float:
    """Validate the order quantity is positive."""
    if quantity <= 0:
        raise ValueError(f"Quantity must be positive, got {quantity}.")
    return quantity


def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    """
    Validate the price parameter.

    - Required and must be positive for LIMIT and STOP_LIMIT orders.
    - Ignored for MARKET orders.
    """
    if order_type in ("LIMIT", "STOP_LIMIT"):
        if price is None or price <= 0:
            raise ValueError(
                f"A positive price is required for {order_type} orders."
            )
    return price


def validate_stop_price(stop_price: Optional[float], order_type: str) -> Optional[float]:
    """
    Validate the stop price parameter.

    Required and must be positive for STOP_LIMIT orders only.
    """
    if order_type == "STOP_LIMIT":
        if stop_price is None or stop_price <= 0:
            raise ValueError(
                "A positive stop price is required for STOP_LIMIT orders."
            )
    return stop_price


def validate_all(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
) -> dict:
    """
    Run every validator and return a cleaned parameter dict.

    Raises ValueError on the first failure.
    """
    cleaned_symbol = validate_symbol(symbol)
    cleaned_side = validate_side(side)
    cleaned_type = validate_order_type(order_type)
    cleaned_qty = validate_quantity(quantity)
    cleaned_price = validate_price(price, cleaned_type)
    cleaned_stop = validate_stop_price(stop_price, cleaned_type)

    return {
        "symbol": cleaned_symbol,
        "side": cleaned_side,
        "order_type": cleaned_type,
        "quantity": cleaned_qty,
        "price": cleaned_price,
        "stop_price": cleaned_stop,
    }
