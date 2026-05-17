# SimplAlgo Setup Guide

## 🚀 Getting Started with SimplAlgo Quantitative Trading System

Welcome to SimplAlgo - your advanced NIFTY/BANKNIFTY F&O algorithmic trading platform! This guide will help you set up and run the complete quantitative trading system.

## 📋 Prerequisites

1. **Python 3.9+** installed on your system
2. **Git** (for version control)
3. **Zerodha Kite API credentials** (for live trading)
4. **Minimum 8GB RAM** (32GB recommended for optimal performance)

## 🛠️ Installation Steps

### Step 1: Environment Setup

```bash
# Navigate to the project directory
cd SimplAlgo

# Activate your virtual environment
conda activate algo

# Verify all dependencies are installed
pip list | grep -E "(fastapi|pandas|scikit|kiteconnect|tensorflow)"
```

### Step 2: Configuration

#### Zerodha API Setup (Optional - for live trading)

1. **Get Zerodha Kite API credentials:**
   - Visit [Kite Connect](https://kite.trade/)
   - Create a developer account
   - Generate API Key and Secret

2. **Set environment variables:**

**On Windows (Command Prompt):**
```cmd
set ZERODHA_API_KEY=your_api_key_here
set ZERODHA_API_SECRET=your_api_secret_here
set ZERODHA_USER_ID=your_user_id_here
```

**On Windows (PowerShell):**
```powershell
$env:ZERODHA_API_KEY="your_api_key_here"
$env:ZERODHA_API_SECRET="your_api_secret_here"
$env:ZERODHA_USER_ID="your_user_id_here"
```

**On Linux/Mac:**
```bash
export ZERODHA_API_KEY=your_api_key_here
export ZERODHA_API_SECRET=your_api_secret_here
export ZERODHA_USER_ID=your_user_id_here
```

3. **Create .env file (Alternative method):**
```bash
# Create .env file in project root
echo "ZERODHA_API_KEY=your_api_key_here" > .env
echo "ZERODHA_API_SECRET=your_api_secret_here" >> .env
echo "ZERODHA_USER_ID=your_user_id_here" >> .env
```

## 🏃‍♂️ Running the System

### Option 1: Run Complete Trading System

```bash
# Run the main trading system
python run_trading_system.py
```

This will start:
- ✅ Market data monitoring
- ✅ Quantitative strategy engine
- ✅ Alpha158 factor calculations
- ✅ ML prediction models
- ✅ Risk management system
- ✅ Performance monitoring

### Option 2: Run FastAPI Server (Development)

```bash
# Run the API server for frontend development
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Access the API at: http://localhost:8000

### Option 3: Run Components Separately

#### Start Market Data Analysis
```bash
python -c "
from backend.quant.advanced_models import Alpha158FactorLibrary
import pandas as pd
print('Testing Alpha158 factors...')
# Add your test code here
"
```

#### Test ML Models
```bash
python -c "
from backend.quant.advanced_models import MachineLearningPredictor
print('Testing ML prediction models...')
# Add your test code here
"
```

## 📊 System Configuration

### Trading Parameters

Edit the `TradingConfig` class in `run_trading_system.py`:

```python
# Portfolio Configuration
self.portfolio_size = 1000000      # ₹10 Lakh starting capital
self.max_daily_loss = 0.05         # 5% maximum daily loss
self.max_position_size = 0.1       # 10% maximum position size

# Strategy Configuration
self.enable_momentum_strategy = True
self.enable_pairs_arbitrage = True
self.enable_ml_predictions = True
self.min_signal_confidence = 0.65  # 65% minimum confidence

# Risk Management
self.risk_per_trade = 0.02         # 2% risk per trade
self.max_positions = 8             # Maximum 8 positions
self.stop_loss_multiplier = 2.0    # 2x ATR stop loss

# Performance Targets
self.target_win_rate = 0.70        # 70% target win rate
self.target_annual_return = 0.30   # 30% target annual return
```

## 🔧 System Components

### 1. Market Data Manager (`backend/core/market_data.py`)
- Real-time NIFTY/BANKNIFTY data
- Historical data retrieval
- Option chain management
- WebSocket data streaming

### 2. Strategy Engine (`backend/core/strategy_engine.py`)
- Quantitative momentum strategy
- Statistical arbitrage (NIFTY-BANKNIFTY pairs)
- ML-based predictions
- Risk management integration

### 3. Advanced Models (`backend/quant/advanced_models.py`)
- Alpha158 factor library (158 technical factors)
- Machine learning predictors
- Volatility forecasting
- Statistical arbitrage engine

### 4. Zerodha Integration (`backend/integrations/zerodha_api.py`)
- Order placement and management
- Position tracking
- Real-time data streaming
- Margin calculations

## 📈 Trading Strategies Implemented

### 1. Quantitative Momentum Strategy
- **Alpha158 Factors**: 158 technical indicators
- **ML Predictions**: LSTM, Random Forest, XGBoost ensemble
- **Signal Confidence**: Minimum 65% confidence threshold
- **Expected Win Rate**: 70-75%

### 2. Statistical Arbitrage Strategy
- **Pairs Trading**: NIFTY vs BANKNIFTY correlation
- **Cointegration**: Long-term relationship analysis
- **Mean Reversion**: 2-sigma entry, 0.5-sigma exit
- **Maximum Holding**: 5 days

### 3. Volatility Trading Strategy
- **GARCH Models**: Volatility forecasting
- **IV vs HV**: Implied vs Historical volatility analysis
- **Greeks Management**: Delta, Gamma, Theta optimization
- **Options Strategies**: Straddles, Strangles, Iron Condors

## 📊 Performance Monitoring

### Real-time Metrics
- Portfolio Value
- Active Positions
- Daily P&L
- Win Rate
- Maximum Drawdown

### Reports Generated
- **Hourly**: Performance metrics log
- **Daily**: End-of-day summary report
- **Session**: Complete trading session analysis

### Log Files Location
```
logs/
├── trading_YYYYMMDD.log          # Daily trading logs
└── system_errors.log             # System error logs

reports/
├── session_report_YYYYMMDD_HHMMSS.json    # Session reports
├── daily_performance_YYYYMMDD.json        # Daily performance
└── monthly_summary_YYYYMM.json            # Monthly summary
```

## 🚨 Risk Management Features

### Position Sizing
- **Kelly Criterion**: Optimal position size calculation
- **Volatility Adjustment**: Dynamic sizing based on market volatility
- **Maximum Position**: 10% of portfolio per position

### Stop Loss Management
- **ATR-based**: 2x Average True Range stop loss
- **Dynamic**: Adjusts with market volatility
- **Time-based**: Maximum 5-day holding period

### Portfolio Risk
- **Daily Loss Limit**: 5% maximum daily loss
- **Exposure Limit**: 80% maximum portfolio exposure
- **Concentration Risk**: Maximum 3 positions per symbol

## 🎯 Expected Performance

### Target Metrics
- **Win Rate**: 70-75%
- **Annual Return**: 25-40%
- **Maximum Drawdown**: <15%
- **Sharpe Ratio**: >2.0
- **Calmar Ratio**: >2.5

### Benchmark Comparison
- **NIFTY 50**: 12-15% annual return
- **Bank NIFTY**: 15-20% annual return
- **SimplAlgo Target**: 25-40% annual return

## 🔍 Monitoring and Maintenance

### Daily Tasks
1. Check system logs for errors
2. Review trading performance
3. Monitor risk metrics
4. Validate data quality

### Weekly Tasks
1. Analyze strategy performance
2. Update ML models
3. Review risk parameters
4. Backup trading data

### Monthly Tasks
1. Generate performance report
2. Optimize strategy parameters
3. Update market data
4. Review and improve algorithms

## 🆘 Troubleshooting

### Common Issues

#### 1. Import Errors
```bash
# Fix: Ensure all dependencies are installed
pip install -r backend/requirements.txt
```

#### 2. API Connection Issues
```bash
# Fix: Check API credentials and internet connection
python -c "import kiteconnect; print('KiteConnect version:', kiteconnect.__version__)"
```

#### 3. Memory Issues
```bash
# Fix: Increase system memory or reduce batch sizes
# Monitor memory usage: htop (Linux) or Task Manager (Windows)
```

#### 4. Data Issues
```bash
# Fix: Clear cache and restart
rm -rf data/cache/*
python run_trading_system.py
```

### Getting Help

1. **Check Logs**: Look at `logs/trading_*.log` for detailed error messages
2. **System Status**: Monitor system status in real-time
3. **Performance Metrics**: Review hourly performance logs
4. **Documentation**: Refer to code comments and docstrings

## 🚀 Advanced Usage

### Custom Strategy Development
1. Create new strategy class inheriting from `BaseStrategy`
2. Implement required methods: `generate_signals`, `calculate_entry_price`, etc.
3. Add strategy to `QuantitativeStrategyEngine`
4. Test in simulation mode before live trading

### ML Model Enhancement
1. Add new features to Alpha158 factor library
2. Implement new ML algorithms in `MachineLearningPredictor`
3. Train models on historical data
4. Validate performance on out-of-sample data

### Risk Management Customization
1. Modify risk parameters in `RiskManager`
2. Implement custom risk metrics
3. Add new stop loss strategies
4. Enhance position sizing algorithms

## 📚 Additional Resources

- [Kite Connect Documentation](https://kite.trade/docs/connect/v3/)
- [Alpha158 Factor Research](https://github.com/microsoft/qlib)
- [Quantitative Trading Strategies](https://www.quantopian.com/)
- [Risk Management Best Practices](https://www.cmegroup.com/education/risk-management/)

---

## ⚠️ Important Disclaimers

1. **Risk Warning**: Trading in F&O involves substantial risk and may not be suitable for all investors
2. **Simulation Mode**: Test thoroughly in simulation before live trading
3. **Market Conditions**: Past performance does not guarantee future results
4. **Regulatory Compliance**: Ensure compliance with local trading regulations
5. **Professional Advice**: Consider seeking professional financial advice

---

**Happy Trading! 🎉**

*SimplAlgo Team*
