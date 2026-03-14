# 🤖 Binance Futures Testnet Trading Bot

A structured Python CLI application for placing **Market**, **Limit**, and **Stop-Limit** orders on the Binance Futures Testnet (USDT-M).

---

## ✨ Features

| Feature | Description |
|---|---|
| **Market Orders** | Execute immediately at the current market price |
| **Limit Orders** | Set a target price with GTC (Good-Til-Cancelled) |
| **Stop-Limit Orders** *(Bonus)* | Trigger a limit order when price hits a stop level |
| **Interactive Wizard** *(Bonus)* | Guided menu with prompts, validation, symbol picker |
| **Direct CLI** | Pass all parameters as flags for scripting |
| **Rich Output** | Color-coded tables for request summaries & responses |
| **Structured Logging** | DEBUG-level log file + INFO-level console output |
| **Input Validation** | Validates symbol, side, type, quantity, and prices |
| **Error Handling** | Catches API errors, network failures, and invalid input |

---

## 📁 Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package init
│   ├── client.py            # Binance API client wrapper
│   ├── orders.py            # Order orchestration / business logic
│   ├── validators.py        # Input validation functions
│   └── logging_config.py    # Dual-output logging setup
├── logs/                    # Auto-created log files
├── cli.py                   # CLI entry point (Click + Rich)
├── .env.example             # Example environment variables
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 🚀 Setup

### 1. Prerequisites

- **Python 3.8+** installed
- A **Binance Futures Testnet** account

### 2. Get Testnet API Credentials

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in (or register) using a GitHub account
3. Navigate to **API Key** section
4. Generate a new API Key and Secret

### 3. Install Dependencies

```bash
# Clone the repository
git clone <your-repo-url>
cd trading_bot

# (Recommended) Create a virtual environment
python -m venv venv
source venv/bin/activate       # Linux/Mac
venv\Scripts\activate          # Windows

# Install packages
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
# Copy the example env file
cp .env.example .env        # Linux/Mac
copy .env.example .env      # Windows

# Edit .env and paste your credentials
BINANCE_TESTNET_API_KEY=your_actual_key_here
BINANCE_TESTNET_API_SECRET=your_actual_secret_here
```

---

## 📖 Usage

The bot supports **two modes**: direct CLI flags or interactive wizard.

### Direct CLI Mode

Pass all parameters as command-line flags:

```bash
# Market BUY order
python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

# Market SELL order
python cli.py order --symbol ETHUSDT --side SELL --type MARKET --quantity 0.01

# Limit BUY order
python cli.py order --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 50000

# Limit SELL order
python cli.py order --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 4000

# Stop-Limit order (bonus)
python cli.py order --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.001 --price 60000 --stop-price 61000
```

### Interactive Mode (Bonus)

Launch a guided wizard that walks you through each parameter:

```bash
python cli.py interactive
```

The wizard provides:
- Numbered symbol picker
- Side selection with defaults
- Order type descriptions
- Conditional prompts for price/stop-price
- Confirmation before execution

### CLI Help

```bash
python cli.py --help
python cli.py order --help
```

---

## 📊 Output Example

When placing an order, the bot displays:

1. **Order Request** – A summary table of what's being sent
2. **Order Response** – API response with orderId, status, quantities, and prices
3. **Success/Failure** – Color-coded status message

Example output for a Market order:

```
╔══════════════════════════════════════════════╗
║  Binance Futures Testnet Trading Bot  v1.0  ║
╚══════════════════════════════════════════════╝

╭──────────── 📋 Order Request ────────────╮
│ Parameter  │ Value                        │
├────────────┼──────────────────────────────┤
│ symbol     │ BTCUSDT                      │
│ side       │ BUY                          │
│ type       │ MARKET                       │
│ quantity   │ 0.001                        │
╰──────────────────────────────────────────╯

╭───────── ✅ Order Placed Successfully ─────────╮
│ Field        │ Value                            │
├──────────────┼──────────────────────────────────┤
│ orderId      │ 123456789                        │
│ status       │ FILLED                           │
│ symbol       │ BTCUSDT                          │
│ side         │ BUY                              │
│ type         │ MARKET                           │
│ origQty      │ 0.001                            │
│ executedQty  │ 0.001                            │
│ avgPrice     │ 83500.00                         │
╰────────────────────────────────────────────────╯
```

---

## 📝 Logging

Logs are automatically written to the `logs/` directory with timestamped filenames:

```
logs/trading_bot_20260314_164500.log
```

- **Console**: INFO level (user-facing messages only)
- **Log File**: DEBUG level (full API requests, responses, errors, stack traces)

Each log entry includes: timestamp, level, module, function, line number, and message.

---

## ⚠️ Assumptions

1. **Testnet Only** – This bot is configured exclusively for the Binance Futures Testnet. It will NOT place real orders.
2. **USDT-M Futures** – All orders are for USDT-margined futures contracts.
3. **Supported Symbols** – The bot validates against a predefined list of 10 popular trading pairs (BTCUSDT, ETHUSDT, etc.). This list can be extended in `bot/validators.py`.
4. **Time-in-Force** – LIMIT and STOP_LIMIT orders use GTC (Good-Til-Cancelled) by default.
5. **Quantity Precision** – The bot sends quantities as provided. For production use, you'd want to query exchange info for step sizes and precision rules.
6. **REST API Communication** – Uses direct `requests` calls with HMAC-SHA256 signing instead of the `python-binance` package because its native testnet support for futures is incomplete.

---

## 🛠️ Development

### Adding New Symbols

Edit `SUPPORTED_SYMBOLS` in `bot/validators.py`:

```python
SUPPORTED_SYMBOLS = [
    "BTCUSDT", "ETHUSDT", "BNBUSDT", ...
    "NEWPAIRUSDT",  # Add here
]
```

### Adding New Order Types

1. Add the type to `VALID_ORDER_TYPES` in `bot/validators.py`
2. Create a new method in `bot/client.py`
3. Add routing logic in `bot/orders.py` → `_dispatch()`
4. Update the CLI prompts in `cli.py`

---

## 📄 License

MIT License — use freely for evaluation and educational purposes.
