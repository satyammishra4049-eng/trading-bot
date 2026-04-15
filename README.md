# Binance Futures Testnet Trading Bot

A CLI-based trading bot that places orders on Binance Futures Testnet (USDT-M).

## Setup Instructions

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set up environment variables:
   Create a `.env` file in the project root with:
   ```
   BINANCE_TESTNET_API_KEY=your_api_key_here
   BINANCE_TESTNET_API_SECRET=your_api_secret_here
   ```

## How to Run

Use the CLI with positional arguments:

```bash
python cli.py <symbol> <side> <type> <quantity> [--price <price>]
```

### Example Commands

Market order:
```bash
python cli.py BTCUSDT BUY MARKET 0.001
```

Limit order:
```bash
python cli.py ETHUSDT SELL LIMIT 0.01 --price 3500
```

## Environment Variable Setup

- `BINANCE_TESTNET_API_KEY`: Your Binance Futures Testnet API key
- `BINANCE_TESTNET_API_SECRET`: Your Binance Futures Testnet API secret

Get these from https://testnet.binancefuture.com

## Assumptions

- Python 3.x installed
- Valid API credentials provided
- Sufficient testnet balance for orders

## Log File Explanation

Logs are saved to `trading_bot.log` in the project root.

- Contains all API requests and responses
- Logs errors clearly
- Uses timestamps and proper log levels
