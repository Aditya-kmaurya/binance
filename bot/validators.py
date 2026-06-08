import re
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, field_validator, model_validator, ConfigDict


class OrderSide(str, Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderType(str, Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP_LIMIT = "STOP_LIMIT"


class OrderValidator(BaseModel):
    """Pydantic validation model for order execution parameters."""

    model_config = ConfigDict(populate_by_name=True)

    symbol: str
    side: OrderSide
    type: OrderType
    quantity: float
    price: Optional[float] = None
    stop_price: Optional[float] = Field(default=None, alias="stopPrice")

    @field_validator("symbol")
    @classmethod
    def validate_symbol(cls, v: str) -> str:
        """Validates symbol format (uppercase alphanumeric, e.g. BTCUSDT)."""
        v = v.strip().upper()
        if not v:
            raise ValueError("Symbol cannot be empty.")
        # Match standard Binance Futures symbols which are uppercase, e.g. BTCUSDT, LTCUSDT
        if not re.match(r"^[A-Z0-9]{5,15}$", v):
            raise ValueError(
                "Symbol must be uppercase alphanumeric between 5 and 15 characters (e.g., BTCUSDT)."
            )
        return v

    @field_validator("quantity")
    @classmethod
    def validate_quantity(cls, v: float) -> float:
        """Ensures order quantity is positive."""
        if v <= 0:
            raise ValueError("Quantity must be greater than 0.")
        return v

    @field_validator("price")
    @classmethod
    def validate_price(cls, v: Optional[float]) -> Optional[float]:
        """Ensures price is positive if provided."""
        if v is not None and v <= 0:
            raise ValueError("Price must be greater than 0.")
        return v

    @field_validator("stop_price")
    @classmethod
    def validate_stop_price(cls, v: Optional[float]) -> Optional[float]:
        """Ensures stop price is positive if provided."""
        if v is not None and v <= 0:
            raise ValueError("Stop price must be greater than 0.")
        return v

    @model_validator(mode="after")
    def validate_type_rules(self) -> "OrderValidator":
        """Performs cross-field validation based on the order type."""
        order_type = self.type
        price = self.price
        stop_price = self.stop_price

        if order_type == OrderType.LIMIT:
            if price is None:
                raise ValueError("Price is required for LIMIT orders.")
        elif order_type == OrderType.STOP_LIMIT:
            if price is None:
                raise ValueError("Price is required for STOP_LIMIT orders.")
            if stop_price is None:
                raise ValueError("Stop price is required for STOP_LIMIT orders.")

        return self
