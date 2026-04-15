#!/usr/bin/env python3
"""
CLI entry point for the Binance Futures Testnet Trading Bot.
"""

import argparse
import sys

from bot.logging_config import setup_logging
from bot.orders import OrderManager

logger = setup_logging()


def main():
    parser = argparse.ArgumentParser(description="Binance Futures Testnet Trading Bot")
    parser.add_argument("symbol", help="Trading pair (e.g. BTCUSDT)")
    parser.add_argument("side", choices=["BUY", "SELL"], help="Order side")
    parser.add_argument("type", choices=["MARKET", "LIMIT"], help="Order type")
    parser.add_argument("quantity", type=float, help="Order quantity")
    parser.add_argument("--price", type=float, help="Limit price (required for LIMIT orders)")

    args = parser.parse_args()

    # Validate price for LIMIT
    if args.type == "LIMIT" and args.price is None:
        print("ERROR: Price is required for LIMIT orders")
        sys.exit(1)

    # Print order summary
    print("Order Summary:")
    print(f"  Symbol: {args.symbol}")
    print(f"  Side: {args.side}")
    print(f"  Type: {args.type}")
    print(f"  Quantity: {args.quantity}")
    if args.price:
        print(f"  Price: {args.price}")

    try:
        manager = OrderManager()
        result = manager.place_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price,
        )
        formatted = manager.format_response(result["response"])
        print("\nOrder Response:")
        print(f"  orderId: {formatted['orderId']}")
        print(f"  status: {formatted['status']}")
        print(f"  executedQty: {formatted['executedQty']}")
        print(f"  avgPrice: {formatted['avgPrice']}")
        print("\nSUCCESS: Order placed successfully")

    except ValueError as e:
        print(f"ERROR: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

