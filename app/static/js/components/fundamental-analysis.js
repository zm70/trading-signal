/**
 * Fundamental Analysis Component
 * Handles fundamental analysis display and interactions
 */
class FundamentalAnalysis {
    constructor() {
        this.currentSymbol = null;
        this.fundamentalData = null;
        this.newsSentiment = null;
        this.socialMetrics = null;
        this.onChainMetrics = null;
        this.isLoading = false;
        
        this.init();
    }
    
    init() {
        this.bindEvents();
        this.setupAutoRefresh();
    }
    
    bindEvents() {
        // Bind to symbol changes
        document.addEventListener('symbolChanged', (e) => {
            this.currentSymbol = e.detail.symbol;
            this.loadFundamentalData();
        });
        
        // Bind to manual refresh button if it exists
        const refreshBtn = document.querySelector('#fundamental-refresh');
        if (refreshBtn) {
            refreshBtn.addEventListener('click', () => {
                this.loadFundamentalData();
            });
        }
        
        // Bind to weight adjustment sliders if they exist
        this.bindWeightSliders();
    }
    
    bindWeightSliders() {
        const technicalSlider = document.querySelector('#technical-weight-slider');
        const fundamentalSlider = document.querySelector('#fundamental-weight-slider');
        
        if (technicalSlider && fundamentalSlider) {
            technicalSlider.addEventListener('input', (e) => {
                const technicalWeight = parseFloat(e.target.value) / 100;
                const fundamentalWeight = 1 - technicalWeight;
                
                fundamentalSlider.value = (fundamentalWeight * 100).toFixed(0);
                this.updateAnalysisWeights(technicalWeight, fundamentalWeight);
            });
            
            fundamentalSlider.addEventListener('input', (e) => {
                const fundamentalWeight = parseFloat(e.target.value) / 100;
                const technicalWeight = 1 - fundamentalWeight;
                
                technicalSlider.value = (technicalWeight * 100).toFixed(0);
                this.updateAnalysisWeights(technicalWeight, fundamentalWeight);
            });
        }
    }
    
    async loadFundamentalData() {
        if (!this.currentSymbol || this.isLoading) return;
        
        this.isLoading = true;
        this.showLoadingState();
        
        try {
            // In a real implementation, you would make an API call here
            // For now, we'll simulate the data loading
            await this.simulateFundamentalDataLoad();
            
            this.renderFundamentalData();
            this.updateCombinedAnalysis();
            
        } catch (error) {
            console.error('Error loading fundamental data:', error);
            this.showErrorState(error.message);
        } finally {
            this.isLoading = false;
            this.hideLoadingState();
        }
    }
    
    async simulateFundamentalDataLoad() {
        // Simulate API delay
        await new Promise(resolve => setTimeout(resolve, 1000));
        
        // Simulate fundamental data
        this.fundamentalData = {
            marketCap: Math.random() * 1000000000000 + 1000000000,
            volume24h: Math.random() * 100000000000 + 10000000000,
            priceChange24h: (Math.random() - 0.5) * 20,
            priceChange7d: (Math.random() - 0.5) * 40,
            priceChange30d: (Math.random() - 0.5) * 60,
            dominance: Math.random() * 10,
            rank: Math.floor(Math.random() * 100) + 1
        };
        
        // Simulate news sentiment
        this.newsSentiment = {
            sentimentScore: (Math.random() - 0.5) * 2,
            sentimentLabel: ['positive', 'neutral', 'negative'][Math.floor(Math.random() * 3)],
            newsCount: Math.floor(Math.random() * 50) + 10,
            positiveNews: Math.floor(Math.random() * 20) + 5,
            negativeNews: Math.floor(Math.random() * 15) + 2,
            neutralNews: Math.floor(Math.random() * 15) + 3
        };
        
        // Simulate social metrics
        this.socialMetrics = {
            twitterFollowers: Math.floor(Math.random() * 5000000) + 100000,
            twitterSentiment: (Math.random() - 0.5) * 2,
            redditSubscribers: Math.floor(Math.random() * 1000000) + 50000,
            redditSentiment: (Math.random() - 0.5) * 2,
            telegramMembers: Math.floor(Math.random() * 500000) + 10000,
            githubActivity: ['High', 'Medium', 'Low'][Math.floor(Math.random() * 3)]
        };
        
        // Simulate on-chain metrics
        this.onChainMetrics = {
            activeAddresses: Math.floor(Math.random() * 2000000) + 100000,
            transactionCount: Math.floor(Math.random() * 1000000) + 50000,
            networkHashRate: Math.floor(Math.random() * 1000) + 100,
            stakingRatio: Math.random() * 30 + 5,
            defiTvl: Math.random() * 10000000 + 100000
        };
    }
    
