"""
Binance Futures Testnet client wrapper.

Uses direct REST API calls (requests + HMAC signing) for reliable
testnet communication. All API calls are logged at DEBUG level.
"""

import hashlib
import hmac
import logging
import os
import time
from typing import Optional
from urllib.parse import urlencode

import requests
from dotenv import load_dotenv

logger = logging.getLogger("trading_bot")

# Binance Futures Testnet base URL
TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceAPIError(Exception):
    """Custom exception for Binance API errors."""

    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
        super().__init__(f"APIError(code={code}): {message}")


class BinanceTestnetClient:
    """Direct REST client for Binance Futures Testnet (USDT-M)."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
    ):
        load_dotenv()

        self.api_key = api_key or os.getenv("BINANCE_TESTNET_API_KEY", "")
        self.api_secret = api_secret or os.getenv("BINANCE_TESTNET_API_SECRET", "")

        if not self.api_key or not self.api_secret:
            raise EnvironmentError(
                "API credentials not found. Set BINANCE_TESTNET_API_KEY and "
                "BINANCE_TESTNET_API_SECRET in your .env file or pass them directly."
            )

        self.base_url = TESTNET_BASE_URL
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
        })

        logger.debug("Initialising Binance Futures Testnet client (direct REST)…")
        logger.info("Binance Futures Testnet client ready.")

    # ------------------------------------------------------------------
    # Signing & request helpers
    # ------------------------------------------------------------------
    def _sign(self, params: dict) -> dict:
        """Add timestamp and HMAC-SHA256 signature to params."""
        params["timestamp"] = int(time.time() * 1000)
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _request(self, method: str, path: str, params: dict, signed: bool = True) -> dict:
        """
        Send a request to the Binance Futures Testnet API.

        Args:
            method: HTTP method (GET, POST, DELETE)
            path: API path (e.g. /fapi/v1/order)
            params: Query/body parameters
            signed: Whether to sign the request

        Returns:
            Parsed JSON response dict.

        Raises:
            BinanceAPIError: On API-level errors
            requests.RequestException: On network failures
        """
        url = f"{self.base_url}{path}"

        if signed:
            params = self._sign(params)

        logger.debug("API %s %s params=%s", method.upper(), url, params)

        try:
            if method.upper() == "GET":
                resp = self.session.get(url, params=params, timeout=10)
            elif method.upper() == "POST":
                resp = self.session.post(url, params=params, timeout=10)
            elif method.upper() == "DELETE":
                resp = self.session.delete(url, params=params, timeout=10)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")

            logger.debug("API response [%s] ← %s", resp.status_code, resp.text[:500])

            data = resp.json()

            # Check for API errors
            if resp.status_code >= 400 or "code" in data:
                code = data.get("code", resp.status_code)
                msg = data.get("msg", resp.text)
                if isinstance(code, int) and code < 0:
                    raise BinanceAPIError(code, msg)

            return data

        except requests.RequestException as exc:
            logger.error("Network error: %s", exc)
            raise

    # ------------------------------------------------------------------
    # Account helpers
    # ------------------------------------------------------------------
    def get_account_info(self) -> dict:
        """Fetch futures account information."""
        logger.debug("Requesting futures account info…")
        return self._request("GET", "/fapi/v2/account", {})

    def get_symbol_ticker(self, symbol: str) -> dict:
        """Get current price ticker for a symbol."""
        logger.debug("Fetching ticker for %s…", symbol)
        return self._request("GET", "/fapi/v1/ticker/price", {"symbol": symbol}, signed=False)

    # ------------------------------------------------------------------
    # Order placement
    # ------------------------------------------------------------------
    def place_market_order(self, symbol: str, side: str, quantity: float) -> dict:
        """Place a MARKET order on Binance Futures Testnet."""
        logger.info(
            "Placing MARKET %s order: %s qty=%s",
            side, symbol, quantity,
        )
        params = {
            "symbol": symbol,
            "side": side,
            "type": "MARKET",
            "quantity": quantity,
        }
        try:
            response = self._request("POST", "/fapi/v1/order", params)
            logger.info(
                "MARKET order placed → orderId=%s status=%s",
                response.get("orderId"), response.get("status"),
            )
            return response
        except BinanceAPIError as exc:
            logger.error("Binance API error on MARKET order: [%s] %s", exc.code, exc.message)
            raise
        except requests.RequestException as exc:
            logger.error("Network/request error on MARKET order: %s", exc)
            raise

    def place_limit_order(
        self, symbol: str, side: str, quantity: float, price: float
    ) -> dict:
        """Place a LIMIT order on Binance Futures Testnet."""
        logger.info(
            "Placing LIMIT %s order: %s qty=%s price=%s",
            side, symbol, quantity, price,
        )
        params = {
            "symbol": symbol,
            "side": side,
            "type": "LIMIT",
            "timeInForce": "GTC",
            "quantity": quantity,
            "price": str(price),
        }
        try:
            response = self._request("POST", "/fapi/v1/order", params)
            logger.info(
                "LIMIT order placed → orderId=%s status=%s",
                response.get("orderId"), response.get("status"),
            )
            return response
        except BinanceAPIError as exc:
            logger.error("Binance API error on LIMIT order: [%s] %s", exc.code, exc.message)
            raise
        except requests.RequestException as exc:
            logger.error("Network/request error on LIMIT order: %s", exc)
            raise

    def place_stop_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        stop_price: float,
    ) -> dict:
        """Place a STOP-LIMIT order on Binance Futures Testnet (bonus)."""
        logger.info(
            "Placing STOP_LIMIT %s order: %s qty=%s price=%s stopPrice=%s",
            side, symbol, quantity, price, stop_price,
        )
        params = {
            "symbol": symbol,
            "side": side,
            "type": "STOP",
            "timeInForce": "GTC",
            "quantity": quantity,
            "price": str(price),
            "stopPrice": str(stop_price),
        }
        try:
            response = self._request("POST", "/fapi/v1/order", params)
            logger.info(
                "STOP_LIMIT order placed → orderId=%s status=%s",
                response.get("orderId"), response.get("status"),
            )
            return response
        except BinanceAPIError as exc:
            logger.error("Binance API error on STOP_LIMIT order: [%s] %s", exc.code, exc.message)
            raise
        except requests.RequestException as exc:
            logger.error("Network/request error on STOP_LIMIT order: %s", exc)
            raise
