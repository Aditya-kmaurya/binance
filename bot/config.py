import os
from dotenv import load_dotenv
from bot.exceptions import ConfigError

# Load variables from .env file at application start
load_dotenv()


class Config:
    """Configuration class that loads and validates environment variables."""

    def __init__(self) -> None:
        self.api_key = os.getenv("BINANCE_API_KEY", "").strip()
        self.api_secret = os.getenv("BINANCE_API_SECRET", "").strip()
        self.testnet_url = os.getenv(
            "BINANCE_TESTNET_URL", "https://testnet.binancefuture.com"
        ).strip()

    def validate(self) -> None:
        """Validates that all necessary keys are present.

        Raises:
            ConfigError: If API credentials are empty or missing.
        """
        if not self.api_key:
            raise ConfigError(
                "BINANCE_API_KEY is missing. Please configure it in your environment or .env file."
            )
        if not self.api_secret:
            raise ConfigError(
                "BINANCE_API_SECRET is missing. Please configure it in your environment or .env file."
            )
        if not self.testnet_url:
            raise ConfigError(
                "BINANCE_TESTNET_URL is missing. Please configure it in your environment or .env file."
            )


# Instantiate config configuration helper
config = Config()
