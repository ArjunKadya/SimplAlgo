"""
Kite Connect v3 API Client - Modern Implementation
Aligned with official Kite Connect v3 specifications
"""

import httpx
import ssl
import certifi
import logging
import os
from typing import Dict, List, Optional, Any, Union
from datetime import datetime, date
from dataclasses import dataclass
from enum import Enum
import hashlib
import asyncio

logger = logging.getLogger(__name__)


class ProductType(Enum):
    """Product types for orders"""
    CNC = "CNC"
    MIS = "MIS"
    NRML = "NRML"


class OrderType(Enum):
    """Order types"""
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    SL = "SL"
    SL_M = "SL-M"


class TransactionType(Enum):
    """Transaction types"""
    BUY = "BUY"
    SELL = "SELL"


class Exchange(Enum):
    """Exchanges"""
    NSE = "NSE"
    BSE = "BSE"
    NFO = "NFO"
    CDS = "CDS"
    MCX = "MCX"


class Validity(Enum):
    """Order validity"""
    DAY = "DAY"
    IOC = "IOC"
    TTL = "TTL"


@dataclass
class KiteV3Config:
    """Kite Connect v3 configuration"""
    api_key: str
    api_secret: str
    access_token: Optional[str] = None
    base_url: str = "https://api.kite.trade"
    timeout: int = 30


