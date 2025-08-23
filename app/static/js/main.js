// Main JavaScript functionality for Crypto Trading Signals
// This file now serves as the main entry point and orchestrates components

// Import components (these will be loaded as separate script tags in HTML)
// Components: detailed-analysis.js, search.js, sidebar.js, signal-card.js

// Global configuration
const CONFIG = {
    CRYPTO_LIST: [
        "BTC", "ETH", "BNB", "ADA", "DOT", "LINK", 
        "AVAX", "LTC", "XRP", "DOGE", 
        "TRX", "ETC"
    ],
    DEFAULT_INTERVAL: '1h',
    DEFAULT_DATA_POINTS: 100
};

// Main App Class
class CryptoApp {
    constructor() {
        this.components = {};
        this.init();
    }

    // Initialize the application
    init() {
        // Wait for DOM to be ready
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', () => this.setupComponents());
        } else {
            this.setupComponents();
        }
    }

    // Setup all components
    setupComponents() {
        // Initialize components
        this.initializeComponents();
        
        // Setup global event listeners
        this.setupGlobalEvents();
        
        // Initialize any page-specific functionality
        this.initializePageSpecific();
    }

    // Initialize components
    initializeComponents() {
        // Components are automatically initialized when their scripts are loaded
        // We just need to ensure they exist
        if (typeof detailedAnalysis !== 'undefined') {
            this.components.detailedAnalysis = detailedAnalysis;
        }
        
        if (typeof currencySearch !== 'undefined') {
            this.components.currencySearch = currencySearch;
        }
        
        if (typeof sidebar !== 'undefined') {
            this.components.sidebar = sidebar;
        }
        
        if (typeof maAnalysis !== 'undefined') {
            this.components.maAnalysis = maAnalysis;
        }
        
        if (typeof fundamentalAnalysis !== 'undefined') {
            this.components.fundamentalAnalysis = fundamentalAnalysis;
        }
    }

    // Setup global event listeners
    setupGlobalEvents() {
        // Handle window resize for responsive design
        window.addEventListener('resize', this.handleResize.bind(this));
        
        // Handle page visibility change
        document.addEventListener('visibilitychange', this.handleVisibilityChange.bind(this));
        
        // Handle beforeunload for cleanup
        window.addEventListener('beforeunload', this.handleBeforeUnload.bind(this));
    }

    // Handle window resize
    handleResize() {
        // Trigger responsive adjustments
        if (window.innerWidth <= 768) {
            document.body.classList.add('mobile');
        } else {
            document.body.classList.remove('mobile');
        }
    }

    // Handle page visibility change
    handleVisibilityChange() {
        if (document.hidden) {
            // Page is hidden, pause any animations or updates
            this.pauseUpdates();
        } else {
            // Page is visible, resume updates
            this.resumeUpdates();
        }
    }

    // Handle before unload
    handleBeforeUnload() {
        // Cleanup any running timers or intervals
        this.cleanup();
    }

    // Initialize page-specific functionality
    initializePageSpecific() {
        // Check if we're on a crypto signal page
        if (window.location.pathname !== '/') {
            this.initializeSignalPage();
        }
    }

    // Initialize signal page specific functionality
    initializeSignalPage() {
        // Add any additional functionality for signal pages
        this.addSignalPageEnhancements();
    }

    // Add enhancements to signal pages
    addSignalPageEnhancements() {
        // Add keyboard shortcuts
        this.addKeyboardShortcuts();
        
        // Add auto-refresh functionality
        this.addAutoRefresh();
    }

    // Add keyboard shortcuts
    addKeyboardShortcuts() {
        document.addEventListener('keydown', (e) => {
            // Ctrl/Cmd + R to refresh
            if ((e.ctrlKey || e.metaKey) && e.key === 'r') {
                e.preventDefault();
                this.refreshData();
            }
            
            // Escape to close modals
            if (e.key === 'Escape') {
                this.closeAllModals();
            }
        });
    }

    // Add auto-refresh functionality
    addAutoRefresh() {
        // Auto-refresh every 5 minutes
        setInterval(() => {
            if (!document.hidden) {
                this.refreshData();
            }
        }, 5 * 60 * 1000);
    }

    // Refresh data
    refreshData() {
        // Reload the current page to get fresh data
        window.location.reload();
    }

    // Close all modals
    closeAllModals() {
        const modals = document.querySelectorAll('.modal');
        modals.forEach(modal => {
            const bootstrapModal = bootstrap.Modal.getInstance(modal);
            if (bootstrapModal) {
                bootstrapModal.hide();
            }
        });
    }

    // Pause updates
    pauseUpdates() {
        // Pause any running animations or timers
        this.paused = true;
    }

    // Resume updates
    resumeUpdates() {
        // Resume any paused animations or timers
        this.paused = false;
    }

    // Cleanup
    cleanup() {
        // Clear any intervals or timers
        this.paused = true;
    }

    // Get component by name
    getComponent(name) {
        return this.components[name];
    }

    // Utility function to format numbers
    static formatNumber(num, decimals = 2) {
        return parseFloat(num).toFixed(decimals);
    }

    // Utility function to add loading state
    static addLoadingState(element) {
        element.classList.add('loading');
        element.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Loading...';
    }

    // Utility function to remove loading state
    static removeLoadingState(element, originalContent) {
        element.classList.remove('loading');
        element.innerHTML = originalContent;
    }
}

// Create global app instance
const cryptoApp = new CryptoApp();

// Global utility functions (for backward compatibility)
function formatNumber(num, decimals = 2) {
    return CryptoApp.formatNumber(num, decimals);
}

function addLoadingState(element) {
    return CryptoApp.addLoadingState(element);
}

function removeLoadingState(element, originalContent) {
    return CryptoApp.removeLoadingState(element, originalContent);
}

// Export for use in other files
if (typeof module !== 'undefined' && module.exports) {
    module.exports = CryptoApp;
}
