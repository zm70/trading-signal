"""
Service for fetching cryptocurrency data from Binance API.
"""
import httpx
import logging
from typing import List, Optional
from app.core.config import settings
from app.models.crypto import KlineData, Timeframe
from app.core.exceptions import BinanceAPIError, SymbolNotFoundError

logger = logging.getLogger(__name__)


class BinanceService:
    """Service for interacting with Binance API."""
    
    def __init__(self):
        self.base_url = settings.binance_base_url
        self.timeout = settings.binance_timeout
        self.client = httpx.AsyncClient(timeout=self.timeout)
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.aclose()
    
    async def get_klines(
        self, 
        symbol: str, 
        interval: Timeframe = Timeframe.ONE_HOUR,
        limit: int = 100
    ) -> List[KlineData]:
        """
        Fetch kline/candlestick data from Binance.
        
        Args:
            symbol: Trading pair symbol (e.g., 'BTCUSDT')
            interval: Timeframe interval
            limit: Number of klines to fetch
            
        Returns:
            List of KlineData objects
            
        Raises:
            BinanceAPIError: If API request fails
            SymbolNotFoundError: If symbol is not found
        """
        try:
            url = f"{self.base_url}/klines"
            params = {
                "symbol": symbol.upper(),
                "interval": interval.value,
                "limit": limit
            }
            
            logger.info(f"Fetching klines for {symbol} with interval {interval.value}")
            response = await self.client.get(url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                klines = []
                
                for kline in data:
                    kline_data = KlineData(
                        open_time=kline[0],
                        open_price=kline[1],
                        high_price=kline[2],
                        low_price=kline[3],
                        close_price=kline[4],
                        volume=kline[5],
                        close_time=kline[6]
                    )
                    klines.append(kline_data)
                
                logger.info(f"Successfully fetched {len(klines)} klines for {symbol}")
                return klines
                
            elif response.status_code == 400:
                error_msg = response.json().get('msg', 'Symbol not found')
                logger.error(f"Symbol not found: {symbol} - {error_msg}")
                raise SymbolNotFoundError(f"Symbol {symbol} not found: {error_msg}")
            else:
                error_msg = f"Binance API error: {response.status_code}"
                logger.error(error_msg)
                raise BinanceAPIError(error_msg)
                
        except httpx.RequestError as e:
            error_msg = f"Request error: {str(e)}"
            logger.error(error_msg)
            raise BinanceAPIError(error_msg)
        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            logger.error(error_msg)
            raise BinanceAPIError(error_msg)
    
    async def get_close_prices(
        self, 
        symbol: str, 
        interval: Timeframe = Timeframe.ONE_HOUR,
        limit: int = 100
    ) -> List[float]:
        """
        Get only close prices for RSI calculation.
        
        Args:
            symbol: Trading pair symbol
            interval: Timeframe interval
            limit: Number of prices to fetch
            
        Returns:
            List of close prices
        """
        klines = await self.get_klines(symbol, interval, limit)
        return [kline.close_price for kline in klines]
    
    async def validate_symbol(self, symbol: str) -> bool:
        """
        Validate if a symbol exists on Binance.
        
        Args:
            symbol: Trading pair symbol
            
        Returns:
            True if symbol exists, False otherwise
        """
        try:
            url = f"{self.base_url}/exchangeInfo"
            response = await self.client.get(url)
            
            if response.status_code == 200:
                data = response.json()
                symbols = [s['symbol'] for s in data.get('symbols', [])]
                return symbol.upper() in symbols
            return False
            
        except Exception as e:
            logger.error(f"Error validating symbol {symbol}: {str(e)}")
            return False

    async def get_current_price(self, symbol: str) -> Optional[float]:
        """
        Get current real-time price for a symbol.
        
        Args:
            symbol: Trading pair symbol (e.g., 'BTCUSDT')
            
        Returns:
            Current price as float, or None if failed
        """
        try:
            url = f"{self.base_url}/ticker/price"
            params = {"symbol": symbol.upper()}
            
            logger.info(f"Fetching current price for {symbol}")
            response = await self.client.get(url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                price = float(data.get('price', 0))
                logger.info(f"Current price for {symbol}: {price}")
                return price
            else:
                logger.error(f"Failed to get price for {symbol}: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error getting current price for {symbol}: {str(e)}")
            return None

    async def get_multiple_prices(self, symbols: List[str]) -> dict:
        """
        Get current prices for multiple symbols at once.
        
        Args:
            symbols: List of trading pair symbols
            
        Returns:
            Dictionary mapping symbols to their current prices
        """
        try:
            url = f"{self.base_url}/ticker/price"
            response = await self.client.get(url)
            
            if response.status_code == 200:
                data = response.json()
                prices = {}
                
                for item in data:
                    symbol = item.get('symbol', '')
                    if symbol in symbols:
                        prices[symbol] = float(item.get('price', 0))
                
                logger.info(f"Successfully fetched prices for {len(prices)} symbols")
                return prices
            else:
                logger.error(f"Failed to get prices: {response.status_code}")
                return {}
                
        except Exception as e:
            logger.error(f"Error getting multiple prices: {str(e)}")
            return {}
