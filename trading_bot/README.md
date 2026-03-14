# Binance Testnet Trading Bot (Python CLI)

## Overview

This project is a simplified Python trading bot that interacts with the Binance Testnet API to place orders via a command-line interface (CLI).
It demonstrates structured code design, input validation, logging, and error handling.

The application allows users to place **MARKET** and **LIMIT** orders using CLI parameters.

---

## Features

* Place **MARKET** and **LIMIT** orders
* Support **BUY** and **SELL** order sides
* Command-line interface using `argparse`
* Structured code architecture
* Logging of API requests, responses, and errors
* Exception handling for API and network failures

---

## Project Structure

```
trading_bot/
│
├── bot/
│   ├── cli.py                # CLI entry point
│   ├── client.py             # Binance client wrapper
│   ├── orders.py             # Order placement logic
│   ├── validators.py         # Input validation
│   └── logging_config.py     # Logging configuration
│
├── logs/
│   └── bot.log               # API request/response logs
│
├── requirements.txt          # Python dependencies
└── README.md
```

---

## Requirements

* Python 3.9+
* Internet connection
* Binance Testnet API credentials

---

## Installation

1. Clone the repository or download the project.

```
git clone <repository-url>
cd trading_bot
```

2. Install dependencies.

```
pip install -r requirements.txt
```

---

## Configuration

Add your Binance Testnet API credentials.

Open:

```
bot/client.py
```

Replace the API key placeholders:

```
key = "YOUR_API_KEY"
secret = "YOUR_SECRET_KEY"
```

---

## Running the Application

### Example 1 – Place a MARKET Order

```
python bot/cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

Example output:

```
Order Request
Symbol : BTCUSDT
Side : BUY
Type : MARKET
Quantity : 0.01

Order Response
Order ID : 17063559
Status : FILLED
Executed Qty : 0.01
```

---

### Example 2 – Place a LIMIT Order

```
python bot/cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 45000
```

Example output:

```
Order Request
Symbol : BTCUSDT
Side : SELL
Type : LIMIT
Quantity : 0.01
Price : 45000

Order Response
Order ID : 17063596
Status : FILLED
Executed Qty : 0.01
```

---

## Logging

All API requests, responses, and errors are logged to:

```
logs/bot.log
```

The log file contains:

* order request parameters
* API responses
* error details (if any)

Example log entry:

```
INFO | client | Placing order | params={'symbol': 'BTCUSDT', 'side': 'BUY', 'type': 'MARKET'}
INFO | client | Order placed successfully
```

---

## Error Handling

The application includes error handling for:

* Invalid CLI inputs
* Binance API errors
* Network failures
* Unexpected exceptions

Custom exception classes are used to provide meaningful error messages.

---

## Assumptions

* The bot interacts with the Binance Testnet environment.
* Orders are executed using test funds provided by the test network.
* The project focuses on demonstrating API interaction and clean code structure rather than full trading strategies.

---

## Dependencies

Main dependency:

```
python-binance
```

All dependencies are listed in `requirements.txt`.

---

## Author

Naveena Sandhi
Python Developer Assignment Submission
