"""
orders.py — Order placement logic and response formatting.

Sits between the CLI and the FuturesClient, providing:
* A clean OrderResult dataclass.
* Human-readable summary builders.
* The single public function `place_order()` that ties everything together.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional

from client import FuturesClient, BinanceClientError, NetworkError
from validators import validate_all, ValidationError
from logging_config import get_logger

logger = get_logger(__name__)


# ── Data structures ───────────────────────────────────────────────────────────

@dataclass
class OrderRequest:
    symbol: str
    side: str
    order_type: str
    quantity: float
    price: Optional[float] = None

    def summary(self) -> str:
        lines = [
            "┌─── Order Request ───────────────────────────────",
            f"│  Symbol     : {self.symbol}",
            f"│  Side       : {self.side}",
            f"│  Type       : {self.order_type}",
            f"│  Quantity   : {self.quantity}",
        ]
        if self.price is not None:
            lines.append(f"│  Price      : {self.price}")
        lines.append("└─────────────────────────────────────────────────")
        return "\n".join(lines)


@dataclass
class OrderResult:
    success: bool
    raw_response: dict[str, Any] = field(default_factory=dict)
    error_message: str = ""

    # Parsed convenience fields
    order_id: Optional[int] = None
    status: Optional[str] = None
    executed_qty: Optional[str] = None
    avg_price: Optional[str] = None
    client_order_id: Optional[str] = None
    symbol: Optional[str] = None
    side: Optional[str] = None
    order_type: Optional[str] = None
    orig_qty: Optional[str] = None

    @classmethod
    def from_api_response(cls, response: dict[str, Any]) -> "OrderResult":
        return cls(
            success=True,
            raw_response=response,
            order_id=response.get("orderId"),
            status=response.get("status"),
            executed_qty=response.get("executedQty"),
            avg_price=response.get("avgPrice"),
            client_order_id=response.get("clientOrderId"),
            symbol=response.get("symbol"),
            side=response.get("side"),
            order_type=response.get("type"),
            orig_qty=response.get("origQty"),
        )

    @classmethod
    def from_error(cls, message: str) -> "OrderResult":
        return cls(success=False, error_message=message)

    def summary(self) -> str:
        if not self.success:
            return (
                "┌─── Order Response ──────────────────────────────\n"
                f"│  ✗ FAILED: {self.error_message}\n"
                "└─────────────────────────────────────────────────"
            )
        lines = [
            "┌─── Order Response ──────────────────────────────",
            f"│  Order ID       : {self.order_id}",
            f"│  Client OID     : {self.client_order_id}",
            f"│  Symbol         : {self.symbol}",
            f"│  Side           : {self.side}",
            f"│  Type           : {self.order_type}",
            f"│  Status         : {self.status}",
            f"│  Original Qty   : {self.orig_qty}",
            f"│  Executed Qty   : {self.executed_qty}",
        ]
        if self.avg_price and float(self.avg_price) > 0:
            lines.append(f"│  Avg Price      : {self.avg_price}")
        lines.append("└─────────────────────────────────────────────────")
        return "\n".join(lines)


# ── Public function ───────────────────────────────────────────────────────────

def place_order(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    futures_client: Optional[FuturesClient] = None,
) -> OrderResult:
    """
    Validate inputs, place the order via FuturesClient, and return an OrderResult.

    Parameters
    ----------
    symbol          : Trading pair (e.g. "BTCUSDT").
    side            : "BUY" or "SELL".
    order_type      : "MARKET" or "LIMIT".
    quantity        : Contract quantity.
    price           : Required for LIMIT, must be None for MARKET.
    futures_client  : Optional pre-built FuturesClient (useful for testing).

    Returns
    -------
    OrderResult — always returned; check `.success` for outcome.
    """

    # ── 1. Validate ──────────────────────────────────────────────────────────
    try:
        params = validate_all(symbol, side, order_type, quantity, price)
    except ValidationError as exc:
        logger.warning("Validation failed: %s", exc)
        return OrderResult.from_error(f"Validation error: {exc}")

    request = OrderRequest(**params)
    logger.info("Validated order request: %s", params)

    # ── 2. Place ─────────────────────────────────────────────────────────────
    client = futures_client or FuturesClient()

    try:
        raw = client.place_order(
            symbol=params["symbol"],
            side=params["side"],
            order_type=params["order_type"],
            quantity=params["quantity"],
            price=params["price"],
        )
    except ValidationError as exc:
        return OrderResult.from_error(f"Validation error: {exc}")
    except BinanceClientError as exc:
        return OrderResult.from_error(str(exc))
    except NetworkError as exc:
        return OrderResult.from_error(f"Network error: {exc}")
    except Exception as exc:
        logger.exception("Unhandled exception in place_order")
        return OrderResult.from_error(f"Unexpected error: {exc}")

    result = OrderResult.from_api_response(raw)
    return result
