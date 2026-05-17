"""
Historical Data API Routes
Provides cached historical data endpoints for the trading platform
"""

from fastapi import APIRouter, HTTPException, Query
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
import logging

from backend.services.historical_data_service import get_historical_service
from backend.services.smart_data_service import get_smart_data_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v3/historical", tags=["Historical Data"])

@router.get("/candles/{instrument_token}")
async def get_historical_candles(
    instrument_token: int,
    interval: str = Query(default="day", description="Interval: minute, 5minute, 15minute, hour, day"),
    from_date: Optional[str] = Query(default=None, description="From date (YYYY-MM-DD)"),
    to_date: Optional[str] = Query(default=None, description="To date (YYYY-MM-DD)"),
    use_cache: bool = Query(default=True, description="Use cached data"),
    force_refresh: bool = Query(default=False, description="Force API refresh")
):
    """
    Get historical candle data with intelligent caching
    
    This endpoint provides OHLCV data optimized for:
    - Chart rendering
    - Technical analysis
    - Backtesting
    - Quantitative research
    """
    try:
        # Parse dates
        if from_date:
            from_dt = datetime.fromisoformat(from_date)
        else:
            from_dt = datetime.now() - timedelta(days=365)
            
        if to_date:
            to_dt = datetime.fromisoformat(to_date)
        else:
            to_dt = datetime.now()
        
        # Get historical service
        historical_service = get_historical_service()
        
        # Fetch data
        data = await historical_service.get_historical_data(
            instrument_token=instrument_token,
            interval=interval,
            from_date=from_dt,
            to_date=to_dt,
            use_cache=use_cache,
            force_refresh=force_refresh
        )
        
        return {
            "status": "success",
            "data": {
                "instrument_token": instrument_token,
                "interval": interval,
                "from_date": from_dt.isoformat(),
                "to_date": to_dt.isoformat(),
                "candles": data,
                "total_records": len(data),
                "data_source": "cache" if use_cache and not force_refresh else "api"
            }
        }
        
    except Exception as e:
        logger.error(f"Error fetching historical candles: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/ohlcv/{instrument_token}")
async def get_ohlcv_data(
    instrument_token: int,
    days: int = Query(default=30, description="Number of days of data"),
    interval: str = Query(default="day", description="Data interval")
):
    """
    Get OHLCV data for the last N days
    Optimized for chart components and technical analysis
    """
    try:
        to_date = datetime.now()
        from_date = to_date - timedelta(days=days)
        
        historical_service = get_historical_service()
        
        data = await historical_service.get_historical_data(
            instrument_token=instrument_token,
            interval=interval,
            from_date=from_date,
            to_date=to_date
        )
        
        # Transform for chart components
        ohlcv_data = []
        for candle in data:
            ohlcv_data.append({
                "time": candle["timestamp"],
                "open": candle["open"],
                "high": candle["high"],
                "low": candle["low"],
                "close": candle["close"],
                "volume": candle["volume"]
            })
        
        return {
            "status": "success",
            "data": ohlcv_data,
            "metadata": {
                "instrument_token": instrument_token,
                "interval": interval,
                "days": days,
                "records": len(ohlcv_data)
            }
        }
        
    except Exception as e:
        logger.error(f"Error fetching OHLCV data: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/microstructure-data/{instrument_token}")
async def get_microstructure_historical_data(
    instrument_token: int,
    hours: int = Query(default=24, description="Hours of intraday data"),
    interval: str = Query(default="5minute", description="Intraday interval")
):
    """
    Get intraday data for microstructure analysis
    Returns high-frequency data for order flow and market structure analysis
    """
    try:
        to_date = datetime.now()
        from_date = to_date - timedelta(hours=hours)
        
        historical_service = get_historical_service()
        
        # Get high-frequency data
        data = await historical_service.get_historical_data(
            instrument_token=instrument_token,
            interval=interval,
            from_date=from_date,
            to_date=to_date
        )
        
        # Calculate additional microstructure metrics
        microstructure_data = []
        for i, candle in enumerate(data):
            # Calculate some basic microstructure indicators
            if i > 0:
                prev_candle = data[i-1]
                price_change = candle["close"] - prev_candle["close"]
                volume_ratio = candle["volume"] / max(prev_candle["volume"], 1)
                
                # Simple VWAP calculation
                typical_price = (candle["high"] + candle["low"] + candle["close"]) / 3
                
                microstructure_data.append({
                    "timestamp": candle["timestamp"],
                    "price": candle["close"],
                    "volume": candle["volume"],
                    "vwap": typical_price,
                    "price_change": price_change,
                    "volume_ratio": volume_ratio,
                    "high": candle["high"],
                    "low": candle["low"],
                    "spread": candle["high"] - candle["low"]
                })
        
        return {
            "status": "success",
            "data": microstructure_data,
            "metadata": {
                "instrument_token": instrument_token,
                "interval": interval,
                "hours": hours,
                "records": len(microstructure_data)
            }
        }
        
    except Exception as e:
        logger.error(f"Error fetching microstructure data: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/cache/stats")
