"""
Historical Data Service for SimplAlgo Platform
Provides comprehensive historical market data from Zerodha Kite Connect
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union
from kiteconnect import KiteConnect

logger = logging.getLogger(__name__)

class HistoricalDataService:
    """Service for fetching historical market data from Zerodha Kite"""
    
    def __init__(self, kite_client: KiteConnect):
        self.kite = kite_client
        
        # Available intervals
        self.intervals = [
            "minute", "day", "3minute", "5minute", "10minute", 
            "15minute", "30minute", "60minute"
        ]
    
    async def get_historical_data(
        self,
        instrument_token: str,
        interval: str,
        from_date: Union[str, datetime],
        to_date: Union[str, datetime],
        continuous: bool = False,
        oi: bool = True
    ) -> Dict[str, Any]:
        """
        Get historical candle data for an instrument
        
        Args:
            instrument_token: Instrument token from instruments list
            interval: Candle interval (minute, day, 3minute, etc.)
            from_date: Start date (YYYY-MM-DD HH:MM:SS or datetime)
            to_date: End date (YYYY-MM-DD HH:MM:SS or datetime)
            continuous: For futures - get continuous data across expiries
            oi: Include Open Interest data for F&O instruments
        """
        try:
            if interval not in self.intervals:
                raise ValueError(f"Invalid interval. Must be one of: {self.intervals}")
            
            # Convert datetime to string if needed
            if isinstance(from_date, datetime):
                from_date = from_date.strftime("%Y-%m-%d %H:%M:%S")
            if isinstance(to_date, datetime):
                to_date = to_date.strftime("%Y-%m-%d %H:%M:%S")
            
            # Fetch historical data
            historical_data = self.kite.historical_data(
                instrument_token=instrument_token,
                from_date=from_date,
                to_date=to_date,
                interval=interval,
                continuous=continuous,
                oi=oi
            )
            
            # Format the response
            formatted_candles = []
            for candle in historical_data:
                formatted_candle = {
                    "timestamp": candle["date"].isoformat() if hasattr(candle["date"], 'isoformat') else str(candle["date"]),
                    "open": candle["open"],
                    "high": candle["high"],
                    "low": candle["low"],
                    "close": candle["close"],
                    "volume": candle["volume"]
                }
                
                # Add OI data if available
                if len(candle) > 6 and oi:
                    formatted_candle["oi"] = candle[6] if len(candle) > 6 else 0
                
                formatted_candles.append(formatted_candle)
            
            return {
                "instrument_token": instrument_token,
                "interval": interval,
                "continuous": continuous,
                "oi_enabled": oi,
                "from_date": from_date,
                "to_date": to_date,
                "candles": formatted_candles,
                "data_source": "zerodha_historical",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error fetching historical data: {e}")
            raise
    
    async def get_instrument_history_for_strategy(
        self,
        symbol: str,
        days: int = 30,
        interval: str = "15minute"
    ) -> Dict[str, Any]:
        """
        Get historical data optimized for strategy backtesting
        
        Args:
            symbol: Trading symbol (e.g., "NSE:NIFTY 50")
            days: Number of days of history
            interval: Data interval
        """
        try:
            # Calculate date range
            to_date = datetime.now()
            from_date = to_date - timedelta(days=days)
            
            # Get instrument token from symbol
            # This would require a symbol-to-token mapping
            # For now, we'll use a placeholder
            instrument_token = await self._get_instrument_token(symbol)
            
            return await self.get_historical_data(
                instrument_token=instrument_token,
                interval=interval,
                from_date=from_date,
                to_date=to_date,
                continuous=True,
                oi=True
            )
            
        except Exception as e:
            logger.error(f"Error fetching strategy historical data: {e}")
            raise
    
    async def get_multiple_instruments_history(
        self,
        instruments: List[Dict[str, str]],
        interval: str = "day",
        days: int = 30
    ) -> Dict[str, Any]:
        """
        Get historical data for multiple instruments
        
        Args:
            instruments: List of instruments with token and symbol
            interval: Data interval
            days: Number of days
        """
        try:
            to_date = datetime.now()
            from_date = to_date - timedelta(days=days)
            
            results = {}
            
            for instrument in instruments:
                token = instrument.get("token")
                symbol = instrument.get("symbol")
                
                if token and symbol:
                    try:
                        data = await self.get_historical_data(
                            instrument_token=token,
                            interval=interval,
                            from_date=from_date,
                            to_date=to_date
                        )
                        results[symbol] = data
                    except Exception as e:
                        logger.warning(f"Failed to fetch data for {symbol}: {e}")
                        results[symbol] = {"error": str(e)}
            
            return {
                "instruments": results,
                "interval": interval,
                "days": days,
                "data_source": "zerodha_historical",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error fetching multiple instruments history: {e}")
            raise
    
    async def _get_instrument_token(self, symbol: str) -> str:
        """
        Get instrument token from symbol
        This would typically use the instruments list API
        """
        # Placeholder implementation
        # In real implementation, this would query the instruments master
        symbol_to_token = {
            "NSE:NIFTY 50": "256265",
            "NSE:NIFTY BANK": "260105",
            "NSE:INFY": "408065"
        }
        
        return symbol_to_token.get(symbol, "256265")  # Default to NIFTY

# Global instance
_historical_service: Optional[HistoricalDataService] = None

def get_historical_service(kite_client: Optional[KiteConnect] = None) -> Optional[HistoricalDataService]:
    """Get or create historical data service instance"""
    global _historical_service
    
    if kite_client and not _historical_service:
        _historical_service = HistoricalDataService(kite_client)
    
    return _historical_service
