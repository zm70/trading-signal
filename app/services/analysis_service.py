"""
Service for technical analysis calculations.
"""
import pandas as pd
import ta
import logging
from typing import List
from app.models.crypto import RSIAnalysis, MACDAnalysis, CombinedAnalysis, SignalType, Timeframe, CryptoAnalysis
from app.core.config import settings

logger = logging.getLogger(__name__)


class AnalysisService:
    """Service for technical analysis calculations."""
    
    def __init__(self):
        self.rsi_window = settings.rsi_window
        self.oversold_threshold = settings.rsi_oversold_threshold
        self.overbought_threshold = settings.rsi_overbought_threshold
        
        # MACD configuration
        self.macd_fast_period = settings.macd_fast_period
        self.macd_slow_period = settings.macd_slow_period
        self.macd_signal_period = settings.macd_signal_period
        self.macd_buy_threshold = settings.macd_buy_threshold
        self.macd_sell_threshold = settings.macd_sell_threshold
    
    def calculate_rsi(self, prices: List[float], window: int = None) -> float:
        """
        Calculate RSI (Relative Strength Index).
        
        Args:
            prices: List of close prices
            window: RSI calculation window (default from config)
            
        Returns:
            RSI value as float
            
        Raises:
            ValueError: If insufficient data for calculation
        """
        if not prices:
            raise ValueError("Price list cannot be empty")
        
        if len(prices) < (window or self.rsi_window):
            raise ValueError(f"Insufficient data. Need at least {window or self.rsi_window} prices")
        
        try:
            series = pd.Series(prices)
            rsi_indicator = ta.momentum.RSIIndicator(series, window=window or self.rsi_window)
            rsi_value = rsi_indicator.rsi().iloc[-1]
            
            # Handle NaN values
            if pd.isna(rsi_value):
                logger.warning("RSI calculation resulted in NaN, using last valid value")
                rsi_values = rsi_indicator.rsi()
                rsi_value = rsi_values.dropna().iloc[-1] if not rsi_values.dropna().empty else 50.0
            
            logger.info(f"RSI calculated: {rsi_value:.2f}")
            return float(rsi_value)
            
        except Exception as e:
            logger.error(f"Error calculating RSI: {str(e)}")
            raise
    
    def calculate_macd(self, prices: List[float]) -> tuple:
        """
        Calculate MACD (Moving Average Convergence Divergence).
        
        Args:
            prices: List of close prices
            
        Returns:
            Tuple of (macd_line, signal_line, histogram)
            
        Raises:
            ValueError: If insufficient data for calculation
        """
        if not prices:
            raise ValueError("Price list cannot be empty")
        
        min_required = max(self.macd_slow_period, self.macd_fast_period) + self.macd_signal_period
        if len(prices) < min_required:
            raise ValueError(f"Insufficient data. Need at least {min_required} prices")
        
        try:
            series = pd.Series(prices)
            macd_indicator = ta.trend.MACD(
                series, 
                window_fast=self.macd_fast_period,
                window_slow=self.macd_slow_period,
                window_sign=self.macd_signal_period
            )
            
            macd_line = macd_indicator.macd().iloc[-1]
            signal_line = macd_indicator.macd_signal().iloc[-1]
            histogram = macd_indicator.macd_diff().iloc[-1]
            
            # Handle NaN values
            if pd.isna(macd_line) or pd.isna(signal_line) or pd.isna(histogram):
                logger.warning("MACD calculation resulted in NaN, using last valid values")
                macd_values = macd_indicator.macd().dropna()
                signal_values = macd_indicator.macd_signal().dropna()
                hist_values = macd_indicator.macd_diff().dropna()
                
                if not macd_values.empty and not signal_values.empty and not hist_values.empty:
                    macd_line = macd_values.iloc[-1]
                    signal_line = signal_values.iloc[-1]
                    histogram = hist_values.iloc[-1]
                else:
                    # Fallback values
                    macd_line = 0.0
                    signal_line = 0.0
                    histogram = 0.0
            
            logger.info(f"MACD calculated: MACD={macd_line:.4f}, Signal={signal_line:.4f}, Histogram={histogram:.4f}")
            return float(macd_line), float(signal_line), float(histogram)
            
        except Exception as e:
            logger.error(f"Error calculating MACD: {str(e)}")
            raise
    
    def generate_signal(self, rsi_value: float) -> RSIAnalysis:
        """
        Generate trading signal based on RSI value.
        
        Args:
            rsi_value: Calculated RSI value
            
        Returns:
            RSIAnalysis object with signal information
        """
        try:
            if rsi_value < self.oversold_threshold:
                signal = SignalType.BUY
                signal_text = f"Buy signal (RSI oversold: {rsi_value:.2f})"
            elif rsi_value > self.overbought_threshold:
                signal = SignalType.SELL
                signal_text = f"Sell signal (RSI overbought: {rsi_value:.2f})"
            else:
                signal = SignalType.HOLD
                signal_text = f"Hold (RSI neutral: {rsi_value:.2f})"
            
            analysis = RSIAnalysis(
                value=rsi_value,
                signal=signal,
                signal_text=signal_text,
                oversold=rsi_value < self.oversold_threshold,
                overbought=rsi_value > self.overbought_threshold
            )
            
            logger.info(f"Signal generated: {signal.value} - {signal_text}")
            return analysis
            
        except Exception as e:
            logger.error(f"Error generating signal: {str(e)}")
            raise
    
    def generate_macd_signal(self, macd_line: float, signal_line: float, histogram: float) -> MACDAnalysis:
        """
        Generate trading signal based on MACD values.
        
        Args:
            macd_line: MACD line value
            signal_line: Signal line value
            histogram: MACD histogram value
            
        Returns:
            MACDAnalysis object with signal information
        """
        try:
            # Determine signal based on MACD analysis
            if macd_line > signal_line and histogram > 0:
                signal = SignalType.BUY
                signal_text = f"Buy signal (MACD above signal, positive histogram: {histogram:.4f})"
            elif macd_line < signal_line and histogram < 0:
                signal = SignalType.SELL
                signal_text = f"Sell signal (MACD below signal, negative histogram: {histogram:.4f})"
            else:
                signal = SignalType.HOLD
                signal_text = f"Hold (MACD neutral: {histogram:.4f})"
            
            # Determine momentum
            if histogram > 0 and macd_line > 0:
                momentum = "bullish"
            elif histogram < 0 and macd_line < 0:
                momentum = "bearish"
            else:
                momentum = "neutral"
            
            analysis = MACDAnalysis(
                macd_line=macd_line,
                signal_line=signal_line,
                histogram=histogram,
                signal=signal,
                signal_text=signal_text,
                bullish_crossover=macd_line > signal_line,
                bearish_crossover=macd_line < signal_line,
                above_zero=macd_line > 0,
                momentum=momentum
            )
            
            logger.info(f"MACD signal generated: {signal.value} - {signal_text}")
            return analysis
            
        except Exception as e:
            logger.error(f"Error generating MACD signal: {str(e)}")
            raise
    
    def generate_combined_analysis(self, rsi_analysis: RSIAnalysis, macd_analysis: MACDAnalysis) -> CombinedAnalysis:
        """
        Generate combined analysis from RSI and MACD.
        
        Args:
            rsi_analysis: RSI analysis results
            macd_analysis: MACD analysis results
            
        Returns:
            CombinedAnalysis object
        """
        try:
            # Determine combined signal
            rsi_signal = rsi_analysis.signal
            macd_signal = macd_analysis.signal
            
            # Calculate confidence score
            confidence_score = 0.0
            
            # RSI contribution (40%)
            if rsi_signal == SignalType.BUY:
                confidence_score += 40
            elif rsi_signal == SignalType.SELL:
                confidence_score += 40
            else:
                confidence_score += 20
            
            # MACD contribution (40%)
            if macd_signal == SignalType.BUY:
                confidence_score += 40
            elif macd_signal == SignalType.SELL:
                confidence_score += 40
            else:
                confidence_score += 20
            
            # Momentum alignment (20%)
            if (rsi_signal == SignalType.BUY and macd_analysis.momentum == "bullish") or \
               (rsi_signal == SignalType.SELL and macd_analysis.momentum == "bearish"):
                confidence_score += 20
            
            # Determine combined signal
            if confidence_score >= 70:
                if rsi_signal == SignalType.BUY and macd_signal == SignalType.BUY:
                    combined_signal = SignalType.BUY
                    signal_strength = "Strong Buy"
                elif rsi_signal == SignalType.SELL and macd_signal == SignalType.SELL:
                    combined_signal = SignalType.SELL
                    signal_strength = "Strong Sell"
                else:
                    combined_signal = rsi_signal if rsi_signal != SignalType.HOLD else macd_signal
                    signal_strength = "Moderate"
            elif confidence_score >= 50:
                combined_signal = rsi_signal if rsi_signal != SignalType.HOLD else macd_signal
                signal_strength = "Weak"
            else:
                combined_signal = SignalType.HOLD
                signal_strength = "Neutral"
            
            analysis = CombinedAnalysis(
                rsi_analysis=rsi_analysis,
                macd_analysis=macd_analysis,
                combined_signal=combined_signal,
                signal_strength=signal_strength,
                confidence_score=confidence_score
            )
            
            logger.info(f"Combined analysis generated: {combined_signal.value} - {signal_strength} (Confidence: {confidence_score:.1f}%)")
            return analysis
            
        except Exception as e:
            logger.error(f"Error generating combined analysis: {str(e)}")
            raise
    
    def analyze_cryptocurrency(
        self, 
        prices: List[float], 
        symbol: str,
        timeframe: Timeframe = Timeframe.ONE_HOUR
    ) -> CryptoAnalysis:
        """
        Complete analysis of a cryptocurrency.
        
        Args:
            prices: List of close prices
            symbol: Cryptocurrency symbol
            timeframe: Analysis timeframe
            
        Returns:
            CryptoAnalysis object
        """
        try:
            logger.info(f"Analyzing {symbol} for timeframe {timeframe.value}")
            
            # Calculate RSI
            rsi_value = self.calculate_rsi(prices)
            rsi_analysis = self.generate_signal(rsi_value)
            
            # Calculate MACD
            macd_line, signal_line, histogram = self.calculate_macd(prices)
            macd_analysis = self.generate_macd_signal(macd_line, signal_line, histogram)
            
            # Generate combined analysis
            combined_analysis = self.generate_combined_analysis(rsi_analysis, macd_analysis)
            
            # Create complete analysis result
            analysis = CryptoAnalysis(
                symbol=symbol,
                timeframe=timeframe,
                rsi_analysis=rsi_analysis,
                macd_analysis=macd_analysis,
                combined_analysis=combined_analysis,
                kline_count=len(prices)
            )
            
            logger.info(f"Analysis completed for {symbol}: RSI={rsi_value:.2f}, MACD={macd_line:.4f}, Combined Signal={combined_analysis.combined_signal.value}")
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing {symbol}: {str(e)}")
            raise
    
    def get_signal_color(self, signal: SignalType) -> str:
        """
        Get Bootstrap color class for signal.
        
        Args:
            signal: Trading signal type
            
        Returns:
            Bootstrap color class string
        """
        color_map = {
            SignalType.BUY: "success",
            SignalType.SELL: "danger",
            SignalType.HOLD: "warning"
        }
        return color_map.get(signal, "secondary")
    
    def get_signal_icon(self, signal: SignalType) -> str:
        """
        Get Font Awesome icon for signal.
        
        Args:
            signal: Trading signal type
            
        Returns:
            Font Awesome icon class string
        """
        icon_map = {
            SignalType.BUY: "arrow-up",
            SignalType.SELL: "arrow-down",
            SignalType.HOLD: "minus"
        }
        return icon_map.get(signal, "question")
