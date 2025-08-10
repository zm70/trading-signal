/**
 * Enhanced Signal Card Component
 * Handles RSI, MACD, and Combined Analysis displays with animations
 */
class SignalCard {
    constructor() {
        this.init();
    }

    init() {
        this.setupAnimations();
        this.setupInteractions();
        this.setupAutoRefresh();
    }

    setupAnimations() {
        // Animate RSI value with counter effect
        this.animateRSI();
        
        // Animate MACD values with staggered timing
        this.animateMACD();
        
        // Animate confidence score
        this.animateConfidence();
        
        // Add entrance animations
        this.addEntranceAnimations();
    }

    animateRSI() {
        const rsiValue = document.querySelector('.rsi-value');
        if (rsiValue) {
            const finalValue = parseFloat(rsiValue.textContent);
            let currentValue = 0;
            const increment = finalValue / 50;
            
            const timer = setInterval(() => {
                currentValue += increment;
                if (currentValue >= finalValue) {
                    currentValue = finalValue;
                    clearInterval(timer);
                    this.addPulseEffect(rsiValue);
                }
                rsiValue.textContent = currentValue.toFixed(2);
            }, 50);
        }
    }

    animateMACD() {
        const macdValues = document.querySelectorAll('.macd-value');
        macdValues.forEach((element, index) => {
            const finalValue = parseFloat(element.textContent);
            let currentValue = 0;
            const increment = finalValue / 30;
            
            setTimeout(() => {
                const timer = setInterval(() => {
                    currentValue += increment;
                    if (currentValue >= finalValue) {
                        currentValue = finalValue;
                        clearInterval(timer);
                        this.addPulseEffect(element);
                    }
                    element.textContent = currentValue.toFixed(4);
                }, 30);
            }, index * 200); // Stagger the animations
        });
    }

    animateConfidence() {
        const confidenceElement = document.querySelector('.confidence-score .badge');
        if (confidenceElement) {
            const confidenceText = confidenceElement.textContent;
            const confidenceMatch = confidenceText.match(/(\d+\.?\d*)/);
            if (confidenceMatch) {
                const finalConfidence = parseFloat(confidenceMatch[1]);
                let currentConfidence = 0;
                const increment = finalConfidence / 40;
                
                setTimeout(() => {
                    const timer = setInterval(() => {
                        currentConfidence += increment;
                        if (currentConfidence >= finalConfidence) {
                            currentConfidence = finalConfidence;
                            clearInterval(timer);
                            this.addPulseEffect(confidenceElement);
                        }
                        confidenceElement.textContent = `Confidence: ${currentConfidence.toFixed(1)}%`;
                    }, 40);
                }, 1000);
            }
        }
    }

    addEntranceAnimations() {
        const cards = document.querySelectorAll('.signal-card');
        cards.forEach((card, index) => {
            card.style.opacity = '0';
            card.style.transform = 'translateY(30px)';
            
            setTimeout(() => {
                card.style.transition = 'all 0.6s ease';
                card.style.opacity = '1';
                card.style.transform = 'translateY(0)';
            }, index * 200);
        });
    }

    addPulseEffect(element) {
        element.style.animation = 'pulse 0.6s ease-in-out';
        setTimeout(() => {
            element.style.animation = '';
        }, 600);
    }

    setupInteractions() {
        // Add hover effects to signal badges
        const signalBadges = document.querySelectorAll('.signal-badge');
        signalBadges.forEach(badge => {
            badge.addEventListener('mouseenter', () => {
                this.enhanceBadge(badge);
            });
            
            badge.addEventListener('mouseleave', () => {
                this.resetBadge(badge);
            });
        });

        // Add click effects to info cards
        const infoCards = document.querySelectorAll('.info-card');
        infoCards.forEach(card => {
            card.addEventListener('click', () => {
                this.showCardDetails(card);
            });
        });

        // Add keyboard navigation
        this.setupKeyboardNavigation();
    }

    enhanceBadge(badge) {
        badge.style.transform = 'scale(1.1)';
        badge.style.boxShadow = '0 8px 25px rgba(0, 0, 0, 0.3)';
        badge.style.transition = 'all 0.3s ease';
    }

    resetBadge(badge) {
        badge.style.transform = 'scale(1)';
        badge.style.boxShadow = '';
    }

    showCardDetails(card) {
        // Create a tooltip or expand the card with more information
        const tooltip = document.createElement('div');
        tooltip.className = 'card-tooltip';
        tooltip.innerHTML = `
            <div class="tooltip-content">
                <h6>${card.querySelector('.info-text strong').textContent}</h6>
                <p>Click for detailed analysis</p>
            </div>
        `;
        
        card.appendChild(tooltip);
        
        setTimeout(() => {
            if (tooltip.parentNode) {
                tooltip.parentNode.removeChild(tooltip);
            }
        }, 3000);
    }

