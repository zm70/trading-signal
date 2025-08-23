"""
Pydantic models for cryptocurrency data and trading signals.
"""
from pydantic import BaseModel, Field, validator
from typing import List, Optional
from enum import Enum
from datetime import datetime


class Timeframe(str, Enum):
    """Supported timeframes for analysis."""
    ONE_MINUTE = "1m"
    FIVE_MINUTES = "5m"
    FIFTEEN_MINUTES = "15m"
    ONE_HOUR = "1h"
    FOUR_HOURS = "4h"
    ONE_DAY = "1d"


class SignalType(str, Enum):
    """Trading signal types."""
    BUY = "buy"
    SELL = "sell"
    HOLD = "hold"


class KlineData(BaseModel):
    """Binance kline/candlestick data."""
    open_time: int = Field(..., description="Open time timestamp")
    open_price: float = Field(..., description="Open price")
    high_price: float = Field(..., description="High price")
    low_price: float = Field(..., description="Low price")
    close_price: float = Field(..., description="Close price")
    volume: float = Field(..., description="Volume")
    close_time: int = Field(..., description="Close time timestamp")
    
    @validator('open_price', 'high_price', 'low_price', 'close_price', 'volume', pre=True)
    def convert_to_float(cls, v):
        """Convert string values to float."""
        return float(v) if isinstance(v, str) else v


class RSIAnalysis(BaseModel):
    """RSI analysis results."""
    value: float = Field(..., description="RSI value")
    signal: SignalType = Field(..., description="Trading signal")
    signal_text: str = Field(..., description="Human readable signal")
    oversold: bool = Field(..., description="Whether price is oversold")
    overbought: bool = Field(..., description="Whether price is overbought")
    
    @validator('oversold', 'overbought', pre=True)
    def set_oversold_overbought(cls, v, values):
        """Set oversold and overbought flags based on RSI value."""
        rsi_value = values.get('value')
        if rsi_value is not None:
            if values.get('field') == 'oversold':
                return rsi_value < 30
            elif values.get('field') == 'overbought':
                return rsi_value > 70
        return v


class MACDAnalysis(BaseModel):
    """MACD analysis results."""
    macd_line: float = Field(..., description="MACD line value")
    signal_line: float = Field(..., description="Signal line value")
    histogram: float = Field(..., description="MACD histogram value")
    signal: SignalType = Field(..., description="Trading signal")
    signal_text: str = Field(..., description="Human readable signal")
    bullish_crossover: bool = Field(..., description="Whether MACD crossed above signal line")
    bearish_crossover: bool = Field(..., description="Whether MACD crossed below signal line")
    above_zero: bool = Field(..., description="Whether MACD is above zero line")
    momentum: str = Field(..., description="Momentum description (bullish/bearish/neutral)")


class MovingAverageAnalysis(BaseModel):
    """Moving Average analysis results."""
    sma_20: float = Field(..., description="Simple Moving Average 20-period")
    sma_50: float = Field(..., description="Simple Moving Average 50-period")
    ema_12: float = Field(..., description="Exponential Moving Average 12-period")
    ema_26: float = Field(..., description="Exponential Moving Average 26-period")
    current_price: float = Field(..., description="Current price")
    signal: SignalType = Field(..., description="Trading signal")
    signal_text: str = Field(..., description="Human readable signal")
    price_above_sma20: bool = Field(..., description="Whether price is above SMA 20")
    price_above_sma50: bool = Field(..., description="Whether price is above SMA 50")
    sma20_above_sma50: bool = Field(..., description="Whether SMA 20 is above SMA 50")
    golden_cross: bool = Field(..., description="Whether golden cross occurred (SMA 20 above SMA 50)")
    death_cross: bool = Field(..., description="Whether death cross occurred (SMA 20 below SMA 50)")
    trend: str = Field(..., description="Trend description (bullish/bearish/neutral)")


class CombinedAnalysis(BaseModel):
    """Combined RSI, MACD, and Moving Average analysis."""
    rsi_analysis: RSIAnalysis = Field(..., description="RSI analysis results")
    macd_analysis: MACDAnalysis = Field(..., description="MACD analysis results")
    ma_analysis: MovingAverageAnalysis = Field(..., description="Moving Average analysis results")
    combined_signal: SignalType = Field(..., description="Combined trading signal")
    signal_strength: str = Field(..., description="Signal strength description")
    confidence_score: float = Field(..., description="Confidence score (0-100)")


class FundamentalData(BaseModel):
    """Fundamental data from various sources."""
    market_cap: Optional[float] = Field(None, description="Market capitalization in USD")
    volume_24h: Optional[float] = Field(None, description="24-hour trading volume")
    circulating_supply: Optional[float] = Field(None, description="Circulating supply")
    total_supply: Optional[float] = Field(None, description="Total supply")
    max_supply: Optional[float] = Field(None, description="Maximum supply")
    price_change_24h: Optional[float] = Field(None, description="24-hour price change percentage")
    price_change_7d: Optional[float] = Field(None, description="7-day price change percentage")
    price_change_30d: Optional[float] = Field(None, description="30-day price change percentage")
    dominance: Optional[float] = Field(None, description="Market dominance percentage")
    rank: Optional[int] = Field(None, description="Market rank")
    last_updated: Optional[datetime] = Field(None, description="Last updated timestamp")


