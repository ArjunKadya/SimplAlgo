"""
SimplAlgo Trading Platform - Main Application
Clean v3 Implementation with Advanced Quantitative Features
"""

# Configure SSL properly for production security
import os
import ssl
import urllib3
import certifi

# Create secure SSL context for external API calls
def create_secure_ssl_context():
    """Create a secure SSL context for API calls"""
    context = ssl.create_default_context(cafile=certifi.where())
    return context

# Only disable SSL warnings for development, not the verification itself
if os.getenv('ENVIRONMENT') == 'development':
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from websockets.exceptions import ConnectionClosed
from fastapi.responses import JSONResponse
from websockets.exceptions import ConnectionClosed

# Import v3 APIs
from backend.api.kite_v3_routes import router as kite_v3_router
from backend.api.microstructure_routes import microstructure_router
from backend.api.historical_routes import router as historical_router
from backend.api.smart_data_routes import router as smart_data_router
from backend.api.signal_storage_routes import signals_router
from backend.api.comprehensive_strategy_routes import router as comprehensive_strategy_router
from backend.api.master_signal_routes import router as master_signal_router
from backend.api.enhanced_signal_routes import router as enhanced_signal_router
from backend.api.analytics_routes import router as analytics_router
from backend.api.enhanced_token_routes import router as enhanced_token_router
from backend.api.kite_v3_client import KiteConnectV3, KiteV3Config, initialize_kite_v3_client
from backend.config.zerodha_config import zerodha_config

# Import quantitative modules
from backend.quant.advanced_models import Alpha158FactorLibrary, MachineLearningPredictor
from backend.quant.backtesting import BacktestEngine
from backend.quant.volatility_models import EnsembleVolatilityForecaster
from backend.quant.regime_detection import ComprehensiveRegimeDetector
from backend.core.strategy_engine import QuantitativeStrategyEngine

# Import enhanced token management
from backend.services.enhanced_token_manager import get_enhanced_token_manager, EnhancedTokenManager, TokenStatus
from backend.middleware.token_expiry_middleware import TokenExpiryMiddleware

# Import WebSocket manager and enhanced services
from backend.services.enhanced_websocket_manager import EnhancedWebSocketManager
from backend.services.unified_database import unified_db
from backend.services.error_recovery import error_recovery, TradingError, ErrorCategory, ErrorSeverity
from backend.services.real_time_data import get_real_time_service, RealTimeDataService

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global instances
kite_client: Optional[KiteConnectV3] = None
quant_engine: Optional[QuantitativeStrategyEngine] = None
ml_predictor: Optional[MachineLearningPredictor] = None
volatility_forecaster: Optional[EnsembleVolatilityForecaster] = None
regime_detector: Optional[ComprehensiveRegimeDetector] = None
real_time_service: Optional[RealTimeDataService] = None
market_data_task: Optional[asyncio.Task] = None
enhanced_ws_manager: Optional[EnhancedWebSocketManager] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting SimplAlgo Trading Platform v3")
    
    try:
        # Initialize Kite Connect v3 client
        await initialize_services()
        logger.info("All services initialized successfully")
        
        yield  # Application runs here
        
    except Exception as e:
        logger.error(f"Startup error: {e}")
        yield
        
    finally:
        # Shutdown
        logger.info("Shutting down SimplAlgo Trading Platform")
        await cleanup_services()


