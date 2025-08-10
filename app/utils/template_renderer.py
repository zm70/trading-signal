"""
Utility for rendering HTML templates.
"""
from typing import List
from app.models.crypto import CryptoAnalysis, Timeframe
from app.core.config import Settings
from jinja2 import Environment, FileSystemLoader, Template
import os


def render_analysis_template(analysis: CryptoAnalysis, settings: Settings) -> str:
    """
    Render the HTML template for cryptocurrency analysis.
    
    Args:
        analysis: CryptoAnalysis object with analysis results
        settings: Application settings
        
    Returns:
        Rendered HTML string
    """
    
    # Get signal styling
    signal_color = _get_signal_color(analysis.combined_analysis.combined_signal.value)
    signal_icon = _get_signal_icon(analysis.combined_analysis.combined_signal.value)
    
    # Get RSI and MACD signal colors
    rsi_signal_color = _get_signal_color(analysis.rsi_analysis.signal.value)
    macd_signal_color = _get_signal_color(analysis.macd_analysis.signal.value)
    
    # Get combined signal color
    combined_signal_color = _get_signal_color(analysis.combined_analysis.combined_signal.value)
    
    # Generate complete HTML directly
    return _generate_complete_html(analysis, settings, {
        'rsi_signal_color': rsi_signal_color,
        'macd_signal_color': macd_signal_color,
        'combined_signal_color': combined_signal_color
    })


