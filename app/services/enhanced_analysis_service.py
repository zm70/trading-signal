"""
Enhanced analysis service that combines technical and fundamental analysis.
"""
import logging
from typing import Optional
from datetime import datetime
from app.models.crypto import (
    CombinedAnalysis, FundamentalAnalysis, EnhancedCombinedAnalysis,
    SignalType
)
from app.services.analysis_service import AnalysisService
from app.services.fundamental_service import FundamentalService

logger = logging.getLogger(__name__)


class EnhancedAnalysisService:
    """Service for combining technical and fundamental analysis."""
    
    def __init__(self):
        self.technical_service = AnalysisService()
        self.fundamental_service = FundamentalService()
        
        # Default weights for combining analysis
        self.technical_weight = 0.6
        self.fundamental_weight = 0.4
        
        # Signal strength thresholds
        self.strong_threshold = 0.8
        self.moderate_threshold = 0.6
        self.weak_threshold = 0.4
    
    async def analyze_cryptocurrency_enhanced(
        self, 
        prices: list[float], 
        symbol: str, 
        timeframe: str,
        technical_weight: Optional[float] = None,
        fundamental_weight: Optional[float] = None
    ) -> EnhancedCombinedAnalysis:
        """
        Perform enhanced analysis combining technical and fundamental factors.
        
        Args:
            prices: List of close prices
            symbol: Cryptocurrency symbol
            timeframe: Analysis timeframe
            technical_weight: Weight for technical analysis (0-1)
            fundamental_weight: Weight for fundamental analysis (0-1)
            
        Returns:
            EnhancedCombinedAnalysis object
        """
        try:
            logger.info(f"Starting enhanced analysis for {symbol}")
            
            # Use provided weights or defaults
            tech_weight = technical_weight or self.technical_weight
            fund_weight = fundamental_weight or self.fundamental_weight
            
            # Ensure weights sum to 1.0
            total_weight = tech_weight + fund_weight
            if total_weight != 1.0:
                tech_weight = tech_weight / total_weight
                fund_weight = fund_weight / total_weight
            
            # Perform technical analysis
            technical_analysis = self.technical_service.analyze_cryptocurrency(
                prices, symbol, timeframe
            )
            
            # Perform fundamental analysis
            fundamental_analysis = await self.fundamental_service.analyze_fundamentals(symbol)
            
            # Combine the analyses
            combined_analysis = self._combine_analyses(
                technical_analysis, fundamental_analysis, tech_weight, fund_weight
            )
            
            logger.info(f"Enhanced analysis completed for {symbol}")
            return combined_analysis
            
        except Exception as e:
            logger.error(f"Error in enhanced analysis for {symbol}: {str(e)}")
            # Return a default analysis if something fails
            return self._create_default_enhanced_analysis(symbol)
    
    def _combine_analyses(
        self, 
        technical: CombinedAnalysis, 
        fundamental: FundamentalAnalysis,
        tech_weight: float,
        fund_weight: float
    ) -> EnhancedCombinedAnalysis:
        """
        Combine technical and fundamental analysis results.
        
        Args:
            technical: Technical analysis results
            fundamental: Fundamental analysis results
            tech_weight: Weight for technical analysis
            fund_weight: Weight for fundamental analysis
            
        Returns:
            EnhancedCombinedAnalysis object
        """
        # Calculate weighted confidence scores
        tech_confidence = technical.confidence_score * tech_weight
        fund_confidence = fundamental.confidence_score * fund_weight
        
        # Calculate overall confidence
        overall_confidence = tech_confidence + fund_confidence
        
        # Convert signals to numerical values for weighted calculation
        tech_signal_value = self._signal_to_value(technical.combined_signal)
        fund_signal_value = self._signal_to_value(fundamental.signal)
        
        # Calculate weighted signal
        weighted_signal_value = (tech_signal_value * tech_weight) + (fund_signal_value * fund_weight)
        
        # Convert back to signal type
        combined_signal = self._value_to_signal(weighted_signal_value)
        
        # Determine signal strength
        signal_strength = self._determine_signal_strength(overall_confidence)
        
        # Generate recommendation
        recommendation = self._generate_recommendation(
            combined_signal, signal_strength, technical, fundamental
        )
        
        return EnhancedCombinedAnalysis(
            technical_analysis=technical,
            fundamental_analysis=fundamental,
            combined_signal=combined_signal,
            signal_strength=signal_strength,
            technical_weight=tech_weight,
            fundamental_weight=fund_weight,
            overall_confidence=overall_confidence,
            recommendation=recommendation,
            last_updated=datetime.now()
        )
    
    def _signal_to_value(self, signal: SignalType) -> float:
        """Convert signal type to numerical value."""
        signal_values = {
            SignalType.BUY: 1.0,
            SignalType.HOLD: 0.0,
            SignalType.SELL: -1.0
        }
        return signal_values.get(signal, 0.0)
    
    def _value_to_signal(self, value: float) -> SignalType:
        """Convert numerical value back to signal type."""
        if value >= 0.3:
            return SignalType.BUY
        elif value <= -0.3:
            return SignalType.SELL
        else:
            return SignalType.HOLD
    
    def _determine_signal_strength(self, confidence: float) -> str:
        """Determine signal strength based on confidence score."""
        if confidence >= self.strong_threshold * 100:
            return "Strong"
        elif confidence >= self.moderate_threshold * 100:
            return "Moderate"
        elif confidence >= self.weak_threshold * 100:
            return "Weak"
        else:
            return "Very Weak"
    
    def _generate_recommendation(
        self, 
        signal: SignalType, 
        strength: str, 
        technical: CombinedAnalysis, 
        fundamental: FundamentalAnalysis
    ) -> str:
        """Generate human-readable trading recommendation."""
        base_recommendation = f"{strength} {signal.value.upper()} signal"
        
        # Add context based on analysis alignment
        tech_signal = technical.combined_signal
        fund_signal = fundamental.signal
        
        if tech_signal == fund_signal:
            if signal == tech_signal:
                return f"{base_recommendation} - Technical and fundamental analysis align"
            else:
                return f"{base_recommendation} - Combined analysis differs from individual signals"
        elif tech_signal == signal:
            return f"{base_recommendation} - Driven by technical indicators"
        elif fund_signal == signal:
            return f"{base_recommendation} - Driven by fundamental factors"
        else:
            return f"{base_recommendation} - Mixed signals from both analyses"
    
    def _create_default_enhanced_analysis(self, symbol: str) -> EnhancedCombinedAnalysis:
        """Create default enhanced analysis when analysis fails."""
        from app.models.crypto import RSIAnalysis, MACDAnalysis, MovingAverageAnalysis
        
        # Create default technical analysis
        default_rsi = RSIAnalysis(
            value=50.0,
            signal=SignalType.HOLD,
            signal_text="Hold (Insufficient data)",
            oversold=False,
            overbought=False
        )
        
        default_macd = MACDAnalysis(
            macd_line=0.0,
            signal_line=0.0,
            histogram=0.0,
            signal=SignalType.HOLD,
            signal_text="Hold (Insufficient data)",
            bullish_crossover=False,
            bearish_crossover=False,
            above_zero=False,
            momentum="neutral"
        )
        
        default_ma = MovingAverageAnalysis(
            sma_20=0.0,
            sma_50=0.0,
            ema_12=0.0,
            ema_26=0.0,
            current_price=0.0,
            signal=SignalType.HOLD,
            signal_text="Hold (Insufficient data)",
            price_above_sma20=False,
            price_above_sma50=False,
            sma20_above_sma50=False,
            golden_cross=False,
            death_cross=False,
            trend="neutral"
        )
        
        default_technical = CombinedAnalysis(
            rsi_analysis=default_rsi,
            macd_analysis=default_macd,
            ma_analysis=default_ma,
            combined_signal=SignalType.HOLD,
            signal_strength="Very Weak",
            confidence_score=0.0
        )
        
        # Create default fundamental analysis
        default_fundamental = self.fundamental_service._create_default_fundamental_analysis(symbol)
        
        return EnhancedCombinedAnalysis(
            technical_analysis=default_technical,
            fundamental_analysis=default_fundamental,
            combined_signal=SignalType.HOLD,
            signal_strength="Very Weak",
            technical_weight=self.technical_weight,
            fundamental_weight=self.fundamental_weight,
            overall_confidence=0.0,
            recommendation="Hold - Insufficient data for analysis",
            last_updated=datetime.now()
        )
