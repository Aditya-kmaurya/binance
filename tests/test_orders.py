import pytest
from pytest_mock import MockerFixture
from bot.client import BinanceFuturesClient
from bot.exceptions import ValidationError, BinanceClientError, NetworkError
from bot.orders import (
    place_market_order,
    place_limit_order,
    place_stop_limit_order,
)


@pytest.fixture
def mock_client(mocker: MockerFixture) -> BinanceFuturesClient:
    """Creates a mocked instance of BinanceFuturesClient."""
    client = mocker.Mock(spec=BinanceFuturesClient)
    return client


def test_place_market_order_success(mock_client: BinanceFuturesClient) -> None:
    """Test successful placement of a MARKET order."""
    raw_response = {
        "orderId": 12345678,
        "symbol": "BTCUSDT",
        "status": "FILLED",
        "side": "BUY",
        "type": "MARKET",
        "origQty": "0.005",
        "executedQty": "0.005",
        "avgPrice": "65120.50",
        "price": "0.0",
    }
    mock_client.send_order.return_value = raw_response  # type: ignore

    res = place_market_order(mock_client, "BTCUSDT", "BUY", 0.005)

    # Verify client call
    mock_client.send_order.assert_called_once_with(
        {
            "symbol": "BTCUSDT",
            "side": "BUY",
            "type": "MARKET",
            "quantity": 0.005,
        }
    )

    # Verify structured parsing
    assert res.order_id == 12345678
    assert res.symbol == "BTCUSDT"
    assert res.status == "FILLED"
    assert res.side == "BUY"
    assert res.quantity == 0.005
    assert res.executed_qty == 0.005
    assert res.avg_price == 65120.50
    assert res.price is None


def test_place_limit_order_success(mock_client: BinanceFuturesClient) -> None:
    """Test successful placement of a LIMIT order."""
    raw_response = {
        "orderId": 87654321,
        "symbol": "ETHUSDT",
        "status": "NEW",
        "side": "SELL",
        "type": "LIMIT",
        "origQty": "0.500",
        "executedQty": "0.000",
        "avgPrice": "0.0",
        "price": "3450.00",
    }
    mock_client.send_order.return_value = raw_response  # type: ignore

    res = place_limit_order(mock_client, "ETHUSDT", "SELL", 0.5, 3450.0)

    # Verify client call
    mock_client.send_order.assert_called_once_with(
        {
            "symbol": "ETHUSDT",
            "side": "SELL",
            "type": "LIMIT",
            "quantity": 0.5,
            "price": 3450.0,
            "timeInForce": "GTC",
        }
    )

    assert res.order_id == 87654321
    assert res.status == "NEW"
    assert res.price == 3450.0
    assert res.avg_price is None


def test_place_stop_limit_order_success(mock_client: BinanceFuturesClient) -> None:
    """Test successful placement of a STOP_LIMIT order."""
    raw_response = {
        "orderId": 99988877,
        "symbol": "BTCUSDT",
        "status": "NEW",
        "side": "BUY",
        "type": "STOP",  # Binance Futures API response type is STOP for stop limit
        "origQty": "0.010",
        "executedQty": "0.000",
        "avgPrice": "0.0",
        "price": "67500.00",
        "stopPrice": "67000.00",
    }
    mock_client.send_order.return_value = raw_response  # type: ignore

    res = place_stop_limit_order(mock_client, "BTCUSDT", "BUY", 0.01, 67500.0, 67000.0)

    # Verify client call (STOP_LIMIT maps to type="STOP" in the raw Binance Futures payload)
    mock_client.send_order.assert_called_once_with(
        {
            "symbol": "BTCUSDT",
            "side": "BUY",
            "type": "STOP",
            "quantity": 0.01,
            "price": 67500.0,
            "stopPrice": 67000.0,
            "timeInForce": "GTC",
        }
    )

    assert res.order_id == 99988877
    assert res.status == "NEW"
    assert res.price == 67500.0
    assert res.avg_price is None


def test_order_validation_failures(mock_client: BinanceFuturesClient) -> None:
    """Test that validation errors inside the order layer are caught and raised."""
    # Negative quantity
    with pytest.raises(ValidationError):
        place_market_order(mock_client, "BTCUSDT", "BUY", -0.001)

    # Missing price in limit order (or validator raises it)
    # Note: price parameter is typed as float, but if a caller violates it, ValidationError is raised.
    with pytest.raises(ValidationError):
        place_limit_order(mock_client, "BTCUSDT", "BUY", 0.01, -100.0)


def test_order_client_exceptions_propagate(mock_client: BinanceFuturesClient) -> None:
    """Test that API and network errors propagate from client to order caller."""
    # API Exception
    mock_client.send_order.side_effect = BinanceClientError("API keys incorrect")
    with pytest.raises(BinanceClientError) as exc:
        place_market_order(mock_client, "BTCUSDT", "BUY", 0.01)
    assert "API keys incorrect" in str(exc.value)

    # Network Exception
    mock_client.send_order.side_effect = NetworkError("Connection timeout")
    with pytest.raises(NetworkError) as exc:
        place_market_order(mock_client, "BTCUSDT", "BUY", 0.01)
    assert "Connection timeout" in str(exc.value)
