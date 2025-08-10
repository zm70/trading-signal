"""
Tests for the analysis service.
"""
import pytest
from app.services.analysis_service import AnalysisService
from app.models.crypto import SignalType


class TestAnalysisService:
    """Test cases for AnalysisService."""
    
    @pytest.fixture
    def analysis_service(self):
        """Create AnalysisService instance for testing."""
        return AnalysisService()
    
    @pytest.fixture
    def sample_prices(self):
        """Sample price data for testing."""
        return [100.0, 101.0, 99.0, 102.0, 98.0, 103.0, 97.0, 104.0, 
                96.0, 105.0, 95.0, 106.0, 94.0, 107.0, 93.0, 108.0]
    
    def test_calculate_rsi(self, analysis_service, sample_prices):
        """Test RSI calculation."""
        rsi_value = analysis_service.calculate_rsi(sample_prices)
        assert isinstance(rsi_value, float)
        assert 0 <= rsi_value <= 100
    
    def test_calculate_rsi_insufficient_data(self, analysis_service):
        """Test RSI calculation with insufficient data."""
        with pytest.raises(ValueError, match="Insufficient data"):
            analysis_service.calculate_rsi([1.0, 2.0, 3.0])
    
    def test_calculate_rsi_empty_data(self, analysis_service):
        """Test RSI calculation with empty data."""
        with pytest.raises(ValueError, match="Price list cannot be empty"):
            analysis_service.calculate_rsi([])
    
    def test_generate_buy_signal(self, analysis_service):
        """Test buy signal generation."""
        analysis = analysis_service.generate_signal(25.0)
        assert analysis.signal == SignalType.BUY
        assert "Buy signal" in analysis.signal_text
        assert analysis.oversold is True
        assert analysis.overbought is False
    
    def test_generate_sell_signal(self, analysis_service):
        """Test sell signal generation."""
        analysis = analysis_service.generate_signal(75.0)
        assert analysis.signal == SignalType.SELL
        assert "Sell signal" in analysis.signal_text
        assert analysis.oversold is False
        assert analysis.overbought is True
    
    def test_generate_hold_signal(self, analysis_service):
        """Test hold signal generation."""
        analysis = analysis_service.generate_signal(50.0)
        assert analysis.signal == SignalType.HOLD
        assert "Hold" in analysis.signal_text
        assert analysis.oversold is False
        assert analysis.overbought is False
    
    def test_get_signal_color(self, analysis_service):
        """Test signal color mapping."""
        assert analysis_service.get_signal_color(SignalType.BUY) == "success"
        assert analysis_service.get_signal_color(SignalType.SELL) == "danger"
        assert analysis_service.get_signal_color(SignalType.HOLD) == "warning"
    
    def test_get_signal_icon(self, analysis_service):
        """Test signal icon mapping."""
        assert analysis_service.get_signal_icon(SignalType.BUY) == "arrow-up"
        assert analysis_service.get_signal_icon(SignalType.SELL) == "arrow-down"
        assert analysis_service.get_signal_icon(SignalType.HOLD) == "minus"
