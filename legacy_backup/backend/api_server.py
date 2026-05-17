"""
Complete FastAPI Server for React Frontend Integration
NIFTY/BANKNIFTY F&O Trading Platform with Real-time WebSocket
"""

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import asyncio
import json
import logging
from datetime import datetime
import uvicorn

# Initialize FastAPI app
app = FastAPI(
    title="SimplAlgo NIFTY/BANKNIFTY Trading API",
    description="Advanced quantitative trading platform for Indian index F&O",
    version="1.0.0"
)

# CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Active WebSocket connections for real-time data
active_connections: List[WebSocket] = []

# Pydantic models for API
class OrderRequest(BaseModel):
    symbol: str
    index_type: str  # "NIFTY" or "BANKNIFTY"
    instrument_type: str  # "FUT", "CE", "PE"
    strike_price: Optional[float] = None
    expiry_date: str
    quantity: int
    order_type: str  # "MARKET", "LIMIT"
    price: Optional[float] = None

class StrategyConfig(BaseModel):
    name: str
    index_type: str
    strategy_type: str  # "PAIRS_TRADING", "MOMENTUM", "MEAN_REVERSION"
    parameters: Dict[str, Any]
    is_active: bool

class RiskLimits(BaseModel):
    max_position_size: float
    max_daily_loss: float
    stop_loss_percent: float

# Mock data for demonstration
MOCK_DATA = {
    "current_prices": {"NIFTY": 24500.75, "BANKNIFTY": 51200.50},
    "positions": [
        {
            "symbol": "NIFTY24JAN24500CE",
            "quantity": 25,
            "avg_price": 145.50,
            "current_price": 158.25,
            "pnl": 318.75,
            "pnl_percent": 8.76
        }
    ],
    "option_chain": {
        "NIFTY": {
            "24400": {"CE": {"ltp": 125.50, "oi": 2500}, "PE": {"ltp": 45.25, "oi": 1800}},
            "24500": {"CE": {"ltp": 85.75, "oi": 4500}, "PE": {"ltp": 75.50, "oi": 3200}},
            "24600": {"CE": {"ltp": 55.25, "oi": 3100}, "PE": {"ltp": 125.75, "oi": 2800}}
        }
    }
}

# WebSocket manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket connected. Total connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        logger.info(f"WebSocket disconnected. Total connections: {len(self.active_connections)}")

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                # Remove broken connections
                self.active_connections.remove(connection)

manager = ConnectionManager()

# API Endpoints

