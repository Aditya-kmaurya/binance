import pytest
from pydantic import ValidationError
from bot.validators import OrderValidator, OrderSide, OrderType


def test_valid_market_order() -> None:
    """Test validator with valid MARKET order params."""
    data = {"symbol": "BTCUSDT", "side": "BUY", "type": "MARKET", "quantity": 0.005}
    validator = OrderValidator(**data)
    assert validator.symbol == "BTCUSDT"
    assert validator.side == OrderSide.BUY
    assert validator.type == OrderType.MARKET
    assert validator.quantity == 0.005
    assert validator.price is None
    assert validator.stop_price is None


def test_valid_limit_order() -> None:
    """Test validator with valid LIMIT order params."""
    data = {
        "symbol": "ETHUSDT",
        "side": "SELL",
        "type": "LIMIT",
        "quantity": 0.1,
        "price": 3200.50,
    }
    validator = OrderValidator(**data)
    assert validator.symbol == "ETHUSDT"
    assert validator.side == OrderSide.SELL
    assert validator.type == OrderType.LIMIT
    assert validator.price == 3200.50


def test_valid_stop_limit_order() -> None:
    """Test validator with valid STOP_LIMIT order params."""
    data = {
        "symbol": "SOLUSDT",
        "side": "BUY",
        "type": "STOP_LIMIT",
        "quantity": 1.5,
        "price": 145.0,
        "stopPrice": 140.0,  # Field maps to stop_price
    }
    validator = OrderValidator(**data)
    assert validator.symbol == "SOLUSDT"
    assert validator.side == OrderSide.BUY
    assert validator.type == OrderType.STOP_LIMIT
    assert validator.price == 145.0
    assert validator.stop_price == 140.0


def test_invalid_symbols() -> None:
    """Test invalid symbol formatting rules."""
    # Too short
    with pytest.raises(ValidationError) as exc:
        OrderValidator(symbol="BTC", side="BUY", type="MARKET", quantity=1.0)
    assert "Symbol must be uppercase alphanumeric" in str(exc.value)

    # Invalid characters
    with pytest.raises(ValidationError) as exc:
        OrderValidator(symbol="BTC-USDT", side="BUY", type="MARKET", quantity=1.0)
    assert "Symbol must be uppercase alphanumeric" in str(exc.value)

    # Lowercase should raise error or be converted?
    # Note: our validator throws error or handles it. In validators.py:
    # v = v.strip().upper() - wait! The validator strip and upper happens before checking regex!
    # Let's test if lowercase is automatically converted.
    validator = OrderValidator(
        symbol="btcusdt", side="BUY", type="MARKET", quantity=1.0
    )
    assert validator.symbol == "BTCUSDT"


def test_invalid_sides_and_types() -> None:
    """Test validation errors for invalid Enum values."""
    with pytest.raises(ValidationError):
        OrderValidator(symbol="BTCUSDT", side="HOLD", type="MARKET", quantity=1.0)

    with pytest.raises(ValidationError):
        OrderValidator(
            symbol="BTCUSDT", side="BUY", type="TRAILING_STOP", quantity=1.0
        )


def test_invalid_quantity() -> None:
    """Test validation of quantity <= 0."""
    with pytest.raises(ValidationError) as exc:
        OrderValidator(symbol="BTCUSDT", side="BUY", type="MARKET", quantity=-0.01)
    assert "Quantity must be greater than 0" in str(exc.value)

    with pytest.raises(ValidationError) as exc:
        OrderValidator(symbol="BTCUSDT", side="BUY", type="MARKET", quantity=0)
    assert "Quantity must be greater than 0" in str(exc.value)


def test_limit_order_missing_price() -> None:
    """Test LIMIT orders require a positive price."""
    with pytest.raises(ValidationError) as exc:
        OrderValidator(symbol="BTCUSDT", side="BUY", type="LIMIT", quantity=1.0)
    assert "Price is required for LIMIT orders" in str(exc.value)

    with pytest.raises(ValidationError) as exc:
        OrderValidator(
            symbol="BTCUSDT", side="BUY", type="LIMIT", quantity=1.0, price=-5.0
        )
    assert "Price must be greater than 0" in str(exc.value)


def test_stop_limit_missing_params() -> None:
    """Test STOP_LIMIT orders require both price and stop price."""
    # Missing both
    with pytest.raises(ValidationError) as exc:
        OrderValidator(symbol="BTCUSDT", side="BUY", type="STOP_LIMIT", quantity=1.0)
    assert "Price is required for STOP_LIMIT orders" in str(exc.value)

    # Missing stop_price only
    with pytest.raises(ValidationError) as exc:
        OrderValidator(
            symbol="BTCUSDT",
            side="BUY",
            type="STOP_LIMIT",
            quantity=1.0,
            price=60000.0,
        )
    assert "Stop price is required for STOP_LIMIT orders" in str(exc.value)

    # Missing price only
    with pytest.raises(ValidationError) as exc:
        OrderValidator(
            symbol="BTCUSDT",
            side="BUY",
            type="STOP_LIMIT",
            quantity=1.0,
            stop_price=59000.0,
        )
    assert "Price is required for STOP_LIMIT orders" in str(exc.value)
