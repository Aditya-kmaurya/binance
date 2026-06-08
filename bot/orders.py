from bot.client import BinanceFuturesClient
from bot.exceptions import ValidationError
from bot.logging_config import logger
from bot.models import OrderResponse
from bot.validators import OrderSide, OrderType, OrderValidator


def place_market_order(
    client: BinanceFuturesClient, symbol: str, side: str, quantity: float
) -> OrderResponse:
    """Places a MARKET order on Binance Futures Testnet.

    Args:
        client: Authenticated BinanceFuturesClient instance.
        symbol: The asset pair symbol (e.g. BTCUSDT).
        side: The order side (BUY or SELL).
        quantity: The quantity to trade.

    Returns:
        OrderResponse: Parsed structured order response.

    Raises:
        ValidationError: If inputs fail Pydantic schema validation.
        BinanceClientError: For Binance-specific API errors.
        NetworkError: For connection/timeout issues.
    """
    try:
        # Validate using Pydantic
        validated = OrderValidator(
            symbol=symbol,
            side=OrderSide(side.upper()),
            type=OrderType.MARKET,
            quantity=quantity,
        )
    except Exception as e:
        err_msg = f"Validation failure placing MARKET order: {str(e)}"
        logger.error(err_msg)
        raise ValidationError(err_msg)

    # Log sending command (exact style match)
    logger.info(
        f"Sending MARKET {validated.side.value} order {validated.symbol} qty={validated.quantity}"
    )

    # Prepare Binance payload
    params = {
        "symbol": validated.symbol,
        "side": validated.side.value,
        "type": "MARKET",
        "quantity": validated.quantity,
    }

    raw_response = client.send_order(params)
    response_model = OrderResponse.from_binance_response(raw_response)

    # Log order created message
    logger.info(
        f"Order created order_id={response_model.order_id} status={response_model.status}"
    )
    return response_model


def place_limit_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
) -> OrderResponse:
    """Places a LIMIT order on Binance Futures Testnet.

    Args:
        client: Authenticated BinanceFuturesClient instance.
        symbol: The asset pair symbol (e.g. BTCUSDT).
        side: The order side (BUY or SELL).
        quantity: The quantity to trade.
        price: The execution limit price.

    Returns:
        OrderResponse: Parsed structured order response.

    Raises:
        ValidationError: If inputs fail Pydantic schema validation.
        BinanceClientError: For Binance-specific API errors.
        NetworkError: For connection/timeout issues.
    """
    try:
        # Validate using Pydantic
        validated = OrderValidator(
            symbol=symbol,
            side=OrderSide(side.upper()),
            type=OrderType.LIMIT,
            quantity=quantity,
            price=price,
        )
    except Exception as e:
        err_msg = f"Validation failure placing LIMIT order: {str(e)}"
        logger.error(err_msg)
        raise ValidationError(err_msg)

    # Log sending command
    logger.info(
        f"Sending LIMIT {validated.side.value} order {validated.symbol} qty={validated.quantity} price={validated.price}"
    )

    # Prepare Binance payload. Limit orders require timeInForce, we default to 'GTC'
    params = {
        "symbol": validated.symbol,
        "side": validated.side.value,
        "type": "LIMIT",
        "quantity": validated.quantity,
        "price": validated.price,
        "timeInForce": "GTC",
    }

    raw_response = client.send_order(params)
    response_model = OrderResponse.from_binance_response(raw_response)

    # Log order created message
    logger.info(
        f"Order created order_id={response_model.order_id} status={response_model.status}"
    )
    return response_model


def place_stop_limit_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    stop_price: float,
) -> OrderResponse:
    """Places a STOP_LIMIT order on Binance Futures Testnet.

    Args:
        client: Authenticated BinanceFuturesClient instance.
        symbol: The asset pair symbol (e.g. BTCUSDT).
        side: The order side (BUY or SELL).
        quantity: The quantity to trade.
        price: The execution limit price.
        stop_price: The stop trigger price.

    Returns:
        OrderResponse: Parsed structured order response.

    Raises:
        ValidationError: If inputs fail Pydantic schema validation.
        BinanceClientError: For Binance-specific API errors.
        NetworkError: For connection/timeout issues.
    """
    try:
        # Validate using Pydantic
        validated = OrderValidator(
            symbol=symbol,
            side=OrderSide(side.upper()),
            type=OrderType.STOP_LIMIT,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )
    except Exception as e:
        err_msg = f"Validation failure placing STOP_LIMIT order: {str(e)}"
        logger.error(err_msg)
        raise ValidationError(err_msg)

    # Log sending command
    logger.info(
        f"Sending STOP_LIMIT {validated.side.value} order {validated.symbol} qty={validated.quantity} price={validated.price} stopPrice={validated.stop_price}"
    )

    # Prepare Binance payload.
    # Note: Binance Futures uses "STOP" type for Stop-Limit orders that execute at a specific limit price.
    params = {
        "symbol": validated.symbol,
        "side": validated.side.value,
        "type": "STOP",
        "quantity": validated.quantity,
        "price": validated.price,
        "stopPrice": validated.stop_price,
        "timeInForce": "GTC",
    }

    raw_response = client.send_order(params)
    response_model = OrderResponse.from_binance_response(raw_response)

    # Log order created message
    logger.info(
        f"Order created order_id={response_model.order_id} status={response_model.status}"
    )
    return response_model
