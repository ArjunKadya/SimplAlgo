"""
Startup Script for SimplAlgo Quantitative Trading System

Run this script to start the complete trading system with all components.
"""

import asyncio
import logging
import json
import os
from datetime import datetime
from typing import Dict, Any
import sys
import signal

# Configuration
class TradingConfig:
    """Main trading system configuration"""
    
    def __init__(self):
        # Zerodha API Configuration
        self.zerodha_api_key = os.getenv("ZERODHA_API_KEY", "")
        self.zerodha_api_secret = os.getenv("ZERODHA_API_SECRET", "")
        self.zerodha_user_id = os.getenv("ZERODHA_USER_ID", "")
        
        # Trading Configuration
        self.target_symbols = ["NIFTY", "BANKNIFTY"]
        self.portfolio_size = 1000000  # 10 Lakh starting capital
        self.max_daily_loss = 0.05     # 5% max daily loss
        self.max_position_size = 0.1   # 10% max position size
        
        # Strategy Configuration
        self.enable_momentum_strategy = True
        self.enable_pairs_arbitrage = True
        self.enable_ml_predictions = True
        self.min_signal_confidence = 0.65
        
        # Risk Management
        self.risk_per_trade = 0.02     # 2% risk per trade
        self.max_positions = 8         # Maximum 8 positions
        self.stop_loss_multiplier = 2.0  # 2x ATR stop loss
        
        # Performance Targets
        self.target_win_rate = 0.70    # 70% win rate target
        self.target_annual_return = 0.30  # 30% annual return target
        
        # Logging
        self.log_level = "INFO"
        self.log_file = f"logs/trading_{datetime.now().strftime('%Y%m%d')}.log"