@app.get("/")
def read_root():
    """Health check endpoint"""
    return {
        "message": "SimplAlgo NIFTY/BANKNIFTY Trading Platform",
        "status": "running",
        "version": "1.0.0",
        "supported_indices": ["NIFTY", "BANKNIFTY"],
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/market/status")
async def get_market_status():
    """Get current market status"""
    now = datetime.now()
    market_open = now.replace(hour=9, minute=15, second=0, microsecond=0)
    market_close = now.replace(hour=15, minute=30, second=0, microsecond=0)
    
    is_open = market_open <= now <= market_close and now.weekday() < 5
    
    return {
        "is_market_open": is_open,
        "current_time": now.isoformat(),
        "market_session": "OPEN" if is_open else "CLOSED",
        "next_session": "Current session" if is_open else "Tomorrow 09:15"
    }

@app.get("/api/indices/{index_type}/price")
async def get_index_price(index_type: str):
    """Get current index price"""
    if index_type.upper() not in ["NIFTY", "BANKNIFTY"]:
        raise HTTPException(status_code=400, detail="Invalid index type")
    
    price = MOCK_DATA["current_prices"][index_type.upper()]
    return {
        "index": index_type.upper(),
        "price": price,
        "change": 45.25,
        "change_percent": 0.18,
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/option-chain/{index_type}")
async def get_option_chain(index_type: str):
    """Get option chain for index"""
    if index_type.upper() not in ["NIFTY", "BANKNIFTY"]:
        raise HTTPException(status_code=400, detail="Invalid index type")
    
    # Mock option chain data
    current_price = MOCK_DATA["current_prices"][index_type.upper()]
    atm_strike = round(current_price / 50) * 50 if index_type.upper() == "NIFTY" else round(current_price / 100) * 100
    
    option_chain = {}
    for i in range(-5, 6):  # 5 strikes above and below ATM
        strike = atm_strike + (i * 50 if index_type.upper() == "NIFTY" else i * 100)
        option_chain[str(strike)] = {
            "CE": {
                "ltp": max(5.0, current_price - strike + 50 + (i * 10)),
                "bid": max(5.0, current_price - strike + 45 + (i * 10)),
                "ask": max(5.0, current_price - strike + 55 + (i * 10)),
                "volume": 2500 + (i * 100),
                "oi": 15000 + (i * 500),
                "iv": 15.5 + abs(i) * 0.5
            },
            "PE": {
                "ltp": max(5.0, strike - current_price + 50 + (abs(i) * 10)),
                "bid": max(5.0, strike - current_price + 45 + (abs(i) * 10)),
                "ask": max(5.0, strike - current_price + 55 + (abs(i) * 10)),
                "volume": 2200 + (abs(i) * 80),
                "oi": 12000 + (abs(i) * 400),
                "iv": 15.8 + abs(i) * 0.5
            }
        }
    
    return {
        "index": index_type.upper(),
        "current_price": current_price,
        "atm_strike": atm_strike,
        "option_chain": option_chain,
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/portfolio/positions")
async def get_positions():
    """Get current portfolio positions"""
    return {
        "positions": MOCK_DATA["positions"],
        "total_pnl": sum(pos["pnl"] for pos in MOCK_DATA["positions"]),
        "total_value": 250000.0,
        "margin_used": 75000.0,
        "available_margin": 175000.0,
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/analytics/portfolio")
async def get_portfolio_analytics():
    """Get portfolio analytics for dashboard"""
    return {
        "daily_pnl": 1250.75,
        "daily_pnl_percent": 0.75,
        "total_trades": 15,
        "winning_trades": 11,
        "win_rate": 73.33,
        "sharpe_ratio": 1.45,
        "max_drawdown": -2.5,
        "portfolio_value": 250000.0,
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/strategies")
async def get_strategies():
    """Get active trading strategies"""
    strategies = [
        {
            "id": "pairs_nifty_bnf",
            "name": "NIFTY-BANKNIFTY Pairs Trading",
            "type": "STATISTICAL_ARBITRAGE",
            "status": "ACTIVE",
            "pnl": 2350.50,
            "trades_today": 3,
            "win_rate": 68.5,
            "parameters": {
                "lookback_period": 60,
                "entry_threshold": 2.0,
                "exit_threshold": 0.5
            }
        },
        {
            "id": "momentum_nifty",
            "name": "NIFTY Momentum Strategy",
            "type": "MOMENTUM",
            "status": "ACTIVE",
            "pnl": 1875.25,
            "trades_today": 2,
            "win_rate": 72.1,
            "parameters": {
                "lookback_days": 20,
                "momentum_threshold": 0.02
            }
        }
    ]
    
    return {
        "strategies": strategies,
        "total_active": len([s for s in strategies if s["status"] == "ACTIVE"]),
        "total_pnl": sum(s["pnl"] for s in strategies),
        "timestamp": datetime.now().isoformat()
    }

@app.post("/api/orders/place")
async def place_order(order: OrderRequest):
    """Place F&O order"""
    try:
        # Validate order
        if order.index_type.upper() not in ["NIFTY", "BANKNIFTY"]:
            raise HTTPException(status_code=400, detail="Invalid index type")
        
        # Generate order ID
        order_id = f"ORD_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Broadcast order update via WebSocket
        order_update = {
            "type": "order_update",
            "data": {
                "order_id": order_id,
                "symbol": order.symbol,
                "status": "PLACED",
                "quantity": order.quantity,
                "timestamp": datetime.now().isoformat()
            }
        }
        await manager.broadcast(json.dumps(order_update))
        
        return {
            "order_id": order_id,
            "status": "PLACED",
            "message": "Order placed successfully",
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error placing order: {e}")
        raise HTTPException(status_code=500, detail="Failed to place order")

@app.get("/api/risk/metrics")
async def get_risk_metrics():
    """Get real-time risk metrics"""
    return {
        "portfolio_var": -5250.0,  # Value at Risk (1 day, 95%)
        "portfolio_beta": 1.15,
        "portfolio_delta": 125.5,
        "portfolio_gamma": 0.85,
        "portfolio_theta": -45.2,
        "portfolio_vega": 12.8,
        "margin_utilization": 0.42,
        "concentration_risk": 0.35,
        "timestamp": datetime.now().isoformat()
    }

# WebSocket endpoint for real-time data
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Send real-time market data every 2 seconds
            market_data = {
                "type": "market_data",
                "data": {
                    "NIFTY": {
                        "price": MOCK_DATA["current_prices"]["NIFTY"] + (asyncio.get_event_loop().time() % 10 - 5),
                        "change": 0.15,
                        "volume": 1250000
                    },
                    "BANKNIFTY": {
                        "price": MOCK_DATA["current_prices"]["BANKNIFTY"] + (asyncio.get_event_loop().time() % 20 - 10),
                        "change": 0.22,
                        "volume": 850000
                    },
                    "timestamp": datetime.now().isoformat()
                }
            }
            
            await manager.send_personal_message(json.dumps(market_data), websocket)
            await asyncio.sleep(2)
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# Background task for broadcasting updates
async def broadcast_updates():
    """Background task to broadcast trading signals and updates"""
    while True:
        try:
            # Send trading signals every 30 seconds
            signal_data = {
                "type": "trading_signal",
                "data": {
                    "strategy": "NIFTY-BANKNIFTY Pairs",
                    "signal": "BUY",
                    "confidence": 0.75,
                    "target_price": 24550.0,
                    "stop_loss": 24450.0,
                    "timestamp": datetime.now().isoformat()
                }
            }
            
            await manager.broadcast(json.dumps(signal_data))
            await asyncio.sleep(30)
            
        except Exception as e:
            logger.error(f"Error in broadcast updates: {e}")
            await asyncio.sleep(30)

@app.on_event("startup")
async def startup_event():
    """Start background tasks"""
    logger.info("SimplAlgo API Server starting up...")
    # Start background broadcasting
    asyncio.create_task(broadcast_updates())

if __name__ == "__main__":
    uvicorn.run(
        "api_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