def _generate_complete_html(analysis: CryptoAnalysis, settings: Settings, colors: dict) -> str:
    """Generate complete HTML with both RSI and MACD sections."""
    
    # Generate currency list HTML
    currency_list_html = _generate_currency_list(settings.popular_cryptos, analysis.symbol)
    
    return f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>{analysis.symbol} Trading Signal</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
        <style>
            body {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            }}
            .main-container {{
                background: rgba(255, 255, 255, 0.95);
                border-radius: 20px;
                box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
                backdrop-filter: blur(10px);
                margin: 20px;
                overflow: hidden;
            }}
            .sidebar {{
                background: linear-gradient(180deg, #2c3e50 0%, #34495e 100%);
                color: white;
                padding: 30px 20px;
                min-height: 100vh;
            }}
            .currency-item {{
                background: rgba(255, 255, 255, 0.1);
                border-radius: 10px;
                padding: 12px 15px;
                margin: 8px 0;
                cursor: pointer;
                transition: all 0.3s ease;
                border: 2px solid transparent;
            }}
            .currency-item:hover {{
                background: rgba(255, 255, 255, 0.2);
                transform: translateX(5px);
                border-color: #3498db;
            }}
            .currency-item.active {{
                background: #3498db;
                border-color: #2980b9;
            }}
            .main-content {{
                padding: 40px;
            }}
            .signal-card {{
                background: white;
                border-radius: 15px;
                padding: 30px;
                box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
                margin-bottom: 30px;
                border-left: 5px solid #3498db;
            }}
            .rsi-display, .macd-display {{
                text-align: center;
                margin: 30px 0;
            }}
            .rsi-value {{
                font-size: 4rem;
                font-weight: 700;
                color: #2c3e50;
            }}
            .macd-value {{
                font-size: 2rem;
                font-weight: 700;
                color: #2c3e50;
            }}
            .signal-badge {{
                font-size: 1.2rem;
                padding: 15px 25px;
                border-radius: 25px;
                font-weight: 600;
            }}
            .stats-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 20px;
                margin-top: 30px;
            }}
            .stat-card {{
                background: #f8f9fa;
                padding: 20px;
                border-radius: 10px;
                text-align: center;
                border: 1px solid #e9ecef;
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
                        <h3 class="mt-2">Cryptocurrencies</h3>
                    </div>
                    <div class="currency-list">
                        {currency_list_html}
                    </div>
                </div>
                
                <!-- Main Content -->
                <div class="col-md-9 col-lg-10 main-content">
                    <div class="crypto-header text-center mb-4">
                        <h1><i class="fas fa-chart-area me-3"></i>{analysis.symbol} Trading Signal</h1>
                        <p>Technical Analysis and Trading Signals based on RSI & MACD</p>
                    </div>
                    
                    <!-- RSI Analysis Section -->
                    <div class="signal-card mb-4">
                        <h4 class="text-center mb-3">
                            <i class="fas fa-chart-line me-2 text-primary"></i>RSI Analysis
                        </h4>
                        <div class="rsi-display">
                            <div class="rsi-value">{analysis.rsi_analysis.value:.2f}</div>
                            <div class="text-muted">RSI Value</div>
                        </div>
                        
                        <div class="text-center mb-3">
                            <span class="badge bg-{colors['rsi_signal_color']} signal-badge">
                                <i class="fas fa-{'arrow-up' if analysis.rsi_analysis.signal.value == 'buy' else 'arrow-down' if analysis.rsi_analysis.signal.value == 'sell' else 'minus'} me-2"></i>
                                {analysis.rsi_analysis.signal.value.upper()}
                            </span>
                        </div>
                        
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
                    <div class="signal-card mb-4">
                        <h4 class="text-center mb-3">
                            <i class="fas fa-chart-bar me-2 text-success"></i>MACD Analysis
                        </h4>
                        <div class="macd-display">
                            <div class="row">
                                <div class="col-md-4">
                                    <div class="text-center p-3">
                                        <div class="macd-value">{analysis.macd_analysis.macd_line:.4f}</div>
                                        <div class="text-muted">MACD Line</div>
                                    </div>
                                </div>
                                <div class="col-md-4">
                                    <div class="text-center p-3">
                                        <div class="macd-value">{analysis.macd_analysis.signal_line:.4f}</div>
                                        <div class="text-muted">Signal Line</div>
                                    </div>
                                </div>
                                <div class="col-md-4">
                                    <div class="text-center p-3">
                                        <div class="macd-value {'text-success' if analysis.macd_analysis.histogram >= 0 else 'text-danger'}">{analysis.macd_analysis.histogram:.4f}</div>
                                        <div class="text-muted">Histogram</div>
                                    </div>
                                </div>
                            </div>
                            
                            <div class="text-center mt-3">
                                <span class="badge bg-{colors['macd_signal_color']} signal-badge">
                                    <i class="fas fa-chart-bar me-2"></i>
                                    {analysis.macd_analysis.signal.value.upper()}
                                </span>
                            </div>
                            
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
                    
                    <!-- Combined Analysis Section -->
                    <div class="signal-card mb-4">
                        <h4 class="text-center mb-3">
                            <i class="fas fa-layer-group me-2 text-primary"></i>Combined Analysis
                        </h4>
                        <div class="text-center">
                            <span class="badge bg-{colors['combined_signal_color']} signal-badge fs-5">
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
    </body>
    </html>
    """


def _generate_fallback_html(analysis: CryptoAnalysis, settings: Settings) -> str:
    """Generate fallback HTML if template loading fails."""
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>{analysis.symbol} Analysis</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body class="bg-light">
        <div class="container mt-5">
            <h1>{analysis.symbol} Trading Analysis</h1>
            <div class="row">
                <div class="col-md-6">
                    <h3>RSI Analysis</h3>
                    <p>RSI Value: {analysis.rsi_analysis.value:.2f}</p>
                    <p>Signal: {analysis.rsi_analysis.signal.value}</p>
                </div>
                <div class="col-md-6">
                    <h3>MACD Analysis</h3>
                    <p>MACD Line: {analysis.macd_analysis.macd_line:.4f}</p>
                    <p>Signal Line: {analysis.macd_analysis.signal_line:.4f}</p>
                    <p>Histogram: {analysis.macd_analysis.histogram:.4f}</p>
                </div>
            </div>
            <div class="row mt-3">
                <div class="col-12">
                    <h3>Combined Analysis</h3>
                    <p>Signal: {analysis.combined_analysis.combined_signal.value}</p>
                    <p>Confidence: {analysis.combined_analysis.confidence_score:.1f}%</p>
                </div>
            </div>
        </div>
    </body>
    </html>
    """


def _get_signal_color(signal: str) -> str:
    """Get Bootstrap color class for signal."""
    color_map = {
        "buy": "success",
        "sell": "danger",
        "hold": "warning"
    }
    return color_map.get(signal, "secondary")


def _get_signal_icon(signal: str) -> str:
    """Get Font Awesome icon for signal."""
    icon_map = {
        "buy": "arrow-up",
        "sell": "arrow-down",
        "hold": "minus"
    }
    return icon_map.get(signal, "question")


def _generate_currency_list(cryptos: List[str], active_symbol: str) -> str:
    """Generate HTML for currency list."""
    html = ""
    for crypto in cryptos:
        active_class = "active" if crypto == active_symbol else ""
        html += f"""
            <div class="currency-item {active_class}" onclick="window.location.href='/{crypto}'">
                <i class="fas fa-coins me-2"></i>
                {crypto}
            </div>
        """
    return html


def _generate_timeframe_list(timeframes: List[str]) -> str:
    """Generate HTML for timeframe list."""
    html = ""
    timeframe_labels = {
        "1m": "1 minute (1m)",
        "5m": "5 minutes (5m)",
        "15m": "15 minutes (15m)",
        "1h": "1 hour (1h)",
        "4h": "4 hours (4h)",
        "1d": "Daily (1d)"
    }
    
    for timeframe in timeframes:
        label = timeframe_labels.get(timeframe, timeframe)
        html += f"""
            <div class="timeframe-item" onclick="analyzeTimeframe('{timeframe}')">
                <span class="timeframe-label">{label}</span>
                <i class="fas fa-arrow-right"></i>
            </div>
        """
    return html
