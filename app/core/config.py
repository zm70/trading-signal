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
    
    # Fundamental analysis settings
    fundamental_analysis_enabled: bool = True
    coingecko_api_timeout: int = 30
    cryptopanic_api_timeout: int = 30
    social_metrics_enabled: bool = True
    on_chain_metrics_enabled: bool = True
    
    # Analysis weights (technical vs fundamental)
    technical_analysis_weight: float = 0.6
    fundamental_analysis_weight: float = 0.4
    
    # Fundamental scoring thresholds
    fundamental_score_strong_buy: float = 70.0
    fundamental_score_buy: float = 55.0
    fundamental_score_hold: float = 45.0
    fundamental_score_sell: float = 30.0
    
    # News sentiment settings
    news_analysis_enabled: bool = True
    news_articles_limit: int = 20
    sentiment_threshold_positive: float = 0.1
    sentiment_threshold_negative: float = -0.1
    
    # Social metrics thresholds
    social_twitter_followers_threshold: int = 1000000
    social_github_activity_high: str = "High"
    
    # On-chain metrics thresholds
    onchain_active_addresses_threshold: int = 100000
    onchain_transaction_count_threshold: int = 100000
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