    renderFundamentalData() {
        if (!this.fundamentalData) return;
        
        // Update fundamental score display
        const fundamentalScore = this.calculateFundamentalScore();
        this.updateFundamentalScore(fundamentalScore);
        
        // Update market data
        this.updateMarketData();
        
        // Update news sentiment
        this.updateNewsSentiment();
        
        // Update social metrics
        this.updateSocialMetrics();
        
        // Update on-chain metrics
        this.updateOnChainMetrics();
        
        // Update confidence score
        this.updateConfidenceScore();
    }
    
    calculateFundamentalScore() {
        let score = 50; // Base score
        
        // Market cap factor (0-20 points)
        if (this.fundamentalData.marketCap > 10000000000) score += 20;
        else if (this.fundamentalData.marketCap > 1000000000) score += 15;
        else if (this.fundamentalData.marketCap > 100000000) score += 10;
        else if (this.fundamentalData.marketCap > 10000000) score += 5;
        
        // Volume factor (0-15 points)
        const volumeMarketCapRatio = this.fundamentalData.volume24h / this.fundamentalData.marketCap;
        if (volumeMarketCapRatio > 0.1) score += 15;
        else if (volumeMarketCapRatio > 0.05) score += 10;
        else if (volumeMarketCapRatio > 0.02) score += 5;
        
        // Price change factors (0-15 points)
        if (this.fundamentalData.priceChange24h > 5) score += 5;
        else if (this.fundamentalData.priceChange24h < -5) score -= 5;
        
        if (this.fundamentalData.priceChange7d > 10) score += 5;
        else if (this.fundamentalData.priceChange7d < -10) score -= 5;
        
        if (this.fundamentalData.priceChange30d > 20) score += 5;
        else if (this.fundamentalData.priceChange30d < -20) score -= 5;
        
        // News sentiment factor (0-15 points)
        if (this.newsSentiment.sentimentLabel === 'positive') score += 15;
        else if (this.newsSentiment.sentimentLabel === 'negative') score -= 10;
        else if (this.newsSentiment.sentimentLabel === 'neutral') score += 5;
        
        // Social metrics factor (0-10 points)
        if (this.socialMetrics.twitterFollowers > 1000000) score += 5;
        if (this.socialMetrics.githubActivity === 'High') score += 5;
        
        // On-chain metrics factor (0-10 points)
        if (this.onChainMetrics.activeAddresses > 100000) score += 5;
        if (this.onChainMetrics.transactionCount > 100000) score += 5;
        
        return Math.max(0, Math.min(100, score));
    }
    
    updateFundamentalScore(score) {
        const scoreElement = document.querySelector('#fundamental-score');
        if (scoreElement) {
            scoreElement.textContent = score.toFixed(1);
        }
        
        // Update signal badge
        const signalElement = document.querySelector('#fundamental-signal');
        if (signalElement) {
            let signal = 'HOLD';
            let signalClass = 'warning';
            
            if (score >= 70) {
                signal = 'BUY';
                signalClass = 'success';
            } else if (score >= 55) {
                signal = 'BUY';
                signalClass = 'success';
            } else if (score >= 45) {
                signal = 'HOLD';
                signalClass = 'warning';
            } else if (score >= 30) {
                signal = 'SELL';
                signalClass = 'danger';
            } else {
                signal = 'SELL';
                signalClass = 'danger';
            }
            
            signalElement.className = `badge bg-${signalClass} signal-badge`;
            signalElement.textContent = signal;
        }
    }
    
