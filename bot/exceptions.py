class TradingBotError(Exception):
    """Base exception for all trading bot errors."""
    pass


class ConfigError(TradingBotError):
    """Raised when configuration or environment variables are missing or invalid."""
    pass


class ValidationError(TradingBotError):
    """Raised when order parameters fail validation checks."""
    pass


class BinanceClientError(TradingBotError):
    """Raised when the Binance API returns an error or authentication fails."""
    pass


class NetworkError(TradingBotError):
    """Raised when there is a connection timeout or network failure."""
    pass
