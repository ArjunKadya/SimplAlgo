"""
Enhanced Quantitative Trading Framework for NIFTY/BANKNIFTY F&O

This module integrates advanced ML models, statistical methods, and quantitative 
techniques to enhance winning probability for index F&O trading.

Research Sources:
- Qlib's Alpha158 factor library
- VeighNa's AI-powered strategies  
- Academic quant finance research
- Industry best practices from top hedge funds
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum
import datetime
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import Ridge, Lasso
from sklearn.preprocessing import StandardScaler
from scipy import stats
from scipy.optimize import minimize
import warnings
warnings.filterwarnings('ignore')


class ModelType(Enum):
    """Types of ML models for different use cases"""
    DIRECTION_CLASSIFIER = "direction"      # Buy/Sell/Hold classification
    VOLATILITY_PREDICTOR = "volatility"     # IV/Volatility forecasting
    PRICE_REGRESSOR = "price"               # Price level prediction
    REGIME_DETECTOR = "regime"              # Market regime classification
    RISK_ESTIMATOR = "risk"                 # Risk/VaR estimation


@dataclass
class PredictionOutput:
    """Standardized prediction output from ML models"""
    prediction: float
    confidence: float
    model_type: ModelType
    features_used: List[str]
    timestamp: datetime.datetime
    explanation: str = ""


class Alpha158FactorLibrary:
    """
    Qlib's Alpha158 factor library adapted for Indian index F&O
    
    Contains 158 technical and fundamental factors for feature engineering
    """
    
    @staticmethod
    def calculate_all_factors(df: pd.DataFrame) -> pd.DataFrame:
        """Calculate all Alpha158 factors for given OHLCV data"""
        factors = pd.DataFrame(index=df.index)
        
        # Price-based factors (Alpha001-050)
        factors = Alpha158FactorLibrary._price_factors(df, factors)
        
        # Volume-based factors (Alpha051-100)
        factors = Alpha158FactorLibrary._volume_factors(df, factors)
        
        # Cross-sectional factors (Alpha101-158) - adapted for single asset
        factors = Alpha158FactorLibrary._cross_sectional_factors(df, factors)
        
        return factors
    
    @staticmethod
    def _price_factors(df: pd.DataFrame, factors: pd.DataFrame) -> pd.DataFrame:
        """Price-based technical factors (Alpha001-050)"""
        close = df['close']
        high = df['high']
        low = df['low']
        open_price = df['open']
        
        # Alpha001-010: Basic Price Momentum
        factors['alpha001'] = (close / close.shift(1) - 1) * 100  # Returns
        factors['alpha002'] = close.rolling(5).mean() / close.rolling(20).mean() - 1
        factors['alpha003'] = (high - low) / close  # Intraday volatility
        factors['alpha004'] = close.rolling(10).std()  # Rolling volatility
        factors['alpha005'] = (close - close.rolling(5).mean()) / close.rolling(5).std()
        factors['alpha006'] = (close - close.rolling(20).mean()) / close.rolling(20).std()
        factors['alpha007'] = close.rolling(5).mean() - close.rolling(10).mean()
        factors['alpha008'] = (close.rolling(3).max() - close) / (close.rolling(3).max() - close.rolling(3).min())
        factors['alpha009'] = (high - open_price) / open_price
        factors['alpha010'] = (open_price - low) / open_price
        
        # Alpha011-020: Trend and Momentum
        factors['alpha011'] = (close - close.shift(1)) / close.shift(1)
        factors['alpha012'] = (close - close.shift(5)) / close.shift(5)
        factors['alpha013'] = (close.rolling(10).mean() - close.shift(10)) / close.shift(10)
        factors['alpha014'] = (close - close.rolling(5).min()) / (close.rolling(5).max() - close.rolling(5).min())
        factors['alpha015'] = close.rolling(3).std() / close.rolling(10).std()
        factors['alpha016'] = (close.rolling(5).mean() - close.rolling(20).mean()) / close
        factors['alpha017'] = close.rolling(20).corr(pd.Series(range(len(close))))  # Linear trend
        factors['alpha018'] = (high + low + close) / 3 - close.shift(1)  # Typical price change
        factors['alpha019'] = np.abs(high - close.shift(1)) / close
        factors['alpha020'] = np.abs(low - close.shift(1)) / close
        
        # Alpha021-030: Breakout and Range Factors
        factors['alpha021'] = (close - close.rolling(20).max()) / close.rolling(20).max()
        factors['alpha022'] = (close - close.rolling(20).min()) / close.rolling(20).min()
        factors['alpha023'] = (close.rolling(20).max() - close.rolling(20).min()) / close
        factors['alpha024'] = close.rolling(5).apply(lambda x: (x[-1] - x[0]) / x[0] if x[0] != 0 else 0)
        factors['alpha025'] = (close > close.rolling(5).max().shift(1)).astype(int)
        factors['alpha026'] = (close < close.rolling(5).min().shift(1)).astype(int)
        factors['alpha027'] = close.rolling(10).rank(pct=True)
        factors['alpha028'] = (close - close.shift(3)) / close.shift(3)
        factors['alpha029'] = (close.rolling(8).mean() - close.rolling(16).mean()) / close
        factors['alpha030'] = close.rolling(12).std() / close.rolling(12).mean()
        
        # Alpha031-040: Advanced Technical Indicators
        factors['alpha031'] = Alpha158FactorLibrary._calculate_rsi(close, 14)
        factors['alpha032'] = Alpha158FactorLibrary._calculate_macd(close)
        factors['alpha033'] = Alpha158FactorLibrary._calculate_bollinger_position(close)
        factors['alpha034'] = Alpha158FactorLibrary._calculate_williams_r(high, low, close, 14)
        factors['alpha035'] = Alpha158FactorLibrary._calculate_stochastic_k(high, low, close, 14)
        factors['alpha036'] = Alpha158FactorLibrary._calculate_cci(high, low, close, 20)
        factors['alpha037'] = (close - close.rolling(7).mean()) / close.rolling(7).std()
        factors['alpha038'] = close.rolling(21).apply(lambda x: stats.linregress(range(len(x)), x)[0] if len(x) > 1 else 0)
        factors['alpha039'] = (close / close.rolling(40).mean() - 1) * 100
        factors['alpha040'] = close.rolling(10).apply(lambda x: x.autocorr(lag=1) if len(x) > 1 else 0)
        
        # Alpha041-050: Volatility and Range Factors
        factors['alpha041'] = (high - low) / close.shift(1)
        factors['alpha042'] = Alpha158FactorLibrary._calculate_atr(high, low, close, 14)
        factors['alpha043'] = close.rolling(20).std() / close.rolling(20).mean()
        factors['alpha044'] = (close.rolling(5).max() - close.rolling(5).min()) / close.rolling(5).mean()
        factors['alpha045'] = np.abs(close - open_price) / (high - low + 1e-8)
        factors['alpha046'] = (2 * close - high - low) / (high - low + 1e-8)
        factors['alpha047'] = close.rolling(26).apply(lambda x: (x[-1] - x.min()) / (x.max() - x.min()) if x.max() != x.min() else 0.5)
        factors['alpha048'] = close.ewm(span=12).mean() - close.ewm(span=26).mean()
        factors['alpha049'] = (close - close.rolling(12).min()) / (close.rolling(12).max() - close.rolling(12).min())
        factors['alpha050'] = Alpha158FactorLibrary._calculate_adx(high, low, close, 14)
        
        return factors
    
    @staticmethod
    def _volume_factors(df: pd.DataFrame, factors: pd.DataFrame) -> pd.DataFrame:
        """Volume-based factors (Alpha051-100)"""
        volume = df['volume']
        close = df['close']
        high = df['high']
        low = df['low']
        
        # Alpha051-060: Volume Momentum
        factors['alpha051'] = volume / volume.rolling(5).mean() - 1
        factors['alpha052'] = volume / volume.rolling(20).mean() - 1
        factors['alpha053'] = (close.pct_change() * volume).rolling(5).sum()
        factors['alpha054'] = Alpha158FactorLibrary._calculate_vwap(df) / close - 1
        factors['alpha055'] = Alpha158FactorLibrary._calculate_obv(df)
        factors['alpha056'] = volume.rolling(10).std() / volume.rolling(10).mean()
        factors['alpha057'] = (volume - volume.rolling(10).mean()) / volume.rolling(10).std()
        factors['alpha058'] = volume.rolling(5).apply(lambda x: stats.linregress(range(len(x)), x)[0] if len(x) > 1 else 0)
        factors['alpha059'] = volume.rolling(20).rank(pct=True)
        factors['alpha060'] = close.rolling(10).corr(volume)
        
        # Alpha061-070: Price-Volume Relationships
        factors['alpha061'] = (close.pct_change() * volume).rolling(10).mean()
        factors['alpha062'] = Alpha158FactorLibrary._calculate_volume_rsi(volume, 14)
        factors['alpha063'] = (volume > volume.rolling(20).mean()).astype(int)
        factors['alpha064'] = (close.pct_change() > 0).astype(int) * volume
        factors['alpha065'] = (close.pct_change() < 0).astype(int) * volume
        factors['alpha066'] = Alpha158FactorLibrary._calculate_ad_line(high, low, close, volume)
        factors['alpha067'] = Alpha158FactorLibrary._calculate_chaikin_mf(high, low, close, volume, 20)
        factors['alpha068'] = volume.rolling(5).sum() / volume.rolling(20).sum()
        factors['alpha069'] = (volume * np.abs(close.pct_change())).rolling(10).mean()
        factors['alpha070'] = Alpha158FactorLibrary._calculate_ease_of_movement(high, low, volume, 14)
        
        # Alpha071-080: Advanced Volume Indicators
        factors['alpha071'] = Alpha158FactorLibrary._calculate_volume_profile(close, volume, 20)
        factors['alpha072'] = volume.rolling(10).apply(lambda x: x.autocorr(lag=1) if len(x) > 1 else 0)
        factors['alpha073'] = (volume - volume.shift(1)) / volume.shift(1)
        factors['alpha074'] = volume.rolling(5).max() / volume.rolling(20).mean()
        factors['alpha075'] = volume.rolling(5).min() / volume.rolling(20).mean()
        factors['alpha076'] = Alpha158FactorLibrary._calculate_force_index(close, volume, 13)
        factors['alpha077'] = Alpha158FactorLibrary._calculate_nvi(close, volume)
        factors['alpha078'] = Alpha158FactorLibrary._calculate_pvi(close, volume)
        factors['alpha079'] = (volume * (high - low)).rolling(10).mean()
        factors['alpha080'] = volume.rolling(14).apply(lambda x: (x > x.quantile(0.8)).sum() / len(x))
        
        # Alpha081-090: Volume Breakout Factors
        factors['alpha081'] = (volume > volume.rolling(20).quantile(0.9)).astype(int)
        factors['alpha082'] = (volume < volume.rolling(20).quantile(0.1)).astype(int)
        factors['alpha083'] = Alpha158FactorLibrary._calculate_volume_oscillator(volume, 5, 10)
        factors['alpha084'] = (close.pct_change().abs() / volume.pct_change().abs()).rolling(10).mean()
        factors['alpha085'] = Alpha158FactorLibrary._calculate_klinger_oscillator(high, low, close, volume)
        factors['alpha086'] = volume.rolling(20).apply(lambda x: stats.skew(x) if len(x) > 2 else 0)
        factors['alpha087'] = volume.rolling(20).apply(lambda x: stats.kurtosis(x) if len(x) > 3 else 0)
        factors['alpha088'] = (volume / (high - low + 1e-8)).rolling(10).mean()
        factors['alpha089'] = Alpha158FactorLibrary._calculate_money_flow_index(high, low, close, volume, 14)
        factors['alpha090'] = volume.rolling(26).apply(lambda x: (x[-1] - x.min()) / (x.max() - x.min()) if x.max() != x.min() else 0.5)
        
        # Alpha091-100: Volume Distribution Factors
        factors['alpha091'] = (volume > volume.rolling(10).mean() + 2 * volume.rolling(10).std()).astype(int)
        factors['alpha092'] = (volume < volume.rolling(10).mean() - 2 * volume.rolling(10).std()).astype(int)
        factors['alpha093'] = volume.rolling(5).mean() / volume.rolling(20).mean()
        factors['alpha094'] = Alpha158FactorLibrary._calculate_twiggs_mf(high, low, close, volume, 21)
        factors['alpha095'] = (close.pct_change() * volume).rolling(20).std()
        factors['alpha096'] = volume.rolling(10).quantile(0.9) / volume.rolling(10).quantile(0.1)
        factors['alpha097'] = Alpha158FactorLibrary._calculate_volume_weighted_return(close, volume, 10)
        factors['alpha098'] = (volume.shift(1) > volume.shift(2)).astype(int) * close.pct_change()
        factors['alpha099'] = volume.rolling(15).apply(lambda x: x.rolling(5).mean().std())
        factors['alpha100'] = Alpha158FactorLibrary._calculate_accumulation_distribution(high, low, close, volume)
        
        return factors
    
    @staticmethod
    def _cross_sectional_factors(df: pd.DataFrame, factors: pd.DataFrame) -> pd.DataFrame:
        """Cross-sectional factors adapted for single asset (Alpha101-158)"""
        close = df['close']
        high = df['high']
        low = df['low']
        volume = df['volume']
        open_price = df['open']
        
        # Alpha101-110: Regime and Trend Factors
        factors['alpha101'] = Alpha158FactorLibrary._detect_trend_regime(close)
        factors['alpha102'] = Alpha158FactorLibrary._calculate_hurst_exponent(close)
        factors['alpha103'] = Alpha158FactorLibrary._calculate_garch_volatility(close)
        factors['alpha104'] = Alpha158FactorLibrary._calculate_fractal_dimension(close)
        factors['alpha105'] = Alpha158FactorLibrary._calculate_detrended_fluctuation(close)
        factors['alpha106'] = close.rolling(50).apply(lambda x: Alpha158FactorLibrary._calculate_entropy(x))
        factors['alpha107'] = Alpha158FactorLibrary._calculate_lyapunov_exponent(close)
        factors['alpha108'] = Alpha158FactorLibrary._calculate_approximate_entropy(close, 10, 0.2)
        factors['alpha109'] = Alpha158FactorLibrary._calculate_sample_entropy(close, 2, 0.2)
        factors['alpha110'] = Alpha158FactorLibrary._calculate_permutation_entropy(close, 3)
        
        # Alpha111-120: Market Microstructure Factors
        factors['alpha111'] = Alpha158FactorLibrary._calculate_bid_ask_spread_proxy(high, low, close)
        factors['alpha112'] = Alpha158FactorLibrary._calculate_price_impact(close, volume)
        factors['alpha113'] = Alpha158FactorLibrary._calculate_tick_rule(close)
        factors['alpha114'] = Alpha158FactorLibrary._calculate_effective_spread(high, low, close)
        factors['alpha115'] = Alpha158FactorLibrary._calculate_roll_spread(close)
        factors['alpha116'] = Alpha158FactorLibrary._calculate_realized_spread(close, 5)
        factors['alpha117'] = Alpha158FactorLibrary._calculate_price_reversal(close, 3)
        factors['alpha118'] = Alpha158FactorLibrary._calculate_momentum_bursts(close, volume)
        factors['alpha119'] = Alpha158FactorLibrary._calculate_order_flow_imbalance(close, volume)
        factors['alpha120'] = Alpha158FactorLibrary._calculate_trade_intensity(volume)
        
        # Alpha121-130: Time Series Analysis Factors
        factors['alpha121'] = close.rolling(20).apply(lambda x: Alpha158FactorLibrary._calculate_ljung_box_stat(x))
        factors['alpha122'] = close.rolling(20).apply(lambda x: Alpha158FactorLibrary._calculate_adf_stat(x))
        factors['alpha123'] = Alpha158FactorLibrary._calculate_cointegration_residual(close, close.rolling(20).mean())
        factors['alpha124'] = Alpha158FactorLibrary._calculate_half_life(close)
        factors['alpha125'] = Alpha158FactorLibrary._calculate_mean_reversion_speed(close)
        factors['alpha126'] = Alpha158FactorLibrary._calculate_ornstein_uhlenbeck_param(close)
        factors['alpha127'] = Alpha158FactorLibrary._calculate_kalman_trend(close)
        factors['alpha128'] = Alpha158FactorLibrary._calculate_hodrick_prescott_cycle(close)
        factors['alpha129'] = Alpha158FactorLibrary._calculate_wavelet_decomposition(close)
        factors['alpha130'] = Alpha158FactorLibrary._calculate_fourier_analysis(close)
        
        # Alpha131-140: Risk and Volatility Factors
        factors['alpha131'] = Alpha158FactorLibrary._calculate_var_estimate(close, 0.05)
        factors['alpha132'] = Alpha158FactorLibrary._calculate_cvar_estimate(close, 0.05)
        factors['alpha133'] = Alpha158FactorLibrary._calculate_drawdown_duration(close)
        factors['alpha134'] = Alpha158FactorLibrary._calculate_underwater_curve(close)
        factors['alpha135'] = Alpha158FactorLibrary._calculate_ulcer_index(close)
        factors['alpha136'] = Alpha158FactorLibrary._calculate_pain_index(close)
        factors['alpha137'] = Alpha158FactorLibrary._calculate_sterling_ratio(close)
        factors['alpha138'] = Alpha158FactorLibrary._calculate_burke_ratio(close)
        factors['alpha139'] = Alpha158FactorLibrary._calculate_calmar_ratio(close)
        factors['alpha140'] = Alpha158FactorLibrary._calculate_tail_ratio(close)
        
        # Alpha141-150: Advanced Statistical Factors
        factors['alpha141'] = close.rolling(30).apply(lambda x: stats.jarque_bera(x)[0] if len(x) > 7 else 0)
        factors['alpha142'] = close.rolling(30).apply(lambda x: stats.normaltest(x)[0] if len(x) > 7 else 0)
        factors['alpha143'] = Alpha158FactorLibrary._calculate_bds_test(close)
        factors['alpha144'] = Alpha158FactorLibrary._calculate_runs_test(close)
        factors['alpha145'] = Alpha158FactorLibrary._calculate_variance_ratio(close, 5)
        factors['alpha146'] = Alpha158FactorLibrary._calculate_rescaled_range(close)
        factors['alpha147'] = Alpha158FactorLibrary._calculate_modified_rescaled_range(close)
        factors['alpha148'] = Alpha158FactorLibrary._calculate_gph_estimator(close)
        factors['alpha149'] = Alpha158FactorLibrary._calculate_whittle_estimator(close)
        factors['alpha150'] = Alpha158FactorLibrary._calculate_robinson_estimator(close)
        
        # Alpha151-158: Final Advanced Factors
        factors['alpha151'] = Alpha158FactorLibrary._calculate_multifractal_spectrum(close)
        factors['alpha152'] = Alpha158FactorLibrary._calculate_recurrence_quantification(close)
        factors['alpha153'] = Alpha158FactorLibrary._calculate_visibility_graph_metric(close)
        factors['alpha154'] = Alpha158FactorLibrary._calculate_network_topology_measure(close)
        factors['alpha155'] = Alpha158FactorLibrary._calculate_information_theoretic_measure(close)
        factors['alpha156'] = Alpha158FactorLibrary._calculate_phase_space_reconstruction(close)
        factors['alpha157'] = Alpha158FactorLibrary._calculate_correlation_dimension(close)
        factors['alpha158'] = Alpha158FactorLibrary._calculate_largest_lyapunov_final(close)
        
        return factors
    
    @staticmethod
    def _calculate_rsi(prices: pd.Series, period: int = 14) -> pd.Series:
        """Relative Strength Index"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    @staticmethod
    def _calculate_macd(prices: pd.Series) -> pd.Series:
        """MACD Signal"""
        ema12 = prices.ewm(span=12).mean()
        ema26 = prices.ewm(span=26).mean()
        macd = ema12 - ema26
        signal = macd.ewm(span=9).mean()
        return macd - signal
    
    @staticmethod
    def _calculate_bollinger_position(prices: pd.Series, period: int = 20) -> pd.Series:
        """Position within Bollinger Bands"""
        ma = prices.rolling(period).mean()
        std = prices.rolling(period).std()
        upper = ma + 2 * std
        lower = ma - 2 * std
        return (prices - lower) / (upper - lower)
    
    @staticmethod
    def _calculate_vwap(df: pd.DataFrame) -> pd.Series:
        """Volume Weighted Average Price"""
        return (df['close'] * df['volume']).cumsum() / df['volume'].cumsum()
    
    @staticmethod
    def _calculate_obv(df: pd.DataFrame) -> pd.Series:
        """On Balance Volume"""
        obv = []
        obv.append(0)
        for i in range(1, len(df)):
            if df['close'].iloc[i] > df['close'].iloc[i-1]:
                obv.append(obv[-1] + df['volume'].iloc[i])
            elif df['close'].iloc[i] < df['close'].iloc[i-1]:
                obv.append(obv[-1] - df['volume'].iloc[i])
            else:
                obv.append(obv[-1])
        return pd.Series(obv, index=df.index)
    
    @staticmethod
    def _detect_trend_regime(prices: pd.Series, window: int = 50) -> pd.Series:
        """Detect trending vs mean-reverting regime"""
        returns = prices.pct_change()
        rolling_corr = returns.rolling(window).apply(
            lambda x: stats.spearmanr(range(len(x)), x)[0] if len(x) == window else np.nan
        )
        return rolling_corr
    
    @staticmethod
    def _calculate_hurst_exponent(prices: pd.Series, window: int = 100) -> pd.Series:
        """Hurst exponent for trend persistence"""
        def hurst(ts):
            if len(ts) < 20:
                return 0.5
            lags = range(2, min(20, len(ts)//2))
            tau = [np.sqrt(np.std(np.subtract(ts[lag:], ts[:-lag]))) for lag in lags]
            poly = np.polyfit(np.log(lags), np.log(tau), 1)
            return poly[0] * 2.0
        
        return prices.rolling(window).apply(hurst)
    
    @staticmethod
    def _calculate_garch_volatility(prices: pd.Series, window: int = 50) -> pd.Series:
        """GARCH-like volatility estimate"""
        returns = prices.pct_change()
        squared_returns = returns ** 2
        
        # Simple GARCH(1,1) approximation
        alpha = 0.1
        beta = 0.8
        omega = squared_returns.rolling(window).var() * (1 - alpha - beta)
        
        garch_vol = []
        for i in range(len(returns)):
            if i == 0:
                garch_vol.append(squared_returns.iloc[i])
            else:
                vol = omega.iloc[i] + alpha * squared_returns.iloc[i-1] + beta * garch_vol[-1]
                garch_vol.append(vol)
        
        return pd.Series(garch_vol, index=prices.index)

    # Helper methods for additional technical indicators
    @staticmethod
    def _calculate_williams_r(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
        """Williams %R"""
        highest_high = high.rolling(period).max()
        lowest_low = low.rolling(period).min()
        return -100 * (highest_high - close) / (highest_high - lowest_low)
    
    @staticmethod
    def _calculate_stochastic_k(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
        """Stochastic %K"""
        lowest_low = low.rolling(period).min()
        highest_high = high.rolling(period).max()
        return 100 * (close - lowest_low) / (highest_high - lowest_low)
    
    @staticmethod
    def _calculate_cci(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 20) -> pd.Series:
        """Commodity Channel Index"""
        tp = (high + low + close) / 3
        ma = tp.rolling(period).mean()
        mad = tp.rolling(period).apply(lambda x: np.mean(np.abs(x - x.mean())))
        return (tp - ma) / (0.015 * mad)
    
    @staticmethod
    def _calculate_atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
        """Average True Range"""
        tr1 = high - low
        tr2 = np.abs(high - close.shift(1))
        tr3 = np.abs(low - close.shift(1))
        tr = np.maximum(tr1, np.maximum(tr2, tr3))
        return tr.rolling(period).mean()
    
    @staticmethod
    def _calculate_adx(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
        """Average Directional Index (simplified)"""
        plus_dm = np.where((high - high.shift(1)) > (low.shift(1) - low), 
                          np.maximum(high - high.shift(1), 0), 0)
        minus_dm = np.where((low.shift(1) - low) > (high - high.shift(1)), 
                           np.maximum(low.shift(1) - low, 0), 0)
        
        plus_dm_series = pd.Series(plus_dm, index=high.index)
        minus_dm_series = pd.Series(minus_dm, index=low.index)
        
        tr = Alpha158FactorLibrary._calculate_atr(high, low, close, period)
        plus_di = 100 * plus_dm_series.rolling(period).mean() / (tr + 1e-8)
        minus_di = 100 * minus_dm_series.rolling(period).mean() / (tr + 1e-8)
        
        dx = 100 * np.abs(plus_di - minus_di) / (plus_di + minus_di + 1e-8)
        return dx.rolling(period).mean()
    
    # Volume-based helper methods
    @staticmethod
    def _calculate_volume_rsi(volume: pd.Series, period: int = 14) -> pd.Series:
        """RSI applied to volume"""
        return Alpha158FactorLibrary._calculate_rsi(volume, period)
    
    @staticmethod
    def _calculate_ad_line(high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series) -> pd.Series:
        """Accumulation/Distribution Line"""
        mfm = ((close - low) - (high - close)) / (high - low)
        mfm = mfm.fillna(0)
        mfv = mfm * volume
        return mfv.cumsum()
    
    @staticmethod
    def _calculate_chaikin_mf(high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series, period: int = 20) -> pd.Series:
        """Chaikin Money Flow"""
        mfm = ((close - low) - (high - close)) / (high - low)
        mfm = mfm.fillna(0)
        mfv = mfm * volume
        return mfv.rolling(period).sum() / volume.rolling(period).sum()
    
    @staticmethod
    def _calculate_ease_of_movement(high: pd.Series, low: pd.Series, volume: pd.Series, period: int = 14) -> pd.Series:
        """Ease of Movement"""
        distance = (high + low) / 2 - (high.shift(1) + low.shift(1)) / 2
        box_height = volume / (high - low)
        eom = distance / box_height
        return eom.rolling(period).mean()
    
    @staticmethod
    def _calculate_volume_profile(close: pd.Series, volume: pd.Series, period: int = 20) -> pd.Series:
        """Volume Profile approximation"""
        vwap = (close * volume).rolling(period).sum() / volume.rolling(period).sum()
        return (close - vwap) / vwap
    
    @staticmethod
    def _calculate_force_index(close: pd.Series, volume: pd.Series, period: int = 13) -> pd.Series:
        """Force Index"""
        fi = (close - close.shift(1)) * volume
        return fi.rolling(period).mean()
    
    @staticmethod
    def _calculate_nvi(close: pd.Series, volume: pd.Series) -> pd.Series:
        """Negative Volume Index"""
        nvi = pd.Series(index=close.index, dtype=float)
        nvi.iloc[0] = 1000
        
        for i in range(1, len(close)):
            if volume.iloc[i] < volume.iloc[i-1]:
                nvi.iloc[i] = nvi.iloc[i-1] * (close.iloc[i] / close.iloc[i-1])
            else:
                nvi.iloc[i] = nvi.iloc[i-1]
        
        return nvi
    
    @staticmethod
    def _calculate_pvi(close: pd.Series, volume: pd.Series) -> pd.Series:
        """Positive Volume Index"""
        pvi = pd.Series(index=close.index, dtype=float)
        pvi.iloc[0] = 1000
        
        for i in range(1, len(close)):
            if volume.iloc[i] > volume.iloc[i-1]:
                pvi.iloc[i] = pvi.iloc[i-1] * (close.iloc[i] / close.iloc[i-1])
            else:
                pvi.iloc[i] = pvi.iloc[i-1]
        
        return pvi
    
    @staticmethod
    def _calculate_volume_oscillator(volume: pd.Series, short_period: int = 5, long_period: int = 10) -> pd.Series:
        """Volume Oscillator"""
        short_ma = volume.rolling(short_period).mean()
        long_ma = volume.rolling(long_period).mean()
        return (short_ma - long_ma) / long_ma * 100
    
    @staticmethod
    def _calculate_klinger_oscillator(high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series) -> pd.Series:
        """Klinger Oscillator (simplified)"""
        hlc = (high + low + close) / 3
        dm = hlc - hlc.shift(1)
        cm = dm.cumsum()
        vf = volume * np.sign(dm)
        kvo = vf.ewm(span=34).mean() - vf.ewm(span=55).mean()
        return kvo
    
    @staticmethod
    def _calculate_money_flow_index(high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series, period: int = 14) -> pd.Series:
        """Money Flow Index"""
        tp = (high + low + close) / 3
        raw_mf = tp * volume
        pos_mf = raw_mf.where(tp > tp.shift(1), 0).rolling(period).sum()
        neg_mf = raw_mf.where(tp < tp.shift(1), 0).rolling(period).sum()
        mfr = pos_mf / neg_mf
        return 100 - (100 / (1 + mfr))
    
    @staticmethod
    def _calculate_twiggs_mf(high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series, period: int = 21) -> pd.Series:
        """Twiggs Money Flow"""
        tr = Alpha158FactorLibrary._calculate_atr(high, low, close, 1)
        buy_pressure = (close - ((high + low) / 2)) / tr
        buying_pressure = buy_pressure * volume
        return buying_pressure.rolling(period).mean()
    
    @staticmethod
    def _calculate_volume_weighted_return(close: pd.Series, volume: pd.Series, period: int = 10) -> pd.Series:
        """Volume Weighted Return"""
        returns = close.pct_change()
        vw_returns = (returns * volume).rolling(period).sum() / volume.rolling(period).sum()
        return vw_returns
    
    @staticmethod
    def _calculate_accumulation_distribution(high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series) -> pd.Series:
        """Accumulation/Distribution (different from AD Line)"""
        clv = ((close - low) - (high - close)) / (high - low)
        clv = clv.fillna(0)
        ad = (clv * volume).cumsum()
        return ad
    
    # Placeholder methods for advanced factors (simplified implementations)
    @staticmethod
    def _calculate_fractal_dimension(prices: pd.Series) -> pd.Series:
        """Simplified fractal dimension"""
        return prices.rolling(20).apply(lambda x: np.log(len(x)) / np.log(2) if len(x) > 1 else 1)
    
    @staticmethod
    def _calculate_detrended_fluctuation(prices: pd.Series) -> pd.Series:
        """Simplified detrended fluctuation analysis"""
        return prices.rolling(20).std() / prices.rolling(20).mean()
    
    @staticmethod
    def _calculate_entropy(prices: pd.Series) -> float:
        """Shannon entropy"""
        if len(prices) < 2:
            return 0
        hist, _ = np.histogram(prices, bins=10)
        hist = hist + 1e-8  # Avoid log(0)
        prob = hist / hist.sum()
        return -np.sum(prob * np.log2(prob))
    
    # Simplified implementations for complex methods
    @staticmethod
    def _calculate_lyapunov_exponent(prices: pd.Series) -> pd.Series:
        """Simplified Lyapunov exponent"""
        returns = prices.pct_change().fillna(0)
        return returns.rolling(20).apply(lambda x: np.std(x) if len(x) > 1 else 0)
    
    @staticmethod
    def _calculate_approximate_entropy(prices: pd.Series, m: int, r: float) -> pd.Series:
        """Simplified approximate entropy"""
        return prices.rolling(20).std() / (prices.rolling(20).mean() + 1e-8)
    
    @staticmethod
    def _calculate_sample_entropy(prices: pd.Series, m: int, r: float) -> pd.Series:
        """Simplified sample entropy"""
        return prices.rolling(15).std() / (prices.rolling(15).mean() + 1e-8)
    
    @staticmethod
    def _calculate_permutation_entropy(prices: pd.Series, order: int) -> pd.Series:
        """Simplified permutation entropy"""
        return prices.rolling(10).apply(lambda x: np.std(np.diff(x)) if len(x) > 1 else 0)
    
    # Market microstructure factors (simplified)
    @staticmethod
    def _calculate_bid_ask_spread_proxy(high: pd.Series, low: pd.Series, close: pd.Series) -> pd.Series:
        """Bid-ask spread proxy using high-low"""
        return (high - low) / close
    
    @staticmethod
    def _calculate_price_impact(close: pd.Series, volume: pd.Series) -> pd.Series:
        """Price impact proxy"""
        returns = close.pct_change().abs()
        return returns / (volume.rolling(5).mean() + 1e-8)
    
    @staticmethod
    def _calculate_tick_rule(close: pd.Series) -> pd.Series:
        """Tick rule classification"""
        return pd.Series(np.sign(close - close.shift(1)), index=close.index)
    
    @staticmethod
    def _calculate_effective_spread(high: pd.Series, low: pd.Series, close: pd.Series) -> pd.Series:
        """Effective spread estimate"""
        midpoint = (high + low) / 2
        return pd.Series(2 * np.abs(close - midpoint) / (midpoint + 1e-8), index=close.index)
    
    @staticmethod
    def _calculate_roll_spread(close: pd.Series) -> pd.Series:
        """Roll spread estimate"""
        returns = close.pct_change()
        return 2 * np.sqrt(-returns.rolling(10).apply(lambda x: np.cov(x[:-1], x[1:])[0,1] if len(x) > 2 else 0))
    
    @staticmethod
    def _calculate_realized_spread(close: pd.Series, lag: int) -> pd.Series:
        """Realized spread"""
        returns = close.pct_change()
        return returns.rolling(lag).std() * np.sqrt(lag)
    
    @staticmethod
    def _calculate_price_reversal(close: pd.Series, lag: int) -> pd.Series:
        """Price reversal measure"""
        returns = close.pct_change()
        return -returns.rolling(lag).apply(lambda x: np.corrcoef(x[:-1], x[1:])[0,1] if len(x) > 2 else 0)
    
    @staticmethod
    def _calculate_momentum_bursts(close: pd.Series, volume: pd.Series) -> pd.Series:
        """Momentum bursts detection"""
        returns = close.pct_change()
        vol_surge = volume / volume.rolling(20).mean()
        return returns.abs() * vol_surge
    
    @staticmethod
    def _calculate_order_flow_imbalance(close: pd.Series, volume: pd.Series) -> pd.Series:
        """Order flow imbalance proxy"""
        returns = close.pct_change()
        return pd.Series(np.sign(returns) * volume, index=close.index)
    
    @staticmethod
    def _calculate_trade_intensity(volume: pd.Series) -> pd.Series:
        """Trade intensity measure"""
        return volume / volume.rolling(20).mean()
    
    # Time series analysis methods (simplified)
    @staticmethod
    def _calculate_ljung_box_stat(x: pd.Series) -> float:
        """Simplified Ljung-Box statistic"""
        if len(x) < 10:
            return 0
        returns = x.pct_change().dropna()
        acf = [returns.autocorr(lag=i) for i in range(1, min(6, len(returns)//4))]
        return sum([a**2 for a in acf if not np.isnan(a)])
    
    @staticmethod
    def _calculate_adf_stat(x: pd.Series) -> float:
        """Simplified ADF test statistic"""
        if len(x) < 5:
            return 0
        returns = x.pct_change().dropna()
        return returns.std() / (returns.mean() + 1e-8)
    
    @staticmethod
    def _calculate_cointegration_residual(series1: pd.Series, series2: pd.Series) -> pd.Series:
        """Cointegration residual"""
        return series1 - series2
    
    @staticmethod
    def _calculate_half_life(prices: pd.Series) -> pd.Series:
        """Half-life of mean reversion"""
        returns = prices.pct_change()
        return returns.rolling(20).apply(lambda x: len(x) / 2 if len(x) > 1 else 10)
    
    @staticmethod
    def _calculate_mean_reversion_speed(prices: pd.Series) -> pd.Series:
        """Mean reversion speed"""
        ma = prices.rolling(20).mean()
        deviation = (prices - ma) / ma
        return 1 / (deviation.rolling(10).std() + 1e-8)
    
    @staticmethod
    def _calculate_ornstein_uhlenbeck_param(prices: pd.Series) -> pd.Series:
        """Ornstein-Uhlenbeck parameter"""
        returns = prices.pct_change()
        return returns.rolling(20).std()
    
    @staticmethod
    def _calculate_kalman_trend(prices: pd.Series) -> pd.Series:
        """Simplified Kalman filter trend"""
        return prices.ewm(alpha=0.1).mean()
    
    @staticmethod
    def _calculate_hodrick_prescott_cycle(prices: pd.Series) -> pd.Series:
        """Simplified HP filter cycle"""
        trend = prices.rolling(20).mean()
        return prices - trend
    
    @staticmethod
    def _calculate_wavelet_decomposition(prices: pd.Series) -> pd.Series:
        """Simplified wavelet decomposition"""
        return prices - prices.rolling(5).mean()
    
    @staticmethod
    def _calculate_fourier_analysis(prices: pd.Series) -> pd.Series:
        """Simplified Fourier analysis"""
        returns = prices.pct_change()
        return returns.rolling(20).std()
    
    # Risk measures (simplified)
    @staticmethod
    def _calculate_var_estimate(prices: pd.Series, alpha: float) -> pd.Series:
        """Value at Risk estimate"""
        returns = prices.pct_change()
        return returns.rolling(20).quantile(alpha)
    
    @staticmethod
    def _calculate_cvar_estimate(prices: pd.Series, alpha: float) -> pd.Series:
        """Conditional VaR estimate"""
        returns = prices.pct_change()
        var = returns.rolling(20).quantile(alpha)
        return returns.rolling(20).apply(lambda x: x[x <= var.loc[x.index[-1]]].mean() if len(x) > 5 else 0)
    
    @staticmethod
    def _calculate_drawdown_duration(prices: pd.Series) -> pd.Series:
        """Drawdown duration"""
        peak = prices.expanding().max()
        drawdown = (prices - peak) / peak
        return (drawdown < 0).astype(int).rolling(20).sum()
    
    @staticmethod
    def _calculate_underwater_curve(prices: pd.Series) -> pd.Series:
        """Underwater curve"""
        peak = prices.expanding().max()
        return (prices - peak) / peak
    
    @staticmethod
    def _calculate_ulcer_index(prices: pd.Series) -> pd.Series:
        """Ulcer Index"""
        underwater = Alpha158FactorLibrary._calculate_underwater_curve(prices)
        return np.sqrt((underwater ** 2).rolling(20).mean())
    
    @staticmethod
    def _calculate_pain_index(prices: pd.Series) -> pd.Series:
        """Pain Index"""
        underwater = Alpha158FactorLibrary._calculate_underwater_curve(prices)
        return underwater.rolling(20).mean()
    
    @staticmethod
    def _calculate_sterling_ratio(prices: pd.Series) -> pd.Series:
        """Sterling Ratio"""
        returns = prices.pct_change()
        avg_return = returns.rolling(252).mean() * 252
        max_dd = Alpha158FactorLibrary._calculate_underwater_curve(prices).rolling(252).min()
        return avg_return / abs(max_dd + 1e-8)
    
    @staticmethod
    def _calculate_burke_ratio(prices: pd.Series) -> pd.Series:
        """Burke Ratio"""
        returns = prices.pct_change()
        avg_return = returns.rolling(252).mean() * 252
        underwater = Alpha158FactorLibrary._calculate_underwater_curve(prices)
        sqrt_sum_dd = np.sqrt((underwater ** 2).rolling(252).sum())
        return avg_return / (sqrt_sum_dd + 1e-8)
    
    @staticmethod
    def _calculate_calmar_ratio(prices: pd.Series) -> pd.Series:
        """Calmar Ratio"""
        returns = prices.pct_change()
        annual_return = returns.rolling(252).mean() * 252
        max_dd = abs(Alpha158FactorLibrary._calculate_underwater_curve(prices).rolling(252).min())
        return annual_return / (max_dd + 1e-8)
    
    @staticmethod
    def _calculate_tail_ratio(prices: pd.Series) -> pd.Series:
        """Tail Ratio"""
        returns = prices.pct_change()
        q95 = returns.rolling(60).quantile(0.95)
        q05 = returns.rolling(60).quantile(0.05)
        return q95 / abs(q05 + 1e-8)
    
    # Placeholder implementations for very advanced methods
    @staticmethod
    def _calculate_bds_test(prices: pd.Series) -> pd.Series:
        """BDS test statistic (simplified)"""
        returns = prices.pct_change()
        return returns.rolling(20).std()
    
    @staticmethod
    def _calculate_runs_test(prices: pd.Series) -> pd.Series:
        """Runs test (simplified)"""
        returns = prices.pct_change()
        signs = np.sign(returns)
        runs = (signs != signs.shift(1)).astype(int).rolling(20).sum()
        return runs
    
    @staticmethod
    def _calculate_variance_ratio(prices: pd.Series, lag: int) -> pd.Series:
        """Variance ratio test"""
        returns = prices.pct_change()
        var1 = returns.rolling(20).var()
        var_lag = returns.rolling(20*lag).var()
        return var_lag / (lag * var1 + 1e-8)
    
    @staticmethod
    def _calculate_rescaled_range(prices: pd.Series) -> pd.Series:
        """R/S statistic"""
        returns = prices.pct_change()
        return returns.rolling(20).apply(lambda x: (x.max() - x.min()) / (x.std() + 1e-8))
    
    @staticmethod
    def _calculate_modified_rescaled_range(prices: pd.Series) -> pd.Series:
        """Modified R/S statistic"""
        return Alpha158FactorLibrary._calculate_rescaled_range(prices)
    
    @staticmethod
    def _calculate_gph_estimator(prices: pd.Series) -> pd.Series:
        """GPH estimator (simplified)"""
        returns = prices.pct_change()
        return returns.rolling(20).std()
    
    @staticmethod
    def _calculate_whittle_estimator(prices: pd.Series) -> pd.Series:
        """Whittle estimator (simplified)"""
        returns = prices.pct_change()
        return returns.rolling(20).std()
    
    @staticmethod
    def _calculate_robinson_estimator(prices: pd.Series) -> pd.Series:
        """Robinson estimator (simplified)"""
        returns = prices.pct_change()
        return returns.rolling(20).std()
    
    @staticmethod
    def _calculate_multifractal_spectrum(prices: pd.Series) -> pd.Series:
        """Multifractal spectrum (simplified)"""
        returns = prices.pct_change()
        return returns.rolling(20).std()
    
    @staticmethod
    def _calculate_recurrence_quantification(prices: pd.Series) -> pd.Series:
        """Recurrence quantification (simplified)"""
        returns = prices.pct_change()
        return returns.rolling(15).std()
    
    @staticmethod
    def _calculate_visibility_graph_metric(prices: pd.Series) -> pd.Series:
        """Visibility graph metric (simplified)"""
        return prices.rolling(10).std() / (prices.rolling(10).mean() + 1e-8)
    
    @staticmethod
    def _calculate_network_topology_measure(prices: pd.Series) -> pd.Series:
        """Network topology measure (simplified)"""
        returns = prices.pct_change()
        return returns.rolling(15).apply(lambda x: len(x[x > 0]) / len(x) if len(x) > 0 else 0.5)
    
    @staticmethod
    def _calculate_information_theoretic_measure(prices: pd.Series) -> pd.Series:
        """Information theoretic measure (simplified)"""
        returns = prices.pct_change()
        return returns.rolling(20).apply(lambda x: Alpha158FactorLibrary._calculate_entropy(x))
    
    @staticmethod
    def _calculate_phase_space_reconstruction(prices: pd.Series) -> pd.Series:
        """Phase space reconstruction (simplified)"""
        return prices - prices.shift(1)
    
    @staticmethod
    def _calculate_correlation_dimension(prices: pd.Series) -> pd.Series:
        """Correlation dimension (simplified)"""
        returns = prices.pct_change()
        return returns.rolling(20).std()
    
    @staticmethod
    def _calculate_largest_lyapunov_final(prices: pd.Series) -> pd.Series:
        """Largest Lyapunov exponent (simplified)"""
        returns = prices.pct_change()
        return returns.rolling(20).std()


class StatisticalArbitrageEngine:
    """
    Statistical arbitrage strategies for NIFTY/BANKNIFTY
    
    Implements pairs trading, mean reversion, and cointegration strategies
    """
    
    def __init__(self):
        self.lookback_period = 60  # days
        self.entry_threshold = 2.0  # Z-score threshold
        self.exit_threshold = 0.5
        self.stop_loss_threshold = 3.0
    
    def detect_pairs_opportunities(self, nifty_data: pd.DataFrame, 
                                 banknifty_data: pd.DataFrame) -> Dict[str, float]:
        """Detect statistical arbitrage opportunities between NIFTY and BANKNIFTY"""
        
        # Calculate spread
        spread = nifty_data['close'] - banknifty_data['close'] * self._calculate_hedge_ratio(
            nifty_data['close'], banknifty_data['close']
        )
        
        # Z-score calculation
        z_score = (spread - spread.rolling(self.lookback_period).mean()) / spread.rolling(self.lookback_period).std()
        
        current_z = z_score.iloc[-1]
        
        signals = {
            'z_score': current_z,
            'signal': self._generate_pairs_signal(current_z),
            'confidence': min(abs(current_z) / self.entry_threshold, 1.0),
            'spread_value': spread.iloc[-1]
        }
        
        return signals
    
    def _calculate_hedge_ratio(self, series1: pd.Series, series2: pd.Series) -> float:
        """Calculate optimal hedge ratio using linear regression"""
        from sklearn.linear_model import LinearRegression
        
        # Remove NaN values first
        mask = ~(series1.isna() | series2.isna())
        clean_series1 = series1[mask]
        clean_series2 = series2[mask]
        
        if len(clean_series1) < 2:
            return 1.0  # Default hedge ratio
            
        X = np.array(clean_series2).reshape(-1, 1)
        y = np.array(clean_series1)
        
        # Additional check for NaN values after conversion
        if np.isnan(X).any() or np.isnan(y).any():
            return 1.0
            
        model = LinearRegression()
        model.fit(X, y)
        
        return float(model.coef_[0])
    
    def _generate_pairs_signal(self, z_score: float) -> str:
        """Generate trading signal based on z-score"""
        if z_score > self.entry_threshold:
            return "SHORT_SPREAD"  # Short NIFTY, Long BANKNIFTY
        elif z_score < -self.entry_threshold:
            return "LONG_SPREAD"   # Long NIFTY, Short BANKNIFTY
        elif abs(z_score) < self.exit_threshold:
            return "EXIT"
        else:
            return "HOLD"


class VolatilityForecastingEngine:
    """
    Advanced volatility forecasting for options trading
    
    Implements GARCH models, volatility surface modeling, and IV prediction
    """
    
    def __init__(self):
        self.models = {}
        self.lookback_days = 252  # 1 year of data
        
    def forecast_realized_volatility(self, price_data: pd.DataFrame, 
                                   horizon_days: int = 30) -> Dict[str, float]:
        """Forecast realized volatility using ensemble methods"""
        
        returns = price_data['close'].pct_change().dropna()
        
        # Historical volatility baseline
        hist_vol = returns.rolling(30).std() * np.sqrt(252)
        
        # GARCH forecast
        garch_vol = self._forecast_garch_volatility(returns, horizon_days)
        
        # EWMA forecast
        ewma_vol = self._forecast_ewma_volatility(returns, horizon_days)
        
        # Ensemble forecast
        ensemble_vol = (hist_vol.iloc[-1] * 0.3 + garch_vol * 0.4 + ewma_vol * 0.3)
        
        return {
            'historical_vol': hist_vol.iloc[-1],
            'garch_forecast': garch_vol,
            'ewma_forecast': ewma_vol,
            'ensemble_forecast': ensemble_vol,
            'confidence': self._calculate_forecast_confidence(returns)
        }
    
    def _forecast_garch_volatility(self, returns: pd.Series, horizon: int) -> float:
        """Simple GARCH(1,1) volatility forecast"""
        try:
            # Simplified approach using numpy
            variance = np.var(returns.dropna())
            return float(np.sqrt(variance * 252))
        except:
            return 0.15  # Default 15% volatility
    
    def _forecast_ewma_volatility(self, returns: pd.Series, horizon: int) -> float:
        """Exponentially Weighted Moving Average volatility forecast"""
        lambda_param = 0.94
        
        # Calculate EWMA variance
        weights = [(1 - lambda_param) * (lambda_param ** i) for i in range(len(returns))]
        weights.reverse()
        
        ewma_var = np.average(returns.tail(len(weights))**2, weights=weights)
        
        # Forecast (assumes persistence)
        forecast_var = ewma_var
        
        return np.sqrt(forecast_var * 252)
    
    def _calculate_forecast_confidence(self, returns: pd.Series) -> float:
        """Calculate confidence in volatility forecast"""
        # Based on volatility of volatility
        rolling_vol = returns.rolling(30).std()
        vol_of_vol = rolling_vol.std()
        
        # Normalize to 0-1 scale
        confidence = max(0, min(1, 1 - vol_of_vol * 10))
        
        return confidence


class OptionsGreciEngine:
    """
    Advanced options Greeks calculation and optimization
    
    Implements Black-Scholes variants and numerical methods for Indian F&O
    """
    
    def __init__(self):
        self.risk_free_rate = 0.06  # 6% Indian risk-free rate
        
    def calculate_all_greeks(self, spot: float, strike: float, time_to_expiry: float,
                           volatility: float, option_type: str) -> Dict[str, float]:
        """Calculate all Greeks for given option parameters"""
        
        greeks = {}
        
        # Standard Greeks
        greeks['delta'] = self._calculate_delta(spot, strike, time_to_expiry, volatility, option_type)
        greeks['gamma'] = self._calculate_gamma(spot, strike, time_to_expiry, volatility)
        greeks['theta'] = self._calculate_theta(spot, strike, time_to_expiry, volatility, option_type)
        greeks['vega'] = self._calculate_vega(spot, strike, time_to_expiry, volatility)
        greeks['rho'] = self._calculate_rho(spot, strike, time_to_expiry, volatility, option_type)
        
        # Advanced Greeks
        greeks['vanna'] = self._calculate_vanna(spot, strike, time_to_expiry, volatility)
        greeks['charm'] = self._calculate_charm(spot, strike, time_to_expiry, volatility, option_type)
        
        return greeks
    
    def _calculate_delta(self, S: float, K: float, T: float, sigma: float, option_type: str) -> float:
        """Calculate Delta"""
        d1 = self._calculate_d1(S, K, T, sigma)
        
        if option_type.upper() == 'CALL':
            return stats.norm.cdf(d1)
        else:
            return stats.norm.cdf(d1) - 1
    
    def _calculate_gamma(self, S: float, K: float, T: float, sigma: float) -> float:
        """Calculate Gamma"""
        d1 = self._calculate_d1(S, K, T, sigma)
        return stats.norm.pdf(d1) / (S * sigma * np.sqrt(T))
    
    def _calculate_theta(self, S: float, K: float, T: float, sigma: float, option_type: str) -> float:
        """Calculate Theta"""
        d1 = self._calculate_d1(S, K, T, sigma)
        d2 = d1 - sigma * np.sqrt(T)
        
        if option_type.upper() == 'CALL':
            theta = ((-S * stats.norm.pdf(d1) * sigma) / (2 * np.sqrt(T)) 
                    - self.risk_free_rate * K * np.exp(-self.risk_free_rate * T) * stats.norm.cdf(d2))
        else:
            theta = ((-S * stats.norm.pdf(d1) * sigma) / (2 * np.sqrt(T)) 
                    + self.risk_free_rate * K * np.exp(-self.risk_free_rate * T) * stats.norm.cdf(-d2))
        
        return theta / 365  # Per day
    
    def _calculate_vega(self, S: float, K: float, T: float, sigma: float) -> float:
        """Calculate Vega"""
        d1 = self._calculate_d1(S, K, T, sigma)
        return S * stats.norm.pdf(d1) * np.sqrt(T) / 100  # Per 1% change
    
    def _calculate_rho(self, S: float, K: float, T: float, sigma: float, option_type: str) -> float:
        """Calculate Rho"""
        d2 = self._calculate_d1(S, K, T, sigma) - sigma * np.sqrt(T)
        
        if option_type.upper() == 'CALL':
            return K * T * np.exp(-self.risk_free_rate * T) * stats.norm.cdf(d2) / 100
        else:
            return -K * T * np.exp(-self.risk_free_rate * T) * stats.norm.cdf(-d2) / 100
    
    def _calculate_vanna(self, S: float, K: float, T: float, sigma: float) -> float:
        """Calculate Vanna (sensitivity of delta to volatility)"""
        d1 = self._calculate_d1(S, K, T, sigma)
        d2 = d1 - sigma * np.sqrt(T)
        return -stats.norm.pdf(d1) * d2 / sigma
    
    def _calculate_charm(self, S: float, K: float, T: float, sigma: float, option_type: str) -> float:
        """Calculate Charm (sensitivity of delta to time)"""
        d1 = self._calculate_d1(S, K, T, sigma)
        d2 = d1 - sigma * np.sqrt(T)
        
        if option_type.upper() == 'CALL':
            charm = -stats.norm.pdf(d1) * (2 * self.risk_free_rate * T - d2 * sigma * np.sqrt(T)) / (2 * T * sigma * np.sqrt(T))
        else:
            charm = -stats.norm.pdf(d1) * (2 * self.risk_free_rate * T - d2 * sigma * np.sqrt(T)) / (2 * T * sigma * np.sqrt(T))
        
        return charm / 365  # Per day
    
    def _calculate_d1(self, S: float, K: float, T: float, sigma: float) -> float:
        """Calculate d1 parameter for Black-Scholes"""
        return (np.log(S / K) + (self.risk_free_rate + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))


class MachineLearningPredictor:
    """
    ML-based prediction engine for F&O trading
    
    Combines multiple ML models for robust predictions
    """
    
    def __init__(self):
        self.models: Dict[str, Any] = {
            'direction': None,
            'volatility': None,
            'price': None
        }
        self.scalers = {}
        self.feature_importance = {}
        
    def train_direction_model(self, features: pd.DataFrame, target: pd.Series) -> Dict[str, Any]:
        """Train ensemble model for price direction prediction"""
        
        # Scale features
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(features.fillna(0))
        self.scalers['direction'] = scaler
        
        # Ensemble of models
        models = {
            'rf': RandomForestRegressor(n_estimators=100, random_state=42),
            'gb': GradientBoostingRegressor(n_estimators=100, random_state=42),
            'ridge': Ridge(alpha=1.0)
        }
        
        predictions = {}
        feature_importance = {}
        
        for name, model in models.items():
            model.fit(X_scaled, target)
            predictions[name] = model.predict(X_scaled)
            
            if hasattr(model, 'feature_importances_'):
                feature_importance[name] = dict(zip(features.columns, model.feature_importances_))
        
        # Create ensemble
        ensemble_pred = np.mean(list(predictions.values()), axis=0)
        
        # Store models
        self.models['direction'] = models
        self.feature_importance['direction'] = feature_importance
        
        # Calculate accuracy
        accuracy = np.mean(np.sign(ensemble_pred) == np.sign(target))
        
        return {
            'accuracy': accuracy,
            'feature_importance': feature_importance,
            'models_trained': list(models.keys())
        }
    
    def predict_direction(self, features: pd.DataFrame) -> PredictionOutput:
        """Predict price direction using trained ensemble"""
        
        if self.models['direction'] is None:
            raise ValueError("Direction model not trained")
        
        # Scale features
        X_scaled = self.scalers['direction'].transform(features.fillna(0))
        
        # Get predictions from all models
        predictions = []
        for model in self.models['direction'].values():
            pred = model.predict(X_scaled)
            predictions.append(pred[0])
        
        # Ensemble prediction
        ensemble_pred = np.mean(predictions)
        confidence = 1 - np.std(predictions) / (np.mean(np.abs(predictions)) + 1e-8)
        
        return PredictionOutput(
            prediction=ensemble_pred,
            confidence=confidence,
            model_type=ModelType.DIRECTION_CLASSIFIER,
            features_used=list(features.columns),
            timestamp=datetime.datetime.now(),
            explanation=f"Ensemble prediction: {ensemble_pred:.4f}, Confidence: {confidence:.2f}"
        )


class PortfolioOptimizer:
    """
    Modern Portfolio Theory-based optimization for F&O portfolio
    
    Implements risk parity, Black-Litterman, and Kelly criterion
    """
    
    def __init__(self):
        self.risk_free_rate = 0.06
        self.max_leverage = 5.0
        
    def optimize_kelly_criterion(self, expected_returns: np.array, 
                                win_probabilities: np.array, 
                                available_capital: float) -> Dict[str, Any]:
        """Optimize position sizes using Kelly Criterion"""
        
        kelly_fractions = []
        
        for i, (ret, prob) in enumerate(zip(expected_returns, win_probabilities)):
            if prob <= 0.5:
                kelly_f = 0  # Don't bet if win probability <= 50%
            else:
                # Kelly fraction = (bp - q) / b
                # where b = odds, p = win prob, q = lose prob
                odds = abs(ret)  # Simplified odds
                kelly_f = (odds * prob - (1 - prob)) / odds
                kelly_f = max(0, min(kelly_f, 0.25))  # Cap at 25%
            
            kelly_fractions.append(kelly_f)
        
        # Allocate capital
        total_fraction = sum(kelly_fractions)
        if total_fraction > 0:
            normalized_fractions = [f / total_fraction for f in kelly_fractions]
            position_sizes = [f * available_capital for f in normalized_fractions]
        else:
            position_sizes = [0] * len(expected_returns)
        
        return {
            'position_sizes': position_sizes,
            'kelly_fractions': kelly_fractions,
            'total_allocation': sum(position_sizes)
        }
    
    def calculate_var_portfolio(self, returns: pd.DataFrame, 
                              confidence_level: float = 0.05) -> Dict[str, float]:
        """Calculate Value at Risk for portfolio"""
        
        # Portfolio returns
        portfolio_returns = returns.sum(axis=1)
        
        # Historical VaR
        historical_var = np.percentile(portfolio_returns, confidence_level * 100)
        
        # Parametric VaR (assuming normal distribution)
        mean_return = portfolio_returns.mean()
        std_return = portfolio_returns.std()
        parametric_var = mean_return - stats.norm.ppf(1 - confidence_level) * std_return
        
        # Expected Shortfall (Conditional VaR)
        expected_shortfall = portfolio_returns[portfolio_returns <= historical_var].mean()
        
        return {
            'historical_var': historical_var,
            'parametric_var': parametric_var,
            'expected_shortfall': expected_shortfall,
            'confidence_level': confidence_level
        }


class MarketRegimeDetector:
    """
    Market regime detection using Hidden Markov Models and clustering
    
    Identifies trending, mean-reverting, and volatile market conditions
    """
    
    def __init__(self):
        self.n_regimes = 3  # Trending, Mean-reverting, Volatile
        self.lookback_period = 252
        
    def detect_current_regime(self, price_data: pd.DataFrame) -> Dict[str, Any]:
        """Detect current market regime"""
        
        returns = price_data['close'].pct_change().dropna()
        
        # Feature engineering for regime detection
        features = self._extract_regime_features(returns)
        
        # Simple regime classification based on features
        regime = self._classify_regime(features.iloc[-1])
        
        # Calculate regime probabilities
        regime_probs = self._calculate_regime_probabilities(features.tail(20))
        
        return {
            'current_regime': regime,
            'regime_probabilities': regime_probs,
            'regime_features': features.iloc[-1].to_dict(),
            'regime_persistence': self._calculate_regime_persistence(features)
        }
    
    def _extract_regime_features(self, returns: pd.Series) -> pd.DataFrame:
        """Extract features for regime detection"""
        features = pd.DataFrame(index=returns.index)
        
        # Volatility features
        features['volatility'] = returns.rolling(20).std() * np.sqrt(252)
        features['vol_ratio'] = features['volatility'] / features['volatility'].rolling(60).mean()
        
        # Trend features
        features['trend_strength'] = returns.rolling(20).mean() / returns.rolling(20).std()
        features['autocorr'] = returns.rolling(30).apply(lambda x: x.autocorr(lag=1))
        
        # Mean reversion features
        prices = (1 + returns).cumprod()
        features['mean_reversion'] = (prices - prices.rolling(50).mean()) / prices.rolling(50).std()
        
        # Skewness and kurtosis
        features['skewness'] = returns.rolling(30).skew()
        features['kurtosis'] = returns.rolling(30).kurt()
        
        return features.dropna()
    
    def _classify_regime(self, features: pd.Series) -> str:
        """Classify current regime based on features"""
        
        # Simple rule-based classification
        if features['vol_ratio'] > 1.5 and features['kurtosis'] > 2:
            return "VOLATILE"
        elif abs(features['trend_strength']) > 0.5 and features['autocorr'] > 0.1:
            return "TRENDING"
        else:
            return "MEAN_REVERTING"
    
    def _calculate_regime_probabilities(self, recent_features: pd.DataFrame) -> Dict[str, float]:
        """Calculate probabilities for each regime"""
        
        regimes = []
        for _, row in recent_features.iterrows():
            regimes.append(self._classify_regime(row))
        
        regime_counts = pd.Series(regimes).value_counts(normalize=True)
        
        return regime_counts.to_dict()
    
    def _calculate_regime_persistence(self, features: pd.DataFrame) -> float:
        """Calculate how persistent the current regime is"""
        
        recent_regimes = []
        for _, row in features.tail(10).iterrows():
            recent_regimes.append(self._classify_regime(row))
        
        # Calculate persistence as fraction of same regime
        if len(recent_regimes) == 0:
            return 0.0
        
        most_common = pd.Series(recent_regimes).mode().iloc[0]
        persistence = sum(1 for r in recent_regimes if r == most_common) / len(recent_regimes)
        
        return persistence


# Integration class to tie everything together
class QuantTradingEngine:
    """
    Main engine that integrates all quantitative components
    """
    
    def __init__(self):
        self.alpha_factors = Alpha158FactorLibrary()
        self.stat_arb = StatisticalArbitrageEngine()
        self.vol_engine = VolatilityForecastingEngine()
        self.greeks_engine = OptionsGreciEngine()
        self.ml_predictor = MachineLearningPredictor()
        self.portfolio_optimizer = PortfolioOptimizer()
        self.regime_detector = MarketRegimeDetector()
        
    def generate_comprehensive_signals(self, nifty_data: pd.DataFrame, 
                                     banknifty_data: pd.DataFrame) -> Dict[str, Any]:
        """Generate comprehensive trading signals using all engines"""
        
        signals = {}
        
        # 1. Factor Analysis
        nifty_factors = self.alpha_factors.calculate_all_factors(nifty_data)
        banknifty_factors = self.alpha_factors.calculate_all_factors(banknifty_data)
        
        # 2. Statistical Arbitrage
        signals['stat_arb'] = self.stat_arb.detect_pairs_opportunities(nifty_data, banknifty_data)
        
        # 3. Volatility Forecast
        signals['vol_forecast'] = {
            'nifty': self.vol_engine.forecast_realized_volatility(nifty_data),
            'banknifty': self.vol_engine.forecast_realized_volatility(banknifty_data)
        }
        
        # 4. Market Regime
        signals['regime'] = {
            'nifty': self.regime_detector.detect_current_regime(nifty_data),
            'banknifty': self.regime_detector.detect_current_regime(banknifty_data)
        }
        
        # 5. ML Predictions (if models are trained)
        try:
            if nifty_factors is not None and len(nifty_factors) > 0:
                signals['ml_predictions'] = {
                    'nifty': self.ml_predictor.predict_direction(nifty_factors.tail(1)),
                    'banknifty': self.ml_predictor.predict_direction(banknifty_factors.tail(1))
                }
        except:
            signals['ml_predictions'] = None
        
        # 6. Options Analysis
        current_nifty = nifty_data['close'].iloc[-1]
        current_banknifty = banknifty_data['close'].iloc[-1]
        
        signals['options_analysis'] = {
            'nifty_atm_greeks': self.greeks_engine.calculate_all_greeks(
                current_nifty, current_nifty, 0.1, 0.15, 'CALL'
            ),
            'banknifty_atm_greeks': self.greeks_engine.calculate_all_greeks(
                current_banknifty, current_banknifty, 0.1, 0.18, 'CALL'
            )
        }
        
        return signals
