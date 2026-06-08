from typing import Any, Dict, List
import requests
from binance import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
from bot.exceptions import BinanceClientError, NetworkError
from bot.logging_config import logger


class BinanceFuturesClient:
    """Wrapper class for the Binance Futures Client, providing robust error handling and logging."""

    def __init__(self, api_key: str, api_secret: str, testnet: bool = True) -> None:
        self.api_key = api_key
        self.api_secret = api_secret
        self.testnet = testnet
        try:
            logger.info("Initializing Binance Futures Client...")
            self.client = Client(
                api_key=api_key, api_secret=api_secret, testnet=testnet
            )
        except Exception as e:
            logger.error(f"Initialization error: {str(e)}")
            raise BinanceClientError(
                f"Failed to initialize Binance client: {str(e)}"
            )

    def send_order(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Sends an order request to the Binance Futures API.

        Args:
            params: Parameters for the order (symbol, side, type, etc.)

        Returns:
            Dict: The raw API response dictionary.

        Raises:
            BinanceClientError: For Binance-specific API errors.
            NetworkError: For connection or timeout failures.
        """
        logger.info(f"API Request -> futures_create_order with params: {params}")
        try:
            # Send the request to Binance Futures
            response = self.client.futures_create_order(**params)
            logger.info(
                f"API Response -> futures_create_order success: orderId={response.get('orderId')} status={response.get('status')}"
            )
            return response
        except BinanceAPIException as e:
            logger.error(
                f"API Response -> Binance API Error: code={e.code}, message={e.message}"
            )
            raise BinanceClientError(
                f"Binance API error (code={e.code}): {e.message}"
            )
        except BinanceRequestException as e:
            logger.error(f"API Response -> Binance request error: {str(e)}")
            raise BinanceClientError(f"Binance request error: {str(e)}")
        except requests.exceptions.Timeout as e:
            logger.error(f"API Response -> Connection timeout: {str(e)}")
            raise NetworkError(f"Connection timed out: {str(e)}")
        except requests.exceptions.RequestException as e:
            logger.error(f"API Response -> Network error: {str(e)}")
            raise NetworkError(f"Network communication failure: {str(e)}")
        except Exception as e:
            logger.error(f"API Response -> Unexpected error: {str(e)}")
            raise BinanceClientError(
                f"An unexpected API error occurred: {str(e)}"
            )

    def get_account_info(self) -> Dict[str, Any]:
        """Retrieves futures account information.

        Returns:
            Dict: The raw API account information.

        Raises:
            BinanceClientError: For Binance-specific API errors.
            NetworkError: For connection or timeout failures.
        """
        logger.info("API Request -> futures_account")
        try:
            response = self.client.futures_account()
            logger.info("API Response -> futures_account success")
            return response
        except BinanceAPIException as e:
            logger.error(
                f"API Response -> Binance API Error: code={e.code}, message={e.message}"
            )
            raise BinanceClientError(
                f"Binance API error (code={e.code}): {e.message}"
            )
        except requests.exceptions.RequestException as e:
            logger.error(f"API Response -> Network error: {str(e)}")
            raise NetworkError(f"Network communication failure: {str(e)}")
        except Exception as e:
            logger.error(f"API Response -> Unexpected error: {str(e)}")
            raise BinanceClientError(
                f"An unexpected API error occurred: {str(e)}"
            )

    def get_orders_history(self, symbol: str) -> List[Dict[str, Any]]:
        """Retrieves all order history for a specific symbol.

        Args:
            symbol: Ticker symbol (e.g. BTCUSDT)

        Returns:
            List[Dict]: The raw list of past orders.

        Raises:
            BinanceClientError: For Binance-specific API errors.
            NetworkError: For connection or timeout failures.
        """
        logger.info(f"API Request -> futures_get_all_orders with symbol: {symbol}")
        try:
            response = self.client.futures_get_all_orders(symbol=symbol)
            logger.info(
                f"API Response -> futures_get_all_orders success, count: {len(response)}"
            )
            return response
        except BinanceAPIException as e:
            logger.error(
                f"API Response -> Binance API Error: code={e.code}, message={e.message}"
            )
            raise BinanceClientError(
                f"Binance API error (code={e.code}): {e.message}"
            )
        except requests.exceptions.RequestException as e:
            logger.error(f"API Response -> Network error: {str(e)}")
            raise NetworkError(f"Network communication failure: {str(e)}")
        except Exception as e:
            logger.error(f"API Response -> Unexpected error: {str(e)}")
            raise BinanceClientError(
                f"An unexpected API error occurred: {str(e)}"
            )
