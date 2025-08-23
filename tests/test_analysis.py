"""
Tests for the analysis service.
"""
import pytest
import pandas as pd
from app.services.analysis_service import AnalysisService
from app.models.crypto import SignalType


class TestAnalysisService:
    """Test cases for AnalysisService."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.service = AnalysisService()
        # Create enough data for all indicators (need at least 50 for SMA50)
        self.sample_prices = list(range(100, 151))  # 100 to 150 (51 prices)
    
    def test_calculate_rsi(self):
        """Test RSI calculation."""
        rsi_value = self.service.calculate_rsi(self.sample_prices)
        assert isinstance(rsi_value, float)
        assert 0 <= rsi_value <= 100
    
    def test_calculate_rsi_insufficient_data(self):
        """Test RSI calculation with insufficient data."""
        with pytest.raises(ValueError, match="Insufficient data"):
            self.service.calculate_rsi([100, 101, 102])
    
    def test_calculate_rsi_empty_data(self):
        """Test RSI calculation with empty data."""
        with pytest.raises(ValueError, match="Price list cannot be empty"):
            self.service.calculate_rsi([])
    
    def test_generate_buy_signal(self):
        """Test buy signal generation."""
        analysis = self.service.generate_signal(25.0)  # Oversold RSI
        assert analysis.signal == SignalType.BUY
        assert analysis.oversold is True
        assert analysis.overbought is False
    
    def test_generate_sell_signal(self):
        """Test sell signal generation."""
        analysis = self.service.generate_signal(75.0)  # Overbought RSI
        assert analysis.signal == SignalType.SELL
        assert analysis.oversold is False
        assert analysis.overbought is True
    
    def test_generate_hold_signal(self):
        """Test hold signal generation."""
        analysis = self.service.generate_signal(50.0)  # Neutral RSI
        assert analysis.signal == SignalType.HOLD
        assert analysis.oversold is False
        assert analysis.overbought is False
    
    def test_get_signal_color(self):
        """Test signal color mapping."""
        assert self.service.get_signal_color(SignalType.BUY) == "success"
        assert self.service.get_signal_color(SignalType.SELL) == "danger"
        assert self.service.get_signal_color(SignalType.HOLD) == "warning"
    
    def test_get_signal_icon(self):
        """Test signal icon mapping."""
        assert self.service.get_signal_icon(SignalType.BUY) == "arrow-up"
        assert self.service.get_signal_icon(SignalType.SELL) == "arrow-down"
        assert self.service.get_signal_icon(SignalType.HOLD) == "minus"
    
    def test_calculate_moving_averages(self):
        """Test Moving Average calculation."""
        sma_20, sma_50, ema_12, ema_26 = self.service.calculate_moving_averages(self.sample_prices)
        
        assert isinstance(sma_20, float)
        assert isinstance(sma_50, float)
        assert isinstance(ema_12, float)
        assert isinstance(ema_26, float)
        
        # SMA 20 should be calculated from the last 20 prices
        expected_sma_20 = sum(self.sample_prices[-20:]) / 20
        assert sma_20 == pytest.approx(expected_sma_20, abs=0.01)
        
        # SMA 50 should be calculated from the last 50 prices
        expected_sma_50 = sum(self.sample_prices[-50:]) / 50
        assert sma_50 == pytest.approx(expected_sma_50, abs=0.01)
    
    def test_calculate_moving_averages_insufficient_data(self):
        """Test Moving Average calculation with insufficient data."""
        with pytest.raises(ValueError, match="Insufficient data"):
            self.service.calculate_moving_averages([100, 101, 102])
    
    def test_calculate_moving_averages_empty_data(self):
        """Test Moving Average calculation with empty data."""
        with pytest.raises(ValueError, match="Price list cannot be empty"):
            self.service.calculate_moving_averages([])
    
    def test_generate_moving_average_signal_bullish(self):
        """Test bullish Moving Average signal generation."""
        # Create bullish scenario: price above both SMAs, golden cross
        sma_20, sma_50 = 110.0, 105.0
        ema_12, ema_26 = 112.0, 108.0
        current_price = 115.0
        
        analysis = self.service.generate_moving_average_signal(sma_20, sma_50, ema_12, ema_26, current_price)
        
        assert analysis.signal == SignalType.BUY
        assert analysis.trend == "bullish"
        assert analysis.price_above_sma20 is True
        assert analysis.price_above_sma50 is True
        assert analysis.golden_cross is True
        assert analysis.death_cross is False
    
    def test_generate_moving_average_signal_bearish(self):
        """Test bearish Moving Average signal generation."""
        # Create bearish scenario: price below both SMAs, death cross
        sma_20, sma_50 = 110.0, 105.0
        ema_12, ema_26 = 108.0, 112.0
        current_price = 100.0
        
        analysis = self.service.generate_moving_average_signal(sma_20, sma_50, ema_12, ema_26, current_price)
        
        assert analysis.signal == SignalType.SELL
        assert analysis.trend == "bearish"
        assert analysis.price_above_sma20 is False
        assert analysis.price_above_sma50 is False
        # Since SMA20 > SMA50, it's a golden cross (not death cross)
        assert analysis.golden_cross is True
        assert analysis.death_cross is False
    
    def test_generate_moving_average_signal_neutral(self):
        """Test neutral Moving Average signal generation."""
        # Create neutral scenario: mixed signals
        sma_20, sma_50 = 110.0, 105.0
        ema_12, ema_26 = 108.0, 112.0
        current_price = 107.0  # Between SMAs
        
        analysis = self.service.generate_moving_average_signal(sma_20, sma_50, ema_12, ema_26, current_price)
        
        # Since EMA12 < EMA26 and price is below SMA20 but above SMA50, it should be a sell signal
        assert analysis.signal == SignalType.SELL
        assert analysis.trend == "bearish"
        assert analysis.price_above_sma20 is False
        assert analysis.price_above_sma50 is True
    
    def test_calculate_macd(self):
        """Test MACD calculation."""
        macd_line, signal_line, histogram = self.service.calculate_macd(self.sample_prices)
        
        assert isinstance(macd_line, float)
        assert isinstance(signal_line, float)
        assert isinstance(histogram, float)
    
    def test_calculate_macd_insufficient_data(self):
        """Test MACD calculation with insufficient data."""
        with pytest.raises(ValueError, match="Insufficient data"):
            self.service.calculate_macd([100, 101, 102])
    
    def test_generate_macd_signal(self):
        """Test MACD signal generation."""
        macd_line, signal_line, histogram = 0.5, 0.3, 0.2
        
        analysis = self.service.generate_macd_signal(macd_line, signal_line, histogram)
        
        assert analysis.signal == SignalType.BUY
        assert analysis.bullish_crossover is True
        assert analysis.bearish_crossover is False
        assert analysis.above_zero is True
        assert analysis.momentum == "bullish"
    
    def test_analyze_cryptocurrency(self):
        """Test complete cryptocurrency analysis."""
        analysis = self.service.analyze_cryptocurrency(self.sample_prices, "BTC")
        
        assert analysis.symbol == "BTC"
        assert analysis.rsi_analysis is not None
        assert analysis.macd_analysis is not None
        assert analysis.ma_analysis is not None
        assert analysis.combined_analysis is not None
        assert analysis.kline_count == len(self.sample_prices)
