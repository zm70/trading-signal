#!/usr/bin/env python3
"""
Simple test script for fundamental analysis service
"""
import asyncio
import sys
import os

# Add the app directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

async def test_fundamental_service():
    """Test the fundamental service import and basic functionality."""
    try:
        print("Testing fundamental service import...")
        from app.services.fundamental_service import FundamentalService
        print("✓ Fundamental service imported successfully")
        
        print("Creating fundamental service instance...")
        service = FundamentalService()
        print("✓ Fundamental service instance created")
        
        print("Testing fundamental data fetch...")
        data = await service.get_fundamental_data("BTC")
        print(f"✓ Fundamental data fetched: {type(data)}")
        
        print("Testing news sentiment fetch...")
        sentiment = await service.get_news_sentiment("BTC")
        print(f"✓ News sentiment fetched: {type(sentiment)}")
        
        print("Testing full fundamental analysis...")
        analysis = await service.analyze_fundamentals("BTC")
        print(f"✓ Full analysis completed: {type(analysis)}")
        print(f"  Score: {analysis.overall_score}")
        print(f"  Signal: {analysis.signal}")
        
        print("\n🎉 All fundamental service tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Error testing fundamental service: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

async def test_enhanced_service():
    """Test the enhanced analysis service."""
    try:
        print("\nTesting enhanced analysis service...")
        from app.services.enhanced_analysis_service import EnhancedAnalysisService
        print("✓ Enhanced analysis service imported successfully")
        
        print("Creating enhanced service instance...")
        service = EnhancedAnalysisService()
        print("✓ Enhanced service instance created")
        
        # Simulate some price data
        prices = [50000.0] * 100  # 100 data points
        
        print("Testing enhanced analysis...")
        analysis = await service.analyze_cryptocurrency_enhanced(prices, "BTC", "1h")
        print(f"✓ Enhanced analysis completed: {type(analysis)}")
        print(f"  Combined Signal: {analysis.combined_signal}")
        print(f"  Overall Confidence: {analysis.overall_confidence}")
        
        print("\n🎉 All enhanced analysis tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Error testing enhanced analysis: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """Run all tests."""
    print("🚀 Starting fundamental analysis tests...\n")
    
    fundamental_ok = await test_fundamental_service()
    enhanced_ok = await test_enhanced_service()
    
    if fundamental_ok and enhanced_ok:
        print("\n🎉 All tests passed! The fundamental analysis is working correctly.")
        return 0
    else:
        print("\n❌ Some tests failed. Check the errors above.")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
