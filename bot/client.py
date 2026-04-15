"""
Binance Futures Testnet client wrapper using python-binance library.
"""

import logging
import os

from binance.client import Client
from dotenv import load_dotenv

logger = logging.getLogger("trading_bot")


class BinanceTestnetClient:
    """Client for Binance Futures Testnet using python-binance."""

    def __init__(self):
        load_dotenv()

        api_key = os.getenv("BINANCE_TESTNET_API_KEY")
        api_secret = os.getenv("BINANCE_TESTNET_API_SECRET")

        if not api_key or not api_secret:
            raise EnvironmentError(
                "API credentials not found. Set BINANCE_TESTNET_API_KEY and "
                "BINANCE_TESTNET_API_SECRET in your .env file."
            )

        self.client = Client(api_key, api_secret, testnet=True)

        logger.info("Binance Futures Testnet client ready.")

    def place_order(self, symbol: str, side: str, order_type: str, quantity: float, price: float = None) -> dict:
        """Place an order on Binance Futures Testnet."""
        logger.info("Placing %s %s order: %s qty=%s price=%s", order_type, side, symbol, quantity, price)

        try:
            if order_type == "MARKET":
                order = self.client.futures_create_order(
                    symbol=symbol,
                    side=side,
                    type="MARKET",
                    quantity=quantity
                )
            elif order_type == "LIMIT":
                order = self.client.futures_create_order(
                    symbol=symbol,
                    side=side,
                    type="LIMIT",
                    quantity=quantity,
                    price=price,
                    timeInForce="GTC"
                )
            else:
                raise ValueError(f"Unsupported order type: {order_type}")

            logger.debug("Order response: %s", order)
            return order

        except Exception as e:
            logger.error("Order failed: %s", e)
            raise