class KiteConnectV3:
    """
    Official Kite Connect v3 API Client
    Following exact v3 specifications
    """
    
    def __init__(self, config: KiteV3Config):
        self.config = config
        
        # Configure httpx client with SSL verification disabled for now
        # SSL certificate verification is failing in Windows environment
        self.session = httpx.AsyncClient(
            base_url=config.base_url,
            timeout=config.timeout,
            verify=False,  # Disable SSL verification due to certificate issues
            headers={
                "X-Kite-Version": "3",
                "User-Agent": "SimplAlgo/1.0"
            }
        )
        
        logger.warning("SSL verification disabled due to certificate verification issues")
        
    async def set_access_token(self, access_token: str):
        """Set access token for authenticated requests"""
        self.config.access_token = access_token
        self.session.headers.update({
            "Authorization": f"token {self.config.api_key}:{access_token}"
        })
        
    def generate_session(self, request_token: str) -> str:
        """Generate session using request token"""
        checksum = hashlib.sha256(
            f"{self.config.api_key}{request_token}{self.config.api_secret}".encode()
        ).hexdigest()
        return checksum
        
    # ========================================================================
    # Authentication APIs
    # ========================================================================
    
    def get_login_url(self) -> str:
        """Get Kite Connect login URL"""
        return f"https://kite.trade/connect/login?api_key={self.config.api_key}&v=3"
        
    async def generate_session_token(self, request_token: str) -> Dict[str, Any]:
        """Generate session using request token"""
        checksum = self.generate_session(request_token)
        
        response = await self.session.post("/session/token", data={
            "api_key": self.config.api_key,
            "request_token": request_token,
            "checksum": checksum
        })
        
        if response.status_code == 200:
            data = response.json()
            await self.set_access_token(data["data"]["access_token"])
            return data
        else:
            raise Exception(f"Session generation failed: {response.text}")
            
    async def invalidate_session(self) -> Dict[str, Any]:
        """Invalidate current session"""
        response = await self.session.delete("/session/token")
        return response.json()
        
    # ========================================================================
    # User Profile APIs
    # ========================================================================
    
    async def get_profile(self) -> Dict[str, Any]:
        """Get user profile"""
        response = await self.session.get("/user/profile")
        return response.json()
        
    async def get_margins(self, segment: Optional[str] = None) -> Dict[str, Any]:
        """Get account margins"""
        url = "/user/margins"
        if segment:
            url += f"/{segment}"
        response = await self.session.get(url)
        return response.json()
        
    async def get_historical_data(
        self,
        instrument_token: str,
        interval: str,
        from_date: Union[datetime, date, str],
        to_date: Union[datetime, date, str],
        continuous: bool = False,
        oi: bool = False
    ) -> Dict[str, Any]:
        """Get historical data using correct Kite Connect API format"""
        
        # Format dates
        if isinstance(from_date, (datetime, date)):
            from_date = from_date.strftime("%Y-%m-%d")
        if isinstance(to_date, (datetime, date)):
            to_date = to_date.strftime("%Y-%m-%d")
            
        # Build parameters - do NOT include interval in params since it's in URL
        params = {
            "from": from_date,
            "to": to_date,
            "continuous": 1 if continuous else 0,
            "oi": 1 if oi else 0
        }
        
        # Build URL with interval in path only
        url = f"/instruments/historical/{instrument_token}/{interval}"
        
        logger.info(f"Making API request: {url} with params: {params}")
        
        response = await self.session.get(url, params=params)
        return response.json()
        
    # ========================================================================
    # Instruments APIs
    # ========================================================================
    
    async def get_instruments(self, exchange: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get instruments list"""
        url = "/instruments"
        if exchange:
            url += f"/{exchange}"
        response = await self.session.get(url)
        return response.json()
        
    # ========================================================================
    # Market Data APIs
    # ========================================================================
    
    async def get_quotes(self, instruments: List[str]) -> Dict[str, Any]:
        """
        Get full market quotes for instruments
        instruments: List of 'exchange:tradingsymbol' format strings
        """
        params = {f'i': instruments}
        response = await self.session.get("/quote", params=params)
        return response.json()
        
    async def get_ohlc(self, instruments: List[str]) -> Dict[str, Any]:
        """
        Get OHLC quotes for instruments  
        instruments: List of 'exchange:tradingsymbol' format strings
        """
        params = {f'i': instruments}
        response = await self.session.get("/quote/ohlc", params=params)
        return response.json()
        
    async def get_ltp(self, instruments: List[str]) -> Dict[str, Any]:
        """
        Get LTP quotes for instruments
        instruments: List of 'exchange:tradingsymbol' format strings  
        """
        params = {f'i': instruments}
        response = await self.session.get("/quote/ltp", params=params)
        return response.json()
        
    # ========================================================================
    # Order Management APIs
    # ========================================================================
    
    async def place_order(
        self,
        variety: str,
        exchange: str,
        tradingsymbol: str,
        transaction_type: str,
        quantity: int,
        product: str,
        order_type: str,
        price: Optional[float] = None,
        trigger_price: Optional[float] = None,
        disclosed_quantity: Optional[int] = None,
        validity: str = "DAY",
        tag: Optional[str] = None
    ) -> Dict[str, Any]:
        """Place order"""
        
        data = {
            "variety": variety,
            "exchange": exchange,
            "tradingsymbol": tradingsymbol,
            "transaction_type": transaction_type,
            "quantity": quantity,
            "product": product,
            "order_type": order_type,
            "validity": validity
        }
        
        if price is not None:
            data["price"] = price
        if trigger_price is not None:
            data["trigger_price"] = trigger_price
        if disclosed_quantity is not None:
            data["disclosed_quantity"] = disclosed_quantity
        if tag:
            data["tag"] = tag
            
        response = await self.session.post("/orders/regular", data=data)
        return response.json()
        
    async def modify_order(
        self,
        variety: str,
        order_id: str,
        quantity: Optional[int] = None,
        price: Optional[float] = None,
        order_type: Optional[str] = None,
        trigger_price: Optional[float] = None,
        validity: Optional[str] = None,
        disclosed_quantity: Optional[int] = None
    ) -> Dict[str, Any]:
        """Modify order"""
        
        data: Dict[str, Any] = {"variety": variety}
        
        if quantity is not None:
            data["quantity"] = quantity
        if price is not None:
            data["price"] = price
        if order_type is not None:
            data["order_type"] = order_type
        if trigger_price is not None:
            data["trigger_price"] = trigger_price
        if validity is not None:
            data["validity"] = validity
        if disclosed_quantity is not None:
            data["disclosed_quantity"] = disclosed_quantity
            
        response = await self.session.put(f"/orders/regular/{order_id}", data=data)
        return response.json()
        
    async def cancel_order(self, variety: str, order_id: str) -> Dict[str, Any]:
        """Cancel order"""
        response = await self.session.delete(f"/orders/regular/{order_id}")
        return response.json()
        
    async def get_orders(self) -> Dict[str, Any]:
        """Get all orders"""
        response = await self.session.get("/orders")
        return response.json()
        
    async def get_order_history(self, order_id: str) -> Dict[str, Any]:
        """Get order history"""
        response = await self.session.get(f"/orders/{order_id}")
        return response.json()
        
    async def get_trades(self) -> Dict[str, Any]:
        """Get all trades"""
        response = await self.session.get("/trades")
        return response.json()
        
    async def get_order_trades(self, order_id: str) -> Dict[str, Any]:
        """Get trades for specific order"""
        response = await self.session.get(f"/orders/{order_id}/trades")
        return response.json()
        
    # ========================================================================
    # Portfolio APIs
    # ========================================================================
    
    async def get_positions(self) -> Dict[str, Any]:
        """Get positions"""
        response = await self.session.get("/portfolio/positions")
        return response.json()
        
    async def get_holdings(self) -> Dict[str, Any]:
        """Get holdings"""
        response = await self.session.get("/portfolio/holdings")
        return response.json()
        
    async def convert_position(
        self,
        exchange: str,
        tradingsymbol: str,
        transaction_type: str,
        position_type: str,
        quantity: int,
        old_product: str,
        new_product: str
    ) -> Dict[str, Any]:
        """Convert position"""
        
        data = {
            "exchange": exchange,
            "tradingsymbol": tradingsymbol,
            "transaction_type": transaction_type,
            "position_type": position_type,
            "quantity": quantity,
            "old_product": old_product,
            "new_product": new_product
        }
        
        response = await self.session.put("/portfolio/positions", data=data)
        return response.json()
        
    # ========================================================================
    # GTT APIs
    # ========================================================================
    
    async def place_gtt(
        self,
        trigger_type: str,
        tradingsymbol: str,
        exchange: str,
        trigger_values: List[float],
        last_price: float,
        orders: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Place GTT order"""
        
        data = {
            "trigger_type": trigger_type,
            "tradingsymbol": tradingsymbol,
            "exchange": exchange,
            "trigger_values": trigger_values,
            "last_price": last_price,
            "orders": orders
        }
        
        response = await self.session.post("/gtt/triggers", json=data)
        return response.json()
        
    async def get_gtts(self) -> Dict[str, Any]:
        """Get all GTT orders"""
        response = await self.session.get("/gtt/triggers")
        return response.json()
        
    async def get_gtt(self, trigger_id: str) -> Dict[str, Any]:
        """Get specific GTT order"""
        response = await self.session.get(f"/gtt/triggers/{trigger_id}")
        return response.json()
        
    async def modify_gtt(
        self,
        trigger_id: str,
        trigger_type: str,
        tradingsymbol: str,
        exchange: str,
        trigger_values: List[float],
        last_price: float,
        orders: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Modify GTT order"""
        
        data = {
            "trigger_type": trigger_type,
            "tradingsymbol": tradingsymbol,
            "exchange": exchange,
            "trigger_values": trigger_values,
            "last_price": last_price,
            "orders": orders
        }
        
        response = await self.session.put(f"/gtt/triggers/{trigger_id}", json=data)
        return response.json()
        
    async def delete_gtt(self, trigger_id: str) -> Dict[str, Any]:
        """Delete GTT order"""
        response = await self.session.delete(f"/gtt/triggers/{trigger_id}")
        return response.json()
        
    # ========================================================================
    # MF APIs
    # ========================================================================
    
    async def get_mf_instruments(self) -> List[Dict[str, Any]]:
        """Get mutual fund instruments"""
        response = await self.session.get("/mf/instruments")
        return response.json()
        
    # ========================================================================
    # Utility Methods
    # ========================================================================
    
    async def close(self):
        """Close the HTTP session"""
        await self.session.aclose()


# Global instance
kite_v3_client: Optional[KiteConnectV3] = None


def get_kite_v3_client() -> KiteConnectV3:
    """Get global Kite v3 client instance"""
    global kite_v3_client
    if not kite_v3_client:
        raise Exception("Kite v3 client not initialized")
    return kite_v3_client


def initialize_kite_v3_client(config: KiteV3Config) -> KiteConnectV3:
    """Initialize global Kite v3 client"""
    global kite_v3_client
    kite_v3_client = KiteConnectV3(config)
    return kite_v3_client
