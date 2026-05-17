"""
Main Application Runner for SimplAlgo Quantitative Trading System

This is the main entry point that orchestrates all components of the 
NIFTY/BANKNIFTY F&O algorithmic trading platform.
"""

import asyncio
import logging
import json
import os
from datetime import datetime
from typing import Dict, Any, Optional
import sys
import signal
import random
import math
import time
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

# Import Zerodha API integration
from backend.api.zerodha_routes import router as zerodha_router
from backend.api.enhanced_routes import router as enhanced_router
from backend.api.zerodha_client import ZerodhaAPIClient, create_zerodha_client
from backend.services.real_time_data import get_real_time_service
from backend.services.historical_data import get_historical_service
from backend.services.gtt_orders import get_gtt_service
from backend.services.alerts import get_alerts_service
from backend.services.instruments import get_instruments_service

# Import core modules (simplified imports for now)
# from core.market_data import MarketDataManager
# from core.strategy_engine import QuantitativeStrategyEngine
# from quant.advanced_models import Alpha158FactorLibrary, MachineLearningPredictor
# Zerodha integration (commented out for now - enable when credentials are configured)
# from integrations.zerodha_api import ZerodhaIntegration, ZerodhaConfig

# Global variables
zerodha_client = None
real_time_service = None

# Mock classes for basic functionality
class IndexType:
    NIFTY = "NIFTY"
    BANKNIFTY = "BANKNIFTY"

class InstrumentType:
    FUTURES = "FUT"
    CALL_OPTION = "CE"
    PUT_OPTION = "PE"

class IndexContract:
    def __init__(self, index_type, instrument_type, strike_price=None, expiry_date=None):
        self.index_type = index_type
        self.instrument_type = instrument_type
        self.strike_price = strike_price
        self.expiry_date = expiry_date

class TradingPlatform:
    def __init__(self):
        self.connected = False
    
    def connect(self):
        self.connected = True
        return True
    
    def get_current_price(self, index_type):
        # Mock price data
        if index_type == IndexType.NIFTY:
            return {"price": 19850.50, "change": 125.30}
        else:
            return {"price": 44250.75, "change": -85.20}
    
    def get_atm_strikes(self, index_type):
        # Mock ATM strikes
        if index_type == IndexType.NIFTY:
            return {"atm_strike": 19850, "strikes": [19800, 19850, 19900]}
        else:
            return {"atm_strike": 44250, "strikes": [44200, 44250, 44300]}
    
    def place_order(self, contract, quantity, order_type):
        # Mock order placement
        return {
            "order_id": f"ORDER_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "status": "PLACED",
            "contract": f"{contract.index_type} {contract.instrument_type}",
            "quantity": quantity
        }
    
    def get_portfolio_summary(self):
        # Mock portfolio data
        return {
            "total_pnl": 15420.50,
            "positions": [
                {"symbol": "NIFTY23DEC19850CE", "qty": 50, "pnl": 8750.00},
                {"symbol": "BANKNIFTY23DEC44200PE", "qty": 25, "pnl": 6670.50}
            ],
            "margin_used": 125000.00,
            "margin_available": 75000.00
        }


# Initialize FastAPI app
app = FastAPI(
    title="NIFTY/BANKNIFTY Index F&O Trading Platform",
    description="Lightweight algorithmic trading platform for Indian index futures and options",
    version="1.0.0"
)

# Add CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Zerodha API routes
app.include_router(zerodha_router)
app.include_router(enhanced_router)

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    global zerodha_client, real_time_service
    try:
        # Try to initialize Zerodha client if credentials are available
        zerodha_client = create_zerodha_client()
        if zerodha_client and zerodha_client.access_token:
            logger.info("Zerodha client initialized successfully")
            
            # Initialize real-time data service if Zerodha client is available
            from kiteconnect import KiteConnect
            kite = KiteConnect(api_key=zerodha_client.api_key)
            kite.set_access_token(zerodha_client.access_token)
            real_time_service = get_real_time_service(kite)
            logger.info("Real-time data service initialized")
        else:
            logger.info("Zerodha client not initialized - credentials may be missing")
    except Exception as e:
        logger.warning(f"Failed to initialize services: {e}")
        zerodha_client = None
        real_time_service = None