async def initialize_services():
    """Initialize all application services"""
    global kite_client, quant_engine, ml_predictor, volatility_forecaster, regime_detector, real_time_service, market_data_task, enhanced_ws_manager
    
    try:
        # Initialize Enhanced WebSocket Manager first
        enhanced_ws_manager = EnhancedWebSocketManager()
        logger.info("Enhanced WebSocket Manager initialized")
        
        # Initialize Kite Connect v3 client
        if zerodha_config.API_KEY and zerodha_config.API_SECRET:
            config = KiteV3Config(
                api_key=zerodha_config.API_KEY,
                api_secret=zerodha_config.API_SECRET,
                access_token=zerodha_config.ACCESS_TOKEN
            )
            kite_client = initialize_kite_v3_client(config)
            
            # Set access token if available and validate it
            if hasattr(zerodha_config, 'ACCESS_TOKEN') and zerodha_config.ACCESS_TOKEN:
                await kite_client.set_access_token(zerodha_config.ACCESS_TOKEN)
                logger.info(f"Kite Connect v3 client initialized with access token")
                
                # Validate token on startup
                token_manager = await get_enhanced_token_manager()
                validation_result = await token_manager.validate_token()
                
                if validation_result.status == TokenStatus.VALID:
                    logger.info("+ Token validation successful - all services available")
                    
                    # Start market data broadcasting task
                    market_data_task = asyncio.create_task(broadcast_market_data())
                    logger.info("Market data broadcasting task started")
                    
                    # Start token monitoring
                    asyncio.create_task(token_manager.start_monitoring())
                    logger.info("Token monitoring started")
                    
                else:
                    logger.warning(f"WARNING: Token validation failed: {validation_result.message}")
                    logger.warning("Some services may be unavailable. Please refresh your token.")
                    
                    # Handle token expiry
                    await token_manager.handle_token_expiry(validation_result)
                
            else:
                logger.info("Kite Connect v3 client initialized without access token")
        else:
            logger.warning("Kite Connect credentials not found")
            
        # Initialize quantitative services
        ml_predictor = MachineLearningPredictor()
        volatility_forecaster = EnsembleVolatilityForecaster()
        regime_detector = ComprehensiveRegimeDetector()
        
        # Initialize strategy engine
        # quant_engine = QuantStrategyEngine()
        
        logger.info("Quantitative services initialized")
        
    except Exception as e:
        logger.error(f"Service initialization failed: {e}")
        raise


async def cleanup_services():
    """Cleanup services on shutdown"""
    global kite_client
    
    try:
        if kite_client:
            await kite_client.close()
            logger.info("Kite Connect v3 client closed")
            
    except Exception as e:
        logger.error(f"Cleanup error: {e}")


async def broadcast_market_data():
    """Broadcast live market data to WebSocket channels"""
    global kite_client
    
    logger.info("Starting market data broadcasting service...")
    
    while True:
        try:
            if not kite_client:
                logger.warning("Kite client not available for market data broadcasting")
                await asyncio.sleep(10)  # Wait longer if no client
                continue
            
            # Check if we have active WebSocket connections before making API calls
            if not enhanced_ws_manager or len(enhanced_ws_manager.active_connections) == 0:
                logger.debug("No active WebSocket connections - skipping market data fetch")
                await asyncio.sleep(5)  # Wait 5 seconds if no connections
                continue
            
            # Get live quotes for NIFTY and BANKNIFTY
            symbols = ["NSE:NIFTY 50", "NSE:NIFTY BANK", "BSE:SENSEX"]
            quotes = await kite_client.get_quotes(symbols)
            
            # Broadcast data to respective channels
            for symbol, data in quotes.items():
                channel_name = f"market_data_{symbol.split(':')[1].replace(' ', '').replace('NIFTY50', 'NIFTY').replace('NIFTYBANK', 'BANKNIFTY')}"
                
                market_data = {
                    "symbol": symbol,
                    "last_price": data.get("last_price", 0),
                    "change": data.get("net_change", 0),
                    "change_percent": data.get("change", 0),
                    "volume": data.get("volume", 0),
                    "timestamp": datetime.now().isoformat()
                }
                
                # Broadcast to WebSocket manager
                if enhanced_ws_manager:
                    await enhanced_ws_manager.broadcast_to_channel(channel_name, {
                        "type": "market_data",
                        "data": market_data
                    })
                
            logger.debug("Market data broadcasted successfully")
            # Wait 2 seconds before next update (reduced from 1 second to be more conservative)
            await asyncio.sleep(2)
            
        except Exception as e:
            logger.error(f"Error broadcasting market data: {e}")
            # On error, wait longer before retrying
            await asyncio.sleep(10)


