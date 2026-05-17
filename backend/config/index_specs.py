"""
NIFTY/BANKNIFTY Index F&O Specifications

Contract details, trading characteristics, and market behavior patterns
for NIFTY and BANKNIFTY index futures and options.
"""

# Contract Details
NIFTY_SPECS = {
    'instrument': 'NIFTY',
    'exchange': 'NFO',
    'lot_size': 25,
    'tick_size': 0.05,
    'currency': 'INR',
    'expiry_cycle': {
        'futures': ['Current Month', 'Next Month', 'Next Quarter'],
        'options': ['Current Month', 'Next Month', 'Next Quarter']
    },
    'trading_hours': {
        'start': '09:15',
        'end': '15:30',
        'pre_open': '09:00-09:15'
    },
    'margin_requirement': {
        'futures': '10-15%',
        'options_buy': 'Premium + margin',
        'options_sell': 'SPAN + Exposure margin'
    }
}

BANKNIFTY_SPECS = {
    'instrument': 'BANKNIFTY', 
    'exchange': 'NFO',
    'lot_size': 15,
    'tick_size': 0.05,
    'currency': 'INR',
    'expiry_cycle': {
        'futures': ['Current Month', 'Next Month'],
        'options': ['Weekly', 'Monthly']  # Weekly on Thursdays
    },
    'trading_hours': {
        'start': '09:15',
        'end': '15:30', 
        'pre_open': '09:00-09:15'
    },
    'weekly_expiry': 'Thursday',
    'monthly_expiry': 'Last Thursday of month'
}

# Strike Price Intervals
STRIKE_INTERVALS = {
    'NIFTY': {
        'standard': 50,    # 50 point intervals
        'deep_otm': 100    # 100 point intervals for far strikes
    },
    'BANKNIFTY': {
        'standard': 100,   # 100 point intervals  
        'deep_otm': 500    # 500 point intervals for far strikes
    }
}

# Typical Option Chain Range
OPTION_RANGE = {
    'NIFTY': {
        'atm_range': 500,      # +/- 500 points from ATM
        'total_strikes': 50,   # Approx 50 strikes each side
        'liquid_range': 200    # Most liquid within +/- 200 points
    },
    'BANKNIFTY': {
        'atm_range': 1000,     # +/- 1000 points from ATM
        'total_strikes': 40,   # Approx 40 strikes each side  
        'liquid_range': 500    # Most liquid within +/- 500 points
    }
}

# Liquidity Patterns
LIQUIDITY_PROFILE = {
    'NIFTY': {
        'best_time': '09:30-11:00, 14:00-15:15',
        'avg_spread': '0.05-0.15',
        'volume_peak': 'First & last hour',
        'iv_patterns': 'Higher during market events'
    },
    'BANKNIFTY': {
        'best_time': '09:30-10:30, 14:30-15:15', 
        'avg_spread': '0.05-0.25',
        'volume_peak': 'First hour & expiry day',
        'iv_patterns': 'Volatile around banking events'
    }
}

# Margin Requirements (Approximate)
TYPICAL_MARGINS = {
    'NIFTY_FUTURES': {
        'span_margin': '12-15%',
        'exposure_margin': '3%',
        'total_margin': '15-18%'
    },
    'BANKNIFTY_FUTURES': {
        'span_margin': '15-20%', 
        'exposure_margin': '3%',
        'total_margin': '18-23%'
    },
    'OPTIONS_BUYING': {
        'margin': 'Premium amount only',
        'leverage': 'No additional margin required'
    }
}

# Index Correlation & Behavior
INDEX_CORRELATIONS = {
    'nifty_banknifty': 0.85,      # Strong positive correlation
    'nifty_vix': -0.75,           # Strong negative correlation
    'banknifty_vix': -0.70,       # Strong negative correlation
    'intraday_correlation': 0.90   # Very high during same trading session
}

# Volatility Characteristics
VOLATILITY_PATTERNS = {
    'NIFTY': {
        'avg_daily_range': '0.8-1.5%',
        'intraday_moves': '50-150 points',
        'high_vol_events': 'Budget, RBI policy, global events'
    },
    'BANKNIFTY': {
        'avg_daily_range': '1.2-2.5%',
        'intraday_moves': '200-800 points', 
        'high_vol_events': 'Banking results, RBI policy'
    }
}
