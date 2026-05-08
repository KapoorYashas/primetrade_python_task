# Binance Futures Testnet Trading Bot

A minimal, production-quality Python CLI trading bot for Binance Futures Testnet (USDT-M).

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST client + HMAC signing
│   ├── orders.py          # Order placement business logic
│   ├── validators.py      # Input validation
│   ├── logging_config.py  # File + console logging setup
│   └── cli.py             # argparse CLI entry point
├── logs/                  # Auto-created; log files written here
├── main.py                # Convenience entry point
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Clone / extract the project

```bash
cd trading_bot
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Get Binance Futures Testnet credentials

1. Register at <https://testnet.binancefuture.com>
2. Log in → **API Management** → **Create API Key**
3. Copy your **API Key** and **Secret Key**

### 5. Set environment variables

```bash
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_api_secret_here"
```

Windows (PowerShell):
```powershell
$env:BINANCE_API_KEY="your_api_key_here"
$env:BINANCE_API_SECRET="your_api_secret_here"
```

Alternatively, pass them directly via `--api-key` / `--api-secret` flags.

---

## How to Run

```
python main.py --symbol SYMBOL --side BUY|SELL --type MARKET|LIMIT|STOP_LIMIT --quantity QTY [--price PRICE] [--stop-price STOP]
```

### Examples

#### Market BUY
```bash
python main.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

#### Limit SELL
```bash
python main.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 65000
```

#### Stop-Limit BUY (Bonus)
```bash
python main.py --symbol ETHUSDT --side BUY --type STOP_LIMIT --quantity 0.1 --price 3200 --stop-price 3150
```

#### Passing credentials inline (no env vars)
```bash
python main.py \
  --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01 \
  --api-key YOUR_KEY --api-secret YOUR_SECRET
```

---

## Output

**Request summary** is printed before the API call:
```
──────────────────────────────────────────────────
  ORDER REQUEST SUMMARY
──────────────────────────────────────────────────
  Symbol      : BTCUSDT
  Side        : BUY
  Type        : MARKET
  Quantity    : 0.01
──────────────────────────────────────────────────
```

**Response details** after a successful call:
```
──────────────────────────────────────────────────
  ORDER RESPONSE
──────────────────────────────────────────────────
  orderId       : 123456789
  symbol        : BTCUSDT
  side          : BUY
  type          : MARKET
  origQty       : 0.01
  executedQty   : 0.01
  avgPrice      : 62345.10
  status        : FILLED
──────────────────────────────────────────────────

✔  Order placed successfully!
```

---

## Logging

Logs are written to `logs/trading_bot_YYYYMMDD.log`.

- **File**: DEBUG level — full request params, raw API responses, errors
- **Console**: INFO level — order summaries and outcomes only

Sample logs for a MARKET order and a LIMIT order are included in `logs/`.

---

## Assumptions

- Only USDT-M perpetual futures are targeted (not coin-M).
- `timeInForce` defaults to `GTC` (Good Till Cancelled) for LIMIT/STOP_LIMIT.
- The bot does **not** manage positions or fetch account balances — it is purely an order-placement tool.
- For `STOP_LIMIT`, Binance Futures uses order type `STOP` with both `price` and `stopPrice` fields.
- Credentials are never logged.

---

## Bonus Feature

**Stop-Limit orders** are supported as the third order type via `--type STOP_LIMIT`. Internally this maps to Binance Futures' `STOP` type with `stopPrice` as the trigger.
