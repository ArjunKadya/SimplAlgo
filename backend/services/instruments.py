"""
Instruments Master Service for SimplAlgo Platform
Provides comprehensive instruments data from Zerodha Kite Connect
"""

import csv
import gzip
import io
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any
from kiteconnect import KiteConnect
import requests

logger = logging.getLogger(__name__)

class InstrumentsService:
    """Service for managing instruments master data"""
    
    def __init__(self, kite_client: KiteConnect):
        self.kite = kite_client
        self.instruments_cache: Dict[str, Any] = {}
        self.last_updated: Optional[datetime] = None
        
        # Exchange mappings
        self.exchanges = {
            "NSE": "NSE",
            "BSE": "BSE",
            "NFO": "NFO",  # NSE F&O
            "CDS": "CDS",  # Currency derivatives
            "BCD": "BCD",  # BSE Currency derivatives
            "MCX": "MCX"   # Multi Commodity Exchange
        }
        
        # Instrument types
        self.instrument_types = {
            "EQ": "Equity",
            "FUT": "Futures",
            "CE": "Call Option",
            "PE": "Put Option"
        }
    
    async def get_all_instruments(self, exchange: Optional[str] = None) -> Dict[str, Any]:
        """
        Get complete instruments list (CSV dump)
        
        Args:
            exchange: Optional exchange filter (NSE, BSE, NFO, etc.)
        """
        try:
            # Get instruments from Kite
            if exchange:
                instruments = self.kite.instruments(exchange)
            else:
                instruments = self.kite.instruments()
            
            # Convert to standardized format
            formatted_instruments = []
            for instrument in instruments:
                formatted_instrument = {
                    "instrument_token": instrument.get("instrument_token"),
                    "exchange_token": instrument.get("exchange_token"),
                    "tradingsymbol": instrument.get("tradingsymbol"),
                    "name": instrument.get("name", ""),
                    "last_price": instrument.get("last_price", 0),
                    "expiry": instrument.get("expiry", ""),
                    "strike": instrument.get("strike", 0),
                    "tick_size": instrument.get("tick_size", 0),
                    "lot_size": instrument.get("lot_size", 1),
                    "instrument_type": instrument.get("instrument_type"),
                    "segment": instrument.get("segment"),
                    "exchange": instrument.get("exchange")
                }
                formatted_instruments.append(formatted_instrument)
            
            # Update cache
            cache_key = exchange if exchange else "ALL"
            self.instruments_cache[cache_key] = formatted_instruments
            self.last_updated = datetime.now()
            
            return {
                "instruments": formatted_instruments,
                "total_count": len(formatted_instruments),
                "exchange": exchange,
                "last_updated": self.last_updated.isoformat(),
                "data_source": "zerodha_instruments",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error fetching instruments: {e}")
            raise
    
    async def search_instruments(
        self,
        query: str,
        exchange: Optional[str] = None,
        instrument_type: Optional[str] = None,
        limit: int = 50
    ) -> Dict[str, Any]:
        """
        Search instruments by symbol, name, or other criteria
        
        Args:
            query: Search query (symbol or name)
            exchange: Filter by exchange
            instrument_type: Filter by instrument type (EQ, FUT, CE, PE)
            limit: Maximum results to return
        """
        try:
            # Get instruments (use cache if available)
            cache_key = exchange if exchange else "ALL"
            
            if cache_key not in self.instruments_cache:
                await self.get_all_instruments(exchange)
            
            instruments = self.instruments_cache[cache_key]
            
            # Search and filter
            results = []
            query_lower = query.lower()
            
            for instrument in instruments:
                # Check if query matches symbol or name
                symbol_match = query_lower in instrument["tradingsymbol"].lower()
                name_match = query_lower in instrument.get("name", "").lower()
                
                if symbol_match or name_match:
                    # Apply instrument type filter
                    if instrument_type and instrument["instrument_type"] != instrument_type:
                        continue
                    
                    results.append(instrument)
                    
                    if len(results) >= limit:
                        break
            
            return {
                "instruments": results,
                "query": query,
                "filters": {
                    "exchange": exchange,
                    "instrument_type": instrument_type,
                    "limit": limit
                },
                "results_count": len(results),
                "data_source": "zerodha_instruments",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error searching instruments: {e}")
            raise
    
    async def get_nifty_stocks(self) -> Dict[str, Any]:
        """Get NIFTY 50 constituent stocks"""
        try:
            # Get NSE equity instruments
            if "NSE" not in self.instruments_cache:
                await self.get_all_instruments("NSE")
            
            instruments = self.instruments_cache["NSE"]
            
            # Filter for equity instruments only
            equity_stocks = [
                inst for inst in instruments 
                if inst["instrument_type"] == "EQ" and inst["segment"] == "NSE"
            ]
            
            # For demo, return first 50 equity stocks
            # In production, this would use actual NIFTY 50 constituents list
            nifty_stocks = equity_stocks[:50]
            
            return {
                "nifty_stocks": nifty_stocks,
                "count": len(nifty_stocks),
                "data_source": "zerodha_instruments",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error fetching NIFTY stocks: {e}")
            raise
    
    async def get_options_chain(
        self,
        underlying: str,
        expiry: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get options chain for an underlying
        
        Args:
            underlying: Underlying symbol (e.g., NIFTY, BANKNIFTY)
            expiry: Optional expiry date filter
        """
        try:
            # Get NFO instruments
            if "NFO" not in self.instruments_cache:
                await self.get_all_instruments("NFO")
            
            instruments = self.instruments_cache["NFO"]
            
            # Filter for options of the underlying
            options = []
            for instrument in instruments:
                if (underlying.upper() in instrument["tradingsymbol"].upper() and 
                    instrument["instrument_type"] in ["CE", "PE"]):
                    
                    # Apply expiry filter if provided
                    if expiry and instrument.get("expiry") != expiry:
                        continue
                    
                    options.append(instrument)
            
            # Group by strike and expiry
            options_chain = {}
            for option in options:
                strike = option["strike"]
                option_expiry = option.get("expiry", "")
                option_type = option["instrument_type"]
                
                key = f"{option_expiry}_{strike}"
                if key not in options_chain:
                    options_chain[key] = {
                        "strike": strike,
                        "expiry": option_expiry,
                        "CE": None,
                        "PE": None
                    }
                
                options_chain[key][option_type] = option
            
            # Convert to list and sort by strike
            chain_list = list(options_chain.values())
            chain_list.sort(key=lambda x: x["strike"])
            
            return {
                "underlying": underlying,
                "expiry_filter": expiry,
                "options_chain": chain_list,
                "total_strikes": len(chain_list),
                "data_source": "zerodha_instruments",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error fetching options chain: {e}")
            raise
    
    async def get_futures_contracts(self, underlying: str) -> Dict[str, Any]:
        """Get futures contracts for an underlying"""
        try:
            # Get NFO instruments
            if "NFO" not in self.instruments_cache:
                await self.get_all_instruments("NFO")
            
            instruments = self.instruments_cache["NFO"]
            
            # Filter for futures of the underlying
            futures = [
                inst for inst in instruments
                if (underlying.upper() in inst["tradingsymbol"].upper() and 
                    inst["instrument_type"] == "FUT")
            ]
            
            # Sort by expiry
            futures.sort(key=lambda x: x.get("expiry", ""))
            
            return {
                "underlying": underlying,
                "futures_contracts": futures,
                "count": len(futures),
                "data_source": "zerodha_instruments",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error fetching futures contracts: {e}")
            raise
    
    async def get_instrument_by_token(self, instrument_token: str) -> Dict[str, Any]:
        """Get instrument details by token"""
        try:
            # Search across all cached instruments
            for exchange, instruments in self.instruments_cache.items():
                for instrument in instruments:
                    if str(instrument["instrument_token"]) == str(instrument_token):
                        return {
                            "instrument": instrument,
                            "data_source": "zerodha_instruments",
                            "timestamp": datetime.now().isoformat()
                        }
            
            # If not found in cache, refresh and try again
            await self.get_all_instruments()
            
            for exchange, instruments in self.instruments_cache.items():
                for instrument in instruments:
                    if str(instrument["instrument_token"]) == str(instrument_token):
                        return {
                            "instrument": instrument,
                            "data_source": "zerodha_instruments",
                            "timestamp": datetime.now().isoformat()
                        }
            
            raise ValueError(f"Instrument with token {instrument_token} not found")
            
        except Exception as e:
            logger.error(f"Error fetching instrument by token: {e}")
            raise
    
    def get_cache_info(self) -> Dict[str, Any]:
        """Get information about the instruments cache"""
        return {
            "cached_exchanges": list(self.instruments_cache.keys()),
            "total_cached_instruments": sum(len(instruments) for instruments in self.instruments_cache.values()),
            "last_updated": self.last_updated.isoformat() if self.last_updated else None,
            "cache_age_minutes": (datetime.now() - self.last_updated).total_seconds() / 60 if self.last_updated else None
        }

# Global instance
_instruments_service: Optional[InstrumentsService] = None

def get_instruments_service(kite_client: Optional[KiteConnect] = None) -> Optional[InstrumentsService]:
    """Get or create instruments service instance"""
    global _instruments_service
    
    if kite_client and not _instruments_service:
        _instruments_service = InstrumentsService(kite_client)
    
    return _instruments_service
