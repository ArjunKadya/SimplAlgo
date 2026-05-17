# SimplAlgo

**AI-Powered F&O Day Trading Platform for Indian Markets**

Inspired by industry-leading platforms like Qlib, VeighNa, FreqTrade, and Jesse - optimized for F&O intraday trading.

## 🎯 Key Features
- **Simple Strategy Syntax**: Jesse-inspired clean API
- **Alpha Factor Library**: Qlib's Alpha158 + F&O specific factors  
- **Event-Driven Engine**: VeighNa-style robust architecture
- **Config-Driven**: FreqTrade-style YAML configurations
- **ML Pipeline**: Markov Chain + LSTM models
- **Risk Management**: Built-in position sizing & stop-loss
- **Real-time Trading**: Zerodha Kite API integration

## 📁 Structure
```
SimplAlgo/
├── backend/
│   ├── core/          # Event-driven trading engine
│   ├── strategies/    # Strategy framework & examples
│   ├── ml/           # ML models (Markov, LSTM)
│   ├── data/         # Data providers & feature engineering
│   ├── risk/         # Risk management & position sizing
│   └── backtest/     # Backtesting engine & metrics
├── frontend/         # React + TypeScript dashboard
├── config/          # Strategy & risk configurations
└── scripts/         # Backtest, retrain, deployment scripts
```

## 🚀 Quick Start
1. Configure Zerodha API credentials
2. Define strategies using simple Python syntax
3. Backtest with historical F&O data
4. Deploy for live trading with built-in risk controls

## 📊 Strategy Example
```python
class GoldenCross(BaseStrategy):
    def should_long(self):
        return self.sma_fast > self.sma_slow
    
    def go_long(self):
        self.buy = self.qty, self.price
        self.take_profit = self.qty, self.price * 1.02  # 2% profit
        self.stop_loss = self.qty, self.price * 0.98    # 2% stop loss
```

See `UPDATED_REQUIREMENTS.md` for detailed implementation plan.