async def get_cache_statistics():
    """Get cache statistics and health info"""
    try:
        historical_service = get_historical_service()
        stats = await historical_service.get_cache_stats()
        
        return {
            "status": "success",
            "data": stats
        }
        
    except Exception as e:
        logger.error(f"Error getting cache stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/cache/clear")
async def clear_cache(
    instrument_token: Optional[int] = None,
    interval: Optional[str] = None
):
    """Clear cache (optionally for specific instrument/interval)"""
    try:
        historical_service = get_historical_service()
        await historical_service.clear_cache(instrument_token, interval)
        
        return {
            "status": "success",
            "message": "Cache cleared successfully"
        }
        
    except Exception as e:
        logger.error(f"Error clearing cache: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/preload")
async def preload_data(
    instrument_tokens: List[int],
    intervals: List[str] = ["day", "hour", "5minute"],
    days: int = Query(default=365, description="Days of data to preload")
):
    """
    Preload historical data for multiple instruments
    Useful for warming up the cache
    """
    try:
        historical_service = get_historical_service()
        
        to_date = datetime.now()
        from_date = to_date - timedelta(days=days)
        
        results = []
        
        for instrument_token in instrument_tokens:
            for interval in intervals:
                try:
                    data = await historical_service.get_historical_data(
                        instrument_token=instrument_token,
                        interval=interval,
                        from_date=from_date,
                        to_date=to_date,
                        force_refresh=True  # Force fresh data
                    )
                    
                    results.append({
                        "instrument_token": instrument_token,
                        "interval": interval,
                        "records": len(data),
                        "status": "success"
                    })
                    
                except Exception as e:
                    results.append({
                        "instrument_token": instrument_token,
                        "interval": interval,
                        "status": "error",
                        "error": str(e)
                    })
        
        return {
            "status": "success",
            "data": results,
            "summary": {
                "total_requests": len(results),
                "successful": len([r for r in results if r["status"] == "success"]),
                "failed": len([r for r in results if r["status"] == "error"])
            }
        }
        
    except Exception as e:
        logger.error(f"Error preloading data: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# Smart Data Endpoints (with Intelligent Fallback)
# ============================================================================

@router.get("/smart/ohlcv/{instrument_token}")
async def get_smart_ohlcv_data(
    instrument_token: int,
    symbol: str = Query(description="Instrument symbol (e.g., NIFTY, BANKNIFTY)"),
    days: int = Query(default=30, description="Number of days of data"),
    interval: str = Query(default="day", description="Data interval"),
    force_live: bool = Query(default=False, description="Force live API even after hours")
):
    """
    Smart OHLCV data with intelligent fallback
    - Live API during market hours
    - Historical cache after hours
    - Generated realistic data for development
    """
    try:
        smart_service = get_smart_data_service()
        
        # Calculate date range
        to_date = datetime.now()
        from_date = to_date - timedelta(days=days)
        
        # Get smart data with fallback
        data, quality = await smart_service.get_smart_historical_data(
            instrument_token=instrument_token,
            symbol=symbol,
            interval=interval,
            days=days,
            force_live=force_live
        )
        
        # Transform for frontend compatibility
        ohlcv_data = []
        for candle in data:
            ohlcv_data.append({
                "time": candle["timestamp"],
                "open": candle["open"],
                "high": candle["high"],
                "low": candle["low"],
                "close": candle["close"],
                "volume": candle["volume"]
            })
        
        return {
            "status": "success",
            "data": ohlcv_data,
            "metadata": {
                "instrument_token": instrument_token,
                "symbol": symbol,
                "interval": interval,
                "days": days,
                "records": len(ohlcv_data),
                "data_source": quality.source.value,
                "quality_score": quality.accuracy,
                "freshness": quality.freshness,
                "last_updated": quality.timestamp.isoformat()
            }
        }
        
    except Exception as e:
        logger.error(f"Error fetching smart OHLCV data: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/smart/chart-data/{instrument_token}")
async def get_smart_chart_data(
    instrument_token: int,
    symbol: str = Query(description="Instrument symbol"),
    timeframe: str = Query(default="1D", description="Chart timeframe (1m, 5m, 15m, 1H, 1D)"),
    periods: int = Query(default=100, description="Number of periods to fetch")
):
    """
    Smart chart data optimized for TradingView-style charts
    Automatically selects best data source based on market hours
    """
    try:
        smart_service = get_smart_data_service()
        
        # Convert timeframe to interval
        timeframe_map = {
            "1m": "minute",
            "5m": "5minute", 
            "15m": "15minute",
            "1H": "hour",
            "1D": "day"
        }
        interval = timeframe_map.get(timeframe, "day")
        
        # Calculate date range based on timeframe and periods
        if interval == "minute":
            days = max(1, periods // (6 * 60))  # 6 hours * 60 minutes
        elif interval == "5minute":
            days = max(1, periods // (6 * 12))  # 6 hours * 12 (5-min periods)
        elif interval == "15minute":
            days = max(1, periods // (6 * 4))   # 6 hours * 4 (15-min periods)
        elif interval == "hour":
            days = max(1, periods // 6)         # 6 hours per day
        else:  # daily
            days = periods
            
        to_date = datetime.now()
        from_date = to_date - timedelta(days=days)
        
        # Get smart data
        data, quality = await smart_service.get_smart_historical_data(
            instrument_token=instrument_token,
            symbol=symbol,
            interval=interval,
            days=days
        )
        
        # Format for chart libraries
        chart_data = {
            "candles": data[-periods:],  # Limit to requested periods
            "symbol": symbol,
            "timeframe": timeframe,
            "data_source": quality.source.value,
            "quality_score": quality.accuracy,
            "last_updated": quality.timestamp.isoformat()
        }
        
        return {
            "status": "success",
            "data": chart_data
        }
        
    except Exception as e:
        logger.error(f"Error fetching smart chart data: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/smart/realtime-fallback/{instrument_token}")
async def get_realtime_with_fallback(
    instrument_token: int,
    symbol: str = Query(description="Instrument symbol")
):
    """
    Get real-time data with intelligent fallback
    - Live API during market hours
    - Last cached price after hours
    - Simulated movement for development
    """
    try:
        smart_service = get_smart_data_service()
        
        # Check market session
        session = smart_service.get_current_market_session()
        
        if session.value == "live":
            # Try to get live data
            try:
                # Get latest 1-minute data (last 10 minutes worth)
                data, quality = await smart_service.get_smart_historical_data(
                    instrument_token=instrument_token,
                    symbol=symbol,
                    interval="minute",
                    days=1,  # Get today's data
                    force_live=True
                )
                
                if data:
                    latest = data[-1]
                    return {
                        "status": "success",
                        "data": {
                            "price": latest["close"],
                            "change": latest["close"] - latest["open"],
                            "change_percent": ((latest["close"] - latest["open"]) / latest["open"]) * 100,
                            "volume": latest["volume"],
                            "timestamp": latest["timestamp"],
                            "source": "live_api",
                            "session": session.value
                        }
                    }
            except:
                pass
        
        # Fallback to cached data
        data, quality = await smart_service.get_smart_historical_data(
            instrument_token=instrument_token,
            symbol=symbol,
            interval="day",
            days=2  # Get last 2 days
        )
        
        if data:
            latest = data[-1]
            # Add slight random movement for after-hours simulation
            import random
            simulated_change = random.uniform(-0.5, 0.5)  # ±0.5% movement
            current_price = latest["close"] * (1 + simulated_change/100)
            
            return {
                "status": "success",
                "data": {
                    "price": round(current_price, 2),
                    "change": round(current_price - latest["close"], 2),
                    "change_percent": round(simulated_change, 2),
                    "volume": latest["volume"],
                    "timestamp": datetime.now().isoformat(),
                    "source": "cached_with_simulation",
                    "session": session.value
                }
            }
        
        raise HTTPException(status_code=404, detail="No data available")
        
    except Exception as e:
        logger.error(f"Error fetching realtime data with fallback: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/smart/quality-report")
async def get_data_quality_report():
    """Get comprehensive data quality report"""
    try:
        smart_service = get_smart_data_service()
        report = await smart_service.get_data_quality_report()
        
        return {
            "status": "success",
            "data": report
        }
        
    except Exception as e:
        logger.error(f"Error getting data quality report: {e}")
        raise HTTPException(status_code=500, detail=str(e))
