"""
Signal Storage API Routes - RESTful endpoints for signal persistence
Provides CRUD operations for all signal types following FastAPI patterns
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Dict, List, Optional, Any
from datetime import datetime
import uuid
import logging

from backend.services.signal_storage_service import (
    signal_storage,
    OrderFlowSignal,
    MicrostructureSignal, 
    AISignal,
    StrategySignal,
    SignalAnalytics
)

# Setup logging
logger = logging.getLogger(__name__)

# Create router
signals_router = APIRouter(prefix="/api/v3/signals", tags=["Signal Storage"])

# Pydantic models for request/response
from pydantic import BaseModel
from typing import Optional as OptionalType

class OrderFlowSignalRequest(BaseModel):
    instrument_token: int
    symbol: str
    signal_type: str  # BUY, SELL, NEUTRAL
    pattern: str
    description: str
    strength: str  # WEAK, MODERATE, STRONG
    price: float
    confidence: int
    target_price: OptionalType[float] = None
    stop_loss: OptionalType[float] = None
    volume: OptionalType[int] = None
    context: OptionalType[str] = None
    expires_at: OptionalType[str] = None  # ISO format

class MicrostructureSignalRequest(BaseModel):
    instrument_token: int
    symbol: str
    liquidity_pressure: float
    vwap_momentum: float
    trade_imbalance: float
    obi_weighted: float
    signal_strength: float
    bias: str  # bullish, bearish, neutral
    confidence: float
    interpretation: str
    alerts: List[str] = []

class AISignalRequest(BaseModel):
    symbol: str
    strategy: str
    action: str  # BUY, SELL, HOLD
    confidence: float
    entry_price: float
    target_price: float
    stop_loss: float
    risk_reward_ratio: float
    probability_score: float
    signal_strength: str  # WEAK, MODERATE, STRONG, VERY_STRONG
    timeframe: str
    ai_reasoning: str
    technical_indicators: Dict[str, Any]
    market_context: Dict[str, Any]
    expires_at: OptionalType[str] = None  # ISO format

class StrategySignalRequest(BaseModel):
    strategy_name: str
    symbol: str
    signal_type: str
    confidence: float
    price: float
    metadata: Dict[str, Any]
    is_actionable: bool

class SignalAnalyticsRequest(BaseModel):
    signal_id: str
    strategy: str
    symbol: str
    entry_price: float
    exit_price: OptionalType[float] = None
    pnl: OptionalType[float] = None
    accuracy: OptionalType[float] = None
    duration_minutes: OptionalType[int] = None
    status: str = "ACTIVE"

# Order Flow Signal Endpoints
@signals_router.post("/order-flow")
async def store_order_flow_signal(signal_data: OrderFlowSignalRequest) -> Dict[str, Any]:
    """Store a new order flow signal"""
    try:
        signal_id = f"of_{uuid.uuid4().hex[:8]}_{int(datetime.now().timestamp())}"
        
        # Convert to internal model
        signal = OrderFlowSignal(
            id=signal_id,
            instrument_token=signal_data.instrument_token,
            symbol=signal_data.symbol,
            signal_type=signal_data.signal_type,
            pattern=signal_data.pattern,
            description=signal_data.description,
            strength=signal_data.strength,
            price=signal_data.price,
            confidence=signal_data.confidence,
            target_price=signal_data.target_price,
            stop_loss=signal_data.stop_loss,
            volume=signal_data.volume,
            context=signal_data.context,
            timestamp=datetime.now(),
            expires_at=datetime.fromisoformat(signal_data.expires_at) if signal_data.expires_at else None
        )
        
        success = signal_storage.store_order_flow_signal(signal)
        
        if success:
            return {
                "status": "success",
                "signal_id": signal_id,
                "message": "Order flow signal stored successfully"
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to store signal")
            
    except Exception as e:
        logger.error(f"Error storing order flow signal: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@signals_router.get("/order-flow")
async def get_order_flow_signals(
    symbol: Optional[str] = Query(None),
    instrument_token: Optional[int] = Query(None),
    limit: int = Query(100)
) -> Dict[str, Any]:
    """Get order flow signals with optional filtering"""
    try:
        signals = signal_storage.get_order_flow_signals(
            symbol=symbol,
            instrument_token=instrument_token, 
            limit=limit
        )
        
        return {
            "status": "success",
            "count": len(signals),
            "signals": signals
        }
        
    except Exception as e:
        logger.error(f"Error getting order flow signals: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Microstructure Signal Endpoints
@signals_router.post("/microstructure")
async def store_microstructure_signal(signal_data: MicrostructureSignalRequest) -> Dict[str, Any]:
    """Store a new microstructure signal"""
    try:
        signal_id = f"ms_{uuid.uuid4().hex[:8]}_{int(datetime.now().timestamp())}"
        
        signal = MicrostructureSignal(
            id=signal_id,
            instrument_token=signal_data.instrument_token,
            symbol=signal_data.symbol,
            liquidity_pressure=signal_data.liquidity_pressure,
            vwap_momentum=signal_data.vwap_momentum,
            trade_imbalance=signal_data.trade_imbalance,
            obi_weighted=signal_data.obi_weighted,
            signal_strength=signal_data.signal_strength,
            bias=signal_data.bias,
            confidence=signal_data.confidence,
            interpretation=signal_data.interpretation,
            alerts=signal_data.alerts,
            timestamp=datetime.now()
        )
        
        success = signal_storage.store_microstructure_signal(signal)
        
        if success:
            return {
                "status": "success",
                "signal_id": signal_id,
                "message": "Microstructure signal stored successfully"
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to store signal")
            
    except Exception as e:
        logger.error(f"Error storing microstructure signal: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@signals_router.get("/microstructure")
async def get_microstructure_signals(
    symbol: Optional[str] = Query(None),
    instrument_token: Optional[int] = Query(None),
    limit: int = Query(100)
) -> Dict[str, Any]:
    """Get microstructure signals with optional filtering"""
    try:
        signals = signal_storage.get_microstructure_signals(
            symbol=symbol,
            instrument_token=instrument_token,
            limit=limit
        )
        
        return {
            "status": "success", 
            "count": len(signals),
            "signals": signals
        }
        
    except Exception as e:
        logger.error(f"Error getting microstructure signals: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# AI Signal Endpoints
@signals_router.post("/ai")
async def store_ai_signal(signal_data: AISignalRequest) -> Dict[str, Any]:
    """Store a new AI/ML signal"""
    try:
        signal_id = f"ai_{uuid.uuid4().hex[:8]}_{int(datetime.now().timestamp())}"
        
        signal = AISignal(
            id=signal_id,
            symbol=signal_data.symbol,
            strategy=signal_data.strategy,
            action=signal_data.action,
            confidence=signal_data.confidence,
            entry_price=signal_data.entry_price,
            target_price=signal_data.target_price,
            stop_loss=signal_data.stop_loss,
            risk_reward_ratio=signal_data.risk_reward_ratio,
            probability_score=signal_data.probability_score,
            signal_strength=signal_data.signal_strength,
            timeframe=signal_data.timeframe,
            ai_reasoning=signal_data.ai_reasoning,
            technical_indicators=signal_data.technical_indicators,
            market_context=signal_data.market_context,
            timestamp=datetime.now(),
            expires_at=datetime.fromisoformat(signal_data.expires_at) if signal_data.expires_at else None
        )
        
        success = signal_storage.store_ai_signal(signal)
        
        if success:
            return {
                "status": "success",
                "signal_id": signal_id,
                "message": "AI signal stored successfully"
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to store signal")
            
    except Exception as e:
        logger.error(f"Error storing AI signal: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@signals_router.get("/ai")
async def get_ai_signals(
    symbol: Optional[str] = Query(None),
    strategy: Optional[str] = Query(None),
    limit: int = Query(100)
) -> Dict[str, Any]:
    """Get AI signals with optional filtering"""
    try:
        signals = signal_storage.get_ai_signals(
            symbol=symbol,
            strategy=strategy,
            limit=limit
        )
        
        return {
            "status": "success",
            "count": len(signals),
            "signals": signals
        }
        
    except Exception as e:
        logger.error(f"Error getting AI signals: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Strategy Signal Endpoints
@signals_router.post("/strategy")
async def store_strategy_signal(signal_data: StrategySignalRequest) -> Dict[str, Any]:
    """Store a new strategy signal"""
    try:
        signal_id = f"st_{uuid.uuid4().hex[:8]}_{int(datetime.now().timestamp())}"
        
        signal = StrategySignal(
            id=signal_id,
            strategy_name=signal_data.strategy_name,
            symbol=signal_data.symbol,
            signal_type=signal_data.signal_type,
            confidence=signal_data.confidence,
            price=signal_data.price,
            metadata=signal_data.metadata,
            is_actionable=signal_data.is_actionable,
            timestamp=datetime.now()
        )
        
        success = signal_storage.store_strategy_signal(signal)
        
        if success:
            return {
                "status": "success",
                "signal_id": signal_id,
                "message": "Strategy signal stored successfully"
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to store signal")
            
    except Exception as e:
        logger.error(f"Error storing strategy signal: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@signals_router.get("/strategy")
async def get_strategy_signals(
    strategy_name: Optional[str] = Query(None),
    symbol: Optional[str] = Query(None),
    limit: int = Query(100)
) -> Dict[str, Any]:
    """Get strategy signals with optional filtering"""
    try:
        signals = signal_storage.get_strategy_signals(
            strategy_name=strategy_name,
            symbol=symbol,
            limit=limit
        )
        
        return {
            "status": "success",
            "count": len(signals),
            "signals": signals
        }
        
    except Exception as e:
        logger.error(f"Error getting strategy signals: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Analytics Endpoints
@signals_router.post("/analytics")
async def store_signal_analytics(analytics_data: SignalAnalyticsRequest) -> Dict[str, Any]:
    """Store signal performance analytics"""
    try:
        analytics_id = f"an_{uuid.uuid4().hex[:8]}_{int(datetime.now().timestamp())}"
        
        analytics = SignalAnalytics(
            id=analytics_id,
            signal_id=analytics_data.signal_id,
            strategy=analytics_data.strategy,
            symbol=analytics_data.symbol,
            entry_price=analytics_data.entry_price,
            exit_price=analytics_data.exit_price,
            pnl=analytics_data.pnl,
            accuracy=analytics_data.accuracy,
            duration_minutes=analytics_data.duration_minutes,
            status=analytics_data.status,
            created_at=datetime.now(),
            closed_at=datetime.now() if analytics_data.status == "CLOSED" else None
        )
        
        success = signal_storage.store_signal_analytics(analytics)
        
        if success:
            return {
                "status": "success",
                "analytics_id": analytics_id,
                "message": "Signal analytics stored successfully"
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to store analytics")
            
    except Exception as e:
        logger.error(f"Error storing signal analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@signals_router.get("/analytics")
async def get_signal_analytics(
    strategy: Optional[str] = Query(None),
    symbol: Optional[str] = Query(None),
    limit: int = Query(100)
) -> Dict[str, Any]:
    """Get signal analytics with optional filtering"""
    try:
        analytics = signal_storage.get_signal_analytics(
            strategy=strategy,
            symbol=symbol,
            limit=limit
        )
        
        return {
            "status": "success",
            "count": len(analytics),
            "analytics": analytics
        }
        
    except Exception as e:
        logger.error(f"Error getting signal analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Utility Endpoints
@signals_router.delete("/cleanup")
async def cleanup_expired_signals() -> Dict[str, Any]:
    """Clean up expired signals"""
    try:
        cleaned_count = signal_storage.cleanup_expired_signals()
        
        return {
            "status": "success",
            "cleaned_signals": cleaned_count,
            "message": f"Cleaned {cleaned_count} expired signals"
        }
        
    except Exception as e:
        logger.error(f"Error cleaning expired signals: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@signals_router.get("/summary")
async def get_signals_summary() -> Dict[str, Any]:
    """Get summary statistics of all signals"""
    try:
        summary = signal_storage.get_signal_summary()
        
        return {
            "status": "success",
            "summary": summary
        }
        
    except Exception as e:
        logger.error(f"Error getting signals summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Backward compatibility endpoints
@signals_router.get("/active")
async def get_active_signals(limit: int = Query(50)) -> Dict[str, Any]:
    """Get recent active signals from all types - backward compatibility"""
    try:
        # Get recent signals from all types
        ai_signals = signal_storage.get_ai_signals(limit=limit//4)
        strategy_signals = signal_storage.get_strategy_signals(limit=limit//4)
        orderflow_signals = signal_storage.get_order_flow_signals(limit=limit//4)
        microstructure_signals = signal_storage.get_microstructure_signals(limit=limit//4)
        
        # Combine and format for compatibility
        active_signals = []
        
        # Convert AI signals
        for signal in ai_signals[:10]:
            active_signals.append({
                "id": signal["id"],
                "symbol": signal["symbol"],
                "strategy": signal["strategy"],
                "action": signal["action"],
                "confidence": signal["confidence"],
                "entry_price": signal["entry_price"],
                "target_price": signal["target_price"],
                "stop_loss": signal["stop_loss"],
                "signal_strength": signal["signal_strength"],
                "generated_at": signal["timestamp"],
                "type": "AI"
            })
        
        # Convert Order Flow signals
        for signal in orderflow_signals[:10]:
            active_signals.append({
                "id": signal["id"],
                "symbol": signal["symbol"],
                "strategy": "OrderFlow",
                "action": signal["signal_type"],
                "confidence": signal["confidence"] / 100.0,  # Convert percentage
                "entry_price": signal["price"],
                "target_price": signal["target_price"],
                "stop_loss": signal["stop_loss"],
                "signal_strength": signal["strength"],
                "generated_at": signal["timestamp"],
                "type": "OrderFlow"
            })
        
        return active_signals
        
    except Exception as e:
        logger.error(f"Error getting active signals: {e}")
        raise HTTPException(status_code=500, detail=str(e))
