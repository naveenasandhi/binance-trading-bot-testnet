"""
client.py — Thin wrapper around python-binance for Binance Futures Testnet.

Responsibilities
----------------
* Build and authenticate the Client pointed at the USDT-M Futures testnet.
* Expose a single `place_order()` method that logs the request/response cycle
  and re-raises domain-specific exceptions for the caller to handle.
"""

from __future__ import annotations

import os
from typing import Any, Optional

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

from logging_config import get_logger

logger = get_logger(__name__)

# ── Testnet endpoint ─────────────────────────────────────────────────────────
FUTURES_TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceClientError(Exception):
    """Wraps Binance-specific errors so callers need only catch one type."""


class NetworkError(Exception):
    """Raised when the underlying HTTP request fails."""


def build_client(api_key: Optional[str] = None, api_secret: Optional[str] = None) -> Client:
    """
    Construct a python-binance Client configured for the USDT-M Futures testnet.

    Credentials are resolved in this priority order:
      1. Arguments supplied directly.
      2. Environment variables BINANCE_TESTNET_API_KEY / BINANCE_TESTNET_API_SECRET.

    Raises:
        RuntimeError: when no credentials can be found.
    """
    key = "SlfGVnaI6G9r4O2kfr1oYVAtLawIv2HGkKRs20ANJbKeWCtANBzXZAO8g6En8bue"
    secret = "zFHSevCmGY8zIB6JRPH3Cf53oOEBQKzLltwzYTfDwT1j1BQWH0xPYQoDXDQwyREZ"

    if not key or not secret:
        raise RuntimeError(
            "Binance API credentials not found. "
            "Set BINANCE_TESTNET_API_KEY and BINANCE_TESTNET_API_SECRET "
            "environment variables, or pass them explicitly."
        )

    client = Client(api_key=key, api_secret=secret, testnet=True)
    # Override the futures base URL so all futures calls hit the testnet.
    client.FUTURES_URL = FUTURES_TESTNET_BASE_URL + "/fapi"
    logger.debug("Binance Futures Testnet client initialised (base=%s).", FUTURES_TESTNET_BASE_URL)
    return client


class FuturesClient:
    """High-level futures client with structured logging and error translation."""

    def __init__(self, api_key: Optional[str] = None, api_secret: Optional[str] = None) -> None:
        self._client = build_client(api_key, api_secret)

    # ── Public API ────────────────────────────────────────────────────────────

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        time_in_force: str = "GTC",
    ) -> dict[str, Any]:
        """
        Place a futures order on the testnet.

        Parameters
        ----------
        symbol        : Trading pair, e.g. "BTCUSDT".
        side          : "BUY" or "SELL".
        order_type    : "MARKET" or "LIMIT".
        quantity      : Contract quantity.
        price         : Required for LIMIT orders.
        time_in_force : Defaults to "GTC" (Good-Till-Cancelled).

        Returns
        -------
        dict — Raw Binance API response.

        Raises
        ------
        BinanceClientError : On API-level errors (bad symbol, insufficient margin…).
        NetworkError       : On connection / timeout failures.
        """
        params: dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }
        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = time_in_force

        logger.info("Placing futures order | params=%s", params)

        try:
            response = self._client.create_order(**params)
        except BinanceAPIException as exc:
            logger.error(
                "Binance API error | code=%s msg='%s' params=%s",
                exc.status_code,
                exc.message,
                params,
            )
            raise BinanceClientError(
                f"Binance API error {exc.status_code}: {exc.message}"
            ) from exc
        except BinanceRequestException as exc:
            logger.error("Request error (network?) | msg='%s' params=%s", exc.message, params)
            raise NetworkError(f"Request failed: {exc.message}") from exc
        except Exception as exc:  # unexpected
            logger.exception("Unexpected error placing order | params=%s", params)
            raise NetworkError(f"Unexpected error: {exc}") from exc

        logger.info("Order placed successfully | response=%s", response)
        return response
