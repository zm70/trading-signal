"""
API endpoints for cryptocurrency analysis.
"""
from fastapi import APIRouter, HTTPException, Query, Path, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from typing import List, Optional
import logging
import json

from app.models.crypto import CryptoAnalysis, Timeframe, SearchResult
from app.services.binance_service import BinanceService
from app.services.analysis_service import AnalysisService
from app.services.websocket_service import websocket_service
from app.core.config import settings
from app.core.exceptions import BinanceAPIError, SymbolNotFoundError, AnalysisError
from app.utils.template_renderer import render_analysis_template

def _get_signal_color(signal: str) -> str:
    """Get Bootstrap color class for signal."""
    color_map = {
        "buy": "success",
        "sell": "danger", 
        "hold": "warning"
    }
    return color_map.get(signal, "secondary")

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/", response_class=HTMLResponse)
async def root():
    """Root endpoint - redirects to default BTC analysis."""
    return await crypto_analysis("BTC", "1h", 100)


@router.get("/{symbol}", response_class=HTMLResponse)
async def crypto_analysis(
    symbol: str = Path(..., description="Cryptocurrency symbol"),
    interval: str = Query("1h", description="Timeframe interval"),
    limit: int = Query(100, description="Number of data points")
):
    """
    Get cryptocurrency analysis for a specific symbol and timeframe.
    
    Args:
        symbol: Cryptocurrency symbol (e.g., BTC, ETH)
        interval: Timeframe interval (1m, 5m, 15m, 1h, 4h, 1d)
        limit: Number of data points to analyze
        
    Returns:
        HTML page with analysis results
    """
    try:
        # Validate and normalize symbol
        symbol = symbol.upper().replace("USDT", "")
        full_symbol = f"{symbol}USDT"
        
        # Validate timeframe
        try:
            timeframe = Timeframe(interval)
        except ValueError:
            timeframe = Timeframe.ONE_HOUR
            logger.warning(f"Invalid timeframe {interval}, using default 1h")
        
        # Validate limit
        if limit < 14 or limit > 1000:
            limit = 100
            logger.warning(f"Invalid limit {limit}, using default 100")
        
        logger.info(f"Analyzing {symbol} with timeframe {timeframe.value} and limit {limit}")
        
        async with BinanceService() as binance_service:
            # Get close prices
            prices = await binance_service.get_close_prices(full_symbol, timeframe, limit)
            
            if not prices:
                raise AnalysisError(f"No price data available for {symbol}")
            
            # Get current real-time price
            current_price = await binance_service.get_current_price(full_symbol)
            
            # Perform analysis
            analysis_service = AnalysisService()
            analysis = analysis_service.analyze_cryptocurrency(prices, symbol, timeframe)
            
            logger.info(f"Analysis completed for {symbol}: RSI={analysis.rsi_analysis.value:.2f}, MACD={analysis.macd_analysis.macd_line:.4f}")
            
            # Generate HTML directly with both RSI and MACD
            return _generate_html_response(analysis, settings, current_price)
            
    except SymbolNotFoundError as e:
        logger.error(f"Symbol not found: {symbol}")
        raise HTTPException(status_code=404, detail=str(e))
    except BinanceAPIError as e:
        logger.error(f"Binance API error: {str(e)}")
        raise HTTPException(status_code=503, detail="External API service unavailable")
    except AnalysisError as e:
        logger.error(f"Analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail="Analysis failed")
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/search/{query}")
async def search_cryptocurrency(
    query: str = Path(..., description="Search query")
) -> SearchResult:
    """
    Search for cryptocurrencies.
    
    Args:
        query: Search query string
        
    Returns:
        SearchResult with matching cryptocurrencies
    """
    try:
        # Filter popular cryptocurrencies based on query
        matching_cryptos = [
            crypto for crypto in settings.popular_cryptos 
            if query.upper() in crypto.upper()
        ]
        
        return SearchResult(
            query=query,
            results=matching_cryptos,
            count=len(matching_cryptos)
        )
        
    except Exception as e:
        logger.error(f"Search error: {str(e)}")
        raise HTTPException(status_code=500, detail="Search failed")


@router.get("/analysis/{symbol}")
async def get_analysis_api(
    symbol: str = Path(..., description="Cryptocurrency symbol"),
    interval: str = Query("1h", description="Timeframe interval")
) -> CryptoAnalysis:
    """
    Get cryptocurrency analysis via API.
    
    Args:
        symbol: Cryptocurrency symbol (e.g., BTC, ETH)
        interval: Timeframe interval (1m, 5m, 15m, 1h, 4h, 1d)
        
    Returns:
        CryptoAnalysis object with analysis results
    """
    try:
        # Validate and normalize symbol
        symbol = symbol.upper().replace("USDT", "")
        full_symbol = f"{symbol}USDT"
        
        # Validate timeframe
        try:
            timeframe = Timeframe(interval)
        except ValueError:
            timeframe = Timeframe.ONE_HOUR
        
        async with BinanceService() as binance_service:
            # Get close prices
            prices = await binance_service.get_close_prices(full_symbol, timeframe, 100)
            
            if not prices:
                raise AnalysisError(f"No price data available for {symbol}")
            
            # Perform analysis
            analysis_service = AnalysisService()
            analysis = analysis_service.analyze_cryptocurrency(prices, symbol, timeframe)
            
            return analysis
            
    except Exception as e:
        logger.error(f"API analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/prices")
async def get_prices():
    """
    Get current prices for popular cryptocurrencies.
    
    Returns:
        Dictionary mapping symbols to their current prices
    """
    try:
        popular_symbols = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "ADAUSDT"]
        
        async with BinanceService() as binance_service:
            prices = await binance_service.get_multiple_prices(popular_symbols)
            return prices
            
    except Exception as e:
        logger.error(f"Error fetching prices: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch prices")