    updateMarketData() {
        const elements = {
            'market-cap': this.formatCurrency(this.fundamentalData.marketCap),
            'volume-24h': this.formatCurrency(this.fundamentalData.volume24h),
            'price-change-24h': this.formatPercentage(this.fundamentalData.priceChange24h),
            'price-change-7d': this.formatPercentage(this.fundamentalData.priceChange7d),
            'dominance': this.fundamentalData.dominance.toFixed(2) + '%',
            'rank': '#' + this.fundamentalData.rank
        };
        
        Object.entries(elements).forEach(([id, value]) => {
            const element = document.querySelector(`#${id}`);
            if (element) {
                element.textContent = value;
            }
        });
    }
    
    updateNewsSentiment() {
        const elements = {
            'sentiment-score': this.newsSentiment.sentimentScore.toFixed(2),
            'news-count': this.newsSentiment.newsCount,
            'positive-news': this.newsSentiment.positiveNews,
            'negative-news': this.newsSentiment.negativeNews,
            'neutral-news': this.newsSentiment.neutralNews
        };
        
        Object.entries(elements).forEach(([id, value]) => {
            const element = document.querySelector(`#${id}`);
            if (element) {
                element.textContent = value;
            }
        });
        
        // Update sentiment label
        const sentimentLabel = document.querySelector('#sentiment-label');
        if (sentimentLabel) {
            sentimentLabel.textContent = this.newsSentiment.sentimentLabel.toUpperCase();
            sentimentLabel.className = `badge bg-${this.getSentimentColor(this.newsSentiment.sentimentLabel)}`;
        }
    }
    
    updateSocialMetrics() {
        const elements = {
            'twitter-followers': this.formatNumber(this.socialMetrics.twitterFollowers),
            'reddit-subscribers': this.formatNumber(this.socialMetrics.redditSubscribers),
            'telegram-members': this.formatNumber(this.socialMetrics.telegramMembers),
            'github-activity': this.socialMetrics.githubActivity
        };
        
        Object.entries(elements).forEach(([id, value]) => {
            const element = document.querySelector(`#${id}`);
            if (element) {
                element.textContent = value;
            }
        });
    }
    
    updateOnChainMetrics() {
        const elements = {
            'active-addresses': this.formatNumber(this.onChainMetrics.activeAddresses),
            'transaction-count': this.formatNumber(this.onChainMetrics.transactionCount),
            'hash-rate': this.formatNumber(this.onChainMetrics.networkHashRate),
            'staking-ratio': this.onChainMetrics.stakingRatio.toFixed(1) + '%',
            'defi-tvl': this.formatCurrency(this.onChainMetrics.defiTvl)
        };
        
        Object.entries(elements).forEach(([id, value]) => {
            const element = document.querySelector(`#${id}`);
            if (element) {
                element.textContent = value;
            }
        });
    }
    
    updateConfidenceScore() {
        let confidence = 0;
        let totalFactors = 0;
        
        // Fundamental data availability
        if (this.fundamentalData.marketCap) confidence += 25;
        if (this.fundamentalData.volume24h) confidence += 15;
        if (this.fundamentalData.priceChange24h !== null) confidence += 10;
        totalFactors += 3;
        
        // News sentiment availability
        if (this.newsSentiment) confidence += 20;
        totalFactors += 1;
        
        // Social metrics availability
        if (this.socialMetrics) confidence += 15;
        totalFactors += 1;
        
        // On-chain metrics availability
        if (this.onChainMetrics) confidence += 15;
        totalFactors += 1;
        
        // Normalize to 0-100 range
        if (totalFactors > 0) {
            confidence = (confidence / totalFactors) * 100;
        }
        
        const confidenceElement = document.querySelector('#fundamental-confidence');
        if (confidenceElement) {
            confidenceElement.textContent = confidence.toFixed(1) + '%';
        }
    }
    
