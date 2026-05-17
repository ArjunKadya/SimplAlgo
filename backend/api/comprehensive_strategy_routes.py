"""
Comprehensive Strategy API Routes
Provides endpoints for the integrated quantitative strategy engine
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, List, Any, Optional
import pandas as pd
import logging

from ..quant.comprehensive_strategy_engine import ComprehensiveStrategyEngine
from ..quant.master_signal_generator import MasterSignal, SignalAction, SignalStrength
from ..services.signal_storage_service import SignalStorageService

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize services
signal_storage = SignalStorageService()
strategy_engine = ComprehensiveStrategyEngine(signal_storage)

@router.post("/comprehensive/execute")
async def execute_comprehensive_strategy(
    market_data: Dict[str, Any],
    account_balance: float = 1000000
):
    """Execute the comprehensive quantitative strategy pipeline"""
    try:
        # Convert market data to DataFrames
        processed_data = {}
        for key, data in market_data.items():
            if isinstance(data, list) and data:
                processed_data[key] = pd.DataFrame(data)
            elif isinstance(data, dict):
                processed_data[key] = pd.DataFrame([data])
        
        # Execute strategy
        result = await strategy_engine.execute_comprehensive_strategy(
            processed_data, account_balance
        )
        
        return {
            "status": "success",
            "data": result,
            "message": f"Generated {len(result.get('signals', []))} signals across {len(result.get('combined_signals', {}))} symbols"
        }
        
    except Exception as e:
        logger.error(f"Error executing comprehensive strategy: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/comprehensive/signals")
async def get_comprehensive_signals(
    limit: int = 100,
    strategy: Optional[str] = None,
    symbol: Optional[str] = None
):
    """Get recent comprehensive strategy signals"""
    try:
        # Get signals from storage
        strategy_signals = signal_storage.get_strategy_signals(
            strategy_name=strategy,
            symbol=symbol,
            limit=limit
        )
        
        return {
            "status": "success",
            "data": strategy_signals,
            "total": len(strategy_signals)
        }
        
    except Exception as e:
        logger.error(f"Error getting comprehensive signals: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/comprehensive/performance")
async def get_strategy_performance():
    """Get performance metrics for all strategies"""
    try:
        performance = strategy_engine.get_strategy_performance()
        
        return {
            "status": "success",
            "data": performance
        }
        
    except Exception as e:
        logger.error(f"Error getting strategy performance: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/comprehensive/weights")
async def update_strategy_weights(weights: Dict[str, float]):
    """Update strategy weights based on performance"""
    try:
        # Validate weights
        if not all(0 <= w <= 1 for w in weights.values()):
            raise HTTPException(status_code=400, detail="Weights must be between 0 and 1")
        
        if abs(sum(weights.values()) - 1.0) > 0.01:
            raise HTTPException(status_code=400, detail="Weights must sum to approximately 1.0")
        
        strategy_engine.update_strategy_weights(weights)
        
        return {
            "status": "success",
            "message": "Strategy weights updated successfully",
            "new_weights": strategy_engine.strategy_weights
        }
        
    except Exception as e:
        logger.error(f"Error updating strategy weights: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/comprehensive/kelly/add-trade")
async def add_trade_result(trade_return: float):
    """Add a completed trade result to Kelly Criterion history"""
    try:
        strategy_engine.kelly_sizer.add_trade_result(trade_return)
        
        analysis = strategy_engine.kelly_sizer.analyze_trade_history(
            strategy_engine.kelly_sizer.trade_history
        )
        
        return {
            "status": "success",
            "message": "Trade result added successfully",
            "kelly_analysis": analysis
        }
        
    except Exception as e:
        logger.error(f"Error adding trade result: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/comprehensive/kelly/analysis")
async def get_kelly_analysis():
    """Get current Kelly Criterion analysis"""
    try:
        analysis = strategy_engine.kelly_sizer.analyze_trade_history(
            strategy_engine.kelly_sizer.trade_history
        )
        
        return {
            "status": "success",
            "data": analysis
        }
        
    except Exception as e:
        logger.error(f"Error getting Kelly analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/comprehensive/pairs/analyze")
async def analyze_pairs_trading(price_data: Dict[str, List[Dict[str, Any]]]):
    """Analyze pairs trading opportunities"""
    try:
        # Convert to DataFrame
        price_df = pd.DataFrame()
        for symbol, data in price_data.items():
            symbol_df = pd.DataFrame(data)
            if 'close' in symbol_df.columns:
                price_df[symbol] = symbol_df['close']
        
        if price_df.empty:
            raise HTTPException(status_code=400, detail="No valid price data provided")
        
        # Find cointegrated pairs
        pairs = strategy_engine.pairs_trading.find_cointegrated_pairs(price_df)
        
        # Generate signals
        signals = strategy_engine.pairs_trading.generate_signals(price_df)
        
        return {
            "status": "success",
            "data": {
                "cointegrated_pairs": pairs,
                "signals": signals,
                "num_pairs": len(pairs),
                "num_signals": len(signals)
            }
        }
        
    except Exception as e:
        logger.error(f"Error analyzing pairs trading: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/comprehensive/status")
async def get_system_status():
    """Get comprehensive system status and health"""
    try:
        # Get signal counts
        strategy_signals = signal_storage.get_strategy_signals(limit=1000)
        
        strategy_counts = {}
        for signal in strategy_signals:
            strategy_name = signal.get('strategy_name', 'unknown')
            strategy_counts[strategy_name] = strategy_counts.get(strategy_name, 0) + 1
        
        # Get Kelly stats
        kelly_stats = strategy_engine.kelly_sizer.analyze_trade_history(
            strategy_engine.kelly_sizer.trade_history
        )
        
        return {
            "status": "success",
            "data": {
                "system_health": "operational",
                "active_strategies": len(strategy_engine.strategy_weights),
                "strategy_weights": strategy_engine.strategy_weights,
                "signal_counts": strategy_counts,
                "kelly_stats": kelly_stats,
                "total_signals": len(strategy_signals)
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting system status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
