// Detailed Analysis Component
class DetailedAnalysis {
    constructor() {
        this.modalId = 'detailedAnalysisModal';
        this.timeframes = [
            { label: '1 minute (1m)', value: '1m' },
            { label: '5 minutes (5m)', value: '5m' },
            { label: '15 minutes (15m)', value: '15m' },
            { label: '1 hour (1h)', value: '1h' },
            { label: '4 hours (4h)', value: '4h' },
            { label: 'Daily (1d)', value: '1d' }
        ];
    }

    // Show detailed analysis modal
    show(symbol) {
        const modal = this.createModal(symbol);
        document.body.appendChild(modal);
        
        // Show the modal using Bootstrap
        const bootstrapModal = new bootstrap.Modal(modal);
        bootstrapModal.show();
        
        // Remove modal from DOM when hidden
        modal.addEventListener('hidden.bs.modal', () => {
            document.body.removeChild(modal);
        });
    }

    // Create modal HTML
    createModal(symbol) {
        const modal = document.createElement('div');
        modal.className = 'modal fade';
        modal.id = this.modalId;
        
        modal.innerHTML = `
            <div class="modal-dialog modal-lg">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">
                            <i class="fas fa-chart-line me-2"></i>
                            Detailed Analysis: ${symbol}/USDT
                        </h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <div class="row">
                            <div class="col-md-6">
                                <h6 class="text-primary mb-3">Popular Timeframes for Trading Signals</h6>
                                <div class="timeframe-list">
                                    ${this.renderTimeframes(symbol)}
                                </div>
                            </div>
                            <div class="col-md-6">
                                <div class="analysis-info">
                                    <h6 class="text-info mb-3">Analysis Information</h6>
                                    <p><strong>Symbol:</strong> ${symbol}/USDT</p>
                                    <p><strong>Exchange:</strong> Binance</p>
                                    <p><strong>Indicator:</strong> RSI (Relative Strength Index)</p>
                                    <p><strong>Data Points:</strong> 100 candles per timeframe</p>
                                    <p><strong>Signal Types:</strong> Buy, Sell, Hold</p>
                                </div>
                            </div>
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
                        <button type="button" class="btn btn-primary" onclick="window.location.href='/${symbol}'">
                            <i class="fas fa-chart-area me-2"></i>View Current Analysis
                        </button>
                    </div>
                </div>
            </div>
        `;
        
        return modal;
    }

    // Render timeframes list
    renderTimeframes(symbol) {
        return this.timeframes.map(timeframe => `
            <div class="timeframe-item" onclick="detailedAnalysis.analyzeTimeframe('${symbol}', '${timeframe.value}')">
                <span class="timeframe-label">${timeframe.label}</span>
                <i class="fas fa-arrow-right"></i>
            </div>
        `).join('');
    }

    // Analyze specific timeframe
    analyzeTimeframe(symbol, interval) {
        window.location.href = '/' + symbol + '?interval=' + interval;
    }
}

// Create global instance
const detailedAnalysis = new DetailedAnalysis();

// Export for use in other files
if (typeof module !== 'undefined' && module.exports) {
    module.exports = DetailedAnalysis;
}