    updateCombinedAnalysis() {
        // This would integrate with the technical analysis to update the combined signal
        // For now, we'll just log the fundamental analysis completion
        console.log('Fundamental analysis completed, combined analysis updated');
        
        // Dispatch event for other components
        document.dispatchEvent(new CustomEvent('fundamentalAnalysisUpdated', {
            detail: {
                symbol: this.currentSymbol,
                fundamentalScore: this.calculateFundamentalScore(),
                confidence: this.calculateConfidenceScore()
            }
        }));
    }
    
    updateAnalysisWeights(technicalWeight, fundamentalWeight) {
        // Update the analysis weights and recalculate combined analysis
        console.log(`Weights updated: Technical=${technicalWeight}, Fundamental=${fundamentalWeight}`);
        
        // Dispatch event for weight changes
        document.dispatchEvent(new CustomEvent('analysisWeightsChanged', {
            detail: {
                technicalWeight,
                fundamentalWeight
            }
        }));
    }
    
    setupAutoRefresh() {
        // Auto-refresh fundamental data every 5 minutes
        setInterval(() => {
            if (this.currentSymbol && !this.isLoading) {
                this.loadFundamentalData();
            }
        }, 5 * 60 * 1000);
    }
    
    showLoadingState() {
        const loadingElement = document.querySelector('#fundamental-loading');
        if (loadingElement) {
            loadingElement.style.display = 'block';
        }
        
        // Add loading class to cards
        document.querySelectorAll('.analysis-card').forEach(card => {
            card.classList.add('loading');
        });
    }
    
    hideLoadingState() {
        const loadingElement = document.querySelector('#fundamental-loading');
        if (loadingElement) {
            loadingElement.style.display = 'none';
        }
        
        // Remove loading class from cards
        document.querySelectorAll('.analysis-card').forEach(card => {
            card.classList.remove('loading');
        });
    }
    
    showErrorState(message) {
        const errorElement = document.querySelector('#fundamental-error');
        if (errorElement) {
            errorElement.textContent = message;
            errorElement.style.display = 'block';
        }
    }
    
    // Utility functions
    formatCurrency(value) {
        if (value >= 1e12) return `$${(value / 1e12).toFixed(2)}T`;
        if (value >= 1e9) return `$${(value / 1e9).toFixed(2)}B`;
        if (value >= 1e6) return `$${(value / 1e6).toFixed(2)}M`;
        if (value >= 1e3) return `$${(value / 1e3).toFixed(2)}K`;
        return `$${value.toFixed(2)}`;
    }
    
    formatPercentage(value) {
        const sign = value >= 0 ? '+' : '';
        return `${sign}${value.toFixed(2)}%`;
    }
    
    formatNumber(value) {
        if (value >= 1e6) return `${(value / 1e6).toFixed(1)}M`;
        if (value >= 1e3) return `${(value / 1e3).toFixed(1)}K`;
        return value.toLocaleString();
    }
    
    getSentimentColor(sentiment) {
        switch (sentiment) {
            case 'positive': return 'success';
            case 'negative': return 'danger';
            default: return 'warning';
        }
    }
    
    calculateConfidenceScore() {
        // This would be a more sophisticated calculation
        return 75.0; // Placeholder
    }
}

// Initialize the component when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.fundamentalAnalysis = new FundamentalAnalysis();
});

// Export for module usage
if (typeof module !== 'undefined' && module.exports) {
    module.exports = FundamentalAnalysis;
}
