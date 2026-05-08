import argparse
import os
import sys
from decimal import Decimal

from .client import BinanceAPIError, BinanceClient
from .logging_config import setup_logger
from .orders import place_order
from .validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)

logger = setup_logger("cli")

GREEN = "\033[92m"
RED = "\033[91m"
CYAN = "\033[96m"
YELLOW = "\033[93m"
RESET = "\033[0m"
BOLD = "\033[1m"


def _print_summary(symbol, side, order_type, quantity, price, stop_price):
    print(f"\n{BOLD}{CYAN}{'─'*50}")
    print(f"  ORDER REQUEST SUMMARY")
    print(f"{'─'*50}{RESET}")
    print(f"  Symbol      : {symbol}")
    print(f"  Side        : {side}")
    print(f"  Type        : {order_type}")
    print(f"  Quantity    : {quantity}")
    if price:
        print(f"  Price       : {price}")
    if stop_price:
        print(f"  Stop Price  : {stop_price}")
    print(f"{CYAN}{'─'*50}{RESET}\n")


def _print_result(result):
    print(f"\n{BOLD}{GREEN}{'─'*50}")
    print(f"  ORDER RESPONSE")
    print(f"{'─'*50}{RESET}")
    for key, value in result.items():
        if value not in (None, "", "0", "0.00000000"):
            print(f"  {key:<14}: {value}")
    print(f"{GREEN}{'─'*50}{RESET}\n")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet — simplified trading bot",
        formatter_class=argparse.RawTextHelpFormatter,
    )

    parser.add_argument(
        "--symbol",
        required=True,
        help="Trading pair, e.g. BTCUSDT",
    )
    parser.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL"],
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_LIMIT"],
        help="Order type: MARKET, LIMIT, or STOP_LIMIT",
    )
    parser.add_argument(
        "--quantity",
        required=True,
        help="Order quantity (e.g. 0.01)",
    )
    parser.add_argument(
        "--price",
        default=None,
        help="Limit price — required for LIMIT and STOP_LIMIT orders",
    )
    parser.add_argument(
        "--stop-price",
        default=None,
        help="Stop trigger price — required for STOP_LIMIT orders",
    )
    parser.add_argument(
        "--api-key",
        default=None,
        help="Binance API key (or set BINANCE_API_KEY env var)",
    )
    parser.add_argument(
        "--api-secret",
        default=None,
        help="Binance API secret (or set BINANCE_API_SECRET env var)",
    )
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    api_key = args.api_key or os.getenv("BINANCE_API_KEY", "")
    api_secret = args.api_secret or os.getenv("BINANCE_API_SECRET", "")

    if not api_key or not api_secret:
        print(
            f"{RED}Error: Binance API key/secret not found.\n"
            f"Set BINANCE_API_KEY and BINANCE_API_SECRET environment variables, "
            f"or pass --api-key / --api-secret.{RESET}"
        )
        sys.exit(1)

    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity = validate_quantity(args.quantity)
        price = validate_price(args.price, order_type)
        stop_price = validate_stop_price(args.stop_price, order_type)
    except ValidationError as exc:
        print(f"{RED}Validation error: {exc}{RESET}")
        logger.error("Validation error: %s", exc)
        sys.exit(1)

    _print_summary(symbol, side, order_type, quantity, price, stop_price)

    client = BinanceClient(api_key, api_secret)
    try:
        result = place_order(
            client=client,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )
        _print_result(result)
        print(f"{BOLD}{GREEN}✔  Order placed successfully!{RESET}\n")
        logger.info("✔ Order placed successfully. orderId=%s", result.get("orderId"))

    except BinanceAPIError as exc:
        print(f"\n{RED}✘  Binance API error [{exc.code}]: {exc.message}{RESET}\n")
        logger.error("Binance API error [%d]: %s", exc.code, exc.message)
        sys.exit(1)
    except (ConnectionError, TimeoutError) as exc:
        print(f"\n{RED}✘  Network error: {exc}{RESET}\n")
        logger.error("Network error: %s", exc)
        sys.exit(1)
    except Exception as exc:
        print(f"\n{RED}✘  Unexpected error: {exc}{RESET}\n")
        logger.exception("Unexpected error: %s", exc)
        sys.exit(1)


if __name__ == "__main__":
    main()
