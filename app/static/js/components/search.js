// Smart Search Component with Popularity Management
class CurrencySearch {
    constructor() {
        this.searchInput = null;
        this.searchResult = null;
        this.defaultCryptoList = [
            "BTC", "ETH", "BNB", "ADA", "DOT", "LINK", 
            "AVAX", "LTC", "XRP", "DOGE", 
            "TRX", "ETC"
        ];
        this.maxListSize = 12; // Maximum number of currencies to show
        this.init();
    }

    // Initialize search component
    init() {
        this.searchInput = document.getElementById('currencySearch');
        this.searchResult = document.getElementById('searchResult');
        
        if (this.searchInput) {
            this.bindEvents();
            this.loadSmartCurrencyList();
        }
    }

    // Load smart currency list from localStorage or use default
    loadSmartCurrencyList() {
        const savedList = localStorage.getItem('smartCurrencyList');
        if (savedList) {
            try {
                this.cryptoList = JSON.parse(savedList);
                console.log('Loaded smart currency list:', this.cryptoList);
            } catch (e) {
                console.error('Error loading saved list, using default:', e);
                this.cryptoList = [...this.defaultCryptoList];
            }
        } else {
            this.cryptoList = [...this.defaultCryptoList];
            this.saveSmartCurrencyList();
        }
        
        // Update the sidebar with current list
        this.updateSidebarList();
    }

    // Save smart currency list to localStorage
    saveSmartCurrencyList() {
        try {
            localStorage.setItem('smartCurrencyList', JSON.stringify(this.cryptoList));
            console.log('Saved smart currency list:', this.cryptoList);
        } catch (e) {
            console.error('Error saving list:', e);
        }
    }

    // Update sidebar currency list
    updateSidebarList() {
        const currencyList = document.querySelector('.currency-list');
        if (!currencyList) return;

        // Clear current list
        currencyList.innerHTML = '';

        // Add currencies with current order
        this.cryptoList.forEach((crypto, index) => {
            const item = document.createElement('div');
            item.className = 'currency-item';
            
            // Check if this is the current active currency
            const currentSymbol = this.getCurrentSymbol();
            if (crypto === currentSymbol) {
                item.classList.add('active');
            }
            
            item.innerHTML = `
                <i class="fas fa-coins me-2"></i>
                ${crypto}
            `;
            
            // Bind events
            item.addEventListener('mouseenter', this.handleMouseEnter.bind(this));
            item.addEventListener('mouseleave', this.handleMouseLeave.bind(this));
            item.addEventListener('click', () => this.handleCurrencyClick(crypto));
            
            currencyList.appendChild(item);
        });
    }

    // Get current symbol from URL
    getCurrentSymbol() {
        const path = window.location.pathname;
        const symbol = path.substring(1); // Remove leading slash
        return symbol || 'BTC';
    }

    // Handle mouse enter for currency items
    handleMouseEnter(event) {
        const item = event.currentTarget;
        item.style.transform = 'translateX(5px) scale(1.02)';
        item.style.transition = 'all 0.3s ease';
    }

    // Handle mouse leave for currency items
    handleMouseLeave(event) {
        const item = event.currentTarget;
        item.style.transform = 'translateX(0) scale(1)';
    }

    // Handle currency click
    handleCurrencyClick(symbol) {
        // Boost popularity of clicked currency
        this.boostCurrencyPopularity(symbol);
        
        // Navigate to currency page
        window.location.href = '/' + symbol;
    }

    // Boost currency popularity (move to top)
    boostCurrencyPopularity(symbol) {
        console.log(`Boosting popularity for ${symbol}`);
        
        // Remove from current position
        const currentIndex = this.cryptoList.indexOf(symbol);
        if (currentIndex > -1) {
            this.cryptoList.splice(currentIndex, 1);
        }
        
        // Add to top
        this.cryptoList.unshift(symbol);
        
        // If list is too long, remove the least popular (last item)
        if (this.cryptoList.length > this.maxListSize) {
            const removed = this.cryptoList.pop();
            console.log(`Removed least popular currency: ${removed}`);
        }
        
        // Save and update
        this.saveSmartCurrencyList();
        this.updateSidebarList();
        
        // Show popularity boost animation
        this.showPopularityBoost(symbol);
    }

