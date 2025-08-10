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


class CombinedAnalysis(BaseModel):
    """Combined RSI and MACD analysis."""
    rsi_analysis: RSIAnalysis = Field(..., description="RSI analysis results")
    macd_analysis: MACDAnalysis = Field(..., description="MACD analysis results")
    combined_signal: SignalType = Field(..., description="Combined trading signal")
    signal_strength: str = Field(..., description="Signal strength description")
    confidence_score: float = Field(..., description="Confidence score (0-100)")


class CryptoAnalysis(BaseModel):
    """Complete cryptocurrency analysis."""
    symbol: str = Field(..., description="Cryptocurrency symbol")
    timeframe: Timeframe = Field(..., description="Analysis timeframe")
    rsi_analysis: RSIAnalysis = Field(..., description="RSI analysis results")
    macd_analysis: MACDAnalysis = Field(..., description="MACD analysis results")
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
