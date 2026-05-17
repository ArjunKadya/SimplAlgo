# Market Microstructure Frontend Component

## Overview

The Market Microstructure component provides advanced order flow analysis and real-time market microstructure insights for institutional-grade trading. It integrates seamlessly with the existing Quant Dashboard as a new tab.

## Features

### 1. **Order Book Imbalance (OBI) Analysis**
- **Multi-level OBI**: Tracks imbalance across 5 order book levels (L1-L5)
- **Weighted OBI**: Provides volume-weighted aggregate imbalance signal
- **OBI Momentum**: Measures rate of change in order book imbalance
- **OBI Volatility**: Tracks instability in order book structure

### 2. **VWAP Analysis**
- **Real-time VWAP**: Current volume-weighted average price
- **VWAP Deviation**: Percentage deviation from VWAP (price premium/discount)
- **Time-weighted VWAP**: Enhanced VWAP with time decay factors
- **VWAP Trend**: Directional momentum of VWAP movement

### 3. **Trade Flow Analysis**
- **Trade Imbalance**: Buy vs Sell volume imbalance ratio
- **Buy/Sell Pressure**: Separate pressure metrics for each side
- **Count Imbalance**: Number of buy vs sell trades
- **Aggressive Ratio**: Proportion of aggressive (market) orders

### 4. **Market Impact Estimation**
- **Size-based Impact**: Impact estimates for different order sizes (small, medium, large)
- **Buy/Sell Impact**: Separate impact calculations for each direction
- **Impact Level Classification**: Low/Medium/High impact warnings
- **Basis Points Precision**: Impact measured in basis points

### 5. **Composite Signals**
- **Microstructure Signal**: Unified signal combining all factors
- **Signal Confidence**: Statistical confidence in the signal
- **Liquidity Pressure**: Overall liquidity stress indicator
- **VWAP Momentum**: Momentum component from VWAP analysis
- **Bias Detection**: Bullish/Bearish/Neutral market bias
- **High Impact Warnings**: Alerts for high-impact market conditions

## Component Integration

### Location
```
frontend/src/components/quant/MarketMicrostructure.tsx
```

### Integration Points
1. **Quant Dashboard**: Added as 6th tab ("Microstructure")
2. **Overview Card**: Summary card in main overview tab
3. **Real-time Data**: Connects to backend microstructure API endpoints

### API Endpoints Used
- `/api/v3/microstructure/obi/{instrument_token}` - Order book imbalance
- `/api/v3/microstructure/vwap/{instrument_token}` - VWAP analysis
- `/api/v3/microstructure/trade-imbalance/{instrument_token}` - Trade flow
- `/api/v3/microstructure/market-impact/{instrument_token}` - Market impact
- `/api/v3/microstructure/composite-signals/{instrument_token}` - Combined signals
- `/api/v3/microstructure/summary/{instrument_token}` - Analysis summary
- `/api/v3/microstructure/start-analysis/{instrument_token}` - Start real-time analysis
- `/api/v3/microstructure/stop-analysis/{instrument_token}` - Stop analysis

## User Interface

### Tab Structure
1. **Overview**: Composite signals and key metrics
2. **Order Book**: Detailed OBI analysis across all levels
3. **VWAP**: VWAP metrics and deviation analysis
4. **Trade Flow**: Buy/sell pressure and volume analysis
5. **Market Impact**: Order size impact estimates

### Key Features
- **Real-time Toggle**: Start/stop live analysis
- **Instrument Selection**: NIFTY, BANKNIFTY, FINNIFTY support
- **Auto-refresh**: 2-second updates when analysis is active
- **Visual Indicators**: Color-coded signals and progress bars
- **Professional Layout**: Dark theme consistent with platform

### Signal Interpretation
- **Green**: Bullish/positive signals
- **Red**: Bearish/negative signals
- **Yellow**: Neutral/warning signals
- **Blue**: Information/neutral metrics

## Technical Implementation

### TypeScript Interfaces
```typescript
interface OBIData {
  instrument_token: number;
  timestamp: string;
  obi_levels: { L1: number; L2: number; L3: number; L4: number; L5: number; };
  obi_weighted: number;
  obi_momentum: number;
  obi_trend: number;
  obi_volatility: number;
  interpretation: string;
}

interface CompositeSignals {
  instrument_token: number;
  timestamp: string;
  liquidity_pressure: number;
  vwap_momentum: number;
  microstructure_signal: number;
  microstructure_bias: 'bullish' | 'bearish' | 'neutral';
  high_impact_warning: boolean;
  signal_strength: number;
  confidence: number;
  interpretation: string;
}
```

### State Management
- Real-time data fetching with auto-refresh
- Error handling and loading states
- Instrument and tab state management

### Performance Considerations
- Efficient data fetching with Promise.allSettled
- Optimized re-renders with useCallback
- Clean interval management

## Usage Instructions

### For Traders
1. Navigate to **Quant Dashboard → Microstructure** tab
2. Select desired instrument (NIFTY/BANKNIFTY/FINNIFTY)
3. Click **"Start Analysis"** for real-time monitoring
4. Monitor composite signals in **Overview** tab for quick decisions
5. Use specific tabs for detailed analysis:
   - **Order Book**: For market depth analysis
   - **VWAP**: For price level analysis
   - **Trade Flow**: For volume analysis
   - **Market Impact**: For order sizing

### Signal Guidance
- **Microstructure Signal > 0.3**: Bullish microstructure
- **Microstructure Signal < -0.3**: Bearish microstructure
- **High Impact Warning**: Exercise caution with large orders
- **VWAP Deviation > 1%**: Significant price premium/discount
- **Trade Imbalance > 0.6**: Strong directional pressure

## Benefits

### For Institutional Trading
- **Optimal Order Timing**: Identify best execution windows
- **Impact Minimization**: Estimate and reduce market impact
- **Liquidity Assessment**: Real-time liquidity condition monitoring
- **Price Discovery**: Advanced VWAP-based price analysis

### For Algorithmic Trading
- **Signal Generation**: High-frequency microstructure signals
- **Risk Management**: Real-time impact and liquidity warnings
- **Market Regime**: Microstructure-based regime detection
- **Execution Analytics**: Post-trade analysis capabilities

This component represents institutional-grade market microstructure analysis now available directly within the SimplAlgo platform's user interface.