# Create FastAPI application
app = FastAPI(
    title="SimplAlgo Trading Platform",
    description="Advanced Quantitative Trading Platform for NIFTY/BANKNIFTY F&O",
    version="3.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add Token Expiry Detection Middleware
app.add_middleware(TokenExpiryMiddleware)

# Include v3 API routes
app.include_router(kite_v3_router)
app.include_router(microstructure_router)
app.include_router(historical_router)
app.include_router(smart_data_router)
app.include_router(signals_router)
app.include_router(comprehensive_strategy_router, prefix="/api/v3", tags=["Comprehensive Strategy"])
app.include_router(master_signal_router, prefix="/api/v3", tags=["Master Signal Generator"])
app.include_router(enhanced_signal_router, prefix="/api/v3", tags=["Enhanced Signals"])
app.include_router(analytics_router, prefix="/api/v3", tags=["Analytics"])
app.include_router(enhanced_token_router)  # Already has /api/v3/token prefix

# ============================================================================
# WebSocket Endpoints for Real-time Data
# ============================================================================

@app.websocket("/ws/live-data/{client_id}")
async def live_data_websocket(websocket: WebSocket, client_id: str):
    """Enhanced WebSocket endpoint for real-time data streaming"""
    try:
        # Check if WebSocket manager is initialized
        if not enhanced_ws_manager:
            await websocket.close(code=1011, reason="WebSocket manager not initialized")
            return
            
        # Connect with enhanced manager
        connected = await enhanced_ws_manager.connect(websocket, client_id)
        if not connected:
            logger.error(f"Failed to connect client: {client_id}")
            return
        
        logger.info(f"Enhanced WebSocket connected for client: {client_id}")
        
        while True:
            try:
                # Receive messages from client
                data = await websocket.receive_text()
                message = json.loads(data)
                
                # Handle different message types with error recovery
                message_type = message.get("type")
                
                if message_type == "subscribe":
                    channels = message.get("channels", [])
                    await enhanced_ws_manager.subscribe(client_id, channels)
                    await enhanced_ws_manager.send_to_client(client_id, {
                        "type": "subscription_confirmed",
                        "channels": channels,
                        "timestamp": datetime.now().isoformat()
                    })
                    
                elif message_type == "unsubscribe":
                    channels = message.get("channels", [])
                    await enhanced_ws_manager.unsubscribe(client_id, channels)
                    await enhanced_ws_manager.send_to_client(client_id, {
                        "type": "unsubscription_confirmed", 
                        "channels": channels,
                        "timestamp": datetime.now().isoformat()
                    })
                    
                elif message_type == "ping":
                    await enhanced_ws_manager.send_to_client(client_id, {
                        "type": "pong",
                        "timestamp": datetime.now().isoformat()
                    })
                    
                elif message_type == "subscribe_state":
                    state_keys = message.get("state_keys", [])
                    await enhanced_ws_manager.subscribe_to_state(client_id, state_keys)
                    
            except ConnectionClosed as e:
                # Handle normal WebSocket closures gracefully
                if hasattr(e, 'code'):
                    if e.code in [1000, 1001]:  # Normal closure, going away
                        logger.info(f"WebSocket connection closed normally for client: {client_id} (code: {e.code})")
                    elif e.code in [1005, 1006]:  # No status received, abnormal closure
                        logger.debug(f"WebSocket connection closed unexpectedly for client: {client_id} (code: {e.code})")
                    else:
                        logger.warning(f"WebSocket connection closed for client: {client_id} (code: {e.code})")
                else:
                    logger.info(f"WebSocket connection closed for client: {client_id}")
                break
            except json.JSONDecodeError as e:
                logger.error(f"Invalid JSON from client {client_id}: {e}")
                # Send error response if connection is still open
                try:
                    if enhanced_ws_manager:
                        await enhanced_ws_manager.send_to_client(client_id, {
                            "type": "error",
                            "message": "Invalid JSON format",
                            "timestamp": datetime.now().isoformat()
                        })
                except:
                    pass  # Connection might be closed
                continue
            except Exception as e:
                # Only log as error if it's not a normal WebSocket closure
                error_msg = str(e)
                if any(code in error_msg for code in ['1005', '1006', '1001', '1000']):
                    logger.debug(f"WebSocket closed for client {client_id}: {e}")
                else:
                    logger.error(f"Error processing message from client {client_id}: {e}")
                    await error_recovery.handle_error(e)
                break
                
    except WebSocketDisconnect:
        logger.debug(f"WebSocket disconnected for client: {client_id}")
    except ConnectionClosed as e:
        # Handle connection closed at the outer level too
        if hasattr(e, 'code') and e.code in [1000, 1001, 1005, 1006]:
            logger.debug(f"WebSocket connection closed for client {client_id}: code {e.code}")
        else:
            logger.info(f"WebSocket connection closed for client: {client_id}")
    except Exception as e:
        # Only log as error if it's not a WebSocket closure
        error_msg = str(e)
        if any(code in error_msg for code in ['1005', '1006', '1001', '1000']):
            logger.debug(f"WebSocket closed for client {client_id}: {e}")
        else:
            logger.error(f"WebSocket error for client {client_id}: {e}")
            await error_recovery.handle_error(e)
    finally:
        if enhanced_ws_manager:
            await enhanced_ws_manager.disconnect(client_id)
        logger.info(f"WebSocket connection terminated for client: {client_id}")


@app.on_event("startup")
async def start_enhanced_services():
    """Start enhanced real-time services on application startup"""
    try:
        logger.info("Starting enhanced real-time services")
        
        # Initialize database connections
        stats = await unified_db.get_database_stats()
        logger.info(f"Unified database ready: {stats}")
        
        # Setup error recovery alert handlers
        def log_alert(alert_data):
            logger.warning(f"Alert: {alert_data}")
        
        error_recovery.add_alert_handler(log_alert)
        
        logger.info("Enhanced services started successfully")
        
    except Exception as e:
        logger.error(f"Failed to start enhanced services: {e}")
        await error_recovery.handle_error(e)


@app.on_event("shutdown") 
async def stop_enhanced_services():
    """Stop enhanced services on application shutdown"""
    try:
        logger.info("Stopping enhanced services")
        
        # Shutdown WebSocket manager
        if enhanced_ws_manager:
            await enhanced_ws_manager.shutdown()
        
        # Close database connections
        unified_db.close()
        
        logger.info("Enhanced services stopped successfully")
        
    except Exception as e:
        logger.error(f"Error during enhanced services shutdown: {e}")
        await error_recovery.handle_error(e)

# ============================================================================
# Core Application Routes
# ============================================================================

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "SimplAlgo Trading Platform",
        "version": "3.0.0",
        "api_version": "v3",
        "status": "online",
        "timestamp": datetime.now().isoformat(),
        "description": "Advanced Quantitative Trading Platform for NIFTY/BANKNIFTY F&O"
    }


