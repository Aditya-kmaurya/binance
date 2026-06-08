# Binance Futures Testnet Trading Bot (USDT-M)

A command-line interface (CLI) trading bot to interact with the Binance Futures Testnet (USDT-M) API, built for a backend engineering assessment.

This project allows users to place **MARKET**, **LIMIT**, and **STOP-LIMIT** orders, query **account balances**, and view **recent order history** directly from the terminal. It is built in Python 3.12 using the `python-binance` library, Pydantic (v2) for strict input validation, Typer for CLI commands, and Rich for terminal formatting.

---

## Features

- **Order Management**: Supports placing MARKET, LIMIT, and STOP-LIMIT orders with BUY and SELL sides.
- **Robust Validation**: Enforces symbols (e.g., BTCUSDT), side types, quantities, and prices using Pydantic models before hitting the API.
- **Account Balance Command**: Quick access to check wallet balances, available margin, and unrealized profit/loss.
- **Order History Command**: Displays the last 10 historical orders for a specified symbol in a neat terminal table.
- **Rotating Logging**: Logs all requests, API responses, errors, and validation warnings in `logs/app.log` (automatically rotating at 5MB).
- **Graceful Error Handling**: Detects and explains API errors, network issues, and configuration failures in user-friendly CLI messages.
- **Dockerized**: Fully containerized and ready to deploy or run without local Python installations.

---

## Project Structure

```text
trading_bot/
│
├── bot/
│   ├── __init__.py          # Marks folder as package
│   ├── client.py            # Authenticated Binance API client wrapper
│   ├── orders.py            # Business logic for placing different order types
│   ├── validators.py        # Pydantic schemas validating user input
│   ├── logging_config.py    # Setting up the rotating file handler
│   ├── exceptions.py        # Custom exceptions (e.g., NetworkError, ConfigError)
│   ├── config.py            # Configuration loader using python-dotenv
│   └── models.py            # Pydantic models representing API data responses
│
├── tests/
│   ├── test_validators.py   # Pytest suite checking validation rules
│   └── test_orders.py       # Pytest suite mocking API actions
│
├── logs/                    # Location where app.log is written (created automatically)
│
├── cli.py                   # Main CLI entrypoint using Typer
├── .env.example             # Template for API credentials
├── requirements.txt         # Project dependencies
├── Dockerfile               # Container setup
├── README.md                # Documentation (this file)
└── .gitignore               # Ignored files for git
```

---

## Setup Instructions

### Prerequisites
- Python 3.12 (or higher) installed on your system.
- An API Key and API Secret generated from the [Binance Futures Testnet](https://testnet.binancefuture.com).

### Installation
1. **Clone or copy the directory** to your local machine:
   ```bash
   cd stock
   ```
2. **Create a virtual environment** and activate it:
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```
3. **Install the dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

### Environment Variables
1. Copy the `.env.example` file to `.env`:
   ```bash
   copy .env.example .env   # Windows
   cp .env.example .env     # macOS/Linux
   ```
2. Open `.env` and fill in your Binance Futures Testnet credentials:
   ```env
   BINANCE_API_KEY=your_actual_futures_testnet_api_key
   BINANCE_API_SECRET=your_actual_futures_testnet_api_secret
   BINANCE_TESTNET_URL=https://testnet.binancefuture.com
   ```

---

## Running Examples

To check all available commands and help menu, run:
```bash
python cli.py --help
```

### 1. Place a Market Order
```bash
python cli.py place-order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### 2. Place a Limit Order
```bash
python cli.py place-order --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 100000
```

### 3. Place a Stop-Limit Order (Bonus Feature 1)
For Stop-Limit orders, both a limit price (`--price`) and a trigger price (`--stop-price`) are required:
```bash
python cli.py place-order --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.001 --price 69500 --stop-price 69000
```

### 4. Check Account Balance (Bonus Feature 2)
Prints asset wallet balances, unrealized profit/loss, margin balances, and available balances for non-zero assets in your futures account.
```bash
python cli.py balance
```

### 5. Check Order History (Bonus Feature 3)
Fetches and formats recent order history for a trading pair:
```bash
python cli.py orders --symbol BTCUSDT
```

---

## Docker Usage

You can build and run the application in a Docker container to ensure absolute portability:

1. **Build the image**:
   ```bash
   docker build -t trading-bot .
   ```

2. **Run the CLI commands through the container** (you need to pass the `.env` file containing secrets):
   ```bash
   # Show help
   docker run --env-file .env trading-bot
   
   # Retrieve Account Balance
   docker run --env-file .env trading-bot balance
   
   # Place a Market order
   docker run --env-file .env trading-bot place-order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
   ```

---

## Assumptions & Design Choices

1. **Testnet Futures Target**: The application targets the USDT-Margined Futures Testnet. By setting `testnet=True` in `python-binance`, the library automatically targets the futures testnet endpoint `https://testnet.binancefuture.com/fapi`.
2. **Stop-Limit Mapping**: The Binance Futures API specifies that stop-limit orders use the `STOP` type with both a `price` and a `stopPrice`. We map our `STOP_LIMIT` command type to `"STOP"` before sending the payload to Binance Futures.
3. **PnL Styling**: For readability, positive unrealized profit is shown in green, negative is shown in red, and zero is white.
4. **Validation Failures Logging**: To help audit errors, whenever Pydantic or the Binance API fails a validation check, the error details are logged to `logs/app.log` in addition to being displayed to the user.

---

## Example Outputs

### Placing a Market Order (Successful Response)
```text
==================================
ORDER SUMMARY
=============

Symbol:   BTCUSDT
Side:     BUY
Type:     MARKET
Quantity: 0.001
Price:    N/A

==================================
ORDER RESPONSE
==============

Order ID:      45812984
Status:        FILLED
Executed Qty:  0.001
Average Price: 68140.20

SUCCESS
```

### Placing a Limit Order (Validation Failure)
```text
==================================
ORDER SUMMARY
=============

Symbol:   BTCUSDT
Side:     SELL
Type:     LIMIT
Quantity: 0.001
Price:    N/A

==================================
ORDER RESPONSE
==============

Error Details: Invalid order parameters: 1 validation error for OrderValidator
  Price is required for LIMIT orders.

FAILED
```

---

## Screenshots / Logs Section

Logs are appended to `logs/app.log`. Here is a realistic snippet of how the logs look:

```text
2026-06-08 15:10:05 INFO Initializing Binance Futures Client...
2026-06-08 15:10:11 INFO Sending MARKET BUY order BTCUSDT qty=0.001
2026-06-08 15:10:11 INFO API Request -> futures_create_order with params: {'symbol': 'BTCUSDT', 'side': 'BUY', 'type': 'MARKET', 'quantity': 0.001}
2026-06-08 15:10:12 INFO API Response -> futures_create_order success: orderId=45812984 status=FILLED
2026-06-08 15:10:12 INFO Order created order_id=45812984 status=FILLED
2026-06-08 15:10:45 INFO Sending LIMIT SELL order BTCUSDT qty=0.001 price=100000.0
2026-06-08 15:10:45 INFO API Request -> futures_create_order with params: {'symbol': 'BTCUSDT', 'side': 'SELL', 'type': 'LIMIT', 'quantity': 0.001, 'price': 100000.0, 'timeInForce': 'GTC'}
2026-06-08 15:10:46 INFO API Response -> futures_create_order success: orderId=45812999 status=NEW
2026-06-08 15:10:46 INFO Order created order_id=45812999 status=NEW
```
