"""
validators.py — Input validation for order parameters.
"""

from __future__ import annotations

from typing import Optional

SUPPORTED_ORDER_TYPES = {"MARKET", "LIMIT"}
SUPPORTED_SIDES = {"BUY", "SELL"}
# Practical ceiling; Binance enforces its own per-symbol limits.
MAX_QUANTITY = 1_000_000


class ValidationError(ValueError):
    """Raised when CLI or programmatic input fails validation."""


def validate_symbol(symbol: str) -> str:
    """Return the symbol uppercased, or raise ValidationError."""
    if not symbol or not symbol.strip():
        raise ValidationError("Symbol must not be empty.")
    cleaned = symbol.strip().upper()
    if not cleaned.isalnum():
        raise ValidationError(
            f"Symbol '{cleaned}' contains invalid characters. "
            "Expected alphanumeric only (e.g. BTCUSDT)."
        )
    return cleaned


def validate_side(side: str) -> str:
    """Return the side uppercased, or raise ValidationError."""
    cleaned = side.strip().upper()
    if cleaned not in SUPPORTED_SIDES:
        raise ValidationError(
            f"Side '{cleaned}' is not supported. "
            f"Choose from: {', '.join(sorted(SUPPORTED_SIDES))}."
        )
    return cleaned


def validate_order_type(order_type: str) -> str:
    """Return the order type uppercased, or raise ValidationError."""
    cleaned = order_type.strip().upper()
    if cleaned not in SUPPORTED_ORDER_TYPES:
        raise ValidationError(
            f"Order type '{cleaned}' is not supported. "
            f"Choose from: {', '.join(sorted(SUPPORTED_ORDER_TYPES))}."
        )
    return cleaned


def validate_quantity(quantity: float) -> float:
    """Return the quantity if valid, or raise ValidationError."""
    if quantity <= 0:
        raise ValidationError(f"Quantity must be positive; got {quantity}.")
    if quantity > MAX_QUANTITY:
        raise ValidationError(
            f"Quantity {quantity} exceeds maximum allowed ({MAX_QUANTITY})."
        )
    return quantity


def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    """
    Validate price based on order type:
    - LIMIT orders require a positive price.
    - MARKET orders must not supply a price (it is ignored but we warn).
    Returns the price (or None for MARKET).
    """
    order_type = order_type.strip().upper()
    if order_type == "LIMIT":
        if price is None:
            raise ValidationError("Price is required for LIMIT orders.")
        if price <= 0:
            raise ValidationError(f"Price must be positive; got {price}.")
        return price
    # MARKET
    if price is not None:
        raise ValidationError(
            "Price must not be supplied for MARKET orders "
            "(it will be ignored by the exchange)."
        )
    return None


def validate_all(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
) -> dict:
    """
    Run all validators and return a clean parameter dict.
    Raises ValidationError on the first failure encountered.
    """
    clean_symbol = validate_symbol(symbol)
    clean_side = validate_side(side)
    clean_order_type = validate_order_type(order_type)
    clean_quantity = validate_quantity(quantity)
    clean_price = validate_price(price, clean_order_type)

    return {
        "symbol": clean_symbol,
        "side": clean_side,
        "order_type": clean_order_type,
        "quantity": clean_quantity,
        "price": clean_price,
    }
