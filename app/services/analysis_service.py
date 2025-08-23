"""
Service for technical analysis calculations.
"""
import pandas as pd
import ta
import logging
from typing import List
from app.models.crypto import RSIAnalysis, MACDAnalysis, CombinedAnalysis, SignalType, Timeframe, CryptoAnalysis, MovingAverageAnalysis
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
        
        # Moving Average configuration
        self.sma_short_period = settings.sma_short_period
        self.sma_long_period = settings.sma_long_period
        self.ema_short_period = settings.ema_short_period
        self.ema_long_period = settings.ema_long_period
    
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
    
    def calculate_moving_averages(self, prices: List[float]) -> tuple:
        """
        Calculate Simple and Exponential Moving Averages.
        
        Args:
            prices: List of close prices
            
        Returns:
            Tuple of (sma_20, sma_50, ema_12, ema_26)
            
        Raises:
            ValueError: If insufficient data for calculation
        """
        if not prices:
            raise ValueError("Price list cannot be empty")
        
        min_required = max(self.sma_long_period, self.ema_long_period)
        if len(prices) < min_required:
            raise ValueError(f"Insufficient data. Need at least {min_required} prices")
        
        try:
            series = pd.Series(prices)
            
            # Calculate Simple Moving Averages
            sma_20 = series.rolling(window=self.sma_short_period).mean().iloc[-1]
            sma_50 = series.rolling(window=self.sma_long_period).mean().iloc[-1]
            
            # Calculate Exponential Moving Averages
            ema_12 = series.ewm(span=self.ema_short_period).mean().iloc[-1]
            ema_26 = series.ewm(span=self.ema_long_period).mean().iloc[-1]
            
            # Handle NaN values
            if pd.isna(sma_20) or pd.isna(sma_50) or pd.isna(ema_12) or pd.isna(ema_26):
                logger.warning("Moving Average calculation resulted in NaN, using last valid values")
                
                # Get last valid values
                sma_20_values = series.rolling(window=self.sma_short_period).mean().dropna()
                sma_50_values = series.rolling(window=self.sma_long_period).mean().dropna()
                ema_12_values = series.ewm(span=self.ema_short_period).mean().dropna()
                ema_26_values = series.ewm(span=self.ema_long_period).mean().dropna()
                
                if not sma_20_values.empty:
                    sma_20 = sma_20_values.iloc[-1]
                if not sma_50_values.empty:
                    sma_50 = sma_50_values.iloc[-1]
                if not ema_12_values.empty:
                    ema_12 = ema_12_values.iloc[-1]
                if not ema_26_values.empty:
                    ema_26 = ema_26_values.iloc[-1]
            
            logger.info(f"Moving Averages calculated: SMA20={sma_20:.4f}, SMA50={sma_50:.4f}, EMA12={ema_12:.4f}, EMA26={ema_26:.4f}")
            return float(sma_20), float(sma_50), float(ema_12), float(ema_26)
            
        except Exception as e:
            logger.error(f"Error calculating Moving Averages: {str(e)}")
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
    
    def generate_moving_average_signal(self, sma_20: float, sma_50: float, ema_12: float, ema_26: float, current_price: float) -> MovingAverageAnalysis:
        """
        Generate trading signal based on Moving Average values.
        
        Args:
            sma_20: 20-period Simple Moving Average
            sma_50: 50-period Simple Moving Average
            ema_12: 12-period Exponential Moving Average
            ema_26: 26-period Exponential Moving Average
            current_price: Current price
            
        Returns:
            MovingAverageAnalysis object with signal information
        """
        try:
            # Determine price position relative to moving averages
            price_above_sma20 = current_price > sma_20
            price_above_sma50 = current_price > sma_50
            sma20_above_sma50 = sma_20 > sma_50
            
            # Determine golden cross and death cross
            golden_cross = sma20_above_sma50
            death_cross = not sma20_above_sma50
            
            # Determine trend
            if price_above_sma20 and price_above_sma50 and sma20_above_sma50:
                trend = "bullish"
                signal = SignalType.BUY
                signal_text = f"Buy signal (Strong uptrend: Price above both SMAs, Golden Cross)"
            elif price_above_sma20 and price_above_sma50:
                trend = "bullish"
                signal = SignalType.BUY
                signal_text = f"Buy signal (Uptrend: Price above both SMAs)"
            elif price_above_sma20:
                # Price above SMA20 but below SMA50 - check EMA for trend
                if ema_12 > ema_26:
                    trend = "bullish"
                    signal = SignalType.BUY
                    signal_text = f"Buy signal (Mixed SMAs but bullish EMA: Price above SMA20, below SMA50)"
                else:
                    trend = "bearish"
                    signal = SignalType.SELL
                    signal_text = f"Sell signal (Mixed SMAs and bearish EMA: Price above SMA20, below SMA50)"
            elif price_above_sma50:
                # Price below SMA20 but above SMA50 - check EMA for trend
                if ema_12 > ema_26:
                    trend = "bullish"
                    signal = SignalType.BUY
                    signal_text = f"Buy signal (Mixed SMAs but bullish EMA: Price below SMA20, above SMA50)"
                else:
                    trend = "bearish"
                    signal = SignalType.SELL
                    signal_text = f"Sell signal (Mixed SMAs and bearish EMA: Price below SMA20, above SMA50)"
            else:
                trend = "bearish"
                signal = SignalType.SELL
                signal_text = f"Sell signal (Downtrend: Price below both SMAs)"
            
            # Adjust signal based on EMA crossovers (only if still HOLD)
            if ema_12 > ema_26 and signal == SignalType.HOLD:
                signal = SignalType.BUY
                signal_text += " (EMA12 above EMA26)"
            elif ema_12 < ema_26 and signal == SignalType.HOLD:
                signal = SignalType.SELL
                signal_text += " (EMA12 below EMA26)"
            
            analysis = MovingAverageAnalysis(
                sma_20=sma_20,
                sma_50=sma_50,
                ema_12=ema_12,
                ema_26=ema_26,
                current_price=current_price,
                signal=signal,
                signal_text=signal_text,
                price_above_sma20=price_above_sma20,
                price_above_sma50=price_above_sma50,
                sma20_above_sma50=sma20_above_sma50,
                golden_cross=golden_cross,
                death_cross=death_cross,
                trend=trend
            )
            
            logger.info(f"Moving Average signal generated: {signal.value} - {signal_text}")
            return analysis
            
        except Exception as e:
            logger.error(f"Error generating Moving Average signal: {str(e)}")
            raise
    
    def generate_combined_analysis(self, rsi_analysis: RSIAnalysis, macd_analysis: MACDAnalysis, ma_analysis: MovingAverageAnalysis) -> CombinedAnalysis:
        """
        Generate combined analysis from RSI, MACD, and Moving Averages.
        
        Args:
            rsi_analysis: RSI analysis results
            macd_analysis: MACD analysis results
            ma_analysis: Moving Average analysis results
            
        Returns:
            CombinedAnalysis object
        """
        try:
            # Determine combined signal
            rsi_signal = rsi_analysis.signal
            macd_signal = macd_analysis.signal
            ma_signal = ma_analysis.signal
            
            # Calculate confidence score
            confidence_score = 0.0
            
            # RSI contribution (30%)
            if rsi_signal == SignalType.BUY:
                confidence_score += 30
            elif rsi_signal == SignalType.SELL:
                confidence_score += 30
            else:
                confidence_score += 15
            
            # MACD contribution (30%)
            if macd_signal == SignalType.BUY:
                confidence_score += 30
            elif macd_signal == SignalType.SELL:
                confidence_score += 30
            else:
                confidence_score += 15
            
            # Moving Average contribution (30%)
            if ma_signal == SignalType.BUY:
                confidence_score += 30
            elif ma_signal == SignalType.SELL:
                confidence_score += 30
            else:
                confidence_score += 15
            
            # Trend alignment bonus (10%)
            if (rsi_signal == SignalType.BUY and macd_analysis.momentum == "bullish" and ma_analysis.trend == "bullish") or \
               (rsi_signal == SignalType.SELL and macd_analysis.momentum == "bearish" and ma_analysis.trend == "bearish"):
                confidence_score += 10
            
            # Determine combined signal
            if confidence_score >= 80:
                if rsi_signal == SignalType.BUY and macd_signal == SignalType.BUY and ma_signal == SignalType.BUY:
                    combined_signal = SignalType.BUY
                    signal_strength = "Strong Buy"
                elif rsi_signal == SignalType.SELL and macd_signal == SignalType.SELL and ma_signal == SignalType.SELL:
                    combined_signal = SignalType.SELL
                    signal_strength = "Strong Sell"
                else:
                    combined_signal = rsi_signal if rsi_signal != SignalType.HOLD else (macd_signal if macd_signal != SignalType.HOLD else ma_signal)
                    signal_strength = "Strong"
            elif confidence_score >= 60:
                combined_signal = rsi_signal if rsi_signal != SignalType.HOLD else (macd_signal if macd_signal != SignalType.HOLD else ma_signal)
                signal_strength = "Moderate"
            elif confidence_score >= 40:
                combined_signal = rsi_signal if rsi_signal != SignalType.HOLD else (macd_signal if macd_signal != SignalType.HOLD else ma_signal)
                signal_strength = "Weak"
            else:
                combined_signal = SignalType.HOLD
                signal_strength = "Neutral"
            
            analysis = CombinedAnalysis(
                rsi_analysis=rsi_analysis,
                macd_analysis=macd_analysis,
                ma_analysis=ma_analysis,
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
            
            # Calculate Moving Averages
            sma_20, sma_50, ema_12, ema_26 = self.calculate_moving_averages(prices)
            current_price = prices[-1] if prices else 0.0
            ma_analysis = self.generate_moving_average_signal(sma_20, sma_50, ema_12, ema_26, current_price)
            
            # Generate combined analysis
            combined_analysis = self.generate_combined_analysis(rsi_analysis, macd_analysis, ma_analysis)
            
            # Create complete analysis result
            analysis = CryptoAnalysis(
                symbol=symbol,
                timeframe=timeframe,
                rsi_analysis=rsi_analysis,
                macd_analysis=macd_analysis,
                ma_analysis=ma_analysis,
                combined_analysis=combined_analysis,
                kline_count=len(prices)
            )
            
            logger.info(f"Analysis completed for {symbol}: RSI={rsi_value:.2f}, MACD={macd_line:.4f}, MA Signal={ma_analysis.signal.value}, Combined Signal={combined_analysis.combined_signal.value}")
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
