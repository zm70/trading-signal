"""
Configuration settings for the Crypto Prediction App.
"""
from pydantic_settings import BaseSettings
from typing import List, Optional
import os


class Settings(BaseSettings):
    """Application settings."""
    
    # App settings
    app_name: str = "Crypto Prediction App"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # API settings
    api_prefix: str = "/api/v1"
    cors_origins: List[str] = ["*"]
    
    # Binance API settings
    binance_base_url: str = "https://api.binance.com/api/v3"
    binance_timeout: int = 30
    
    # Trading settings
    default_timeframe: str = "1h"
    default_limit: int = 100
    rsi_window: int = 14
    rsi_oversold_threshold: float = 30.0
    rsi_overbought_threshold: float = 70.0
    
    # MACD settings
    macd_fast_period: int = 12
    macd_slow_period: int = 26
    macd_signal_period: int = 9
    macd_buy_threshold: float = 0.0
    macd_sell_threshold: float = 0.0
    
    # Moving Average settings
    sma_short_period: int = 20
    sma_long_period: int = 50
    ema_short_period: int = 12
    ema_long_period: int = 26
    
    # Supported timeframes
    supported_timeframes: List[str] = ["1m", "5m", "15m", "1h", "4h", "1d"]
    
    # Popular cryptocurrencies
    popular_cryptos: List[str] = [
        "BTC", "ETH", "BNB", "ADA", "SOL", "DOT", "MATIC", "LINK", 
        "UNI", "AVAX", "ATOM", "LTC", "BCH", "XRP", "DOGE", "SHIB",
        "TRX", "ETC", "FIL", "NEAR", "ALGO", "VET", "MANA", "SAND"
    ]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