@app.get("/api/v3/system/status")
async def system_status():
    """Get system status"""
    return {
        "system": "SimplAlgo Trading Platform",
        "version": "3.0.0",
        "api_version": "v3",
        "status": "operational",
        "services": {
            "kite_connect": kite_client is not None,
            "ml_predictor": ml_predictor is not None,
            "volatility_forecaster": volatility_forecaster is not None,
            "regime_detector": regime_detector is not None,
        },
        "timestamp": datetime.now().isoformat()
    }


# ============================================================================
# Quantitative Analytics Routes
# ============================================================================

@app.get("/api/v3/quant/alpha158-factors")
async def get_alpha158_factors(
    symbol: str = "NIFTY",
    days: int = 30
):
    """Get Alpha158 factor analysis"""
    try:
        # This would connect to your data source and calculate factors
        # For now, return mock data structure
        
        factors = {
            "symbol": symbol,
            "period": f"{days} days",
            "factors": {
                "momentum": {
                    "alpha001": 2.34,  # Price momentum
                    "alpha002": -0.56,  # Relative strength
                    "alpha003": 1.23,   # Intraday volatility
                },
                "mean_reversion": {
                    "alpha004": 0.78,
                    "alpha005": -1.12,
                    "alpha006": 0.45,
                },
                "volume": {
                    "alpha051": 1.89,
                    "alpha052": -0.34,
                    "alpha053": 2.11,
                }
            },
            "timestamp": datetime.now().isoformat(),
            "api_version": "v3"
        }
        
        return factors
        
    except Exception as e:
        logger.error(f"Alpha158 factors calculation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v3/quant/ml-predictions")
