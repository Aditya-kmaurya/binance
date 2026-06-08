from datetime import datetime
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class OrderResponse(BaseModel):
    """Structured response model returned after executing an order."""

    order_id: int = Field(..., description="Unique ID assigned to the order by Binance.")
    status: str = Field(..., description="Current status of the order (e.g., NEW, FILLED, CANCELED).")
    symbol: str = Field(..., description="Trading pair ticker symbol (e.g., BTCUSDT).")
    side: str = Field(..., description="Order side (BUY or SELL).")
    type: str = Field(..., description="Order type (MARKET, LIMIT, STOP_LIMIT).")
    quantity: float = Field(..., description="The original quantity specified in the order.")
    executed_qty: float = Field(..., description="The quantity that has been executed/filled so far.")
    price: Optional[float] = Field(None, description="The price at which the order was placed.")
    avg_price: Optional[float] = Field(None, description="The average price of execution.")

    @classmethod
    def from_binance_response(cls, data: Dict[str, Any]) -> "OrderResponse":
        """Parses raw Binance Futures order response into our structured model."""
        # Get price safely
        raw_price = data.get("price")
        price = float(raw_price) if raw_price and float(raw_price) > 0 else None

        # Get average price safely
        raw_avg_price = data.get("avgPrice")
        avg_price = float(raw_avg_price) if raw_avg_price and float(raw_avg_price) > 0 else None

        return cls(
            order_id=int(data["orderId"]),
            status=data["status"],
            symbol=data["symbol"],
            side=data["side"],
            type=data["type"],
            quantity=float(data.get("origQty", 0.0)),
            executed_qty=float(data.get("executedQty", 0.0)),
            price=price,
            avg_price=avg_price,
        )


class BalanceInfo(BaseModel):
    """Structured model for asset balances on the futures account."""

    asset: str
    wallet_balance: float
    unrealized_profit: float
    margin_balance: float
    available_balance: float

    @classmethod
    def from_binance_response(cls, data: Dict[str, Any]) -> "BalanceInfo":
        """Parses asset balances from the Binance account info response."""
        return cls(
            asset=data["asset"],
            wallet_balance=float(data.get("walletBalance", 0.0)),
            unrealized_profit=float(data.get("unrealizedProfit", 0.0)),
            margin_balance=float(data.get("marginBalance", 0.0)),
            available_balance=float(data.get("availableBalance", 0.0)),
        )


class HistoricalOrder(BaseModel):
    """Structured model representing an order from history."""

    order_id: int
    symbol: str
    side: str
    type: str
    price: float
    avg_price: float
    quantity: float
    executed_qty: float
    status: str
    time: str

    @classmethod
    def from_binance_response(cls, data: Dict[str, Any]) -> "HistoricalOrder":
        """Parses raw historical order items from the Binance list orders endpoint."""
        # Convert timestamp to human-readable date string
        timestamp_ms = data.get("time", 0)
        formatted_time = (
            datetime.fromtimestamp(timestamp_ms / 1000.0).strftime(
                "%Y-%m-%d %H:%M:%S"
            )
            if timestamp_ms
            else "N/A"
        )

        return cls(
            order_id=int(data["orderId"]),
            symbol=data["symbol"],
            side=data["side"],
            type=data["type"],
            price=float(data.get("price", 0.0)),
            avg_price=float(data.get("avgPrice", 0.0)),
            quantity=float(data.get("origQty", 0.0)),
            executed_qty=float(data.get("executedQty", 0.0)),
            status=data["status"],
            time=formatted_time,
        )