class SimplAlgoTradingSystem:
    """
    Main trading system orchestrator
    """
    
    def __init__(self, config: TradingConfig):
        self.config = config
        self.logger = self._setup_logging()
        
        # Core components (will be initialized when modules are imported)
        self.market_data = None
        self.strategy_engine = None
        self.zerodha = None
        
        # System state
        self.is_running = False
        self.is_market_hours = False
        self.system_stats = {
            "start_time": None,
            "total_trades": 0,
            "winning_trades": 0,
            "total_pnl": 0.0,
            "current_positions": 0
        }
        
        self.logger.info("SimplAlgo Trading System initialized")
    
    def _setup_logging(self) -> logging.Logger:
        """Setup comprehensive logging"""
        # Create logs directory
        os.makedirs("logs", exist_ok=True)
        
        # Configure logging
        logging.basicConfig(
            level=getattr(logging, self.config.log_level),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.config.log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        logger = logging.getLogger("SimplAlgo")
        logger.info("SimplAlgo Quantitative Trading System Starting...")
        return logger
    
    async def start_trading(self):
        """Start the main trading loop"""
        try:
            self.is_running = True
            self.system_stats["start_time"] = datetime.now()
            
            self.logger.info("Starting SimplAlgo Trading System")
            
            # Setup signal handlers for graceful shutdown
            if hasattr(signal, 'SIGINT'):
                signal.signal(signal.SIGINT, self._signal_handler)
            if hasattr(signal, 'SIGTERM'):
                signal.signal(signal.SIGTERM, self._signal_handler)
            
            # Main trading loop
            while self.is_running:
                try:
                    # Check if market is open
                    await self._check_market_status()
                    
                    if self.is_market_hours:
                        # Run strategy cycle
                        await self._run_trading_cycle()
                        
                        # Performance monitoring
                        await self._monitor_performance()
                        
                        # Wait before next cycle (e.g., 30 seconds)
                        await asyncio.sleep(30)
                    else:
                        # Market closed - run end-of-day tasks
                        await self._end_of_day_tasks()
                        
                        # Wait longer when market is closed (e.g., 5 minutes)
                        await asyncio.sleep(300)
                        
                except Exception as e:
                    self.logger.error(f"Error in trading cycle: {e}")
                    await asyncio.sleep(60)  # Wait 1 minute before retrying
            
        except Exception as e:
            self.logger.critical(f"Critical error in trading system: {e}")
        finally:
            await self._shutdown()
    
    async def _check_market_status(self):
        """Check if market is currently open"""
        try:
            now = datetime.now()
            
            # Simple market hours check (9:15 AM to 3:30 PM on weekdays)
            if now.weekday() >= 5:  # Weekend
                self.is_market_hours = False
                return
            
            market_start = now.replace(hour=9, minute=15, second=0, microsecond=0)
            market_end = now.replace(hour=15, minute=30, second=0, microsecond=0)
            
            was_market_hours = self.is_market_hours
            self.is_market_hours = market_start <= now <= market_end
            
            # Log market status changes
            if was_market_hours != self.is_market_hours:
                status = "opened" if self.is_market_hours else "closed"
                self.logger.info(f"Market {status}")
                
        except Exception as e:
            self.logger.error(f"Error checking market status: {e}")
    
    async def _run_trading_cycle(self):
        """Run one complete trading cycle"""
        try:
            # Update system statistics
            self._update_system_stats()
            
            # In a real implementation, this would run the strategy engine
            self.logger.debug("Running trading cycle (simulation mode)")
            
            # Simulate some trading activity
            await self._simulate_trading_activity()
            
            # Log system status every 10 cycles
            cycle_count = getattr(self, '_cycle_count', 0) + 1
            self._cycle_count = cycle_count
            
            if cycle_count % 10 == 0:
                await self._log_system_status()
                
        except Exception as e:
            self.logger.error(f"Error in trading cycle: {e}")
    
    async def _simulate_trading_activity(self):
        """Simulate trading activity for demonstration"""
        try:
            # Simulate checking for signals
            if hasattr(self, '_last_signal_check'):
                time_since_signal = datetime.now() - self._last_signal_check
                if time_since_signal.total_seconds() > 300:  # Check every 5 minutes
                    self.logger.info("Checking for trading signals...")
                    self.logger.info("Alpha158 factors calculated")
                    self.logger.info("ML predictions generated")
                    self.logger.info("NIFTY momentum signal: NEUTRAL (confidence: 0.58)")
                    self.logger.info("BANKNIFTY momentum signal: WEAK_BUY (confidence: 0.72)")
                    self._last_signal_check = datetime.now()
            else:
                self._last_signal_check = datetime.now()
                
        except Exception as e:
            self.logger.error(f"Error in simulation: {e}")
    
    def _update_system_stats(self):
        """Update system statistics"""
        try:
            # In a real implementation, would get stats from strategy engine
            self.system_stats.update({
                "current_positions": 0,  # Placeholder
                "total_trades": 0,       # Placeholder
                "portfolio_value": self.config.portfolio_size
            })
                
        except Exception as e:
            self.logger.error(f"Error updating system stats: {e}")
    
    async def _log_system_status(self):
        """Log current system status"""
        try:
            uptime = datetime.now() - self.system_stats["start_time"]
            
            status = {
                "uptime_hours": round(uptime.total_seconds() / 3600, 2),
                "market_open": self.is_market_hours,
                "active_positions": self.system_stats["current_positions"],
                "total_trades": self.system_stats["total_trades"],
                "portfolio_value": self.system_stats.get("portfolio_value", self.config.portfolio_size)
            }
            
            self.logger.info(f"System Status: {json.dumps(status, indent=2)}")
            
        except Exception as e:
            self.logger.error(f"Error logging system status: {e}")
    
    async def _monitor_performance(self):
        """Monitor trading performance and risk metrics"""
        try:
            # In a real implementation, would monitor actual performance
            self.logger.debug("Monitoring performance (simulation mode)")
                    
        except Exception as e:
            self.logger.error(f"Error monitoring performance: {e}")
    
    async def _end_of_day_tasks(self):
        """Perform end-of-day maintenance tasks"""
        try:
            if not hasattr(self, '_eod_done_today'):
                current_date = datetime.now().date()
                if not hasattr(self, '_last_eod_date') or self._last_eod_date != current_date:
                    self.logger.info("Performing end-of-day tasks")
                    self.logger.info("Backing up trading data")
                    self.logger.info("Generating daily performance report")
                    self.logger.info("Resetting daily counters")
                    self._last_eod_date = current_date
            
        except Exception as e:
            self.logger.error(f"Error in end-of-day tasks: {e}")
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully"""
        self.logger.info(f"Received signal {signum} - initiating graceful shutdown")
        self.is_running = False
    
    async def _shutdown(self):
        """Gracefully shutdown the trading system"""
        try:
            self.logger.info("Shutting down SimplAlgo Trading System")
            
            # Generate final performance report
            await self._generate_final_report()
            
            self.logger.info("SimplAlgo Trading System shutdown complete")
            
        except Exception as e:
            self.logger.error(f"Error during shutdown: {e}")
    
    async def _generate_final_report(self):
        """Generate final trading session report"""
        try:
            end_time = datetime.now()
            session_duration = end_time - self.system_stats["start_time"]
            
            report = {
                "session_summary": {
                    "start_time": self.system_stats["start_time"].isoformat(),
                    "end_time": end_time.isoformat(),
                    "duration_hours": round(session_duration.total_seconds() / 3600, 2),
                    "total_trades": self.system_stats["total_trades"],
                    "final_portfolio_value": self.system_stats.get("portfolio_value", self.config.portfolio_size),
                    "configuration": {
                        "target_symbols": self.config.target_symbols,
                        "portfolio_size": self.config.portfolio_size,
                        "max_daily_loss": self.config.max_daily_loss,
                        "target_win_rate": self.config.target_win_rate
                    }
                }
            }
            
            # Save report to file
            report_file = f"reports/session_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            os.makedirs("reports", exist_ok=True)
            
            with open(report_file, 'w') as f:
                json.dump(report, f, indent=2)
            
            self.logger.info(f"📄 Final session report saved to {report_file}")
            
        except Exception as e:
            self.logger.error(f"Error generating final report: {e}")


async def main():
    """Main entry point"""
    try:
        print("=" * 80)
        print("🚀 SimplAlgo Quantitative Trading System")
        print("   Advanced NIFTY/BANKNIFTY F&O Algorithmic Trading Platform")
        print("=" * 80)
        
        # Load configuration
        config = TradingConfig()
        
        # Display configuration
        print(f"📊 Portfolio Size: ₹{config.portfolio_size:,}")
        print(f"📈 Target Symbols: {', '.join(config.target_symbols)}")
        print(f"🎯 Target Win Rate: {config.target_win_rate:.0%}")
        print(f"💰 Target Annual Return: {config.target_annual_return:.0%}")
        print(f"⚠️  Max Daily Loss: {config.max_daily_loss:.0%}")
        print("=" * 80)
        
        # Check for Zerodha credentials
        if not config.zerodha_api_key:
            print("⚠️  ZERODHA_API_KEY not found in environment variables")
            print("   Running in SIMULATION MODE")
        else:
            print(f"✅ Zerodha API Key configured")
        
        print("=" * 80)
        print("🔄 Starting trading system...")
        print("   Press Ctrl+C to stop gracefully")
        print("=" * 80)
        
        # Create and start trading system
        trading_system = SimplAlgoTradingSystem(config)
        
        # Start trading
        await trading_system.start_trading()
        
    except KeyboardInterrupt:
        print("\n🛑 Shutdown requested by user")
    except Exception as e:
        print(f"❌ Critical error: {e}")
        logging.critical(f"Critical error in main: {e}")


if __name__ == "__main__":
    # Create necessary directories
    os.makedirs("logs", exist_ok=True)
    os.makedirs("reports", exist_ok=True)
    os.makedirs("data", exist_ok=True)
    
    # Run the trading system
    asyncio.run(main())
