"""
Order orchestration layer.

Sits between the CLI and the Binance client. Validates inputs,
delegates to the client, and formats the response for display.
"""

import logging
from typing import Optional

from bot.client import BinanceTestnetClient, BinanceAPIError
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
        stop_price: Optional[float] = None,
    ) -> dict:
        """
        Validate inputs and place an order.

        Returns a dict with 'request' (what was sent) and 'response'
        (raw API response).

        Raises:
            ValueError  – invalid input
            BinanceAPIException / BinanceRequestException – API errors
        """
        # 1. Validate
        params = validate_all(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )
        logger.debug("Validated parameters: %s", params)

        # 2. Dispatch to the correct client method
        request_summary = self._build_request_summary(params)
        response = self._dispatch(params)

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
        if params.get("stop_price"):
            summary["stopPrice"] = params["stop_price"]
        return summary

    def _dispatch(self, params: dict) -> dict:
        """Route to the appropriate client method."""
        otype = params["order_type"]

        if otype == "MARKET":
            return self.client.place_market_order(
                symbol=params["symbol"],
                side=params["side"],
                quantity=params["quantity"],
            )
        elif otype == "LIMIT":
            return self.client.place_limit_order(
                symbol=params["symbol"],
                side=params["side"],
                quantity=params["quantity"],
                price=params["price"],
            )
        elif otype == "STOP_LIMIT":
            return self.client.place_stop_limit_order(
                symbol=params["symbol"],
                side=params["side"],
                quantity=params["quantity"],
                price=params["price"],
                stop_price=params["stop_price"],
            )
        else:
            raise ValueError(f"Unhandled order type: {otype}")

    # ------------------------------------------------------------------
    # Response formatting
    # ------------------------------------------------------------------
    @staticmethod
    def format_response(result: dict) -> dict:
        """
        Extract the key fields from a raw API response for display.

        Returns a dict with: orderId, status, symbol, side, type,
        origQty, executedQty, avgPrice, price, stopPrice.
        """
        resp = result.get("response", {})
        return {
            "orderId": resp.get("orderId"),
            "status": resp.get("status"),
            "symbol": resp.get("symbol"),
            "side": resp.get("side"),
            "type": resp.get("type"),
            "origQty": resp.get("origQty"),
            "executedQty": resp.get("executedQty"),
            "avgPrice": resp.get("avgPrice", "N/A"),
            "price": resp.get("price", "N/A"),
            "stopPrice": resp.get("stopPrice", "N/A"),
        }
