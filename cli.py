#!/usr/bin/env python3
"""
CLI entry point for the Binance Futures Testnet Trading Bot.

Supports two modes:
  1. Direct command mode  →  pass all params as CLI flags
  2. Interactive mode      →  guided menu with prompts

Usage examples:
  # Direct – Market order
  python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Direct – Limit order
  python cli.py order --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3500

  # Direct – Stop-Limit order (bonus)
  python cli.py order --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.001 --price 60000 --stop-price 61000

  # Interactive mode
  python cli.py interactive
"""

import os
import sys

# Ensure UTF-8 output on Windows
if sys.platform == "win32":
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, Confirm
from rich import box

from bot.logging_config import setup_logging
from bot.orders import OrderManager
from bot.validators import SUPPORTED_SYMBOLS, VALID_SIDES, VALID_ORDER_TYPES

console = Console(force_terminal=True)
logger = setup_logging()


# ======================================================================
# Helpers
# ======================================================================

def _print_banner():
    """Display a startup banner."""
    banner = (
        "[bold cyan]╔══════════════════════════════════════════════╗[/]\n"
        "[bold cyan]║[/]  [bold white]Binance Futures Testnet Trading Bot[/]  [bold yellow]v1.0[/]  [bold cyan]║[/]\n"
        "[bold cyan]╚══════════════════════════════════════════════╝[/]"
    )
    console.print(banner)
    console.print()


def _print_request_summary(summary: dict):
    """Pretty-print the order request summary."""
    table = Table(
        title="📋 Order Request",
        box=box.ROUNDED,
        title_style="bold magenta",
        border_style="bright_blue",
    )
    table.add_column("Parameter", style="cyan", width=14)
    table.add_column("Value", style="white")

    for key, val in summary.items():
        table.add_row(key, str(val))

    console.print(table)
    console.print()


def _print_response(formatted: dict, success: bool = True):
    """Pretty-print the order response."""
    if success:
        style = "bold green"
        title = "✅ Order Placed Successfully"
    else:
        style = "bold red"
        title = "❌ Order Failed"

    table = Table(
        title=title,
        box=box.HEAVY,
        title_style=style,
        border_style="green" if success else "red",
    )
    table.add_column("Field", style="cyan", width=14)
    table.add_column("Value", style="white")

    for key, val in formatted.items():
        table.add_row(key, str(val))

    console.print(table)
    console.print()


def _execute_order(symbol, side, order_type, quantity, price, stop_price):
    """Shared order execution logic for both CLI modes."""
    manager = OrderManager()

    # Print request summary
    request_preview = {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": quantity,
    }
    if price is not None:
        request_preview["price"] = price
    if stop_price is not None:
        request_preview["stopPrice"] = stop_price

    _print_request_summary(request_preview)

    try:
        result = manager.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )
        formatted = manager.format_response(result)
        _print_response(formatted, success=True)
        logger.info("Order completed successfully: orderId=%s", formatted.get("orderId"))

    except ValueError as exc:
        console.print(Panel(
            f"[bold red]Validation Error:[/] {exc}",
            border_style="red",
        ))
        logger.warning("Validation error: %s", exc)
        sys.exit(1)

    except Exception as exc:
        console.print(Panel(
            f"[bold red]Order Failed:[/] {exc}",
            border_style="red",
        ))
        logger.error("Order failed with exception: %s", exc, exc_info=True)
        sys.exit(1)


# ======================================================================
# Click CLI
# ======================================================================

@click.group()
def cli():
    """Binance Futures Testnet Trading Bot CLI."""
    _print_banner()


@cli.command()
@click.option("--symbol", "-s", required=True, help="Trading pair (e.g. BTCUSDT)")
@click.option(
    "--side", "-S", required=True,
    type=click.Choice(["BUY", "SELL"], case_sensitive=False),
    help="Order side",
)
@click.option(
    "--type", "-t", "order_type", required=True,
    type=click.Choice(["MARKET", "LIMIT", "STOP_LIMIT"], case_sensitive=False),
    help="Order type",
)
@click.option("--quantity", "-q", required=True, type=float, help="Order quantity")
@click.option("--price", "-p", type=float, default=None, help="Limit price (required for LIMIT / STOP_LIMIT)")
@click.option("--stop-price", type=float, default=None, help="Stop price (required for STOP_LIMIT)")
def order(symbol, side, order_type, quantity, price, stop_price):
    """Place an order via command-line flags."""
    _execute_order(
        symbol=symbol.upper(),
        side=side.upper(),
        order_type=order_type.upper(),
        quantity=quantity,
        price=price,
        stop_price=stop_price,
    )


@cli.command()
def interactive():
    """Launch the interactive order wizard."""
    console.print("[bold yellow]🧙 Interactive Order Wizard[/]\n")

    # --- Symbol ---
    console.print("[cyan]Available symbols:[/]")
    for i, sym in enumerate(SUPPORTED_SYMBOLS, 1):
        console.print(f"  [white]{i:>2}.[/] {sym}")
    console.print()

    sym_input = Prompt.ask(
        "[bold]Enter symbol number or name",
        default="1",
    )
    # Allow numeric selection or direct typing
    try:
        idx = int(sym_input) - 1
        if 0 <= idx < len(SUPPORTED_SYMBOLS):
            symbol = SUPPORTED_SYMBOLS[idx]
        else:
            symbol = sym_input.upper()
    except ValueError:
        symbol = sym_input.upper()

    console.print(f"  → Symbol: [bold green]{symbol}[/]\n")

    # --- Side ---
    side = Prompt.ask(
        "[bold]Order side",
        choices=["BUY", "SELL"],
        default="BUY",
    ).upper()
    console.print(f"  → Side: [bold green]{side}[/]\n")

    # --- Order type ---
    console.print("[cyan]Order types:[/]")
    console.print("  [white]1.[/] MARKET      – execute immediately at market price")
    console.print("  [white]2.[/] LIMIT       – execute at a specified price or better")
    console.print("  [white]3.[/] STOP_LIMIT  – trigger at stop price, then limit order")
    console.print()

    type_map = {"1": "MARKET", "2": "LIMIT", "3": "STOP_LIMIT"}
    type_input = Prompt.ask(
        "[bold]Choose order type (1/2/3 or name)",
        default="1",
    )
    order_type = type_map.get(type_input, type_input.upper())
    console.print(f"  → Type: [bold green]{order_type}[/]\n")

    # --- Quantity ---
    quantity = float(Prompt.ask("[bold]Quantity"))
    console.print(f"  → Quantity: [bold green]{quantity}[/]\n")

    # --- Price (conditional) ---
    price = None
    if order_type in ("LIMIT", "STOP_LIMIT"):
        price = float(Prompt.ask("[bold]Limit price"))
        console.print(f"  → Price: [bold green]{price}[/]\n")

    # --- Stop price (conditional) ---
    stop_price = None
    if order_type == "STOP_LIMIT":
        stop_price = float(Prompt.ask("[bold]Stop price"))
        console.print(f"  → Stop price: [bold green]{stop_price}[/]\n")

    # --- Confirm ---
    console.print()
    if not Confirm.ask("[bold yellow]Place this order?", default=True):
        console.print("[dim]Order cancelled.[/]")
        sys.exit(0)

    console.print()
    _execute_order(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
        stop_price=stop_price,
    )


# ======================================================================
# Entry point
# ======================================================================

if __name__ == "__main__":
    cli()
