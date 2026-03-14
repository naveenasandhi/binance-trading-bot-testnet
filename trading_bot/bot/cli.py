#!/usr/bin/env python3
"""
cli.py — Command-line entry point for the Binance Futures Testnet trading bot.

Usage
-----
python cli.py --symbol BTCUSDT --side BUY  --type MARKET --quantity 0.001
python cli.py --symbol ETHUSDT --side SELL --type LIMIT  --quantity 0.1 --price 3000
"""

from __future__ import annotations

import argparse
import sys

from logging_config import get_logger
from orders import place_order

logger = get_logger(__name__)


# ── Argument parser ───────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading-bot",
        description="Binance USDT-M Futures Testnet CLI Trading Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples
--------
  # Market BUY
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Limit SELL
  python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 3000

Environment Variables
---------------------
  BINANCE_TESTNET_API_KEY     Your testnet API key
  BINANCE_TESTNET_API_SECRET  Your testnet API secret
        """,
    )

    parser.add_argument(
        "--symbol",
        required=True,
        metavar="SYMBOL",
        help="Trading pair symbol, e.g. BTCUSDT",
    )
    parser.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL"],
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT"],
        help="Order type: MARKET or LIMIT",
    )
    parser.add_argument(
        "--quantity",
        required=True,
        type=float,
        metavar="QTY",
        help="Order quantity (number of contracts)",
    )
    parser.add_argument(
        "--price",
        required=False,
        type=float,
        default=None,
        metavar="PRICE",
        help="Limit price (required for LIMIT orders, forbidden for MARKET)",
    )
    return parser


# ── Helpers ───────────────────────────────────────────────────────────────────

def _separator(char: str = "─", width: int = 51) -> str:
    return char * width


def _print_section(title: str, body: str) -> None:
    print(body)
    print()


# ── Main ──────────────────────────────────────────────────────────────────────

def main() -> int:
    """
    Entry point.  Returns an exit code:
      0 — success
      1 — failure (validation, API error, network error)
    """
    parser = build_parser()
    args = parser.parse_args()

    logger.info(
        "CLI invoked | symbol=%s side=%s type=%s quantity=%s price=%s",
        args.symbol,
        args.side,
        args.order_type,
        args.quantity,
        args.price,
    )

    print()
    print("=" * 51)
    print("   Binance Futures Testnet — Order Submission")
    print("=" * 51)
    print()

    # ── Place order ───────────────────────────────────────────────────────────
    result = place_order(
        symbol=args.symbol,
        side=args.side,
        order_type=args.order_type,
        quantity=args.quantity,
        price=args.price,
    )

    # ── Request summary ───────────────────────────────────────────────────────
    from orders import OrderRequest
    from validators import validate_all, ValidationError
    try:
        params = validate_all(args.symbol, args.side, args.order_type, args.quantity, args.price)
        req = OrderRequest(**params)
        _print_section("Request", req.summary())
    except ValidationError:
        pass  # Will be shown inside the result block

    # ── Response summary ──────────────────────────────────────────────────────
    _print_section("Response", result.summary())

    # ── Outcome message ───────────────────────────────────────────────────────
    if result.success:
        print("✔  Order placed successfully.")
        print()
        logger.info("Order completed successfully | order_id=%s status=%s", result.order_id, result.status)
        return 0
    else:
        print("✘  Order failed.")
        print(f"   Reason: {result.error_message}")
        print()
        logger.error("Order failed | reason=%s", result.error_message)
        return 1


if __name__ == "__main__":
    sys.exit(main())