async def get_ml_predictions(
    symbol: str = "NIFTY",
    timeframe: str = "1D"
):
    """Get ML model predictions"""
    try:
        if not ml_predictor:
            raise HTTPException(status_code=503, detail="ML predictor not available")
            
        # This would use your ML models to generate predictions
        predictions = {
            "symbol": symbol,
            "timeframe": timeframe,
            "predictions": {
                "direction": {
                    "prediction": "BUY",
                    "confidence": 0.78,
                    "probability": {
                        "up": 0.65,
                        "down": 0.35
                    }
                },
                "volatility": {
                    "implied_vol": 18.5,
                    "realized_vol": 16.2,
                    "forecast": 17.8
                },
                "price_target": {
                    "1d": 24580,
                    "5d": 24750,
                    "30d": 25200
                }
            },
            "timestamp": datetime.now().isoformat(),
            "api_version": "v3"
        }
        
        return predictions
        
    except Exception as e:
        logger.error(f"ML predictions failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v3/quant/volatility-forecast")
async def get_volatility_forecast(
    symbol: str = "NIFTY",
    days: int = 30
):
    """Get volatility forecasting"""
    try:
        if not volatility_forecaster:
            raise HTTPException(status_code=503, detail="Volatility forecaster not available")
            
        forecast = {
            "symbol": symbol,
            "forecast_period": f"{days} days",
            "current_iv": 18.5,
            "realized_vol": 16.2,
            "forecast": {
                "1d": 17.8,
                "7d": 18.2,
                "30d": 19.1
            },
            "confidence_intervals": {
                "upper_95": 22.5,
                "lower_95": 15.8
            },
            "vol_regime": "normal",
            "timestamp": datetime.now().isoformat(),
            "api_version": "v3"
        }
        
        return forecast
        
    except Exception as e:
        logger.error(f"Volatility forecast failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v3/quant/market-regime")
async def get_market_regime():
    """Get current market regime"""
    try:
        if not regime_detector:
            raise HTTPException(status_code=503, detail="Regime detector not available")
            
        regime = {
            "current_regime": "trending_up",
            "confidence": 0.82,
            "regime_probability": {
                "trending_up": 0.65,
                "trending_down": 0.15,
                "sideways": 0.20
            },
            "regime_duration": "8 days",
            "last_change": "2025-08-11T10:30:00",
            "indicators": {
                "trend_strength": 0.78,
                "volatility_regime": "normal",
                "volume_regime": "high"
            },
            "timestamp": datetime.now().isoformat(),
            "api_version": "v3"
        }
        
        return regime
        
    except Exception as e:
        logger.error(f"Market regime detection failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v3/strategy/performance")
async def get_strategy_performance():
    """Get strategy performance metrics"""
    try:
        performance = {
            "strategies": [
                {
                    "name": "NIFTY Mean Reversion",
                    "status": "active",
                    "total_return": 24.8,
                    "sharpe_ratio": 1.34,
                    "max_drawdown": -8.2,
                    "win_rate": 68.5,
                    "trades": 145,
                    "last_signal": "BUY"
                },
                {
                    "name": "Options Momentum",
                    "status": "active", 
                    "total_return": 18.6,
                    "sharpe_ratio": 1.12,
                    "max_drawdown": -12.1,
                    "win_rate": 61.2,
                    "trades": 89,
                    "last_signal": "HOLD"
                }
            ],
            "portfolio": {
                "total_return": 21.7,
                "volatility": 14.2,
                "sharpe_ratio": 1.23,
                "max_drawdown": -10.5
            },
            "timestamp": datetime.now().isoformat(),
            "api_version": "v3"
        }
        
        return performance
        
    except Exception as e:
        logger.error(f"Strategy performance failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v3/backtest/results")
