/**
 * WebSocket service for real-time cryptocurrency price updates
 */
console.log('🚀 WebSocket price script loaded successfully!');

class PriceWebSocketService {
    constructor() {
        this.connections = new Map();
        this.reconnectAttempts = new Map();
        this.maxReconnectAttempts = 5;
        this.reconnectDelay = 1000;
        this.keepAliveInterval = null;
        this.priceUpdateCallbacks = new Map();
    }

    /**
     * Connect to WebSocket for a specific symbol
     * @param {string} symbol - Cryptocurrency symbol (e.g., 'BTC', 'ETH')
     * @param {Function} onPriceUpdate - Callback function for price updates
     * @param {Function} onConnectionChange - Callback for connection status changes
     */
    connectToSymbol(symbol, onPriceUpdate, onConnectionChange = null) {
        if (this.connections.has(symbol)) {
            console.log(`Already connected to ${symbol}`);
            return;
        }

        // Use secure WebSocket if page is served over HTTPS
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}/api/v1/ws/price/${symbol}`;
        console.log(`Connecting to WebSocket: ${wsUrl}`);
        
        const ws = new WebSocket(wsUrl);

        // Store callbacks
        this.priceUpdateCallbacks.set(symbol, onPriceUpdate);

        // Connection opened
        ws.onopen = () => {
            console.log(`Connected to ${symbol} price WebSocket`);
            this.connections.set(symbol, ws);
            this.reconnectAttempts.set(symbol, 0);
            
            if (onConnectionChange) {
                onConnectionChange(symbol, 'connected');
            }
        };

        // Message received
        ws.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);
                console.log(`Received message for ${symbol}:`, data);
                
                switch (data.type) {
                    case 'connection_established':
                        console.log(`WebSocket connection established for ${symbol}`);
                        break;
                        
                    case 'price_update':
                        if (onPriceUpdate && data.symbol === `${symbol}USDT`) {
                            onPriceUpdate(data.data);
                        }
                        break;
                        
                    case 'pong':
                        // Keep-alive response
                        break;
                        
                    case 'error':
                        console.error(`WebSocket error for ${symbol}:`, data.message);
                        break;
                        
                    default:
                        console.log(`Unknown message type: ${data.type}`, data);
                }
            } catch (error) {
                console.error(`Error parsing WebSocket message for ${symbol}:`, error);
            }
        };

        // Connection closed
        ws.onclose = (event) => {
            console.log(`WebSocket connection closed for ${symbol}:`, event.code, event.reason);
            this.connections.delete(symbol);
            
            if (onConnectionChange) {
                onConnectionChange(symbol, 'disconnected');
            }

            // Attempt to reconnect
            this.attemptReconnect(symbol, onPriceUpdate, onConnectionChange);
        };

        // Connection error
        ws.onerror = (error) => {
            console.error(`WebSocket error for ${symbol}:`, error);
            console.error(`WebSocket URL attempted: ${wsUrl}`);
            console.error(`WebSocket readyState: ${ws.readyState}`);
        };

        // Start keep-alive ping
        this.startKeepAlive(symbol);
    }

    /**
     * Attempt to reconnect to WebSocket
     */
    attemptReconnect(symbol, onPriceUpdate, onConnectionChange) {
        const attempts = this.reconnectAttempts.get(symbol) || 0;
        
        if (attempts >= this.maxReconnectAttempts) {
            console.error(`Max reconnection attempts reached for ${symbol}`);
            return;
        }

        this.reconnectAttempts.set(symbol, attempts + 1);
        const delay = this.reconnectDelay * Math.pow(2, attempts); // Exponential backoff

        console.log(`Attempting to reconnect to ${symbol} in ${delay}ms (attempt ${attempts + 1})`);

        setTimeout(() => {
            this.connectToSymbol(symbol, onPriceUpdate, onConnectionChange);
        }, delay);
    }

    /**
     * Start keep-alive ping for WebSocket connection
     */
    startKeepAlive(symbol) {
        const interval = setInterval(() => {
            const ws = this.connections.get(symbol);
            if (ws && ws.readyState === WebSocket.OPEN) {
                ws.send(JSON.stringify({ type: 'ping' }));
            } else {
                clearInterval(interval);
            }
        }, 30000); // Send ping every 30 seconds

        // Store interval reference for cleanup
        if (!this.keepAliveInterval) {
            this.keepAliveInterval = new Map();
        }
        this.keepAliveInterval.set(symbol, interval);
    }

    /**
     * Disconnect from WebSocket for a specific symbol
     */
    disconnectFromSymbol(symbol) {
        const ws = this.connections.get(symbol);
        if (ws) {
            ws.close();
            this.connections.delete(symbol);
            
            // Clear keep-alive interval
            const interval = this.keepAliveInterval?.get(symbol);
            if (interval) {
                clearInterval(interval);
                this.keepAliveInterval.delete(symbol);
            }
            
            // Clear callbacks
            this.priceUpdateCallbacks.delete(symbol);
            
            console.log(`Disconnected from ${symbol} price WebSocket`);
        }
    }

    /**
     * Disconnect from all WebSocket connections
     */
    disconnectAll() {
        for (const [symbol, ws] of this.connections) {
            ws.close();
        }
        this.connections.clear();
        
        // Clear all keep-alive intervals
        if (this.keepAliveInterval) {
            for (const interval of this.keepAliveInterval.values()) {
                clearInterval(interval);
            }
            this.keepAliveInterval.clear();
        }
        
        // Clear all callbacks
        this.priceUpdateCallbacks.clear();
        
        console.log('Disconnected from all price WebSockets');
    }

    /**
     * Check if connected to a specific symbol
     */
    isConnected(symbol) {
        return this.connections.has(symbol) && 
               this.connections.get(symbol).readyState === WebSocket.OPEN;
    }

    /**
     * Get connection status for all symbols
     */
    getConnectionStatus() {
        const status = {};
        for (const [symbol, ws] of this.connections) {
            status[symbol] = ws.readyState === WebSocket.OPEN ? 'connected' : 'disconnected';
        }
        return status;
    }
}

/**
 * Price display manager for real-time updates
 */
class RealTimePriceDisplay {
    constructor(symbol) {
        console.log(`🔧 RealTimePriceDisplay constructor called with symbol: ${symbol}`);
        
        this.symbol = symbol;
        this.priceElement = null;
        this.timeElement = null;
        this.connectionStatusElement = null;
        this.websocketService = new PriceWebSocketService();
        this.currentPrice = null;
        this.priceChange = null;
        this.volume = null;
        this.lastUpdate = null;
        
        console.log('🔧 RealTimePriceDisplay instance created, calling init()...');
        this.init();
    }

    init() {
        console.log(`Initializing RealTimePriceDisplay for symbol: ${this.symbol}`);
        
        // Find price display elements
        this.priceElement = document.querySelector('.price-value');
        this.timeElement = document.getElementById('last-updated');
        this.connectionStatusElement = document.querySelector('.connection-status');
        
        if (!this.priceElement) {
            console.error('Price element not found');
            return;
        }

        console.log('Found price elements:', {
            priceElement: !!this.priceElement,
            timeElement: !!this.timeElement,
            connectionStatusElement: !!this.connectionStatusElement
        });

        // Connect to WebSocket
        this.connectToWebSocket();
        
        // Add visual indicators
        this.addVisualIndicators();
    }

    connectToWebSocket() {
        console.log(`Initializing WebSocket connection for ${this.symbol}`);
        this.websocketService.connectToSymbol(
            this.symbol,
            (priceData) => this.updatePrice(priceData),
            (symbol, status) => this.onConnectionChange(symbol, status)
        );
    }

    updatePrice(priceData) {
        const { price, price_change, volume, timestamp } = priceData;
        console.log(`Price update received for ${this.symbol}:`, priceData);
        
        // Update stored values
        this.currentPrice = price;
        this.priceChange = price_change;
        this.volume = volume;
        this.lastUpdate = new Date(timestamp);
        
        // Update display
        this.updatePriceDisplay();
        this.updateTimeDisplay();
        this.addPriceAnimation();
        
        // Update any other elements that might need the price
        this.updateRelatedElements();
    }

    updatePriceDisplay() {
        if (this.priceElement && this.currentPrice !== null) {
            const formattedPrice = `$${this.currentPrice.toFixed(4)}`;
            this.priceElement.textContent = formattedPrice;
            
            // Add price change indicator
            if (this.priceChange !== null) {
                const changeClass = this.priceChange >= 0 ? 'text-success' : 'text-danger';
                const changeIcon = this.priceChange >= 0 ? '↗' : '↘';
                
                // Remove existing change indicators
                this.priceElement.querySelectorAll('.price-change-indicator').forEach(el => el.remove());
                
                // Add new change indicator
                const changeIndicator = document.createElement('span');
                changeIndicator.className = `price-change-indicator ms-2 ${changeClass}`;
                changeIndicator.innerHTML = `${changeIcon} ${this.priceChange.toFixed(2)}%`;
                this.priceElement.appendChild(changeIndicator);
            }
        }
    }

    updateTimeDisplay() {
        if (this.timeElement && this.lastUpdate) {
            const now = new Date();
            const diffMs = now - this.lastUpdate;
            const diffSeconds = Math.floor(diffMs / 1000);
            
            if (diffSeconds < 60) {
                this.timeElement.textContent = `${diffSeconds} seconds ago`;
            } else if (diffSeconds < 3600) {
                const diffMinutes = Math.floor(diffSeconds / 60);
                this.timeElement.textContent = `${diffMinutes} minutes ago`;
            } else {
                this.timeElement.textContent = this.lastUpdate.toLocaleTimeString();
            }
        }
    }

    addPriceAnimation() {
        if (this.priceElement) {
            // Add flash animation
            this.priceElement.classList.add('price-update-flash');
            setTimeout(() => {
                this.priceElement.classList.remove('price-update-flash');
            }, 1000);
        }
    }

    addVisualIndicators() {
        // Add connection status indicator
        const statusIndicator = document.createElement('div');
        statusIndicator.className = 'connection-status-indicator';
        statusIndicator.innerHTML = `
            <span class="status-dot"></span>
            <span class="status-text">Connecting...</span>
        `;
        
        const priceCard = document.querySelector('.price-display-card');
        if (priceCard) {
            priceCard.appendChild(statusIndicator);
        }
    }

    onConnectionChange(symbol, status) {
        console.log(`Connection status changed for ${symbol}: ${status}`);
        
        // Update connection status text
        if (this.connectionStatusElement) {
            if (status === 'connected') {
                // this.connectionStatusElement.textContent = 'Live';
                // this.connectionStatusElement.className = 'connection-status text-success';
            } else {
                // this.connectionStatusElement.textContent = 'Disconnected';
                // this.connectionStatusElement.className = 'connection-status text-danger';
            }
        }
        
        // Update visual indicator
        const statusIndicator = document.querySelector('.connection-status-indicator');
        if (statusIndicator) {
            const statusDot = statusIndicator.querySelector('.status-dot');
            const statusText = statusIndicator.querySelector('.status-text');
            
            if (status === 'connected') {
                statusDot.className = 'status-dot connected';
                statusText.textContent = 'Live';
                statusText.className = 'status-text text-success';
            } else {
                statusDot.className = 'status-dot disconnected';
                statusText.textContent = 'Disconnected';
                statusText.className = 'status-text text-danger';
            }
        }
    }

    updateRelatedElements() {
        // Update any other elements that might display price information
        const priceElements = document.querySelectorAll('[data-price-symbol]');
        priceElements.forEach(element => {
            if (element.dataset.priceSymbol === this.symbol && this.currentPrice !== null) {
                element.textContent = `$${this.currentPrice.toFixed(4)}`;
            }
        });
    }

    destroy() {
        this.websocketService.disconnectFromSymbol(this.symbol);
    }
}

// Auto-initialize when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 DOM loaded, checking for crypto signal page...');
    
    try {
        // Check if we're on a crypto signal page
        const pathParts = window.location.pathname.split('/');
        console.log('Path parts:', pathParts);
        
        if (pathParts.length > 1 && pathParts[1]) {
            const symbol = pathParts[1].toUpperCase();
            console.log(`✅ Detected crypto symbol: ${symbol}`);
            
            // Initialize real-time price display
            if (window.realTimePriceDisplay) {
                console.log('🔄 Destroying existing display...');
                window.realTimePriceDisplay.destroy();
            }
            
            console.log('🚀 Creating new RealTimePriceDisplay...');
            window.realTimePriceDisplay = new RealTimePriceDisplay(symbol);
            console.log(`✅ Real-time price display initialized for ${symbol}`);
        } else {
            console.log('ℹ️ Not on a crypto signal page, skipping WebSocket initialization');
        }
    } catch (error) {
        console.error('❌ Error during WebSocket initialization:', error);
        console.error('Error stack:', error.stack);
    }
});

// Export for use in other files
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { PriceWebSocketService, RealTimePriceDisplay };
}
