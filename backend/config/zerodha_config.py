"""
Zerodha API Configuration and Settings
"""
import os
from typing import Dict, Any

class ZerodhaConfig:
    """Configuration class for Zerodha API integration"""
    
    def __init__(self):
        # Load environment variables with explicit path
        from dotenv import load_dotenv
        import os
        
        # Try to load .env file from multiple locations
        env_paths = [
            os.path.join(os.path.dirname(__file__), '..', '.env'),  # backend/.env
            os.path.join(os.getcwd(), 'backend', '.env'),           # root/backend/.env
            '.env'                                                   # current directory
        ]
        
        for env_path in env_paths:
            if os.path.exists(env_path):
                load_dotenv(env_path)
                break
        else:
            load_dotenv()  # fallback to default behavior
        
        # API Credentials from environment variables
        self.API_KEY = os.getenv("ZERODHA_API_KEY", "") or os.getenv("KITE_API_KEY", "")
        self.API_SECRET = os.getenv("ZERODHA_API_SECRET", "") or os.getenv("KITE_API_SECRET", "")
        self.ACCESS_TOKEN = os.getenv("ZERODHA_ACCESS_TOKEN", "") or os.getenv("KITE_ACCESS_TOKEN", "")
        self.CLIENT_ID = os.getenv("ZERODHA_CLIENT_ID", "")
        
        # URLs from environment variables (default to localhost for development)
        self.REDIRECT_URL = os.getenv("ZERODHA_REDIRECT_URL", "http://localhost:3000/auth/callback")
        self.POSTBACK_URL = os.getenv("ZERODHA_POSTBACK_URL", "http://localhost:3000/auth/postback")
        
        # Zerodha API endpoints
        self.BASE_URL = "https://api.kite.trade"
        self.LOGIN_URL = "https://kite.zerodha.com/connect/login"
        
        # Trading settings
        self.ALLOWED_INSTRUMENTS = [
            "NIFTY",
            "BANKNIFTY", 
            "FINNIFTY",
            "MIDCPNIFTY"
        ]
        
        # Risk management
        self.MAX_POSITION_SIZE = 1000000  # 10 Lakh
        self.MAX_DAILY_LOSS = 50000      # 50K daily loss limit
        self.MAX_ORDERS_PER_MINUTE = 10
        
    def get_login_url(self) -> str:
        """Generate Zerodha login URL"""
        return f"{self.LOGIN_URL}?api_key={self.API_KEY}&v=3"
    
    def validate_config(self) -> Dict[str, Any]:
        """Validate configuration and return status"""
        status = {
            "valid": True,
            "errors": [],
            "warnings": []
        }
        
        if not self.API_KEY:
            status["errors"].append("API_KEY not provided")
            status["valid"] = False
            
        if not self.API_SECRET:
            status["errors"].append("API_SECRET not provided")
            status["valid"] = False
            
        if not self.CLIENT_ID:
            status["errors"].append("CLIENT_ID not provided")
            status["valid"] = False
            
        if not self.REDIRECT_URL.startswith("https://"):
            status["errors"].append("REDIRECT_URL must be HTTPS")
            status["valid"] = False
            
        if not self.POSTBACK_URL.startswith("https://"):
            status["errors"].append("POSTBACK_URL must be HTTPS")
            status["valid"] = False
            
        return status

# Global config instance
zerodha_config = ZerodhaConfig()
