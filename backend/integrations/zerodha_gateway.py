"""
Zerodha Kite API Integration for NIFTY/BANKNIFTY Index F&O Trading

This module provides specific implementation for index futures and options
trading through Zerodha's Kite API with focus on NIFTY and BANKNIFTY.
"""

import logging
from typing import Dict, List, Optional, Tuple
import datetime
from kiteconnect import KiteConnect
import pandas as pd

from ..config.index_specs import NIFTY_SPECS, BANKNIFTY_SPECS, STRIKE_INTERVALS
from ..core.platform import IndexContract, IndexType, InstrumentType, MarketData


class ZerodhaIndexGateway:
    """Gateway for NIFTY/BANKNIFTY trading through Zerodha Kite API"""
    
    def __init__(self, api_key: str, access_token: str):
        self.kite = KiteConnect(api_key=api_key)
        self.kite.set_access_token(access_token)
        
        self.logger = logging.getLogger(__name__)
        
        # Cache for instrument tokens and contract details
        self.instrument_cache: Dict[str, Dict] = {}
        self.index_instruments: Dict[IndexType, List[Dict]] = {
            IndexType.NIFTY: [],
            IndexType.BANKNIFTY: []
        }
        
        # Initialize instrument data
        self._load_index_instruments()
        
    def _load_index_instruments(self):
        """Load and cache NIFTY/BANKNIFTY instrument details from Zerodha"""
        try:
            instruments = self.kite.instruments("NFO")  # NSE F&O segment
            
            for instrument in instruments:
                # Filter for NIFTY and BANKNIFTY only
                if instrument['name'] in ['NIFTY', 'BANKNIFTY']:
                    index_type = IndexType.NIFTY if instrument['name'] == 'NIFTY' else IndexType.BANKNIFTY
                    self.index_instruments[index_type].append(instrument)
                    
                    # Create cache key for quick lookup
                    cache_key = self._create_cache_key(
                        instrument['name'], 
                        instrument['instrument_type'],
                        instrument.get('strike', 0),
                        instrument['expiry']
                    )
                    self.instrument_cache[cache_key] = instrument
                    
            self.logger.info(f"Loaded {len(self.index_instruments[IndexType.NIFTY])} NIFTY instruments")
            self.logger.info(f"Loaded {len(self.index_instruments[IndexType.BANKNIFTY])} BANKNIFTY instruments")
            
        except Exception as e:
            self.logger.error(f"Failed to load instruments: {e}")
            
    def _create_cache_key(self, name: str, instrument_type: str, 
                         strike: float, expiry: str) -> str:
        """Create unique cache key for instrument lookup"""
        return f"{name}_{instrument_type}_{strike}_{expiry}"
        
    def get_current_index_price(self, index_type: IndexType) -> Optional[float]:
        """Get current spot price for NIFTY or BANKNIFTY index"""
        try:
            # Use index symbol for spot price
            symbol = "NSE:NIFTY 50" if index_type == IndexType.NIFTY else "NSE:NIFTY BANK"
            
            quote = self.kite.quote([symbol])
            if symbol in quote:
                return quote[symbol]['last_price']
                
        except Exception as e:
            self.logger.error(f"Failed to get index price for {index_type}: {e}")
            
        return None
        
    def get_atm_contracts(self, index_type: IndexType, 
                         expiry_date: Optional[datetime.date] = None) -> Tuple[IndexContract, IndexContract]:
        """Get ATM call and put contracts for given index"""
        
        # Get current spot price
        spot_price = self.get_current_index_price(index_type)
        if not spot_price:
            raise ValueError(f"Could not get spot price for {index_type}")
            
        # Calculate ATM strike
        if index_type == IndexType.NIFTY:
            atm_strike = round(spot_price / 50) * 50
        else:  # BANKNIFTY
            atm_strike = round(spot_price / 100) * 100
            
        # Find ATM contracts
        contracts = self._find_contracts_by_strike(index_type, atm_strike, expiry_date)
        
        atm_call = None
        atm_put = None
        
        for contract in contracts:
            if contract.instrument_type == InstrumentType.CALL_OPTION:
                atm_call = contract
            elif contract.instrument_type == InstrumentType.PUT_OPTION:
                atm_put = contract
                
        if not atm_call or not atm_put:
            raise ValueError(f"Could not find ATM contracts for {index_type} at strike {atm_strike}")
            
        return atm_call, atm_put
        
    def get_option_chain(self, index_type: IndexType, 
                        expiry_date: Optional[datetime.date] = None,
                        strike_range: int = 10) -> List[IndexContract]:
        """Get option chain for index with specified strike range"""
        
        spot_price = self.get_current_index_price(index_type)
        if not spot_price:
            return []
            
        # Calculate ATM and strike range
        if index_type == IndexType.NIFTY:
            atm_strike = round(spot_price / 50) * 50
            strike_interval = STRIKE_INTERVALS['NIFTY']['standard']
        else:
            atm_strike = round(spot_price / 100) * 100
            strike_interval = STRIKE_INTERVALS['BANKNIFTY']['standard']
            
        # Generate strike prices around ATM
        strikes = []
        for i in range(-strike_range, strike_range + 1):
            strikes.append(atm_strike + (i * strike_interval))
            
        # Find contracts for all strikes
        option_chain = []
        for strike in strikes:
            contracts = self._find_contracts_by_strike(index_type, strike, expiry_date)
            option_chain.extend(contracts)
            
        return option_chain
        
    def _find_contracts_by_strike(self, index_type: IndexType, strike: float,
                                 expiry_date: Optional[datetime.date] = None) -> List[IndexContract]:
        """Find contracts for specific strike price"""
        
        contracts = []
        index_name = index_type.value
        
        # If no expiry specified, use nearest expiry
        if not expiry_date:
            expiry_date = self._get_nearest_expiry(index_type)
            
        expiry_str = expiry_date.strftime("%Y-%m-%d") if expiry_date else ""
        
        # Look for futures contract
        fut_key = self._create_cache_key(index_name, "FUT", 0, expiry_str)
        if fut_key in self.instrument_cache:
            instrument = self.instrument_cache[fut_key]
            contracts.append(IndexContract(
                symbol=instrument['tradingsymbol'],
                index_type=index_type,
                instrument_type=InstrumentType.FUTURES,
                expiry_date=expiry_date
            ))
            
        # Look for option contracts
        for option_type in ["CE", "PE"]:
            opt_key = self._create_cache_key(index_name, option_type, strike, expiry_str)
            if opt_key in self.instrument_cache:
                instrument = self.instrument_cache[opt_key]
                
                inst_type = InstrumentType.CALL_OPTION if option_type == "CE" else InstrumentType.PUT_OPTION
                
                contracts.append(IndexContract(
                    symbol=instrument['tradingsymbol'],
                    index_type=index_type,
                    instrument_type=inst_type,
                    strike_price=strike,
                    expiry_date=expiry_date
                ))
                
        return contracts
        
    def _get_nearest_expiry(self, index_type: IndexType) -> Optional[datetime.date]:
        """Get nearest expiry date for index F&O"""
        
        current_date = datetime.date.today()
        nearest_expiry = None
        min_days = float('inf')
        
        for instrument in self.index_instruments[index_type]:
            if instrument['expiry']:
                expiry_date = datetime.datetime.strptime(instrument['expiry'], "%Y-%m-%d").date()
                days_to_expiry = (expiry_date - current_date).days
                
                if days_to_expiry >= 0 and days_to_expiry < min_days:
                    min_days = days_to_expiry
                    nearest_expiry = expiry_date
                    
        return nearest_expiry
        
    def get_market_data(self, symbols: List[str]) -> Dict[str, MarketData]:
        """Get real-time market data for list of symbols"""
        
        try:
            quotes = self.kite.quote(symbols)
            market_data = {}
            
            for symbol, quote_data in quotes.items():
                market_data[symbol] = MarketData(
                    symbol=symbol,
                    ltp=quote_data['last_price'],
                    bid=quote_data['depth']['buy'][0]['price'] if quote_data['depth']['buy'] else 0,
                    ask=quote_data['depth']['sell'][0]['price'] if quote_data['depth']['sell'] else 0,
                    volume=quote_data['volume'],
                    oi=quote_data.get('oi', 0),
                    timestamp=datetime.datetime.now()
                )
                
            return market_data
            
        except Exception as e:
            self.logger.error(f"Failed to get market data: {e}")
            return {}
            
    def place_index_order(self, contract: IndexContract, quantity: int,
                         order_type: str = "MARKET", price: float = 0) -> Optional[str]:
        """Place order for index F&O contract"""
        
        try:
            # Find instrument token
            instrument_token = self._get_instrument_token(contract.symbol)
            if not instrument_token:
                raise ValueError(f"Instrument token not found for {contract.symbol}")
                
            # Determine transaction type based on quantity
            transaction_type = "BUY" if quantity > 0 else "SELL"
            quantity = abs(quantity)
            
            # Place order
            order_id = self.kite.place_order(
                exchange="NFO",
                tradingsymbol=contract.symbol,
                transaction_type=transaction_type,
                quantity=quantity,
                order_type=order_type,
                product="NRML",  # Normal delivery for F&O
                price=price if order_type == "LIMIT" else 0
            )
            
            self.logger.info(f"Order placed: {order_id} for {contract.symbol}")
            return order_id
            
        except Exception as e:
            self.logger.error(f"Failed to place order for {contract.symbol}: {e}")
            return None
            
    def _get_instrument_token(self, symbol: str) -> Optional[int]:
        """Get instrument token for symbol"""
        
        for cached_instrument in self.instrument_cache.values():
            if cached_instrument['tradingsymbol'] == symbol:
                return cached_instrument['instrument_token']
                
        return None
        
    def get_positions(self) -> List[Dict]:
        """Get current F&O positions from Zerodha"""
        
        try:
            positions = self.kite.positions()
            
            # Filter for NIFTY/BANKNIFTY positions only
            index_positions = []
            for position in positions['net']:
                if any(index in position['tradingsymbol'] for index in ['NIFTY', 'BANKNIFTY']):
                    index_positions.append(position)
                    
            return index_positions
            
        except Exception as e:
            self.logger.error(f"Failed to get positions: {e}")
            return []
            
    def get_margins(self) -> Dict[str, float]:
        """Get margin information"""
        
        try:
            margins = self.kite.margins()
            
            return {
                'available_cash': margins['equity']['available']['cash'],
                'used_margin': margins['equity']['used']['debits'],
                'available_margin': margins['equity']['available']['adhoc_margin'],
                'total_margin': margins['equity']['available']['total']
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get margins: {e}")
            return {}
