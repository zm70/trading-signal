// Sidebar Component
class Sidebar {
    constructor() {
        this.currencyItems = [];
        this.currentSymbol = '';
        this.init();
    }

    // Initialize sidebar
    init() {
        this.currencyItems = document.querySelectorAll('.currency-item');
        this.currentSymbol = this.getCurrentSymbol();
        this.bindEvents();
        this.setActiveState();
    }

    // Get current symbol from URL
    getCurrentSymbol() {
        const path = window.location.pathname;
        const symbol = path.substring(1); // Remove leading slash
        return symbol || 'BTC'; // Default to BTC if no symbol
    }

    // Bind event listeners
    bindEvents() {
        this.currencyItems.forEach(item => {
            item.addEventListener('mouseenter', this.handleMouseEnter.bind(this));
            item.addEventListener('mouseleave', this.handleMouseLeave.bind(this));
            item.addEventListener('click', this.handleClick.bind(this));
        });
    }

    // Handle mouse enter
    handleMouseEnter(event) {
        const item = event.currentTarget;
        item.style.transform = 'translateX(5px) scale(1.02)';
        item.style.transition = 'all 0.3s ease';
    }

    // Handle mouse leave
    handleMouseLeave(event) {
        const item = event.currentTarget;
        item.style.transform = 'translateX(0) scale(1)';
    }

    // Handle click
    handleClick(event) {
        const item = event.currentTarget;
        const symbol = item.textContent.trim();
        
        // Update active state
        this.setActiveItem(symbol);
        
        // Navigate to symbol page
        window.location.href = '/' + symbol;
    }

    // Set active item
    setActiveItem(symbol) {
        this.currencyItems.forEach(item => {
            item.classList.remove('active');
            if (item.textContent.trim() === symbol) {
                item.classList.add('active');
            }
        });
    }

    // Set active state based on current symbol
    setActiveState() {
        const currentSymbol = this.getCurrentSymbol();
        this.currencyItems.forEach(item => {
            const itemSymbol = item.textContent.trim();
            if (itemSymbol === currentSymbol.replace('USDT', '')) {
                item.classList.add('active');
            } else {
                item.classList.remove('active');
            }
        });
    }

    // Add new currency item
    addCurrencyItem(symbol) {
        const currencyList = document.querySelector('.currency-list');
        const newItem = document.createElement('div');
        newItem.className = 'currency-item';
        newItem.innerHTML = `<i class="fas fa-coins me-2"></i>${symbol}`;
        
        // Bind events to new item
        newItem.addEventListener('mouseenter', this.handleMouseEnter.bind(this));
        newItem.addEventListener('mouseleave', this.handleMouseLeave.bind(this));
        newItem.addEventListener('click', this.handleClick.bind(this));
        
        currencyList.appendChild(newItem);
        this.currencyItems = document.querySelectorAll('.currency-item');
    }

    // Remove currency item
    removeCurrencyItem(symbol) {
        this.currencyItems.forEach(item => {
            if (item.textContent.trim() === symbol) {
                item.remove();
            }
        });
        this.currencyItems = document.querySelectorAll('.currency-item');
    }

    // Update currency list
    updateCurrencyList(newList) {
        const currencyList = document.querySelector('.currency-list');
        currencyList.innerHTML = '';
        
        newList.forEach(symbol => {
            const item = document.createElement('div');
            item.className = 'currency-item';
            if (symbol === this.getCurrentSymbol().replace('USDT', '')) {
                item.classList.add('active');
            }
            item.innerHTML = `<i class="fas fa-coins me-2"></i>${symbol}`;
            
            // Bind events
            item.addEventListener('mouseenter', this.handleMouseEnter.bind(this));
            item.addEventListener('mouseleave', this.handleMouseLeave.bind(this));
            item.addEventListener('click', this.handleClick.bind(this));
            
            currencyList.appendChild(item);
        });
        
        this.currencyItems = document.querySelectorAll('.currency-item');
    }

    // Toggle sidebar visibility (for mobile)
    toggle() {
        const sidebar = document.querySelector('.sidebar');
        sidebar.classList.toggle('show');
    }

    // Hide sidebar (for mobile)
    hide() {
        const sidebar = document.querySelector('.sidebar');
        sidebar.classList.remove('show');
    }

    // Show sidebar (for mobile)
    show() {
        const sidebar = document.querySelector('.sidebar');
        sidebar.classList.add('show');
    }
}

// Create global instance
const sidebar = new Sidebar();

// Export for use in other files
if (typeof module !== 'undefined' && module.exports) {
    module.exports = Sidebar;
}
