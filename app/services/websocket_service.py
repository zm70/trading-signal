"""
WebSocket service for real-time cryptocurrency price updates from Binance.
"""
import asyncio
import json
import logging
import websockets
from typing import Dict, Set, Optional
from datetime import datetime
import ssl

logger = logging.getLogger(__name__)


class BinanceWebSocketService:
    """WebSocket service for real-time Binance price updates."""
    
    def __init__(self):
        self.ws_url = "wss://stream.binance.com:9443/ws"
        self.connections: Dict[str, websockets.WebSocketServerProtocol] = {}
        self.subscribers: Dict[str, Set[websockets.WebSocketServerProtocol]] = {}
        self.binance_ws: Optional[websockets.WebSocketClientProtocol] = None
        self.running = False
        self.price_cache: Dict[str, Dict] = {}
        self.binance_task: Optional[asyncio.Task] = None
        
    async def start(self):
        """Start the WebSocket service."""
        if self.running:
            return
            
        self.running = True
        logger.info("Starting Binance WebSocket service")
        
        # Start the Binance WebSocket connection
        self.binance_task = asyncio.create_task(self._connect_to_binance())
        
    async def stop(self):
        """Stop the WebSocket service."""
        self.running = False
        logger.info("Stopping Binance WebSocket service")
        
        # Cancel Binance task
        if self.binance_task:
            self.binance_task.cancel()
            try:
                await self.binance_task
            except asyncio.CancelledError:
                pass
        
        # Close Binance connection
        if self.binance_ws:
            await self.binance_ws.close()
            
        # Close all client connections
        for connection in list(self.connections.values()):
            try:
                await connection.close()
            except:
                pass
        self.connections.clear()
        self.subscribers.clear()
        
    async def _connect_to_binance(self):
        """Connect to Binance WebSocket stream."""
        while self.running:
            try:
                # Connect to Binance WebSocket
                uri = f"{self.ws_url}/!ticker@arr"
                logger.info(f"Connecting to Binance WebSocket: {uri}")
                
                async with websockets.connect(uri, ssl=True) as websocket:
                    self.binance_ws = websocket
                    logger.info("Connected to Binance WebSocket")
                    
                    # Subscribe to all ticker updates
                    await self._subscribe_to_tickers()
                    
                    # Process incoming messages
                    async for message in websocket:
                        if not self.running:
                            break
                        await self._process_binance_message(message)
                        
            except websockets.exceptions.ConnectionClosed:
                logger.warning("Binance WebSocket connection closed, reconnecting...")
            except Exception as e:
                logger.error(f"Error in Binance WebSocket connection: {e}")
                
            if self.running:
                await asyncio.sleep(5)  # Wait before reconnecting
                
    async def _subscribe_to_tickers(self):
        """Subscribe to ticker updates."""
        # The !ticker@arr stream provides all ticker updates
        # No need to send subscription message for this stream
        logger.info("Subscribed to Binance ticker stream")
        
    async def _process_binance_message(self, message: str):
        """Process incoming message from Binance."""
        try:
            data = json.loads(message)
            
            # Process ticker data
            if isinstance(data, list):
                for ticker in data:
                    symbol = ticker.get('s', '')  # Symbol
                    price = ticker.get('c', '0')  # Current price
                    price_change = ticker.get('P', '0')  # Price change percent
                    volume = ticker.get('v', '0')  # Volume
                    
                    # Update price cache
                    self.price_cache[symbol] = {
                        'price': float(price),
                        'price_change': float(price_change),
                        'volume': float(volume),
                        'timestamp': datetime.now().isoformat()
                    }
                    
                    # Broadcast to subscribers
                    await self._broadcast_price_update(symbol, self.price_cache[symbol])
                    
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse WebSocket message: {e}")
        except Exception as e:
            logger.error(f"Error processing WebSocket message: {e}")
            
    async def _broadcast_price_update(self, symbol: str, price_data: Dict):
        """Broadcast price update to all subscribers."""
        if symbol not in self.subscribers:
            return
            
        message = {
            'type': 'price_update',
            'symbol': symbol,
            'data': price_data
        }
        
        message_str = json.dumps(message)
        disconnected = set()
        
        for connection in self.subscribers[symbol]:
            try:
                await connection.send_text(message_str)
            except websockets.exceptions.ConnectionClosed:
                disconnected.add(connection)
            except Exception as e:
                logger.error(f"Error sending to client: {e}")
                disconnected.add(connection)
                
        # Remove disconnected clients
        for connection in disconnected:
            self.subscribers[symbol].discard(connection)
            # Remove from all connections
            for conn_id, conn in list(self.connections.items()):
                if conn == connection:
                    del self.connections[conn_id]
                    break
                    
    async def subscribe_client(self, websocket: websockets.WebSocketServerProtocol, symbol: str):
        """Subscribe a client to price updates for a specific symbol."""
        client_id = str(id(websocket))
        self.connections[client_id] = websocket
        
        if symbol not in self.subscribers:
            self.subscribers[symbol] = set()
        self.subscribers[symbol].add(websocket)
        
        # Send current cached price if available
        if symbol in self.price_cache:
            message = {
                'type': 'price_update',
                'symbol': symbol,
                'data': self.price_cache[symbol]
            }
            try:
                await websocket.send_text(json.dumps(message))
            except Exception as e:
                logger.error(f"Error sending cached price: {e}")
                
        logger.info(f"Client {client_id} subscribed to {symbol}")
        
    async def unsubscribe_client(self, websocket: websockets.WebSocketServerProtocol):
        """Unsubscribe a client from all price updates."""
        client_id = str(id(websocket))
        
        # Remove from all subscriptions
        for symbol, subscribers in self.subscribers.items():
            subscribers.discard(websocket)
            
        # Remove connection
        if client_id in self.connections:
            del self.connections[client_id]
            
        logger.info(f"Client {client_id} unsubscribed")
        
    def get_current_price(self, symbol: str) -> Optional[Dict]:
        """Get current cached price for a symbol."""
        return self.price_cache.get(symbol)
        
    def get_all_prices(self) -> Dict[str, Dict]:
        """Get all cached prices."""
        return self.price_cache.copy()


# Global WebSocket service instance
websocket_service = BinanceWebSocketService()
