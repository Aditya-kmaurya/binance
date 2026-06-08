import typer
from rich.console import Console
from rich.table import Table
from typing import Optional

from bot.config import config
from bot.exceptions import ConfigError, ValidationError, BinanceClientError, NetworkError
from bot.client import BinanceFuturesClient
from bot.orders import place_market_order, place_limit_order, place_stop_limit_order
from bot.models import BalanceInfo, HistoricalOrder


app = typer.Typer(
    name="trading-bot",
    help="Binance Futures Testnet (USDT-M) CLI Trading Bot",
    add_completion=False,
)
console = Console()


def get_client() -> BinanceFuturesClient:
    """Loads config, validates it, and instantiates the BinanceFuturesClient wrapper."""
    config.validate()
    return BinanceFuturesClient(
        api_key=config.api_key,
        api_secret=config.api_secret,
        testnet=True,
    )


@app.command("place-order")
def place_order_cmd(
    symbol: Optional[str] = typer.Option(
        None, "--symbol", help="The asset symbol (e.g. BTCUSDT)."
    ),
    side: Optional[str] = typer.Option(
        None, "--side", help="Order side (BUY or SELL)."
    ),
    order_type: Optional[str] = typer.Option(
        None, "--type", help="Order type (MARKET, LIMIT, or STOP_LIMIT)."
    ),
    quantity: Optional[float] = typer.Option(
        None, "--quantity", help="The quantity to buy or sell."
    ),
    price: Optional[float] = typer.Option(
        None, "--price", help="Limit price (required for LIMIT & STOP_LIMIT)."
    ),
    stop_price: Optional[float] = typer.Option(
        None, "--stop-price", help="Trigger price (required for STOP_LIMIT)."
    ),
) -> None:
    """Places a new order (MARKET, LIMIT, or STOP_LIMIT) on Binance Futures Testnet."""
    if not symbol:
        console.print("[bold red]Error: Option --symbol is required.[/bold red]")
        raise typer.Exit(code=1)
    if not side:
        console.print("[bold red]Error: Option --side is required.[/bold red]")
        raise typer.Exit(code=1)
    if not order_type:
        console.print("[bold red]Error: Option --type is required.[/bold red]")
        raise typer.Exit(code=1)
    if quantity is None:
        console.print("[bold red]Error: Option --quantity is required.[/bold red]")
        raise typer.Exit(code=1)

    # Print the ORDER SUMMARY first (as requested)
    console.print("\n==================================")
    console.print("[bold yellow]ORDER SUMMARY[/bold yellow]")
    console.print("=============\n")
    console.print(f"Symbol:   {symbol.upper()}")
    console.print(f"Side:     {side.upper()}")
    console.print(f"Type:     {order_type.upper()}")
    console.print(f"Quantity: {quantity}")
    console.print(f"Price:    {price if price is not None else 'N/A'}")
    if order_type.upper() == "STOP_LIMIT":
        console.print(f"Stop Price: {stop_price if stop_price is not None else 'N/A'}")
    console.print()

    try:
        # Initialize client (will validate configuration)
        client = get_client()

        # Parse type and execute order
        o_type = order_type.strip().upper()
        if o_type == "MARKET":
            res = place_market_order(
                client=client,
                symbol=symbol,
                side=side,
                quantity=quantity,
            )
        elif o_type == "LIMIT":
            if price is None:
                raise ValidationError("Price is required for LIMIT orders.")
            res = place_limit_order(
                client=client,
                symbol=symbol,
                side=side,
                quantity=quantity,
                price=price,
            )
        elif o_type == "STOP_LIMIT":
            if price is None:
                raise ValidationError("Price is required for STOP_LIMIT orders.")
            if stop_price is None:
                raise ValidationError("Stop price is required for STOP_LIMIT orders.")
            res = place_stop_limit_order(
                client=client,
                symbol=symbol,
                side=side,
                quantity=quantity,
                price=price,
                stop_price=stop_price,
            )
        else:
            raise ValidationError(
                f"Invalid order type: {order_type}. Choose from MARKET, LIMIT, STOP_LIMIT."
            )

        # Print the success response
        console.print("==================================")
        console.print("[bold green]ORDER RESPONSE[/bold green]")
        console.print("==============\n")
        console.print(f"Order ID:      {res.order_id}")
        console.print(f"Status:        {res.status}")
        console.print(f"Executed Qty:  {res.executed_qty}")
        console.print(
            f"Average Price: {res.avg_price if res.avg_price is not None else 'N/A'}"
        )
        console.print()
        console.print("[bold green]SUCCESS[/bold green]\n")

    except (ValidationError, ConfigError, BinanceClientError, NetworkError) as e:
        console.print("==================================")
        console.print("[bold red]ORDER RESPONSE[/bold red]")
        console.print("==============\n")
        console.print(f"[bold red]Error Details:[/bold red] {str(e)}")
        console.print()
        console.print("[bold red]FAILED[/bold red]\n")
        raise typer.Exit(code=1)
    except Exception as e:
        console.print("==================================")
        console.print("[bold red]ORDER RESPONSE[/bold red]")
        console.print("==============\n")
        console.print(f"[bold red]Unexpected Error:[/bold red] {str(e)}")
        console.print()
        console.print("[bold red]FAILED[/bold red]\n")
        raise typer.Exit(code=1)


