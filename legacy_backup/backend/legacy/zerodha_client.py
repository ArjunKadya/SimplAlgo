"""
Zerodha Kite Connect API Integration
"""
import hashlib
import logging
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import requests
import json

from backend.config.zerodha_config import zerodha_config

logger = logging.getLogger(__name__)

class ZerodhaAPIClient:
    """
    Zerodha Kite Connect API client for SimplAlgo trading system
    """
    
    def __init__(self, api_key: str = None, access_token: str = None):
        self.api_key = api_key or zerodha_config.API_KEY
        self.api_secret = zerodha_config.API_SECRET
        self.access_token = access_token
        self.base_url = zerodha_config.BASE_URL
        
        # Session for connection pooling
        self.session = requests.Session()
        self.session.headers.update({
            'X-Kite-Version': '3',
            'User-Agent': 'SimplAlgo-Quant/1.0'
        })
        
        if self.access_token:
            self.session.headers.update({
                'Authorization': f'token {self.api_key}:{self.access_token}'
            })
    
    def generate_session(self, request_token: str) -> Dict[str, Any]:
        """
        Generate access token from request token
        """
        try:
            # Generate checksum
            checksum_string = f"{self.api_key}{request_token}{self.api_secret}"
            checksum = hashlib.sha256(checksum_string.encode()).hexdigest()
            
            data = {
                'api_key': self.api_key,
                'request_token': request_token,
                'checksum': checksum
            }
            
            response = self.session.post(
                f"{self.base_url}/session/token",
                data=data
            )
            
            if response.status_code == 200:
                session_data = response.json()
                self.access_token = session_data['data']['access_token']
                
                # Update session headers
                self.session.headers.update({
                    'Authorization': f'token {self.api_key}:{self.access_token}'
                })
                
                logger.info("Successfully generated access token")
                return session_data
            else:
                logger.error(f"Failed to generate session: {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error generating session: {e}")
            return None
    
    def get_profile(self) -> Dict[str, Any]:
        """Get user profile"""
        try:
            response = self.session.get(f"{self.base_url}/user/profile")
            if response.status_code == 200:
                return response.json()['data']
            else:
                logger.error(f"Failed to get profile: {response.text}")
                return None
        except Exception as e:
            logger.error(f"Error getting profile: {e}")
            return None
    
    def get_positions(self) -> List[Dict[str, Any]]:
        """Get current positions"""
        try:
            response = self.session.get(f"{self.base_url}/portfolio/positions")
            if response.status_code == 200:
                return response.json()['data']
            else:
                logger.error(f"Failed to get positions: {response.text}")
                return []
        except Exception as e:
            logger.error(f"Error getting positions: {e}")
            return []
    
    def get_holdings(self) -> List[Dict[str, Any]]:
        """Get current holdings"""
        try:
            response = self.session.get(f"{self.base_url}/portfolio/holdings")
            if response.status_code == 200:
                return response.json()['data']
            else:
                logger.error(f"Failed to get holdings: {response.text}")
                return []
        except Exception as e:
            logger.error(f"Error getting holdings: {e}")
            return []
    
    def get_instruments(self, exchange: str = None) -> pd.DataFrame:
        """
        Get instruments list
        """
        try:
            url = f"{self.base_url}/instruments"
            if exchange:
                url += f"/{exchange}"
                
            response = self.session.get(url)
            if response.status_code == 200:
                # Parse CSV response
                from io import StringIO
                df = pd.read_csv(StringIO(response.text))
                return df
            else:
                logger.error(f"Failed to get instruments: {response.text}")
                return pd.DataFrame()
        except Exception as e:
            logger.error(f"Error getting instruments: {e}")
            return pd.DataFrame()
    
    def get_historical_data(self, instrument_token: str, from_date: datetime, 
                          to_date: datetime, interval: str = "minute") -> pd.DataFrame:
        """
        Get historical data for backtesting and analysis
        """
        try:
            params = {
                'from': from_date.strftime('%Y-%m-%d'),
                'to': to_date.strftime('%Y-%m-%d'),
                'interval': interval
            }
            
            response = self.session.get(
                f"{self.base_url}/instruments/historical/{instrument_token}",
                params=params
            )
            
            if response.status_code == 200:
                data = response.json()['data']['candles']
                df = pd.DataFrame(data, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
                df['timestamp'] = pd.to_datetime(df['timestamp'])
                df.set_index('timestamp', inplace=True)
                return df
            else:
                logger.error(f"Failed to get historical data: {response.text}")
                return pd.DataFrame()
                
        except Exception as e:
            logger.error(f"Error getting historical data: {e}")
            return pd.DataFrame()
    
    def place_order(self, variety: str, exchange: str, tradingsymbol: str,
                   transaction_type: str, quantity: int, product: str,
                   order_type: str, price: float = None, trigger_price: float = None,
                   validity: str = "DAY", disclosed_quantity: int = None,
                   squareoff: float = None, stoploss: float = None) -> Dict[str, Any]:
        """
        Place an order
        """
        try:
            data = {
                'variety': variety,
                'exchange': exchange,
                'tradingsymbol': tradingsymbol,
                'transaction_type': transaction_type,
                'quantity': quantity,
                'product': product,
                'order_type': order_type,
                'validity': validity
            }
            
            # Add optional parameters
            if price is not None:
                data['price'] = price
            if trigger_price is not None:
                data['trigger_price'] = trigger_price
            if disclosed_quantity is not None:
                data['disclosed_quantity'] = disclosed_quantity
            if squareoff is not None:
                data['squareoff'] = squareoff
            if stoploss is not None:
                data['stoploss'] = stoploss
            
            response = self.session.post(f"{self.base_url}/orders/{variety}", data=data)
            
            if response.status_code == 200:
                order_response = response.json()
                logger.info(f"Order placed successfully: {order_response}")
                return order_response
            else:
                logger.error(f"Failed to place order: {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error placing order: {e}")
            return None
    
    def get_orders(self) -> List[Dict[str, Any]]:
        """Get all orders"""
        try:
            response = self.session.get(f"{self.base_url}/orders")
            if response.status_code == 200:
                return response.json()['data']
            else:
                logger.error(f"Failed to get orders: {response.text}")
                return []
        except Exception as e:
            logger.error(f"Error getting orders: {e}")
            return []
    
    def cancel_order(self, variety: str, order_id: str) -> bool:
        """Cancel an order"""
        try:
            response = self.session.delete(f"{self.base_url}/orders/{variety}/{order_id}")
            if response.status_code == 200:
                logger.info(f"Order {order_id} cancelled successfully")
                return True
            else:
                logger.error(f"Failed to cancel order: {response.text}")
                return False
        except Exception as e:
            logger.error(f"Error cancelling order: {e}")
            return False
    
    def get_margins(self) -> Dict[str, Any]:
        """Get margin requirements"""
        try:
            response = self.session.get(f"{self.base_url}/user/margins")
            if response.status_code == 200:
                return response.json()['data']
            else:
                logger.error(f"Failed to get margins: {response.text}")
                return {}
        except Exception as e:
            logger.error(f"Error getting margins: {e}")
            return {}


class ZerodhaDataFeed:
    """
    Real-time data feed integration for SimplAlgo
    """
    
    def __init__(self, api_client: ZerodhaAPIClient):
        self.api_client = api_client
        self.subscribed_instruments = set()
        
    def get_live_quotes(self, instruments: List[str]) -> Dict[str, Any]:
        """Get live market quotes"""
        try:
            # Join instruments with exchange prefix
            instruments_str = ",".join(instruments)
            
            response = self.api_client.session.get(
                f"{self.api_client.base_url}/quote",
                params={'i': instruments_str}
            )
            
            if response.status_code == 200:
                return response.json()['data']
            else:
                logger.error(f"Failed to get quotes: {response.text}")
                return {}
                
        except Exception as e:
            logger.error(f"Error getting live quotes: {e}")
            return {}
    
    def get_market_depth(self, instruments: List[str]) -> Dict[str, Any]:
        """Get market depth (order book)"""
        try:
            instruments_str = ",".join(instruments)
            
            response = self.api_client.session.get(
                f"{self.api_client.base_url}/quote/ohlc",
                params={'i': instruments_str}
            )
            
            if response.status_code == 200:
                return response.json()['data']
            else:
                logger.error(f"Failed to get market depth: {response.text}")
                return {}
                
        except Exception as e:
            logger.error(f"Error getting market depth: {e}")
            return {}


# Convenience function to create authenticated client
def create_zerodha_client(api_key: str = None, access_token: str = None) -> ZerodhaAPIClient:
    """Create and return a Zerodha API client"""
    return ZerodhaAPIClient(api_key=api_key, access_token=access_token)
