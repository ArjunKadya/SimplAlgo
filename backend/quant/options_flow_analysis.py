"""
Options Flow Analysis for Smart Money Detection
Detects unusual options activity and block trades for F&O
"""

import pandas as pd
from typing import List, Dict, Any

class OptionsFlowAnalyzer:
    """Detects unusual options activity and smart money flow"""
    def __init__(self):
        pass

    def detect_unusual_activity(self, options_data: pd.DataFrame) -> List[Dict[str, Any]]:
        """Detect large trades, volume spikes, and open interest changes"""
        signals = []
        # Volume spike detection
        avg_volume = options_data['volume'].rolling(20).mean()
        spike = options_data['volume'] > avg_volume * 2.5
        for idx in options_data[spike].index:
            signals.append({
                'type': 'VOLUME_SPIKE',
                'symbol': options_data.at[idx, 'symbol'],
                'strike': options_data.at[idx, 'strike'],
                'expiry': options_data.at[idx, 'expiry'],
                'volume': options_data.at[idx, 'volume'],
                'timestamp': options_data.at[idx, 'timestamp']
            })
        # Open interest change detection
        oi_change = options_data['open_interest'].pct_change().abs() > 0.25
        for idx in options_data[oi_change].index:
            signals.append({
                'type': 'OI_CHANGE',
                'symbol': options_data.at[idx, 'symbol'],
                'strike': options_data.at[idx, 'strike'],
                'expiry': options_data.at[idx, 'expiry'],
                'open_interest': options_data.at[idx, 'open_interest'],
                'timestamp': options_data.at[idx, 'timestamp']
            })
        # Large block trades
        block_trade = options_data['trade_size'] > options_data['trade_size'].rolling(20).mean() * 3
        for idx in options_data[block_trade].index:
            signals.append({
                'type': 'BLOCK_TRADE',
                'symbol': options_data.at[idx, 'symbol'],
                'strike': options_data.at[idx, 'strike'],
                'expiry': options_data.at[idx, 'expiry'],
                'trade_size': options_data.at[idx, 'trade_size'],
                'timestamp': options_data.at[idx, 'timestamp']
            })
        return signals