@app.command("balance")
def balance_cmd() -> None:
    """Displays the user's USDT-M Futures account assets and balances in a clean table."""
    try:
        client = get_client()
        raw_info = client.get_account_info()

        # Parse assets list
        assets_raw = raw_info.get("assets", [])
        balances = []
        for asset_data in assets_raw:
            info = BalanceInfo.from_binance_response(asset_data)
            # Only display assets with non-zero balances or major trading assets to keep list readable
            if info.wallet_balance > 0 or info.asset in ["USDT", "BUSD", "BNB"]:
                balances.append(info)

        # Create Rich Table
        table = Table(
            title="USDT-M Futures Account Balance (Testnet)",
            show_header=True,
            header_style="bold magenta",
        )
        table.add_column("Asset", style="bold cyan")
        table.add_column("Wallet Balance", justify="right")
        table.add_column("Unrealized Profit (PnL)", justify="right")
        table.add_column("Margin Balance", justify="right")
        table.add_column("Available Balance", justify="right")

        for bal in balances:
            # Highlight PnL colors
            pnl_style = "green" if bal.unrealized_profit > 0 else (
                "red" if bal.unrealized_profit < 0 else "white"
            )
            pnl_str = f"[{pnl_style}]{bal.unrealized_profit:+.4f}[/{pnl_style}]"

            table.add_row(
                bal.asset,
                f"{bal.wallet_balance:.4f}",
                pnl_str,
                f"{bal.margin_balance:.4f}",
                f"{bal.available_balance:.4f}",
            )

        console.print("\n", table, "\n")

    except Exception as e:
        console.print(
            f"\n[bold red]Error retrieving account balance:[/bold red] {str(e)}\n"
        )
        raise typer.Exit(code=1)


@app.command("orders")
def orders_cmd(
    symbol: Optional[str] = typer.Option(
        None, "--symbol", "-s", help="The ticker symbol to query, e.g. BTCUSDT"
    )
) -> None:
    """Fetches and displays the recent order history for a specific trading pair."""
    if not symbol:
        console.print("[bold red]Error: Option --symbol is required.[/bold red]")
        raise typer.Exit(code=1)

    try:
        client = get_client()
        sym = symbol.strip().upper()

        raw_orders = client.get_orders_history(symbol=sym)

        # Parse into models and display newest first (limit to last 10)
        orders = [
            HistoricalOrder.from_binance_response(o) for o in raw_orders
        ]
        orders.reverse()
        recent_orders = orders[:10]

        if not recent_orders:
            console.print(
                f"\n[bold yellow]No order history found for {sym}.[/bold yellow]\n"
            )
            return

        table = Table(
            title=f"Order History for {sym} (Last 10 Orders)",
            show_header=True,
            header_style="bold blue",
        )
        table.add_column("Order ID", style="dim")
        table.add_column("Time", justify="center")
        table.add_column("Side", justify="center")
        table.add_column("Type", justify="center")
        table.add_column("Status", justify="center")
        table.add_column("Quantity", justify="right")
        table.add_column("Limit Price", justify="right")
        table.add_column("Avg Price", justify="right")

        for ord_info in recent_orders:
            side_style = "green" if ord_info.side == "BUY" else "red"
            side_str = f"[{side_style}]{ord_info.side}[/{side_style}]"

            status_style = "green" if ord_info.status == "FILLED" else (
                "yellow" if ord_info.status == "NEW" else "red"
            )
            status_str = f"[{status_style}]{ord_info.status}[/{status_style}]"

            table.add_row(
                str(ord_info.order_id),
                ord_info.time,
                side_str,
                ord_info.type,
                status_str,
                f"{ord_info.quantity:.4f}",
                f"{ord_info.price:.4f}" if ord_info.price > 0 else "MARKET",
                f"{ord_info.avg_price:.4f}" if ord_info.avg_price > 0 else "N/A",
            )

        console.print("\n", table, "\n")

    except Exception as e:
        console.print(
            f"\n[bold red]Error retrieving order history for {symbol}:[/bold red] {str(e)}\n"
        )
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
