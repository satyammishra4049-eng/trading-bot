"""
Order orchestration layer.

Sits between the CLI and the Binance client. Validates inputs,
delegates to the client, and formats the response for display.
"""

import logging
from typing import Optional

from bot.client import BinanceTestnetClient
from bot.validators import validate_all

logger = logging.getLogger("trading_bot")


class OrderManager:
    """High-level order management with validation and formatting."""

    def __init__(self, client: Optional[BinanceTestnetClient] = None):
        self.client = client or BinanceTestnetClient()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
    ) -> dict:
        """
        Validate inputs and place an order.

        Returns a dict with 'request' (what was sent) and 'response'
        (raw API response).

        Raises:
            ValueError  – invalid input
            Exception – API errors
        """
        # 1. Validate
        params = validate_all(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
        )
        logger.debug("Validated parameters: %s", params)

        # 2. Place order
        request_summary = self._build_request_summary(params)
        response = self.client.place_order(
            symbol=params["symbol"],
            side=params["side"],
            order_type=params["order_type"],
            quantity=params["quantity"],
            price=params["price"],
        )

        return {
            "request": request_summary,
            "response": response,
        }

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------
    @staticmethod
    def _build_request_summary(params: dict) -> dict:
        """Build a human-readable order request summary."""
        summary = {
            "symbol": params["symbol"],
            "side": params["side"],
            "type": params["order_type"],
            "quantity": params["quantity"],
        }
        if params.get("price"):
            summary["price"] = params["price"]
        return summary

    @staticmethod
    def format_response(response: dict) -> dict:
        """Format the API response for display."""
        return {
            "orderId": response.get("orderId"),
            "status": response.get("status"),
            "executedQty": response.get("executedQty"),
            "avgPrice": response.get("avgPrice"),
        }
