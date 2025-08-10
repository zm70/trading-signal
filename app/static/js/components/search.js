// Search Component
class CurrencySearch {
    constructor() {
        this.searchInput = null;
        this.searchResult = null;
        this.cryptoList = [
            "BTC", "ETH", "BNB", "ADA", "DOT", "LINK", 
            "AVAX", "LTC", "XRP", "DOGE", 
            "TRX", "ETC"
        ];
        this.init();
    }

    // Initialize search component
    init() {
        this.searchInput = document.getElementById('currencySearch');
        this.searchResult = document.getElementById('searchResult');
        
        if (this.searchInput) {
            this.bindEvents();
        }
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
        
        // Check if it's in our predefined list
        const isPredefined = this.cryptoList.includes(searchTerm);
        
        if (isPredefined) {
            // If it's predefined, just navigate to it
            window.location.href = '/' + searchTerm;
            return;
        }
        
        // If not predefined, show search result with option to try
        this.showResults(searchTerm);
    }

    // Show search results
    showResults(searchTerm) {
        this.searchResult.innerHTML = `
            <div class="search-result-item" onclick="currencySearch.tryCurrency('${searchTerm}')">
                <div class="currency-symbol">${searchTerm}</div>
                <div class="currency-name">Click to try this currency</div>
            </div>
            <div class="search-result-item detailed-analysis" onclick="detailedAnalysis.show('${searchTerm}')">
                <div class="currency-symbol">📊</div>
                <div class="currency-name">Detailed Analysis (All Timeframes)</div>
            </div>
        `;
        this.searchResult.style.display = 'block';
    }

    // Hide search results
    hideResults() {
        this.searchResult.style.display = 'none';
    }

    // Try currency function
    tryCurrency(symbol) {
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
}

// Create global instance
const currencySearch = new CurrencySearch();

// Export for use in other files
if (typeof module !== 'undefined' && module.exports) {
    module.exports = CurrencySearch;
}
