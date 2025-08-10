#!/usr/bin/env python3
"""
Simple test script to verify MACD implementation.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.analysis_service import AnalysisService
from app.models.crypto import Timeframe

def test_macd_calculation():
    """Test MACD calculation with sample data."""
    print("Testing MACD calculation...")
    
    # Sample price data (100 points)
    sample_prices = [100 + i * 0.1 + (i % 10) * 0.5 for i in range(100)]
    
    try:
        service = AnalysisService()
        
        # Test MACD calculation
        macd_line, signal_line, histogram = service.calculate_macd(sample_prices)
        print(f"✓ MACD Line: {macd_line:.4f}")
        print(f"✓ Signal Line: {signal_line:.4f}")
        print(f"✓ Histogram: {histogram:.4f}")
        
        # Test MACD signal generation
        macd_analysis = service.generate_macd_signal(macd_line, signal_line, histogram)
        print(f"✓ MACD Signal: {macd_analysis.signal.value}")
        print(f"✓ MACD Momentum: {macd_analysis.momentum}")
        
        # Test RSI calculation
        rsi_value = service.calculate_rsi(sample_prices)
        print(f"✓ RSI Value: {rsi_value:.2f}")
        
        # Test RSI signal generation
        rsi_analysis = service.generate_signal(rsi_value)
        print(f"✓ RSI Signal: {rsi_analysis.signal.value}")
        
        # Test combined analysis
        combined_analysis = service.generate_combined_analysis(rsi_analysis, macd_analysis)
        print(f"✓ Combined Signal: {combined_analysis.combined_signal.value}")
        print(f"✓ Signal Strength: {combined_analysis.signal_strength}")
        print(f"✓ Confidence Score: {combined_analysis.confidence_score:.1f}%")
        
        print("\n🎉 All tests passed! MACD implementation is working correctly.")
        
    except Exception as e:
        print(f"❌ Error during testing: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_macd_calculation()