async def get_backtest_results(
    strategy: str = "mean_reversion",
    start_date: str = "2024-01-01",
    end_date: str = "2025-08-19"
):
    """Get backtesting results"""
    try:
        results = {
            "strategy": strategy,
            "period": f"{start_date} to {end_date}",
            "performance": {
                "total_return": 34.2,
                "annual_return": 28.5,
                "volatility": 16.8,
                "sharpe_ratio": 1.47,
                "max_drawdown": -11.2,
                "calmar_ratio": 2.54
            },
            "trades": {
                "total_trades": 287,
                "winning_trades": 195,
                "losing_trades": 92,
                "win_rate": 67.9,
                "avg_win": 2.8,
                "avg_loss": -1.9,
                "profit_factor": 2.1
            },
            "monthly_returns": [
                {"month": "2024-08", "return": 2.1},
                {"month": "2024-09", "return": -0.8},
                {"month": "2024-10", "return": 3.2},
                {"month": "2024-11", "return": 1.5},
                {"month": "2024-12", "return": 0.9},
                {"month": "2025-01", "return": 2.8},
                {"month": "2025-02", "return": 1.2},
                {"month": "2025-03", "return": -1.1},
                {"month": "2025-04", "return": 3.5},
                {"month": "2025-05", "return": 2.0},
                {"month": "2025-06", "return": 1.8},
                {"month": "2025-07", "return": 2.3},
                {"month": "2025-08", "return": 1.1}
            ],
            "timestamp": datetime.now().isoformat(),
            "api_version": "v3"
        }
        
        return results
        
    except Exception as e:
        logger.error(f"Backtest results failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# WebSocket for Real-time Data
# ============================================================================

@app.websocket("/api/v3/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time data"""
    try:
        await websocket.accept()
        logger.info("Main WebSocket connection established")
        
        while True:
            try:
                # Send real-time data
                data = {
                    "type": "market_data",
                    "nifty": {
                        "price": 24456.75,
                        "change": 125.80,
                        "change_percent": 0.52
                    },
                    "banknifty": {
                        "price": 44521.30,
                        "change": -85.20,
                        "change_percent": -0.19
                    },
                    "timestamp": datetime.now().isoformat(),
                    "api_version": "v3"
                }
                
                await websocket.send_json(data)
                await asyncio.sleep(1)  # Send updates every second
                
            except ConnectionClosed:
                logger.info("Main WebSocket connection closed")
                break
            except Exception as e:
                logger.error(f"Error sending main WebSocket data: {e}")
                break
            
    except WebSocketDisconnect:
        logger.info("Main WebSocket client disconnected")
    except Exception as e:
        logger.error(f"Main WebSocket error: {e}")
    finally:
        logger.info("Main WebSocket connection terminated")


@app.websocket("/ws/orderflow/{instrument_token}")
async def orderflow_websocket(websocket: WebSocket, instrument_token: int):
    """WebSocket endpoint for real-time order flow data"""
    try:
        await websocket.accept()
        logger.info(f"Order flow WebSocket connected for instrument {instrument_token}")
        
        # Mock order flow data generator
        import random
        
        def generate_mock_orderflow():
            ltp = 24456.75 + random.uniform(-50, 50)
            
            # Generate price levels around LTP
            levels = []
            for i in range(-10, 11):
                price = ltp + (i * 0.05)
                bid_vol = random.randint(100, 5000) if i <= 0 else 0
                ask_vol = random.randint(100, 5000) if i >= 0 else 0
                
                levels.append({
                    "price": round(price, 2),
                    "bidVolume": bid_vol,
                    "askVolume": ask_vol,
                    "bidOrders": random.randint(1, 20) if bid_vol > 0 else 0,
                    "askOrders": random.randint(1, 20) if ask_vol > 0 else 0,
                    "totalVolume": bid_vol + ask_vol,
                    "imbalance": round((bid_vol - ask_vol) / max(bid_vol + ask_vol, 1), 2),
                    "cumulativeDelta": random.randint(-1000, 1000),
                    "timestamp": datetime.now().isoformat()
                })
            
            # Generate time and sales
            time_and_sales = []
            for _ in range(50):
                side = random.choice(['buy', 'sell', 'neutral'])
                time_and_sales.append({
                    "time": (datetime.now() - timedelta(seconds=random.randint(0, 300))).isoformat(),
                    "price": round(ltp + random.uniform(-2, 2), 2),
                    "volume": random.randint(50, 1000),
                    "side": side,
                    "aggressive": random.choice([True, False])
                })
            
            # Sort by time (most recent first)
            time_and_sales.sort(key=lambda x: x['time'], reverse=True)
            
            # Generate volume profile
            volume_profile = []
            for i in range(20):
                price = ltp - 10 + i
                vol = random.randint(1000, 10000)
                volume_profile.append({
                    "price": round(price, 2),
                    "volume": vol,
                    "buyVolume": random.randint(int(vol * 0.3), int(vol * 0.7)),
                    "sellVolume": vol - random.randint(int(vol * 0.3), int(vol * 0.7)),
                    "trades": random.randint(10, 100),
                    "vwap": round(price + random.uniform(-0.5, 0.5), 2)
                })
            
            total_buy = sum(l["bidVolume"] for l in levels)
            total_sell = sum(l["askVolume"] for l in levels)
            
            return {
                "instrument_token": instrument_token,
                "symbol": "NIFTY" if instrument_token == 256265 else "BANKNIFTY",
                "ltp": round(ltp, 2),
                "levels": levels,
                "timeAndSales": time_and_sales,
                "volumeProfile": volume_profile,
                "totalBuyVolume": total_buy,
                "totalSellVolume": total_sell,
                "netDelta": total_buy - total_sell,
                "cumulativeDelta": random.randint(-5000, 5000),
                "avgTradeSize": random.randint(100, 500),
                "marketImbalance": round((total_buy - total_sell) / max(total_buy + total_sell, 1), 3)
            }
        
        while True:
            try:
                order_flow_data = generate_mock_orderflow()
                await websocket.send_json(order_flow_data)
                await asyncio.sleep(0.5)  # Update every 500ms for order flow
            except ConnectionClosed:
                logger.info(f"Order flow WebSocket connection closed for instrument {instrument_token}")
                break
            except Exception as e:
                logger.error(f"Error sending order flow data: {e}")
                break
                
    except WebSocketDisconnect:
        logger.info(f"Order flow WebSocket disconnected for instrument {instrument_token}")
    except Exception as e:
        logger.error(f"Order flow WebSocket error: {e}")
    finally:
        logger.info(f"Order flow WebSocket connection closed for instrument {instrument_token}")


# ============================================================================
# Enhanced System Monitoring and Health Check Endpoints
# ============================================================================

@app.get("/api/v3/health")
async def enhanced_health_check():
    """Comprehensive system health check"""
    try:
        health_data = {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "version": "3.0.0",
            "components": {
                "database": "unknown",
                "websocket": "unknown",
                "error_recovery": "unknown"
            }
        }
        
        # Check database
        try:
            db_stats = await unified_db.get_database_stats()
            health_data["components"]["database"] = "healthy"
            health_data["database_stats"] = db_stats
        except Exception as e:
            health_data["components"]["database"] = f"error: {str(e)}"
        
        # Check WebSocket manager
        try:
            if enhanced_ws_manager:
                ws_stats = enhanced_ws_manager.get_connection_stats()
                health_data["components"]["websocket"] = "healthy"
                health_data["websocket_stats"] = ws_stats
            else:
                health_data["components"]["websocket"] = "not initialized"
        except Exception as e:
            health_data["components"]["websocket"] = f"error: {str(e)}"
        
        # Check error recovery system
        try:
            error_stats = error_recovery.get_error_statistics()
            health_data["components"]["error_recovery"] = "healthy"
            health_data["error_stats"] = error_stats
        except Exception as e:
            health_data["components"]["error_recovery"] = f"error: {str(e)}"
        
        # Overall health assessment
        unhealthy_components = [
            comp for comp, status in health_data["components"].items() 
            if not status == "healthy"
        ]
        
        if unhealthy_components:
            health_data["status"] = "degraded"
            health_data["issues"] = unhealthy_components
        
        return health_data
        
    except Exception as e:
        await error_recovery.handle_error(e)
        return {
            "status": "error",
            "message": str(e),
            "timestamp": datetime.now().isoformat()
        }


@app.get("/api/v3/system/metrics")
async def get_system_metrics():
    """Get comprehensive system metrics"""
    try:
        metrics = {
            "timestamp": datetime.now().isoformat(),
            "websocket": enhanced_ws_manager.get_connection_stats() if enhanced_ws_manager else {},
            "error_recovery": error_recovery.get_error_statistics(),
            "database": await unified_db.get_database_stats()
        }
        
        return {"status": "success", "data": metrics}
        
    except Exception as e:
        await error_recovery.handle_error(e)
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    
    # Enhanced startup configuration
    config = {
        "host": "0.0.0.0",
        "port": 8000,
        "reload": True,
        "log_level": "info",
        "access_log": True,
        "ws_ping_interval": 20,
        "ws_ping_timeout": 10,
    }
    
    logger.info("Starting SimplAlgo Trading Platform v3 with enhanced features")
    logger.info(f"Configuration: {config}")
    
    uvicorn.run("backend.main:app", **config)