    // Show popularity boost animation
    showPopularityBoost(symbol) {
        // Create floating notification
        const notification = document.createElement('div');
        notification.className = 'popularity-boost-notification';
        notification.innerHTML = `
            <div class="boost-content">
                <span class="boost-icon">🚀</span>
                <span class="boost-text">${symbol} moved to top!</span>
            </div>
        `;
        
        // Style the notification
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 20px;
            border-radius: 10px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
            z-index: 9999;
            transform: translateX(100%);
            transition: transform 0.5s ease;
            font-weight: 600;
        `;
        
        document.body.appendChild(notification);
        
        // Animate in
        setTimeout(() => {
            notification.style.transform = 'translateX(0)';
        }, 100);
        
        // Animate out and remove
        setTimeout(() => {
            notification.style.transform = 'translateX(100%)';
            setTimeout(() => {
                document.body.removeChild(notification);
            }, 500);
        }, 3000);
    }

    // Bind event listeners
    bindEvents() {
        this.searchInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.search();
            }
        });

        // Add input event for real-time search
        this.searchInput.addEventListener('input', (e) => {
            if (e.target.value.trim() === '') {
                this.hideResults();
            }
        });
    }

    // Perform search
    search() {
        const searchTerm = this.searchInput.value.trim().toUpperCase();
        
        if (!searchTerm) {
            this.hideResults();
            return;
        }
        
        // Check if it's in our current list
        const isInCurrentList = this.cryptoList.includes(searchTerm);
        
        if (isInCurrentList) {
            // If it's in current list, boost popularity and navigate
            this.boostCurrencyPopularity(searchTerm);
            window.location.href = '/' + searchTerm;
            return;
        }
        
        // If not in current list, add it directly and navigate
        this.addNewCurrency(searchTerm);
    }

    // Hide search results
    hideResults() {
        this.searchResult.style.display = 'none';
    }

    // Add new currency to the list
    addNewCurrency(symbol) {
        console.log(`Adding new currency: ${symbol}`);
        
        // Add to top of list
        this.cryptoList.unshift(symbol);
        
        // If list is too long, remove the least popular (last item)
        if (this.cryptoList.length > this.maxListSize) {
            const removed = this.cryptoList.pop();
            console.log(`Removed least popular currency: ${removed}`);
        }
        
        // Save and update
        this.saveSmartCurrencyList();
        this.updateSidebarList();
        
        // Show success message
        this.showPopularityBoost(symbol);
        
        // Navigate to the new currency immediately
        window.location.href = '/' + symbol;
    }

    // Clear search
    clear() {
        this.searchInput.value = '';
        this.hideResults();
    }

    // Get search term
    getSearchTerm() {
        return this.searchInput.value.trim();
    }

    // Set search term
    setSearchTerm(term) {
        this.searchInput.value = term;
    }

    // Reset to default list
    resetToDefault() {
        this.cryptoList = [...this.defaultCryptoList];
        this.saveSmartCurrencyList();
        this.updateSidebarList();
        console.log('Reset to default currency list');
    }

    // Get current currency list
    getCurrentList() {
        return [...this.cryptoList];
    }

    // Get popularity stats
    getPopularityStats() {
        return {
            total: this.cryptoList.length,
            top3: this.cryptoList.slice(0, 3),
            top6: this.cryptoList.slice(0, 6),
            recent: this.cryptoList.slice(0, 5)
        };
    }

    // Show popularity statistics
    showPopularityStats() {
        const stats = this.getPopularityStats();
        
        // Create modal for stats
        const modal = document.createElement('div');
        modal.className = 'popularity-stats-modal';
        modal.innerHTML = `
            <div class="stats-modal-content">
                <div class="stats-modal-header">
                    <h4><i class="fas fa-chart-bar me-2"></i>Popularity Statistics</h4>
                    <button class="close-btn" onclick="this.closest('.popularity-stats-modal').remove()">
                        <i class="fas fa-times"></i>
                    </button>
                </div>
                <div class="stats-modal-body">
                    <div class="stats-section">
                        <h5><i class="fas fa-fire me-2"></i>Top 3 Most Popular</h5>
                        <div class="top-currencies">
                            ${stats.top3.map((crypto, index) => `
                                <div class="top-currency-item rank-${index + 1}">
                                    <span class="rank-number">#${index + 1}</span>
                                    <span class="currency-symbol">${crypto}</span>
                                    <span class="rank-icon">${index === 0 ? '🥇' : index === 1 ? '🥈' : '🥉'}</span>
                                </div>
                            `).join('')}
                        </div>
                    </div>
                    
                    <div class="stats-section">
                        <h5><i class="fas fa-star me-2"></i>Top 6 Trending</h5>
                        <div class="trending-currencies">
                            ${stats.top6.map((crypto, index) => `
                                <div class="trending-currency-item">
                                    <span class="trending-rank">#${index + 1}</span>
                                    <span class="trending-symbol">${crypto}</span>
                                    <span class="trending-status">${index < 3 ? '🔥 Hot' : '⭐ Popular'}</span>
                                </div>
                            `).join('')}
                        </div>
                    </div>
                    
                    <div class="stats-section">
                        <h5><i class="fas fa-info-circle me-2"></i>List Information</h5>
                        <div class="list-info">
                            <div class="info-item">
                                <span class="info-label">Total Currencies:</span>
                                <span class="info-value">${stats.total}</span>
                            </div>
                            <div class="info-item">
                                <span class="info-label">Max List Size:</span>
                                <span class="info-value">${this.maxListSize}</span>
                            </div>
                            <div class="info-item">
                                <span class="info-label">Last Updated:</span>
                                <span class="info-value">${new Date().toLocaleTimeString()}</span>
                            </div>
                        </div>
                    </div>
                </div>
                <div class="stats-modal-footer">
                    <button class="btn btn-primary" onclick="currencySearch.resetToDefault()">
                        <i class="fas fa-undo me-1"></i>Reset to Default
                    </button>
                    <button class="btn btn-secondary" onclick="this.closest('.popularity-stats-modal').remove()">
                        Close
                    </button>
                </div>
            </div>
        `;
        
        // Style the modal
        modal.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.7);
            z-index: 10000;
            display: flex;
            align-items: center;
            justify-content: center;
            animation: fadeIn 0.3s ease;
        `;
        
        document.body.appendChild(modal);
        
        // Add fade in animation
        const style = document.createElement('style');
        style.textContent = `
            @keyframes fadeIn {
                from { opacity: 0; }
                to { opacity: 1; }
            }
            
            .popularity-stats-modal .stats-modal-content {
                background: white;
                border-radius: 15px;
                max-width: 500px;
                width: 90%;
                max-height: 80vh;
                overflow-y: auto;
                animation: slideUp 0.3s ease;
            }
            
            @keyframes slideUp {
                from { transform: translateY(50px); opacity: 0; }
                to { transform: translateY(0); opacity: 1; }
            }
            
            .stats-modal-header {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 20px;
                border-radius: 15px 15px 0 0;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }
            
            .stats-modal-header h4 {
                margin: 0;
                font-weight: 600;
            }
            
            .close-btn {
                background: none;
                border: none;
                color: white;
                font-size: 1.2rem;
                cursor: pointer;
                padding: 5px;
                border-radius: 50%;
                transition: background 0.3s ease;
            }
            
            .close-btn:hover {
                background: rgba(255, 255, 255, 0.2);
            }
            
            .stats-modal-body {
                padding: 20px;
            }
            
            .stats-section {
                margin-bottom: 25px;
            }
            
            .stats-section h5 {
                color: #2c3e50;
                margin-bottom: 15px;
                font-weight: 600;
                border-bottom: 2px solid #ecf0f1;
                padding-bottom: 8px;
            }
            
            .top-currencies .top-currency-item {
                display: flex;
                align-items: center;
                padding: 12px;
                margin: 8px 0;
                border-radius: 10px;
                background: #f8f9fa;
                border-left: 4px solid #3498db;
            }
            
            .top-currencies .rank-1 { border-left-color: #f39c12; }
            .top-currencies .rank-2 { border-left-color: #95a5a6; }
            .top-currencies .rank-3 { border-left-color: #e67e22; }
            
            .rank-number {
                background: #3498db;
                color: white;
                padding: 4px 8px;
                border-radius: 50%;
                font-weight: 600;
                margin-right: 15px;
                min-width: 25px;
                text-align: center;
            }
            
            .rank-1 .rank-number { background: #f39c12; }
            .rank-2 .rank-number { background: #95a5a6; }
            .rank-3 .rank-number { background: #e67e22; }
            
            .currency-symbol {
                flex: 1;
                font-weight: 600;
                color: #2c3e50;
            }
            
            .rank-icon {
                font-size: 1.2rem;
            }
            
            .trending-currencies .trending-currency-item {
                display: flex;
                align-items: center;
                padding: 10px;
                margin: 5px 0;
                border-radius: 8px;
                background: #f8f9fa;
                border: 1px solid #e9ecef;
            }
            
            .trending-rank {
                background: #6c757d;
                color: white;
                padding: 3px 6px;
                border-radius: 5px;
                font-size: 0.8rem;
                margin-right: 10px;
                min-width: 20px;
                text-align: center;
            }
            
            .trending-symbol {
                flex: 1;
                font-weight: 500;
                color: #2c3e50;
            }
            
            .trending-status {
                font-size: 0.8rem;
                padding: 3px 8px;
                border-radius: 10px;
                font-weight: 600;
            }
            
            .trending-status:contains('Hot') {
                background: #dc3545;
                color: white;
            }
            
            .list-info .info-item {
                display: flex;
                justify-content: space-between;
                padding: 8px 0;
                border-bottom: 1px solid #ecf0f1;
            }
            
            .info-label {
                color: #7f8c8d;
                font-weight: 500;
            }
            
            .info-value {
                color: #2c3e50;
                font-weight: 600;
            }
            
            .stats-modal-footer {
                padding: 20px;
                border-top: 1px solid #ecf0f1;
                display: flex;
                gap: 10px;
                justify-content: flex-end;
            }
        `;
        
        document.head.appendChild(style);
    }
}

// Create global instance
const currencySearch = new CurrencySearch();

// Export for use in other files
if (typeof module !== 'undefined' && module.exports) {
    module.exports = CurrencySearch;
}