# Import quantitative modules
from backend.quant.advanced_models import Alpha158FactorLibrary, MachineLearningPredictor, StatisticalArbitrageEngine
from backend.quant.volatility_models import EnsembleVolatilityForecaster
from backend.quant.regime_detection import ComprehensiveRegimeDetector
from backend.quant.strategy_integration import QuantitativeStrategyIntegrator
from backend.quant.backtesting import BacktestEngine
import pandas as pd
import numpy as np

# Initialize quantitative engines
alpha158_library = Alpha158FactorLibrary()
ml_predictor = MachineLearningPredictor()
volatility_forecaster = EnsembleVolatilityForecaster()
regime_detector = ComprehensiveRegimeDetector()
strategy_integrator = QuantitativeStrategyIntegrator()
backtest_engine = BacktestEngine()

# Initialize trading platform
trading_platform = TradingPlatform()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Pydantic models for API requests/responses
class OrderRequest(BaseModel):
    symbol: str
    index_type: str  # "NIFTY" or "BANKNIFTY"
    instrument_type: str  # "FUT", "CE", "PE"
    quantity: int
    order_type: str = "MARKET"
    price: Optional[float] = 0
    strike_price: Optional[float] = None
    expiry_date: Optional[str] = None


@app.get("/")
def read_root():
    """Health check endpoint"""
    return {
        "message": "NIFTY/BANKNIFTY Index F&O Trading Platform",
        "status": "running",
        "supported_indices": ["NIFTY", "BANKNIFTY"],
        "timestamp": datetime.now().isoformat()
    }