    setupKeyboardNavigation() {
        document.addEventListener('keydown', (e) => {
            switch(e.key) {
                case 'ArrowUp':
                    this.navigateCards('up');
                    break;
                case 'ArrowDown':
                    this.navigateCards('down');
                    break;
                case 'Enter':
                    this.activateSelectedCard();
                    break;
            }
        });
    }

    navigateCards(direction) {
        const cards = document.querySelectorAll('.signal-card');
        const currentIndex = Array.from(cards).findIndex(card => 
            card.classList.contains('selected')
        );
        
        let newIndex;
        if (direction === 'up') {
            newIndex = currentIndex > 0 ? currentIndex - 1 : cards.length - 1;
        } else {
            newIndex = currentIndex < cards.length - 1 ? currentIndex + 1 : 0;
        }
        
        // Remove previous selection
        cards.forEach(card => card.classList.remove('selected'));
        
        // Add new selection
        cards[newIndex].classList.add('selected');
        cards[newIndex].scrollIntoView({ behavior: 'smooth', block: 'center' });
    }

    activateSelectedCard() {
        const selectedCard = document.querySelector('.signal-card.selected');
        if (selectedCard) {
            this.showCardDetails(selectedCard);
        }
    }

    setupAutoRefresh() {
        // Auto-refresh every 5 minutes if the page is visible
        setInterval(() => {
            if (!document.hidden && this.shouldRefresh()) {
                this.refreshData();
            }
        }, 5 * 60 * 1000);
    }

    shouldRefresh() {
        // Check if we should refresh based on user activity
        const lastActivity = this.getLastActivity();
        const now = Date.now();
        return (now - lastActivity) > 4 * 60 * 1000; // 4 minutes
    }

    getLastActivity() {
        return this.lastActivity || Date.now();
    }

    refreshData() {
        // Show refresh indicator
        this.showRefreshIndicator();
        
        // Reload the page after a short delay
        setTimeout(() => {
            window.location.reload();
        }, 1000);
    }

    showRefreshIndicator() {
        const refreshIndicator = document.createElement('div');
        refreshIndicator.className = 'refresh-indicator';
        refreshIndicator.innerHTML = `
            <div class="spinner-border text-primary" role="status">
                <span class="visually-hidden">Refreshing...</span>
            </div>
            <span class="ms-2">Refreshing data...</span>
        `;
        
        document.body.appendChild(refreshIndicator);
        
        setTimeout(() => {
            if (refreshIndicator.parentNode) {
                refreshIndicator.parentNode.removeChild(refreshIndicator);
            }
        }, 1000);
    }

    // Utility methods
    static formatNumber(num, decimals = 2) {
        return parseFloat(num).toFixed(decimals);
    }

    static addLoadingState(element) {
        element.classList.add('loading');
        element.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Loading...';
    }

    static removeLoadingState(element, originalContent) {
        element.classList.remove('loading');
        element.innerHTML = originalContent;
    }
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    new SignalCard();
});

// Add CSS animations
const style = document.createElement('style');
style.textContent = `
    @keyframes pulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.05); }
        100% { transform: scale(1); }
    }
    
    .card-tooltip {
        position: absolute;
        top: -40px;
        left: 50%;
        transform: translateX(-50%);
        background: rgba(0, 0, 0, 0.8);
        color: white;
        padding: 8px 12px;
        border-radius: 6px;
        font-size: 0.8rem;
        z-index: 1000;
        animation: fadeIn 0.3s ease;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateX(-50%) translateY(10px); }
        to { opacity: 1; transform: translateX(-50%) translateY(0); }
    }
    
    .refresh-indicator {
        position: fixed;
        top: 20px;
        right: 20px;
        background: white;
        padding: 15px 20px;
        border-radius: 10px;
        box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
        z-index: 1000;
        display: flex;
        align-items: center;
        animation: slideIn 0.3s ease;
    }
    
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    
    .signal-card.selected {
        border-left-color: #e74c3c !important;
        box-shadow: 0 15px 40px rgba(231, 76, 60, 0.2) !important;
    }
    
    .signal-card {
        transition: all 0.3s ease;
    }
    
    .signal-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px rgba(0, 0, 0, 0.15);
    }
`;

document.head.appendChild(style);

// Export for use in other files
if (typeof module !== 'undefined' && module.exports) {
    module.exports = SignalCard;
}
