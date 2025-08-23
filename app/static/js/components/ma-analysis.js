/**
 * Moving Average Analysis Component
 * Handles Moving Average specific functionality and interactions
 */

class MAAnalysis {
    constructor() {
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.initializeTooltips();
        this.addInteractiveFeatures();
    }

    setupEventListeners() {
        // Add event listeners for Moving Average specific interactions
        document.addEventListener('DOMContentLoaded', () => {
            this.setupMAEventListeners();
        });
    }

    setupMAEventListeners() {
        // Add hover effects for MA values
        const maValues = document.querySelectorAll('.ma-value');
        maValues.forEach(value => {
            value.addEventListener('mouseenter', this.handleMAValueHover.bind(this));
            value.addEventListener('mouseleave', this.handleMAValueLeave.bind(this));
        });

        // Add click events for trend indicators
        const trendIndicators = document.querySelectorAll('.trend-indicator');
        trendIndicators.forEach(indicator => {
            indicator.addEventListener('click', this.handleTrendIndicatorClick.bind(this));
        });
    }

    handleMAValueHover(event) {
        const value = event.target;
        const tooltip = this.createTooltip(value);
        document.body.appendChild(tooltip);
        
        // Position tooltip
        const rect = value.getBoundingClientRect();
        tooltip.style.left = rect.left + (rect.width / 2) - (tooltip.offsetWidth / 2) + 'px';
        tooltip.style.top = rect.top - tooltip.offsetHeight - 10 + 'px';
    }

    handleMAValueLeave(event) {
        const tooltips = document.querySelectorAll('.ma-tooltip');
        tooltips.forEach(tooltip => tooltip.remove());
    }

    createTooltip(element) {
        const tooltip = document.createElement('div');
        tooltip.className = 'ma-tooltip';
        tooltip.style.cssText = `
            position: fixed;
            background: rgba(0, 0, 0, 0.9);
            color: white;
            padding: 8px 12px;
            border-radius: 6px;
            font-size: 12px;
            z-index: 1000;
            pointer-events: none;
            white-space: nowrap;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
        `;
        
        // Get the MA type from the element
        const maType = element.textContent.trim();
        tooltip.textContent = this.getMATooltipText(maType);
        
        return tooltip;
    }

    getMATooltipText(maType) {
        const tooltipTexts = {
            'SMA 20': 'Simple Moving Average over 20 periods - Short-term trend indicator',
            'SMA 50': 'Simple Moving Average over 50 periods - Medium-term trend indicator',
            'EMA 12': 'Exponential Moving Average over 12 periods - Fast trend indicator',
            'EMA 26': 'Exponential Moving Average over 26 periods - Slow trend indicator'
        };
        
        return tooltipTexts[maType] || 'Moving Average indicator';
    }

    handleTrendIndicatorClick(event) {
        const indicator = event.target;
        const trendType = indicator.textContent.trim();
        
        // Show detailed trend explanation
        this.showTrendExplanation(trendType);
    }

    showTrendExplanation(trendType) {
        const explanations = {
            'Bullish': 'Price is above key moving averages, indicating upward momentum. Consider buying opportunities.',
            'Bearish': 'Price is below key moving averages, indicating downward momentum. Consider selling or waiting.',
            'Neutral': 'Mixed signals from moving averages. Wait for clearer trend direction.'
        };
        
        const explanation = explanations[trendType] || 'Trend analysis information';
        
        // Create and show modal or notification
        this.showNotification(explanation, 'info');
    }

    showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `ma-notification ma-notification-${type}`;
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: ${type === 'info' ? '#3498db' : type === 'success' ? '#2ecc71' : '#e74c3c'};
            color: white;
            padding: 15px 20px;
            border-radius: 8px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
            z-index: 1001;
            max-width: 300px;
            animation: slideInRight 0.3s ease;
        `;
        
        notification.textContent = message;
        document.body.appendChild(notification);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            notification.style.animation = 'slideOutRight 0.3s ease';
            setTimeout(() => notification.remove(), 300);
        }, 5000);
    }

    initializeTooltips() {
        // Add CSS for tooltip animations
        if (!document.getElementById('ma-tooltip-styles')) {
            const style = document.createElement('style');
            style.id = 'ma-tooltip-styles';
            style.textContent = `
                @keyframes slideInRight {
                    from { transform: translateX(100%); opacity: 0; }
                    to { transform: translateX(0); opacity: 1; }
                }
                @keyframes slideOutRight {
                    from { transform: translateX(0); opacity: 1; }
                    to { transform: translateX(100%); opacity: 0; }
                }
                
                .ma-tooltip {
                    animation: fadeIn 0.2s ease;
                }
                
                @keyframes fadeIn {
                    from { opacity: 0; transform: translateY(-10px); }
                    to { opacity: 1; transform: translateY(0); }
                }
            `;
            document.head.appendChild(style);
        }
    }

    addInteractiveFeatures() {
        // Add interactive features for Moving Average analysis
        this.addTrendVisualization();
        this.addCrossOverAlerts();
    }

    addTrendVisualization() {
        // Add visual trend indicators
        const trendElements = document.querySelectorAll('.trend-indicator');
        trendElements.forEach(element => {
            const trend = element.textContent.trim().toLowerCase();
            element.style.cursor = 'pointer';
            
            // Add trend-specific styling
            if (trend === 'bullish') {
                element.style.color = '#2ecc71';
                element.style.fontWeight = 'bold';
            } else if (trend === 'bearish') {
                element.style.color = '#e74c3c';
                element.style.fontWeight = 'bold';
            } else {
                element.style.color = '#f39c12';
            }
        });
    }

    addCrossOverAlerts() {
        // Add alerts for golden/death cross events
        const goldenCross = document.querySelector('.stat-value:contains("Yes")');
        const deathCross = document.querySelector('.stat-value:contains("Yes")');
        
        if (goldenCross && goldenCross.previousElementSibling.textContent.includes('Golden Cross')) {
            this.showNotification('Golden Cross detected! This is a bullish signal.', 'success');
        }
        
        if (deathCross && deathCross.previousElementSibling.textContent.includes('Death Cross')) {
            this.showNotification('Death Cross detected! This is a bearish signal.', 'warning');
        }
    }

    // Utility methods
    static formatMAValue(value, decimals = 4) {
        return parseFloat(value).toFixed(decimals);
    }

    static getTrendColor(trend) {
        const colors = {
            'bullish': '#2ecc71',
            'bearish': '#e74c3c',
            'neutral': '#f39c12'
        };
        return colors[trend.toLowerCase()] || '#95a5a6';
    }

    static getSignalStrength(maAnalysis) {
        // Calculate signal strength based on MA analysis
        let strength = 0;
        
        if (maAnalysis.price_above_sma20) strength += 25;
        if (maAnalysis.price_above_sma50) strength += 25;
        if (maAnalysis.golden_cross) strength += 25;
        if (maAnalysis.trend === 'bullish') strength += 25;
        
        return strength;
    }
}

// Initialize MA Analysis component
const maAnalysis = new MAAnalysis();

// Export for use in other files
if (typeof module !== 'undefined' && module.exports) {
    module.exports = MAAnalysis;
}