def _generate_html_response(analysis: CryptoAnalysis, settings, current_price: float) -> HTMLResponse:
    """Generate HTML response with both RSI and MACD analysis."""
    
    # Get signal colors
    rsi_color = _get_signal_color(analysis.rsi_analysis.signal.value)
    macd_color = _get_signal_color(analysis.macd_analysis.signal.value)
    combined_color = _get_signal_color(analysis.combined_analysis.combined_signal.value)
    
    # Generate currency list HTML
    currency_list_html = ""
    for crypto in settings.popular_cryptos:
        active_class = "active" if crypto == analysis.symbol else ""
        currency_list_html += f"""
            <div class="currency-item {active_class}" onclick="window.location.href='/{crypto}'">
                <i class="fas fa-coins me-2"></i>
                {crypto}
            </div>
        """
    
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>CoinPulse | {analysis.symbol} Trading Signal</title>
        <!-- Modern Fonts -->
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
        
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
        <style>
            /* CSS Variables for consistent theming */
            :root {{
                /* Primary Colors - Crypto/Fintech inspired */
                --primary: #00d4aa;
                --primary-dark: #00b894;
                --primary-light: #00f5d4;
                
                /* Secondary Colors */
                --secondary: #6366f1;
                --secondary-dark: #4f46e5;
                --secondary-light: #818cf8;
                
                /* Accent Colors */
                --accent: #f59e0b;
                --accent-dark: #d97706;
                --accent-light: #fbbf24;
                
                /* Success/Error Colors */
                --success: #10b981;
                --error: #ef4444;
                --warning: #f59e0b;
                
                /* Neutral Colors - Modern Dark Theme */
                --bg-primary: #0f0f23;
                --bg-secondary: #1a1a2e;
                --bg-tertiary: #16213e;
                --bg-card: #1e293b;
                --bg-sidebar: #0f172a;
                
                /* Text Colors */
                --text-primary: #f8fafc;
                --text-secondary: #cbd5e1;
                --text-muted: #64748b;
                --text-accent: #00d4aa;
                
                /* Border Colors */
                --border-primary: #334155;
                --border-secondary: #475569;
                --border-accent: #00d4aa;
                
                /* Spacing Scale */
                --space-xs: 0.25rem;
                --space-sm: 0.5rem;
                --space-md: 1rem;
                --space-lg: 1.5rem;
                --space-xl: 2rem;
                --space-2xl: 3rem;
                --space-3xl: 4rem;
                
                /* Border Radius */
                --radius-sm: 0.375rem;
                --radius-md: 0.5rem;
                --radius-lg: 0.75rem;
                --radius-xl: 1rem;
                --radius-2xl: 1.5rem;
                
                /* Transitions */
                --transition-fast: 0.15s ease;
                --transition-normal: 0.3s ease;
                --transition-slow: 0.5s ease;
                
                /* Shadow Colors */
                --shadow-sm: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
                --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
                --shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
                --shadow-xl: 0 20px 25px -5px rgba(0, 0, 0, 0.1);
                --shadow-2xl: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
            }}
            
            body {{
                background: var(--bg-primary);
                color: var(--text-primary);
                min-height: 100vh;
                font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            }}
            .main-container {{
                background: var(--bg-primary);
                min-height: 100vh;
                display: flex;
            }}
            .sidebar {{
                background: var(--bg-sidebar);
                color: white;
                padding: var(--space-xl) var(--space-lg);
                min-height: 100vh;
            }}
            .currency-item {{
                background: var(--bg-card);
                border: 1px solid var(--border-primary);
                border-radius: var(--radius-lg);
                padding: var(--space-sm) var(--space-md);
                margin: var(--space-xs) 0;
                cursor: pointer;
                transition: all var(--transition-normal);
                display: flex;
                align-items: center;
                gap: var(--space-sm);
                font-weight: 500;
                font-size: 0.875rem;
            }}
            .currency-item:hover {{
                background: var(--bg-tertiary);
                border-color: var(--primary);
                transform: translateX(4px);
                box-shadow: var(--shadow-md);
            }}
            .currency-item.active {{
                background: linear-gradient(135deg, var(--primary), var(--primary-dark));
                border-color: var(--primary);
                color: var(--bg-primary);
                box-shadow: var(--shadow-lg);
            }}
            .main-content {{
                padding: var(--space-2xl);
            }}
            .signal-card {{
                background: var(--bg-card);
                border: 1px solid var(--border-primary);
                border-radius: var(--radius-xl);
                padding: var(--space-xl);
                margin-bottom: var(--space-lg);
                box-shadow: var(--shadow-lg);
                position: relative;
                overflow: hidden;
            }}
            .signal-card::before {{
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                width: 4px;
                height: 100%;
                background: linear-gradient(180deg, var(--primary), var(--secondary));
            }}
            .rsi-display, .macd-display {{
                text-align: center;
                margin: var(--space-xl) 0;
            }}
            .rsi-value {{
                font-size: 2.5rem;
                font-weight: 700;
                color: var(--text-primary);
                margin-bottom: var(--space-sm);
            }}
            .macd-value {{
                font-size: 1.5rem;
                font-weight: 700;
                color: var(--text-primary);
                margin-bottom: var(--space-sm);
            }}
            .signal-badge {{
                display: inline-block;
                font-size: 0.875rem;
                padding: var(--space-sm) var(--space-lg);
                border-radius: var(--radius-xl);
                font-weight: 600;
                text-transform: uppercase;
                letter-spacing: 0.05em;
            }}
            .stats-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
                gap: var(--space-lg);
                margin-top: var(--space-xl);
            }}
            .stat-card {{
                background: var(--bg-tertiary);
                border: 1px solid var(--border-primary);
                border-radius: var(--radius-lg);
                padding: var(--space-lg);
                text-align: center;
                transition: all var(--transition-normal);
            }}
            
            .price-display-card {{
                background: linear-gradient(135deg, var(--bg-tertiary), var(--bg-secondary));
                border: 1px solid var(--border-primary);
                border-radius: var(--radius-2xl);
                padding: var(--space-xl);
                color: var(--text-primary);
                box-shadow: var(--shadow-xl);
                position: relative;
                overflow: hidden;
            }}
            
            .price-display-card::before {{
                content: '';
                position: absolute;
                top: -50%;
                left: -50%;
                width: 200%;
                height: 200%;
                background: radial-gradient(circle, rgba(0, 212, 170, 0.1) 0%, transparent 70%);
                animation: rotate 20s linear infinite;
            }}
            
            .price-info {{
                position: relative;
                z-index: 1;
            }}
            
            .price-info h3 {{
                color: var(--text-primary);
                font-weight: 600;
                margin-bottom: var(--space-md);
            }}
            
            .current-price {{
                margin: var(--space-xl) 0;
            }}
            
            .price-value {{
                font-size: 2rem;
                font-weight: 700;
                color: var(--text-primary);
                text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
                display: block;
                margin-bottom: var(--space-sm);
            }}
            
            .price-symbol {{
                font-size: 1rem;
                color: var(--text-accent);
                font-weight: 500;
            }}
            
            .price-time {{
                font-size: 0.9rem;
                color: var(--text-muted);
                margin-top: var(--space-sm);
            }}
            
            .price-icon {{
                position: relative;
                z-index: 1;
            }}
            
            .price-icon i {{
                color: rgba(255, 255, 255, 0.9);
                text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
            }}
            
            @keyframes rotate {{
                from {{ transform: rotate(0deg); }}
                to {{ transform: rotate(360deg); }}
            }}
            
            /* Search Container Styles */
            .search-container {{
                margin-bottom: var(--space-xl);
                display: block !important;
                visibility: visible !important;
                opacity: 1 !important;
            }}
            
            .search-container input {{
                color: white !important;
                background: rgba(255, 255, 255, 0.1) !important;
                border: 1px solid rgba(255, 255, 255, 0.2) !important;
            }}
            
            .search-container input::placeholder {{
                color: rgba(255, 255, 255, 0.7) !important;
            }}
            
            .search-container .form-control:focus {{
                background: rgba(255, 255, 255, 0.2) !important;
                border-color: #3498db !important;
                box-shadow: 0 0 0 0.2rem rgba(52, 152, 219, 0.25) !important;
                color: white !important;
            }}
            
            .search-container .btn {{
                background: rgba(52, 152, 219, 0.8) !important;
                border-color: #3498db !important;
                color: white !important;
            }}
            
            .search-container .btn:hover {{
                background: rgba(52, 152, 219, 1) !important;
                border-color: #2980b9 !important;
            }}
            
            .search-result-item {{
                background: rgba(255, 255, 255, 0.1);
                border-radius: 8px;
                padding: var(--space-sm) var(--space-md);
                margin: 5px 0;
                cursor: pointer;
                transition: all 0.3s ease;
                border: 2px solid transparent;
                color: white;
            }}
            
            .search-result-item:hover {{
                background: rgba(255, 255, 255, 0.2);
                transform: translateX(5px);
                border-color: #3498db;
            }}
            
            .search-result-item .currency-symbol {{
                font-weight: 600;
                color: #3498db;
            }}
            
            .search-result-item .currency-name {{
                font-size: 0.9rem;
                opacity: 0.8;
            }}
        </style>
    </head>
    <body>
        <div class="container-fluid">
            <div class="row main-container">
                <!-- Sidebar -->
                <div class="col-md-3 col-lg-2 sidebar">
                    <div class="text-center mb-4">
                        <i class="fas fa-chart-line fa-2x text-primary"></i>
                        <h3 class="mt-2">CoinPulse</h3>
                    </div>
                    
                    <!-- Search Box -->
                    <div class="search-container mb-3">
                        <div class="input-group">
                            <input type="text" id="currencySearch" class="form-control form-control-sm" 
                                   placeholder="Search currency..." 
                                   style="background: rgba(255, 255, 255, 0.1); border: 1px solid rgba(255, 255, 255, 0.2); color: white;">
                            <button class="btn btn-outline-light btn-sm" type="button" onclick="currencySearch.search()">
                                <i class="fas fa-search"></i>
                            </button>
                        </div>
                        <!-- Search results will be handled by JavaScript -->
                        

                    </div>
                    
                    <div class="currency-list">
                        {currency_list_html}
                    </div>
                </div>
                
                <!-- Main Content -->
                <div class="col-md-9 col-lg-10 main-content">
                    <div class="crypto-header text-center mb-4">
                        <h1><i class="fas fa-chart-area me-3"></i>{analysis.symbol} Trading Signal</h1>
                        <p>Technical Analysis and Trading Signals based on RSI, MACD & Moving Averages</p>
                    </div>
                    
                    <!-- Real-time Price Display -->
                    <div class="price-display-card mb-4">
                        <div class="row align-items-center">
                            <div class="col-md-8">
                                <div class="price-info">
                                    <h3 class="mb-2">
                                        <i class="fas fa-dollar-sign me-2 text-success"></i>
                                        Current Price
                                    </h3>
                                    <div class="current-price">
                                        <span class="price-value" data-price-symbol="{analysis.symbol}">
                                            {f"${current_price:.4f}" if current_price else "Connecting..."}
                                        </span>
                                        <span class="price-symbol">{analysis.symbol}USDT</span>
                                    </div>
                                    <div class="price-time" style="display: none;">
                                        <i class="fas fa-clock me-1"></i>
                                        <span id="last-updated">Connecting to live feed...</span>
                                    </div>
                                    <div class="price-details mt-2" style="display: none;">
                                        <small class="text-muted">
                                            <i class="fas fa-wifi me-1"></i>
                                            <span class="connection-status">Establishing WebSocket connection...</span>
                                        </small>
                                    </div>
                                </div>
                            </div>
                            <div class="col-md-4 text-center">
                                <div class="price-icon">
                                    <i class="fas fa-chart-line fa-3x text-primary"></i>
                                </div>
                            </div>
                        </div>
                    </div>

                    <div class="row">
                    <!-- RSI Analysis Section -->

                    <div class="signal-card mb-4 col-md-3">
                        <h4 class="text-center mb-3">
                            <i class="fas fa-chart-line me-2 text-primary"></i>RSI Analysis
                        </h4>
                        <div class="rsi-display">
                            <div class="text-muted1">RSI Value</div>
                            <div class="rsi-value">{analysis.rsi_analysis.value:.2f}</div>
                        </div>
                        
                        <!--
                        <div class="text-center mb-3">
                            <span class="badge bg-{rsi_color} signal-badge">
                                <i class="fas fa-{'arrow-up' if analysis.rsi_analysis.signal.value == 'buy' else 'arrow-down' if analysis.rsi_analysis.signal.value == 'sell' else 'minus'} me-2"></i>
                                {analysis.rsi_analysis.signal.value.upper()}
                            </span>
                        </div>
                        -->
                        
                        <div class="stats-grid">
                            <div class="stat-card">
                                <div class="stat-value">{'Yes' if analysis.rsi_analysis.oversold else 'No'}</div>
                                <div class="stat-label">Oversold</div>
                            </div>
                            <div class="stat-card">
                                <div class="stat-value">{'Yes' if analysis.rsi_analysis.overbought else 'No'}</div>
                                <div class="stat-label">Overbought</div>
                            </div>
                        </div>
                    </div>
                    
                    <!-- MACD Analysis Section -->
                    <div class="signal-card mb-4 col-md-4">
                        <h4 class="text-center mb-3">
                            <i class="fas fa-chart-bar me-2 text-success"></i>MACD Analysis
                        </h4>aer7
                        <div class="macd-display">
                            <div class="row">
                                <div class="col-md-4">
                                    <div class="text-center p-3">
                                        <div class="text-muted1">MACD Line</div>
                                        <div class="macd-value">{analysis.macd_analysis.macd_line:.4f}</div>
                                    </div>
                                </div>
                                <div class="col-md-4">
                                    <div class="text-center p-3">
                                        <div class="text-muted1">Signal Line</div>
                                        <div class="macd-value">{analysis.macd_analysis.signal_line:.4f}</div>
                                    </div>
                                </div>
                                <div class="col-md-4">
                                    <div class="text-center p-3">
                                        <div class="text-muted1">Histogram</div>
                                        <div class="macd-value {'text-success' if analysis.macd_analysis.histogram >= 0 else 'text-danger'}">{analysis.macd_analysis.histogram:.4f}</div>
                                    </div>
                                </div>
                            </div>
                            
                            <!--
                            <div class="text-center mt-3">
                                <span class="badge bg-{macd_color} signal-badge">
                                    <i class="fas fa-chart-bar me-2"></i>
                                    {analysis.macd_analysis.signal.value.upper()}
                                </span>
                            </div>
                            -->
                            
                            <div class="stats-grid mt-3">
                                <div class="stat-card">
                                    <div class="stat-value">{'Yes' if analysis.macd_analysis.bullish_crossover else 'No'}</div>
                                    <div class="stat-label">Bullish Crossover</div>
                                </div>
                                <div class="stat-card">
                                    <div class="stat-value">{'Yes' if analysis.macd_analysis.bearish_crossover else 'No'}</div>
                                    <div class="stat-label">Bearish Crossover</div>
                                </div>
                                <div class="stat-card">
                                    <div class="stat-value">{'Yes' if analysis.macd_analysis.above_zero else 'No'}</div>
                                    <div class="stat-label">Above Zero</div>
                                </div>
                                <div class="stat-card">
                                    <div class="stat-value">{analysis.macd_analysis.momentum.title()}</div>
                                    <div class="stat-label">Momentum</div>
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- Moving Average Analysis Section -->
                    <div class="signal-card mb-4 col-md-5">
                        <h4 class="text-center mb-3">
                            <i class="fas fa-chart-line me-2 text-info"></i>Moving Average Analysis
                        </h4>
                        <div class="row">
                            <div class="col-md-6">
                                <div class="text-center p-3">
                                    <div class="text-muted1">SMA 20</div>
                                    <div class="macd-value">{analysis.ma_analysis.sma_20:.4f}</div>
                                </div>
                            </div>
                            <div class="col-md-6">
                                <div class="text-center p-3">
                                    <div class="text-muted1">SMA 50</div>
                                    <div class="macd-value">{analysis.ma_analysis.sma_50:.4f}</div>
                                </div>
                            </div>
                            <div class="col-md-6">
                                <div class="text-center p-3">
                                    <div class="text-muted1">EMA 12</div>
                                    <div class="macd-value">{analysis.ma_analysis.ema_12:.4f}</div>
                                </div>
                            </div>
                            <div class="col-md-6">
                                <div class="text-center p-3">
                                    <div class="text-muted1">EMA 26</div>
                                    <div class="macd-value">{analysis.ma_analysis.ema_26:.4f}</div>
                                </div>
                            </div>
                        </div>
                        
                        <!-- 
                        <div class="text-center mt-3">
                            <span class="badge bg-{_get_signal_color(analysis.ma_analysis.signal.value)} signal-badge">
                                <i class="fas fa-chart-line me-2"></i>
                                {analysis.ma_analysis.signal.value.upper()}
                            </span>
                        </div>
                        -->
                        
                        <div class="stats-grid mt-3">
                            <div class="stat-card">
                                <div class="stat-value">{'Yes' if analysis.ma_analysis.price_above_sma20 else 'No'}</div>
                                <div class="stat-label">Price > SMA20</div>
                            </div>
                            <div class="stat-card">
                                <div class="stat-value">{'Yes' if analysis.ma_analysis.price_above_sma50 else 'No'}</div>
                                <div class="stat-label">Price > SMA50</div>
                            </div>
                            <div class="stat-card">
                                <div class="stat-value">{'Yes' if analysis.ma_analysis.golden_cross else 'No'}</div>
                                <div class="stat-label">Golden Cross</div>
                            </div>
                            <div class="stat-card">
                                <div class="stat-value">{'Yes' if analysis.ma_analysis.death_cross else 'No'}</div>
                                <div class="stat-label">Death Cross</div>
                            </div>
                            <div class="stat-card">
                                <div class="stat-value">{analysis.ma_analysis.trend.title()}</div>
                                <div class="stat-label">Trend</div>
                            </div>
                        </div>
                    </div>
                    
                    <!-- Combined Analysis Section -->
                    <div class="signal-card mb-4">
                        <h4 class="text-center mb-3">
                            <i class="fas fa-layer-group me-2 text-primary"></i>Combined Analysis
                        </h4>
                        <div class="text-center">
                            <span class="badge bg-{combined_color} signal-badge fs-5">
                                <i class="fas fa-{'arrow-up' if analysis.combined_analysis.combined_signal.value == 'buy' else 'arrow-down' if analysis.combined_analysis.combined_signal.value == 'sell' else 'minus'} me-2"></i>
                                {analysis.combined_analysis.combined_signal.value.upper()} - {analysis.combined_analysis.signal_strength}
                            </span>
                        </div>
                        <div class="text-center mt-3">
                            <div class="badge bg-info fs-6">Confidence: {analysis.combined_analysis.confidence_score:.1f}%</div>
                        </div>
                    </div>
                    
                    <!-- Analysis Info -->
                    <div class="signal-card">
                        <h4 class="text-center mb-3">
                            <i class="fas fa-info-circle me-2 text-info"></i>Analysis Information
                        </h4>
                        <div class="stats-grid">
                            <div class="stat-card">
                                <div class="stat-value">{analysis.symbol}</div>
                                <div class="stat-label">Symbol</div>
                            </div>
                            <div class="stat-card">
                                <div class="stat-value">{analysis.timeframe.value}</div>
                                <div class="stat-label">Timeframe</div>
                            </div>
                            <div class="stat-card">
                                <div class="stat-value">{analysis.kline_count}</div>
                                <div class="stat-label">Data Points</div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        
        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
        <script>
            // Update last updated time
            function updateLastUpdated() {{
                const now = new Date();
                const timeString = now.toLocaleTimeString();
                document.getElementById('last-updated').textContent = timeString;
            }}
            
            // Update time every second
            setInterval(updateLastUpdated, 1000);
            
            // Add some interactive effects to the price display
            document.addEventListener('DOMContentLoaded', function() {{
                const priceCard = document.querySelector('.price-display-card');
                if (priceCard) {{
                    priceCard.addEventListener('mouseenter', function() {{
                        this.style.transform = 'scale(1.02)';
                        this.style.transition = 'transform 0.3s ease';
                    }});
                    
                    priceCard.addEventListener('mouseleave', function() {{
                        this.style.transform = 'scale(1)';
                    }});
                }}
            }});
        </script>
        
        <!-- Component Scripts -->
        <script src="/static/js/components/detailed-analysis.js"></script>
        <script src="/static/js/components/search.js"></script>
        <script src="/static/js/components/sidebar.js"></script>
        <script src="/static/js/components/signal-card.js"></script>
        <script src="/static/js/components/ma-analysis.js"></script>
        
        <!-- WebSocket Script for Real-time Price Updates -->
        <script src="/static/js/websocket-price.js"></script>
        
        <!-- Main App Script -->
        <script src="/static/js/main.js"></script>
    </body>
    </html>
    """
    
    return HTMLResponse(content=html_content)


# WebSocket endpoints for real-time price updates
@router.websocket("/ws/price/{symbol}")
async def websocket_price_endpoint(websocket: WebSocket, symbol: str):
    """
    WebSocket endpoint for real-time price updates.
    
    Args:
        websocket: WebSocket connection
        symbol: Cryptocurrency symbol (e.g., BTC, ETH)
    """
    await websocket.accept()
    
    try:
        # Normalize symbol
        symbol = symbol.upper().replace("USDT", "")
        full_symbol = f"{symbol}USDT"
        
        # Subscribe to price updates
        await websocket_service.subscribe_client(websocket, full_symbol)
        
        # Send initial connection confirmation
        await websocket.send_text(json.dumps({
            "type": "connection_established",
            "symbol": full_symbol,
            "message": "Connected to real-time price updates"
        }))
        
        # Keep connection alive and handle messages
        while True:
            try:
                # Wait for any message from client (ping/pong for keep-alive)
                data = await websocket.receive_text()
                message = json.loads(data)
                
                if message.get("type") == "ping":
                    await websocket.send_text(json.dumps({"type": "pong"}))
                    
            except WebSocketDisconnect:
                logger.info(f"WebSocket disconnected for {full_symbol}")
                break
            except Exception as e:
                logger.error(f"WebSocket error for {full_symbol}: {e}")
                break
                
    except Exception as e:
        logger.error(f"Error in WebSocket connection: {e}")
        try:
            await websocket.send_text(json.dumps({
                "type": "error",
                "message": str(e)
            }))
        except:
            pass
    finally:
        # Unsubscribe client
        await websocket_service.unsubscribe_client(websocket)


@router.websocket("/ws/prices")
async def websocket_all_prices_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for all cryptocurrency prices.
    """
    await websocket.accept()
    
    try:
        # Send initial connection confirmation
        await websocket.send_text(json.dumps({
            "type": "connection_established",
            "message": "Connected to all price updates"
        }))
        
        # Send current cached prices
        all_prices = websocket_service.get_all_prices()
        if all_prices:
            await websocket.send_text(json.dumps({
                "type": "all_prices",
                "data": all_prices
            }))
        
        # Keep connection alive
        while True:
            try:
                data = await websocket.receive_text()
                message = json.loads(data)
                
                if message.get("type") == "ping":
                    await websocket.send_text(json.dumps({"type": "pong"}))
                    
            except WebSocketDisconnect:
                logger.info("WebSocket disconnected for all prices")
                break
            except Exception as e:
                logger.error(f"WebSocket error for all prices: {e}")
                break
                
    except Exception as e:
        logger.error(f"Error in WebSocket connection: {e}")
        try:
            await websocket.send_text(json.dumps({
                "type": "error",
                "message": str(e)
            }))
        except:
            pass
    finally:
        # Close connection
        await websocket.close()