@app.get("/api/indices/current-price/{index_type}")
async def get_index_current_price(index_type: str):
    """Get current spot price for NIFTY or BANKNIFTY"""
    try:
        if index_type.upper() not in ["NIFTY", "BANKNIFTY"]:
            raise HTTPException(status_code=400, detail="Invalid index type")
            
        # Mock current prices for demo
        mock_prices = {"NIFTY": 19800.50, "BANKNIFTY": 44250.75}
        
        return {
            "index": index_type.upper(),
            "current_price": mock_prices[index_type.upper()],
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting index price: {e}")
        raise HTTPException(status_code=500, detail="Failed to get index price")


@app.get("/api/indices/{index_type}/atm-strikes")
async def get_atm_strikes(index_type: str):
    """Get current ATM strike prices for index options"""
    try:
        if index_type.upper() not in ["NIFTY", "BANKNIFTY"]:
            raise HTTPException(status_code=400, detail="Invalid index type")
            
        # Mock current prices
        mock_prices = {"NIFTY": 19800.50, "BANKNIFTY": 44250.75}
        current_price = mock_prices[index_type.upper()]
        
        if index_type.upper() == "NIFTY":
            atm_strike = round(current_price / 50) * 50
        else:
            atm_strike = round(current_price / 100) * 100
            
        return {
            "index": index_type.upper(),
            "current_price": current_price,
            "atm_strike": atm_strike,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting ATM strikes: {e}")
        raise HTTPException(status_code=500, detail="Failed to get ATM strikes")


@app.post("/api/orders/place")
async def place_order(order: OrderRequest):
    """Place order for index F&O contract"""
    try:
        # Validate order request
        if order.index_type.upper() not in ["NIFTY", "BANKNIFTY"]:
            raise HTTPException(status_code=400, detail="Invalid index type")
            
        if order.instrument_type.upper() not in ["FUT", "CE", "PE"]:
            raise HTTPException(status_code=400, detail="Invalid instrument type")
            
        # Create contract object
        index_enum = IndexType.NIFTY if order.index_type.upper() == "NIFTY" else IndexType.BANKNIFTY
        
        if order.instrument_type.upper() == "FUT":
            inst_enum = InstrumentType.FUTURES
        elif order.instrument_type.upper() == "CE":
            inst_enum = InstrumentType.CALL_OPTION
        else:
            inst_enum = InstrumentType.PUT_OPTION
            
        contract = IndexContract(
            index_type=index_enum,
            instrument_type=inst_enum,
            strike_price=order.strike_price,
            expiry_date=order.expiry_date
        )
        
        # Place order through trading platform
        order_id = trading_platform.place_order(contract, order.quantity, order.order_type)
        
        return {
            "order_id": order_id,
            "status": "PLACED",
            "symbol": order.symbol,
            "quantity": order.quantity,
            "order_type": order.order_type,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error placing order: {e}")
        raise HTTPException(status_code=500, detail="Failed to place order")


@app.get("/api/data-source")
async def get_data_source():
    """Check if we're using live data or mock data"""
    try:
        has_real_time = real_time_service is not None
        return {
            "data_source": "zerodha_live" if has_real_time else "mock_data_dynamic",
            "zerodha_connected": bool(has_real_time),
            "message": "Using live Zerodha data" if has_real_time else "Using dynamic mock data - prices change every minute, connect to Zerodha for live data",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error checking data source: {e}")
        return {
            "data_source": "mock_data_dynamic",
            "zerodha_connected": False,
            "message": "Error checking connection - using dynamic mock data",
            "timestamp": datetime.now().isoformat()
        }


@app.get("/api/live-quotes")
async def get_live_quotes(symbols: str = "NSE:NIFTY 50,NSE:NIFTY BANK"):
    """Get real-time quotes for specified symbols - Real-time data only"""
    try:
        if real_time_service:
            symbol_list = [s.strip() for s in symbols.split(",")]
            quotes = await real_time_service.get_live_quotes(symbol_list)
            return quotes
        else:
            # Return unavailable data indicators
            return {
                "quotes": {
                    "NSE:NIFTY 50": {
                        "symbol": "NSE:NIFTY 50",
                        "last_price": 0,
                        "change": 0,
                        "change_percent": 0,
                        "volume": 0,
                        "status": "unavailable",
                        "timestamp": datetime.now().isoformat()
                    },
                    "NSE:NIFTY BANK": {
                        "symbol": "NSE:NIFTY BANK", 
                        "last_price": 0,
                        "change": 0,
                        "change_percent": 0,
                        "volume": 0,
                        "status": "unavailable",
                        "timestamp": datetime.now().isoformat()
                    }
                },
                "data_source": "unavailable",
                "timestamp": datetime.now().isoformat(),
                "message": "Real-time data service not available"
            }
    except Exception as e:
        logger.error(f"Error getting live quotes: {e}")
        raise HTTPException(status_code=500, detail="Failed to get live quotes")


@app.get("/api/live-orders")
async def get_live_orders():
    """Get real-time orders"""
    try:
        if real_time_service:
            orders = await real_time_service.get_live_orders()
            return orders
        else:
            # Mock data fallback
            return {
                "orders": [],
                "data_source": "mock_data_dynamic",
                "timestamp": datetime.now().isoformat()
            }
    except Exception as e:
        logger.error(f"Error getting live orders: {e}")
        raise HTTPException(status_code=500, detail="Failed to get live orders")


@app.get("/api/live-margins")
async def get_live_margins():
    """Get real-time margin information"""
    try:
        if real_time_service:
            margins = await real_time_service.get_live_margins()
            return margins
        else:
            # Dynamic mock data fallback
            # Generate dynamic margin values
            base_net = 75000.0
            margin_seed = int(time.time() / 600)  # Changes every 10 minutes
            random.seed(margin_seed)
            
            net_variation = random.uniform(-5000, 5000)
            current_net = base_net + net_variation
            
            m2m_variation = random.uniform(-3000, 3000)
            current_m2m = 2568.25 + m2m_variation
            
            return {
                "equity": {
                    "enabled": True,
                    "net": round(current_net, 2),
                    "available": {
                        "cash": 50000.0,
                        "live_balance": round(47431.75 - current_m2m, 2)
                    },
                    "utilised": {
                        "debits": 25000.0,
                        "m2m_unrealised": round(current_m2m, 2)
                    }
                },
                "data_source": "mock_data_dynamic",
                "timestamp": datetime.now().isoformat()
            }
    except Exception as e:
        logger.error(f"Error getting live margins: {e}")
        raise HTTPException(status_code=500, detail="Failed to get live margins")


@app.get("/api/positions")
async def get_positions():
    """Get current positions (real data from Zerodha if available, mock data otherwise)"""
    try:
        # Try to get real positions from Zerodha first
        if real_time_service:
            try:
                real_data = await real_time_service.get_live_positions()
                logger.info("Retrieved real positions from Zerodha")
                return real_data
            except Exception as e:
                logger.warning(f"Failed to fetch real positions from Zerodha: {e}")
        
        # Fallback to static placeholder data
        logger.info("Real-time data unavailable - returning placeholder data")
        
        # Static placeholder data with zeros/N/A
        mock_positions = [
            {
                "symbol": "N/A",
                "quantity": 0,
                "average_price": 0,
                "current_price": 0,
                "pnl": 0,
                "pnl_percent": 0,
                "margin_used": 0,
                "status": "unavailable"
            }
        ]
        
        summary = {
            "total_pnl": 0,
            "positions": 0,
            "margin_used": 0,
            "margin_available": 0,
            "status": "unavailable"
        }
        
        return {
            "positions": mock_positions,
            "summary": summary,
            "data_source": "unavailable",
            "timestamp": datetime.now().isoformat(),
            "message": "Real-time data service not available"
        }
        
    except Exception as e:
        logger.error(f"Error getting positions: {e}")
        raise HTTPException(status_code=500, detail="Failed to get positions")


@app.get("/api/market-status")
async def get_market_status():
    """Get current market status"""
    now = datetime.now()
    market_open_time = now.replace(hour=9, minute=15, second=0, microsecond=0)
    market_close_time = now.replace(hour=15, minute=30, second=0, microsecond=0)
    
    is_market_open = market_open_time <= now <= market_close_time
    is_trading_day = now.weekday() < 5  # Monday to Friday
    
    return {
        "is_market_open": is_market_open and is_trading_day,
        "current_time": now.isoformat(),
        "market_open_time": "09:15",
        "market_close_time": "15:30",
        "is_trading_day": is_trading_day,
        "next_trading_session": "Next trading day at 09:15" if not (is_market_open and is_trading_day) else "Current session active"
    }


# ========================================
# QUANTITATIVE ANALYTICS API ENDPOINTS
# ========================================

@app.get("/api/quant/alpha158-factors")
async def get_alpha158_factors():
    """Get Alpha158 factor analysis and rankings"""
    try:
        # Generate sample OHLCV data for demonstration
        dates = pd.date_range(start='2023-01-01', end='2023-12-31', freq='D')
        sample_data = pd.DataFrame({
            'open': np.random.normal(19800, 200, len(dates)),
            'high': np.random.normal(19900, 200, len(dates)),
            'low': np.random.normal(19700, 200, len(dates)),
            'close': np.random.normal(19800, 200, len(dates)),
            'volume': np.random.normal(100000, 20000, len(dates))
        }, index=dates)
        
        # Calculate factors (simplified for demo)
        factors = alpha158_library.calculate_all_factors(sample_data)
        
        # Get recent factor values
        recent_factors = factors.tail(1).to_dict('records')[0] if not factors.empty else {}
        
        # Create factor rankings (mock data for demo)
        factor_rankings = [
            {"factor": "alpha001", "value": recent_factors.get("alpha001", 0.0), "rank": 1, "performance": 8.5},
            {"factor": "alpha002", "value": recent_factors.get("alpha002", 0.0), "rank": 2, "performance": 7.2},
            {"factor": "alpha003", "value": recent_factors.get("alpha003", 0.0), "rank": 3, "performance": 6.8},
            {"factor": "alpha004", "value": recent_factors.get("alpha004", 0.0), "rank": 4, "performance": 6.1},
            {"factor": "alpha005", "value": recent_factors.get("alpha005", 0.0), "rank": 5, "performance": 5.9},
        ]
        
        return {
            "total_factors": 158,
            "calculated_factors": len(factors.columns) if not factors.empty else 0,
            "top_factors": factor_rankings,
            "recent_signals": [
                {"signal": "BUY", "confidence": 0.72, "factors": ["alpha001", "alpha003", "alpha007"]},
                {"signal": "SELL", "confidence": 0.68, "factors": ["alpha002", "alpha005", "alpha012"]}
            ],
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error calculating Alpha158 factors: {e}")
        raise HTTPException(status_code=500, detail="Failed to calculate factors")


@app.get("/api/quant/ml-predictions")
async def get_ml_predictions():
    """Get machine learning predictions and model performance"""
    try:
        # Generate sample predictions
        predictions = {
            "ensemble_prediction": {
                "signal": "BUY",
                "confidence": 0.735,
                "probability": 0.68,
                "target_return": 0.025
            },
            "individual_models": {
                "random_forest": {"signal": "BUY", "confidence": 0.72, "accuracy": 0.68},
                "gradient_boosting": {"signal": "BUY", "confidence": 0.74, "accuracy": 0.71},
                "ridge_regression": {"signal": "HOLD", "confidence": 0.61, "accuracy": 0.64}
            },
            "model_performance": {
                "win_rate": 0.685,
                "sharpe_ratio": 1.34,
                "accuracy_1d": 0.68,
                "accuracy_5d": 0.72,
                "last_updated": datetime.now().isoformat()
            },
            "feature_importance": [
                {"feature": "alpha001", "importance": 0.15},
                {"feature": "alpha007", "importance": 0.12},
                {"feature": "rsi_14", "importance": 0.09},
                {"feature": "macd", "importance": 0.08},
                {"feature": "volume_ratio", "importance": 0.07}
            ]
        }
        
        return predictions
        
    except Exception as e:
        logger.error(f"Error getting ML predictions: {e}")
        raise HTTPException(status_code=500, detail="Failed to get predictions")


@app.get("/api/quant/volatility-forecast")
async def get_volatility_forecast():
    """Get volatility forecasting analysis"""
    try:
        # Generate sample volatility forecasts
        forecasts = {
            "current_volatility": {
                "realized_vol": 0.185,
                "implied_vol": 0.198,
                "vol_regime": "NORMAL",
                "percentile": 45.2
            },
            "forecasts": {
                "1_day": {"garch": 0.19, "ewma": 0.188, "ensemble": 0.189},
                "5_day": {"garch": 0.195, "ewma": 0.192, "ensemble": 0.193},
                "30_day": {"garch": 0.21, "ewma": 0.205, "ensemble": 0.207}
            },
            "vol_regime_probabilities": {
                "low_vol": 0.25,
                "normal_vol": 0.65,
                "high_vol": 0.10
            },
            "options_insights": {
                "iv_rank": 42.5,
                "iv_percentile": 38.7,
                "vol_skew": 0.05,
                "vol_surface_quality": "GOOD"
            },
            "timestamp": datetime.now().isoformat()
        }
        
        return forecasts
        
    except Exception as e:
        logger.error(f"Error forecasting volatility: {e}")
        raise HTTPException(status_code=500, detail="Failed to forecast volatility")


@app.get("/api/quant/market-regime")
async def get_market_regime():
    """Get current market regime analysis"""
    try:
        regime_analysis = {
            "current_regime": {
                "state": "TRENDING",
                "confidence": 0.78,
                "duration_days": 12,
                "characteristics": ["BULLISH_MOMENTUM", "LOW_VOLATILITY", "HIGH_VOLUME"]
            },
            "regime_probabilities": {
                "trending": 0.78,
                "mean_reverting": 0.15,
                "volatile": 0.07
            },
            "regime_history": [
                {"date": "2024-01-15", "regime": "TRENDING", "duration": 8},
                {"date": "2024-01-07", "regime": "MEAN_REVERTING", "duration": 5},
                {"date": "2024-01-02", "regime": "VOLATILE", "duration": 3}
            ],
            "strategy_recommendations": {
                "trending": ["MOMENTUM", "BREAKOUT", "TREND_FOLLOWING"],
                "mean_reverting": ["PAIRS_TRADING", "MEAN_REVERSION", "CONTRARIAN"],
                "volatile": ["SHORT_VOLATILITY", "STRADDLE", "PROTECTIVE_PUTS"]
            },
            "transition_probability": {
                "to_trending": 0.65,
                "to_mean_reverting": 0.25,
                "to_volatile": 0.10
            },
            "timestamp": datetime.now().isoformat()
        }
        
        return regime_analysis
        
    except Exception as e:
        logger.error(f"Error analyzing market regime: {e}")
        raise HTTPException(status_code=500, detail="Failed to analyze regime")


@app.get("/api/quant/strategy-performance")
async def get_strategy_performance():
    """Get multi-strategy performance and allocation"""
    try:
        strategy_performance = {
            "portfolio_allocation": {
                "total_capital": 1000000,
                "allocated_capital": 789560,
                "available_cash": 210440,
                "allocation_breakdown": {
                    "alpha158_momentum": {"allocation": 0.35, "capital": 276646, "pnl": 12450},
                    "statistical_arbitrage": {"allocation": 0.25, "capital": 197390, "pnl": 8720},
                    "volatility_trading": {"allocation": 0.20, "capital": 157912, "pnl": -2130},
                    "regime_switching": {"allocation": 0.15, "capital": 118434, "pnl": 5680},
                    "ml_ensemble": {"allocation": 0.05, "capital": 39478, "pnl": 1890}
                }
            },
            "strategy_metrics": [
                {
                    "strategy": "alpha158_momentum",
                    "win_rate": 0.685,
                    "sharpe_ratio": 1.42,
                    "max_drawdown": -0.085,
                    "total_return": 0.045,
                    "trades": 247,
                    "avg_holding": 2.3
                },
                {
                    "strategy": "statistical_arbitrage", 
                    "win_rate": 0.725,
                    "sharpe_ratio": 1.67,
                    "max_drawdown": -0.065,
                    "total_return": 0.044,
                    "trades": 412,
                    "avg_holding": 1.8
                },
                {
                    "strategy": "volatility_trading",
                    "win_rate": 0.615,
                    "sharpe_ratio": 0.89,
                    "max_drawdown": -0.125,
                    "total_return": -0.011,
                    "trades": 156,
                    "avg_holding": 4.2
                }
            ],
            "rebalancing_recommendations": [
                {"strategy": "alpha158_momentum", "current": 0.35, "recommended": 0.38, "reason": "Strong recent performance"},
                {"strategy": "volatility_trading", "current": 0.20, "recommended": 0.15, "reason": "Recent drawdown"}
            ],
            "overall_performance": {
                "total_pnl": 26610,
                "win_rate": 0.675,
                "sharpe_ratio": 1.28,
                "max_drawdown": -0.095,
                "return_ytd": 0.0266
            },
            "timestamp": datetime.now().isoformat()
        }
        
        return strategy_performance
        
    except Exception as e:
        logger.error(f"Error getting strategy performance: {e}")
        raise HTTPException(status_code=500, detail="Failed to get strategy performance")


@app.get("/api/quant/backtest-results")
async def get_backtest_results():
    """Get backtesting results and analysis"""
    try:
        backtest_results = {
            "summary": {
                "total_return": 0.284,
                "annual_return": 0.237,
                "sharpe_ratio": 1.45,
                "sortino_ratio": 1.82,
                "max_drawdown": -0.087,
                "win_rate": 0.68,
                "profit_factor": 1.85,
                "total_trades": 1247
            },
            "monthly_returns": [
                {"month": "2024-01", "return": 0.025},
                {"month": "2024-02", "return": 0.018},
                {"month": "2024-03", "return": 0.032},
                {"month": "2024-04", "return": -0.012},
                {"month": "2024-05", "return": 0.028}
            ],
            "risk_metrics": {
                "var_95": -0.025,
                "cvar_95": -0.038,
                "volatility": 0.164,
                "skewness": 0.12,
                "kurtosis": 2.85,
                "beta": 0.78
            },
            "performance_attribution": {
                "alpha158_factors": 0.125,
                "market_timing": 0.089,
                "volatility_trading": 0.045,
                "statistical_arbitrage": 0.025
            },
            "timestamp": datetime.now().isoformat()
        }
        
        return backtest_results
        
    except Exception as e:
        logger.error(f"Error getting backtest results: {e}")
        raise HTTPException(status_code=500, detail="Failed to get backtest results")


# ============================================================================
# Enhanced API Endpoints - Historical Data, GTT, Alerts, Instruments
# ============================================================================

@app.get("/api/historical-data/{instrument_token}")
async def get_historical_data(
    instrument_token: str,
    interval: str = "15minute",
    days: int = 30,
    continuous: bool = False,
    oi: bool = True
):
    """Get historical candle data for an instrument"""
    try:
        # Note: Services require actual KiteConnect instance
        # For now, pass None and services will handle gracefully
        historical_service = get_historical_service(None)
        
        if not historical_service:
            return {
                "error": "Historical data service not available",
                "data_source": "mock_historical",
                "timestamp": datetime.now().isoformat()
            }
        
        from datetime import timedelta
        to_date = datetime.now()
        from_date = to_date - timedelta(days=days)
        
        historical_data = await historical_service.get_historical_data(
            instrument_token=instrument_token,
            interval=interval,
            from_date=from_date,
            to_date=to_date,
            continuous=continuous,
            oi=oi
        )
        
        return historical_data
        
    except Exception as e:
        logger.error(f"Error getting historical data: {e}")
        raise HTTPException(status_code=500, detail="Failed to get historical data")

@app.get("/api/instruments/search")
async def search_instruments(
    query: str,
    exchange: Optional[str] = None,
    instrument_type: Optional[str] = None,
    limit: int = 50
):
    """Search for instruments"""
    try:
        instruments_service = get_instruments_service(None)
        
        if not instruments_service:
            return {
                "instruments": [],
                "message": "Instruments service not available",
                "data_source": "mock_instruments",
                "timestamp": datetime.now().isoformat()
            }
        
        results = await instruments_service.search_instruments(
            query=query,
            exchange=exchange,
            instrument_type=instrument_type,
            limit=limit
        )
        
        return results
        
    except Exception as e:
        logger.error(f"Error searching instruments: {e}")
        raise HTTPException(status_code=500, detail="Failed to search instruments")

@app.get("/api/instruments/options-chain/{underlying}")
async def get_options_chain(underlying: str, expiry: Optional[str] = None):
    """Get options chain for an underlying"""
    try:
        instruments_service = get_instruments_service(None)
        
        if not instruments_service:
            return {
                "options_chain": [],
                "message": "Instruments service not available",
                "data_source": "mock_instruments",
                "timestamp": datetime.now().isoformat()
            }
        
        options_chain = await instruments_service.get_options_chain(
            underlying=underlying,
            expiry=expiry
        )
        
        return options_chain
        
    except Exception as e:
        logger.error(f"Error getting options chain: {e}")
        raise HTTPException(status_code=500, detail="Failed to get options chain")

@app.get("/api/gtt-orders")
async def get_gtt_orders():
    """Get all GTT orders"""
    try:
        gtt_service = get_gtt_service(None)
        
        if not gtt_service:
            return {
                "gtt_orders": [],
                "message": "GTT service not available",
                "data_source": "mock_gtt",
                "timestamp": datetime.now().isoformat()
            }
        
        gtt_orders = await gtt_service.get_all_gtt_orders()
        return gtt_orders
        
    except Exception as e:
        logger.error(f"Error getting GTT orders: {e}")
        raise HTTPException(status_code=500, detail="Failed to get GTT orders")

class GTTOrderRequest(BaseModel):
    type: str  # "single" or "two-leg"
    exchange: str
    tradingsymbol: str
    trigger_prices: list
    last_price: float
    orders: list

@app.post("/api/gtt-orders")
async def place_gtt_order(gtt_request: GTTOrderRequest):
    """Place a GTT order"""
    try:
        gtt_service = get_gtt_service(None)
        
        if not gtt_service:
            return {
                "message": "GTT service not available",
                "data_source": "mock_gtt",
                "timestamp": datetime.now().isoformat()
            }
        
        if gtt_request.type == "single":
            if len(gtt_request.trigger_prices) != 1:
                raise HTTPException(status_code=400, detail="Single GTT requires exactly 1 trigger price")
            
            result = await gtt_service.place_single_trigger(
                exchange=gtt_request.exchange,
                tradingsymbol=gtt_request.tradingsymbol,
                trigger_price=gtt_request.trigger_prices[0],
                last_price=gtt_request.last_price,
                order_details=gtt_request.orders[0]
            )
        elif gtt_request.type == "two-leg":
            if len(gtt_request.trigger_prices) != 2:
                raise HTTPException(status_code=400, detail="Two-leg GTT requires exactly 2 trigger prices")
            
            result = await gtt_service.place_two_leg_trigger(
                exchange=gtt_request.exchange,
                tradingsymbol=gtt_request.tradingsymbol,
                trigger_prices=gtt_request.trigger_prices,
                last_price=gtt_request.last_price,
                orders=gtt_request.orders
            )
        else:
            raise HTTPException(status_code=400, detail="Invalid GTT type")
        
        return result
        
    except Exception as e:
        logger.error(f"Error placing GTT order: {e}")
        raise HTTPException(status_code=500, detail="Failed to place GTT order")

@app.get("/api/alerts")
async def get_alerts(status: Optional[str] = None, page: int = 1, page_size: int = 50):
    """Get all alerts"""
    try:
        alerts_service = get_alerts_service(None)
        
        if not alerts_service:
            return {
                "alerts": [],
                "message": "Alerts service not available",
                "data_source": "mock_alerts",
                "timestamp": datetime.now().isoformat()
            }
        
        alerts = await alerts_service.get_all_alerts(
            status=status,
            page=page,
            page_size=page_size
        )
        
        return alerts
        
    except Exception as e:
        logger.error(f"Error getting alerts: {e}")
        raise HTTPException(status_code=500, detail="Failed to get alerts")

class AlertRequest(BaseModel):
    name: str
    type: str  # "simple" or "ato"
    lhs_exchange: str
    lhs_tradingsymbol: str
    lhs_attribute: str
    operator: str
    rhs_constant: float
    basket: Optional[dict] = None  # Required for ATO alerts

@app.post("/api/alerts")
async def create_alert(alert_request: AlertRequest):
    """Create a new alert"""
    try:
        alerts_service = get_alerts_service(None)
        
        if not alerts_service:
            return {
                "message": "Alerts service not available",
                "data_source": "mock_alerts",
                "timestamp": datetime.now().isoformat()
            }
        
        if alert_request.type == "simple":
            result = await alerts_service.create_simple_alert(
                name=alert_request.name,
                lhs_exchange=alert_request.lhs_exchange,
                lhs_tradingsymbol=alert_request.lhs_tradingsymbol,
                lhs_attribute=alert_request.lhs_attribute,
                operator=alert_request.operator,
                rhs_constant=alert_request.rhs_constant
            )
        elif alert_request.type == "ato":
            if not alert_request.basket:
                raise HTTPException(status_code=400, detail="ATO alerts require basket configuration")
            
            result = await alerts_service.create_ato_alert(
                name=alert_request.name,
                lhs_exchange=alert_request.lhs_exchange,
                lhs_tradingsymbol=alert_request.lhs_tradingsymbol,
                lhs_attribute=alert_request.lhs_attribute,
                operator=alert_request.operator,
                rhs_constant=alert_request.rhs_constant,
                basket=alert_request.basket
            )
        else:
            raise HTTPException(status_code=400, detail="Invalid alert type")
        
        return result
        
    except Exception as e:
        logger.error(f"Error creating alert: {e}")
        raise HTTPException(status_code=500, detail="Failed to create alert")

@app.get("/api/streaming/start")
async def start_streaming(mode: str = "full", instruments: Optional[str] = None):
    """Start WebSocket streaming"""
    try:
        if not real_time_service:
            return {
                "error": "Real-time service not available",
                "message": "Zerodha connection required for streaming",
                "timestamp": datetime.now().isoformat()
            }
        
        # Parse instruments list if provided
        instruments_list = None
        if instruments:
            try:
                instruments_list = [int(token.strip()) for token in instruments.split(",")]
            except ValueError:
                raise HTTPException(status_code=400, detail="Invalid instruments format")
        
        result = real_time_service.start_live_streaming(
            mode=mode,
            instruments_list=instruments_list
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Error starting streaming: {e}")
        raise HTTPException(status_code=500, detail="Failed to start streaming")

@app.get("/api/streaming/stop")
async def stop_streaming():
    """Stop WebSocket streaming"""
    try:
        if not real_time_service:
            return {
                "message": "Real-time service not available",
                "timestamp": datetime.now().isoformat()
            }
        
        real_time_service.stop_live_streaming()
        
        return {
            "status": "streaming_stopped",
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error stopping streaming: {e}")
        raise HTTPException(status_code=500, detail="Failed to stop streaming")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