class NewsSentiment(BaseModel):
    """News sentiment analysis data."""
    sentiment_score: float = Field(..., description="Sentiment score (-1 to 1)")
    sentiment_label: str = Field(..., description="Sentiment label (positive/negative/neutral)")
    news_count: int = Field(..., description="Number of news articles analyzed")
    positive_news: int = Field(..., description="Number of positive news articles")
    negative_news: int = Field(..., description="Number of negative news articles")
    neutral_news: int = Field(..., description="Number of neutral news articles")
    last_updated: Optional[datetime] = Field(None, description="Last updated timestamp")


class SocialMetrics(BaseModel):
    """Social media metrics and sentiment."""
    twitter_followers: Optional[int] = Field(None, description="Twitter followers count")
    twitter_sentiment: Optional[float] = Field(None, description="Twitter sentiment score")
    reddit_subscribers: Optional[int] = Field(None, description="Reddit community subscribers")
    reddit_sentiment: Optional[float] = Field(None, description="Reddit sentiment score")
    telegram_members: Optional[int] = Field(None, description="Telegram channel members")
    github_activity: Optional[str] = Field(None, description="GitHub activity level")
    last_updated: Optional[datetime] = Field(None, description="Last updated timestamp")


class OnChainMetrics(BaseModel):
    """On-chain blockchain metrics."""
    active_addresses: Optional[int] = Field(None, description="Active addresses count")
    transaction_count: Optional[int] = Field(None, description="Transaction count")
    network_hash_rate: Optional[float] = Field(None, description="Network hash rate")
    staking_ratio: Optional[float] = Field(None, description="Staking ratio percentage")
    defi_tvl: Optional[float] = Field(None, description="DeFi Total Value Locked")
    last_updated: Optional[datetime] = Field(None, description="Last updated timestamp")


class FundamentalAnalysis(BaseModel):
    """Comprehensive fundamental analysis results."""
    fundamental_data: FundamentalData = Field(..., description="Basic fundamental data")
    news_sentiment: Optional[NewsSentiment] = Field(None, description="News sentiment analysis")
    social_metrics: Optional[SocialMetrics] = Field(None, description="Social media metrics")
    on_chain_metrics: Optional[OnChainMetrics] = Field(None, description="On-chain metrics")
    overall_score: float = Field(..., description="Overall fundamental score (0-100)")
    signal: SignalType = Field(..., description="Fundamental trading signal")
    signal_text: str = Field(..., description="Human readable fundamental signal")
    confidence_score: float = Field(..., description="Confidence score (0-100)")
    last_updated: datetime = Field(..., description="Last updated timestamp")


class EnhancedCombinedAnalysis(BaseModel):
    """Enhanced combined analysis including fundamental factors."""
    technical_analysis: CombinedAnalysis = Field(..., description="Technical analysis results")
    fundamental_analysis: FundamentalAnalysis = Field(..., description="Fundamental analysis results")
    combined_signal: SignalType = Field(..., description="Combined technical and fundamental signal")
    signal_strength: str = Field(..., description="Signal strength description")
    technical_weight: float = Field(0.6, description="Weight given to technical analysis (0-1)")
    fundamental_weight: float = Field(0.4, description="Weight given to fundamental analysis (0-1)")
    overall_confidence: float = Field(..., description="Overall confidence score (0-100)")
    recommendation: str = Field(..., description="Final trading recommendation")
    last_updated: datetime = Field(..., description="Last updated timestamp")


class CryptoAnalysis(BaseModel):
    """Complete cryptocurrency analysis."""
    symbol: str = Field(..., description="Cryptocurrency symbol")
    timeframe: Timeframe = Field(..., description="Analysis timeframe")
    rsi_analysis: RSIAnalysis = Field(..., description="RSI analysis results")
    macd_analysis: MACDAnalysis = Field(..., description="MACD analysis results")
    ma_analysis: MovingAverageAnalysis = Field(..., description="Moving Average analysis results")
    combined_analysis: CombinedAnalysis = Field(..., description="Combined analysis results")
    kline_count: int = Field(..., description="Number of klines analyzed")
    last_updated: datetime = Field(default_factory=datetime.utcnow, description="Last update time")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class SearchResult(BaseModel):
    """Search result for cryptocurrencies."""
    symbol: str = Field(..., description="Cryptocurrency symbol")
    is_popular: bool = Field(..., description="Whether it's in popular list")
    has_data: bool = Field(..., description="Whether data is available")


class TimeframeAnalysis(BaseModel):
    """Analysis for a specific timeframe."""
    timeframe: Timeframe = Field(..., description="Timeframe")
    rsi_value: float = Field(..., description="RSI value")
    signal: SignalType = Field(..., description="Trading signal")
    signal_strength: str = Field(..., description="Signal strength description")
