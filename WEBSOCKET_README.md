# WebSocket Real-Time Price Updates

This document explains the new WebSocket functionality that provides real-time cryptocurrency price updates in the Crypto Prediction App.

## Overview

The application now includes WebSocket support for real-time price updates from Binance, allowing users to see live cryptocurrency prices without refreshing the page.

## Features

- **Real-time Price Updates**: Live price updates from Binance WebSocket streams
- **Automatic Reconnection**: Handles connection drops with exponential backoff
- **Connection Status Indicators**: Visual feedback showing connection status
- **Price Change Indicators**: Shows price change percentage with color coding
- **Keep-alive Mechanism**: Maintains connection stability with ping/pong
- **Responsive Design**: Works on both desktop and mobile devices

## Architecture

### Backend Components

1. **WebSocket Service** (`app/services/websocket_service.py`)
   - Manages Binance WebSocket connections
   - Handles price data processing and caching
   - Manages client subscriptions and broadcasting

2. **WebSocket Endpoints** (`app/api/endpoints.py`)
   - `/ws/price/{symbol}` - Individual symbol price updates
   - `/ws/prices` - All cryptocurrency prices

3. **Main Application** (`app/main.py`)
   - Starts WebSocket service on startup
   - Manages service lifecycle

### Frontend Components

1. **WebSocket Service** (`app/static/js/websocket-price.js`)
   - Manages WebSocket connections
   - Handles reconnection logic
   - Processes incoming messages

2. **Real-time Price Display**
   - Updates price display in real-time
   - Shows connection status
   - Displays price change indicators

## Installation

### Dependencies

The following packages are required for WebSocket functionality:

```bash
pip install websockets websocket-client
```

### Configuration

No additional configuration is required. The WebSocket service automatically:
- Connects to Binance WebSocket streams
- Manages connections and reconnections
- Handles error scenarios

## Usage

### For Users

1. **Navigate to any cryptocurrency page** (e.g., `/BTC`, `/ETH`)
2. **View real-time price updates** in the price display card
3. **Monitor connection status** via the status indicator
4. **See price changes** with visual indicators

### For Developers

#### Backend WebSocket Usage

```python
from app.services.websocket_service import websocket_service

# Get current cached price
price_data = websocket_service.get_current_price("BTCUSDT")

# Get all cached prices
all_prices = websocket_service.get_all_prices()
```

#### Frontend WebSocket Usage

```javascript
// Initialize real-time price display
const priceDisplay = new RealTimePriceDisplay('BTC');

// Manual WebSocket connection
const wsService = new PriceWebSocketService();
wsService.connectToSymbol('BTC', (priceData) => {
    console.log('Price update:', priceData);
});

// Check connection status
const isConnected = wsService.isConnected('BTC');
```

## WebSocket Message Format

### Price Update Message

```json
{
    "type": "price_update",
    "symbol": "BTCUSDT",
    "data": {
        "price": 45000.50,
        "price_change": 2.5,
        "volume": 1234.56,
        "timestamp": "2024-01-15T10:30:00Z"
    }
}
```

### Connection Messages

```json
{
    "type": "connection_established",
    "symbol": "BTCUSDT",
    "message": "Connected to real-time price updates"
}
```

### Keep-alive Messages

```json
// Ping
{"type": "ping"}

// Pong
{"type": "pong"}
```

## Error Handling

### Connection Errors

- Automatic reconnection with exponential backoff
- Maximum 5 reconnection attempts
- Visual error indicators for users

### Binance API Errors

- Graceful fallback to cached prices
- Logging of all errors for debugging
- User-friendly error messages

## Performance Considerations

### Backend

- Price data is cached to reduce API calls
- WebSocket connections are pooled and reused
- Automatic cleanup of disconnected clients

### Frontend

- Efficient DOM updates using data attributes
- Debounced price updates to prevent excessive rendering
- Connection pooling for multiple symbols

## Security

- WebSocket connections are validated
- No sensitive data is transmitted
- Rate limiting on client connections
- Input validation for all messages

## Monitoring

### Logs

The WebSocket service logs:
- Connection events
- Price updates
- Error conditions
- Client connections/disconnections

### Metrics

Available metrics include:
- Active connections count
- Messages processed per second
- Reconnection attempts
- Error rates

## Troubleshooting

### Common Issues

1. **Connection Failed**
   - Check if Binance API is accessible
   - Verify network connectivity
   - Check application logs

2. **No Price Updates**
   - Verify WebSocket connection status
   - Check browser console for errors
   - Ensure symbol is valid

3. **High Memory Usage**
   - Check for memory leaks in connections
   - Verify cleanup on page unload
   - Monitor connection counts

### Debug Mode

Enable debug logging by setting the log level to DEBUG in your configuration.

## Browser Support

- **Modern Browsers**: Full WebSocket support
- **Mobile Browsers**: Responsive design with touch support
- **Fallback**: Graceful degradation for older browsers

## Testing

### Manual Testing

1. Start the application
2. Navigate to a cryptocurrency page
3. Monitor WebSocket connection status
4. Verify price updates in real-time

### Automated Testing

Use the provided test script:

```bash
python test_websocket.py
```

## Future Enhancements

- **Multiple Exchange Support**: Add support for other exchanges
- **Price Alerts**: User-configurable price notifications
- **Historical Data**: Real-time chart updates
- **Advanced Analytics**: Real-time technical indicators

## Support

For issues or questions regarding WebSocket functionality:
1. Check the application logs
2. Verify network connectivity
3. Test with the provided test script
4. Review this documentation

## License

This WebSocket functionality is part of the Crypto Prediction App and follows the same licensing terms.
