/**
 * Quantitative Analytics API Module
 * Handles ML predictions, Alpha158, volatility models, and regime detection
 */

import { apiClient, unwrapApiResponse } from './client';
import type {
  MLPrediction,
  Alpha158Response,
  VolatilityResponse,
  MarketRegimeResponse,
  MLPredictionRequest,
  Alpha158Request,
  VolatilityRequest,
  MarketRegimeRequest,
} from './types';

// ================================
// QUANTITATIVE ANALYTICS ENDPOINTS
// ================================

export class QuantApi {

  // MACHINE LEARNING PREDICTIONS
  // ================================

  /**
   * Get ML predictions for an instrument
   */
  async getMLPredictions(request: MLPredictionRequest): Promise<MLPrediction[]> {
    try {
      const response = await apiClient.post<MLPrediction[]>('/ml/predictions', request);
      return unwrapApiResponse(response);
    } catch (error) {
      console.log('ML API not available, using mock data:', error);
      // Return mock predictions
      return this.generateMockMLPredictions(request);
    }
  }

  /**
   * Get ensemble model predictions
   */
  async getEnsemblePredictions(instrumentToken: string, horizon: number = 5): Promise<MLPrediction[]> {
    return this.getMLPredictions({
      instrument_token: instrumentToken,
      model_type: 'ensemble',
      horizon,
    });
  }

  /**
   * Get LSTM predictions
   */
  async getLSTMPredictions(instrumentToken: string, horizon: number = 10): Promise<MLPrediction[]> {
    return this.getMLPredictions({
      instrument_token: instrumentToken,
      model_type: 'lstm',
      horizon,
    });
  }

  /**
   * Get transformer predictions
   */
  async getTransformerPredictions(instrumentToken: string, horizon: number = 5): Promise<MLPrediction[]> {
    return this.getMLPredictions({
      instrument_token: instrumentToken,
      model_type: 'transformer',
      horizon,
    });
  }

  /**
   * Get LightGBM predictions
   */
  async getLightGBMPredictions(instrumentToken: string, horizon: number = 3): Promise<MLPrediction[]> {
    return this.getMLPredictions({
      instrument_token: instrumentToken,
      model_type: 'lightgbm',
      horizon,
    });
  }

  // ALPHA158 FEATURES
  // ================================

  /**
   * Get Alpha158 features for an instrument
   */
  async getAlpha158Features(request: Alpha158Request): Promise<Alpha158Response> {
    try {
      const response = await apiClient.post<Alpha158Response>('/quant/alpha158', request);
      return unwrapApiResponse(response);
    } catch (error) {
      console.log('Alpha158 API not available, using mock data:', error);
      return this.generateMockAlpha158(request);
    }
  }

  /**
   * Get latest Alpha158 features
   */
  async getLatestAlpha158(instrumentToken: string): Promise<Alpha158Response> {
    return this.getAlpha158Features({
      instrument_token: instrumentToken,
      period: 1,
    });
  }

  /**
   * Get historical Alpha158 features
   */
  async getHistoricalAlpha158(instrumentToken: string, period: number = 30): Promise<Alpha158Response> {
    return this.getAlpha158Features({
      instrument_token: instrumentToken,
      period,
    });
  }

  // VOLATILITY MODELS
  // ================================

  /**
   * Get volatility predictions
   */
  async getVolatilityPredictions(request: VolatilityRequest): Promise<VolatilityResponse> {
    try {
      const response = await apiClient.post<VolatilityResponse>('/quant/volatility', request);
      return unwrapApiResponse(response);
    } catch (error) {
      console.log('Volatility API not available, using mock data:', error);
      return this.generateMockVolatility(request);
    }
  }

  /**
   * Get GARCH volatility predictions
   */
  async getGARCHVolatility(instrumentToken: string, horizon: number = 5): Promise<VolatilityResponse> {
    return this.getVolatilityPredictions({
      instrument_token: instrumentToken,
      model: 'garch',
      horizon,
    });
  }

  /**
   * Get EGARCH volatility predictions
   */
  async getEGARCHVolatility(instrumentToken: string, horizon: number = 5): Promise<VolatilityResponse> {
    return this.getVolatilityPredictions({
      instrument_token: instrumentToken,
      model: 'egarch',
      horizon,
    });
  }

  /**
   * Get ARCH volatility predictions
   */
  async getARCHVolatility(instrumentToken: string, horizon: number = 5): Promise<VolatilityResponse> {
    return this.getVolatilityPredictions({
      instrument_token: instrumentToken,
      model: 'arch',
      horizon,
    });
  }

  // MARKET REGIME DETECTION
  // ================================

  /**
   * Get market regime analysis
   */
  async getMarketRegime(request: MarketRegimeRequest): Promise<MarketRegimeResponse> {
    try {
      const response = await apiClient.post<MarketRegimeResponse>('/quant/regime', request);
      return unwrapApiResponse(response);
    } catch (error) {
      console.log('Regime detection API not available, using mock data:', error);
      return this.generateMockRegime(request);
    }
  }

  /**
   * Get current market regime
   */
  async getCurrentRegime(instrumentToken: string): Promise<MarketRegimeResponse> {
    return this.getMarketRegime({
      instrument_token: instrumentToken,
      lookback: 60,
    });
  }

  /**
   * Get historical regime transitions
   */
  async getRegimeHistory(instrumentToken: string, lookback: number = 252): Promise<MarketRegimeResponse> {
    return this.getMarketRegime({
      instrument_token: instrumentToken,
      lookback,
    });
  }

  // COMPOSITE ANALYTICS
  // ================================

  /**
   * Get comprehensive analytics dashboard data
   */
  async getAnalyticsDashboard(instrumentToken: string): Promise<{
    ml_predictions: MLPrediction[];
    alpha158: Alpha158Response;
    volatility: VolatilityResponse;
    regime: MarketRegimeResponse;
  }> {
    try {
      // Fetch all analytics in parallel
      const [mlPredictions, alpha158, volatility, regime] = await Promise.all([
        this.getEnsemblePredictions(instrumentToken),
        this.getLatestAlpha158(instrumentToken),
        this.getGARCHVolatility(instrumentToken),
        this.getCurrentRegime(instrumentToken),
      ]);

      return {
        ml_predictions: mlPredictions,
        alpha158,
        volatility,
        regime,
      };
    } catch (error) {
      console.error('Error fetching analytics dashboard:', error);
      // Return mock data if API calls fail
      return {
        ml_predictions: this.generateMockMLPredictions({ 
          instrument_token: instrumentToken, 
          model_type: 'ensemble', 
          horizon: 5 
        }),
        alpha158: this.generateMockAlpha158({ 
          instrument_token: instrumentToken, 
          period: 1 
        }),
        volatility: this.generateMockVolatility({ 
          instrument_token: instrumentToken, 
          model: 'garch', 
          horizon: 5 
        }),
        regime: this.generateMockRegime({ 
          instrument_token: instrumentToken, 
          lookback: 60 
        }),
      };
    }
  }

  // MOCK DATA GENERATORS (for fallback)
  // ================================

  private generateMockMLPredictions(request: MLPredictionRequest): MLPrediction[] {
    const predictions: MLPrediction[] = [];
    const basePrice = 100;
    
    for (let i = 0; i < request.horizon; i++) {
      const randomWalk = (Math.random() - 0.5) * 2;
      const price = basePrice + randomWalk * (i + 1);
      
      predictions.push({
        timestamp: new Date(Date.now() + i * 24 * 60 * 60 * 1000).toISOString(),
        instrument_token: request.instrument_token,
        model_type: request.model_type,
        predicted_price: Number(price.toFixed(2)),
        confidence: Math.random() * 0.3 + 0.7, // 70-100%
        direction: price > basePrice ? 'UP' : 'DOWN',
        magnitude: Math.abs(price - basePrice) / basePrice,
        features_used: [
          'price_momentum',
          'volume_profile',
          'volatility_regime',
          'market_microstructure'
        ],
      });
    }
    
    return predictions;
  }

  private generateMockAlpha158(request: Alpha158Request): Alpha158Response {
    const features: Record<string, number> = {};
    
    // Generate 158 mock features
    for (let i = 1; i <= 158; i++) {
      features[`alpha_${i.toString().padStart(3, '0')}`] = Math.random() * 2 - 1; // -1 to 1
    }
    
    return {
      instrument_token: request.instrument_token,
      symbol: `MOCK_${request.instrument_token}`,
      timestamp: new Date().toISOString(),
      total_factors: 158,
      top_factors: [
        { factor_name: 'alpha_001', value: Math.random() * 2 - 1, rank: 1, percentile: 85, category: 'price', description: 'Price momentum factor' },
        { factor_name: 'alpha_002', value: Math.random() * 2 - 1, rank: 2, percentile: 78, category: 'price', description: 'Price reversal factor' },
        { factor_name: 'alpha_003', value: Math.random() * 2 - 1, rank: 3, percentile: 72, category: 'volume', description: 'Volume trend factor' },
        { factor_name: 'alpha_004', value: Math.random() * 2 - 1, rank: 4, percentile: 69, category: 'volume', description: 'Volume mean reversion factor' },
        { factor_name: 'alpha_005', value: Math.random() * 2 - 1, rank: 5, percentile: 65, category: 'technical', description: 'Technical indicator factor' },
      ],
      factor_categories: {
        price: [
          { factor_name: 'alpha_001', value: Math.random() * 2 - 1, rank: 1, percentile: 85, category: 'price', description: 'Price momentum factor' },
          { factor_name: 'alpha_002', value: Math.random() * 2 - 1, rank: 2, percentile: 78, category: 'price', description: 'Price reversal factor' },
        ],
        volume: [
          { factor_name: 'alpha_003', value: Math.random() * 2 - 1, rank: 3, percentile: 72, category: 'volume', description: 'Volume trend factor' },
          { factor_name: 'alpha_004', value: Math.random() * 2 - 1, rank: 4, percentile: 69, category: 'volume', description: 'Volume mean reversion factor' },
        ],
        technical: [
          { factor_name: 'alpha_005', value: Math.random() * 2 - 1, rank: 5, percentile: 65, category: 'technical', description: 'Technical indicator factor' },
        ],
        cross_sectional: [
          { factor_name: 'alpha_006', value: Math.random() * 2 - 1, rank: 6, percentile: 60, category: 'cross_sectional', description: 'Cross-sectional factor' },
        ],
      },
      overall_score: Math.random() * 100,
      signal_strength: Math.random() * 0.4 + 0.6, // 60-100%
      features,
      feature_importance: {
        alpha_001: 0.85,
        alpha_002: 0.78,
        alpha_003: 0.72,
        alpha_004: 0.69,
        alpha_005: 0.65,
      },
    };
  }

  private generateMockVolatility(request: VolatilityRequest): VolatilityResponse {
    const predictions: number[] = [];
    const baseVol = 0.2; // 20% annualized
    
    for (let i = 0; i < request.horizon; i++) {
      const vol = baseVol + (Math.random() - 0.5) * 0.1;
      predictions.push(Number(Math.max(0.05, vol).toFixed(4)));
    }
    
    return {
      instrument_token: request.instrument_token,
      model: request.model,
      timestamp: new Date().toISOString(),
      current_volatility: baseVol,
      predicted_volatility: predictions,
      volatility_regime: Math.random() > 0.5 ? 'high' : 'low',
      confidence_intervals: {
        lower: predictions.map(v => v * 0.8),
        upper: predictions.map(v => v * 1.2),
      },
    };
  }

  private generateMockRegime(request: MarketRegimeRequest): MarketRegimeResponse {
    const regimes = ['bull', 'bear', 'sideways', 'volatile'] as const;
    const currentRegime = regimes[Math.floor(Math.random() * regimes.length)];
    
    return {
      instrument_token: request.instrument_token,
      timestamp: new Date().toISOString(),
      current_regime: currentRegime,
      regime_probability: Math.random() * 0.3 + 0.7, // 70-100%
      regime_duration: Math.floor(Math.random() * 30) + 5, // 5-35 days
      transition_probabilities: {
        bull: Math.random() * 0.4,
        bear: Math.random() * 0.4,
        sideways: Math.random() * 0.4,
        volatile: Math.random() * 0.4,
      },
      historical_regimes: Array.from({ length: 30 }, (_, i) => ({
        date: new Date(Date.now() - i * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
        regime: regimes[Math.floor(Math.random() * regimes.length)],
        probability: Math.random() * 0.3 + 0.7,
      })).reverse(),
    };
  }
}

// ================================
// UTILITY FUNCTIONS
// ================================

/**
 * Calculate signal strength from ML predictions
 */
export function calculateSignalStrength(predictions: MLPrediction[]): {
  strength: number;
  direction: 'UP' | 'DOWN' | 'NEUTRAL';
  consensus: number;
} {
  if (predictions.length === 0) {
    return { strength: 0, direction: 'NEUTRAL', consensus: 0 };
  }
  
  const upVotes = predictions.filter(p => p.direction === 'UP').length;
  const downVotes = predictions.filter(p => p.direction === 'DOWN').length;
  const avgConfidence = predictions.reduce((sum, p) => sum + p.confidence, 0) / predictions.length;
  
  const consensus = Math.max(upVotes, downVotes) / predictions.length;
  const direction = upVotes > downVotes ? 'UP' : downVotes > upVotes ? 'DOWN' : 'NEUTRAL';
  const strength = avgConfidence * consensus;
  
  return {
    strength: Number(strength.toFixed(3)),
    direction,
    consensus: Number(consensus.toFixed(3)),
  };
}

/**
 * Get regime color for UI display
 */
export function getRegimeColor(regime: string): string {
  const colors: Record<string, string> = {
    bull: 'text-green-600',
    bear: 'text-red-600',
    sideways: 'text-gray-600',
    volatile: 'text-yellow-600',
  };
  
  return colors[regime] || 'text-gray-600';
}

/**
 * Format volatility percentage
 */
export function formatVolatility(volatility: number): string {
  return `${(volatility * 100).toFixed(2)}%`;
}

/**
 * Calculate Alpha158 signal
 */
export function calculateAlpha158Signal(features: Record<string, number>): {
  signal: 'BUY' | 'SELL' | 'HOLD';
  strength: number;
} {
  // Simple signal calculation based on top features
  const topFeatures = ['alpha_001', 'alpha_002', 'alpha_003', 'alpha_004', 'alpha_005'];
  const signal_value = topFeatures.reduce((sum, feature) => {
    return sum + (features[feature] || 0);
  }, 0) / topFeatures.length;
  
  const strength = Math.abs(signal_value);
  let signal: 'BUY' | 'SELL' | 'HOLD';
  
  if (signal_value > 0.1) {
    signal = 'BUY';
  } else if (signal_value < -0.1) {
    signal = 'SELL';
  } else {
    signal = 'HOLD';
  }
  
  return {
    signal,
    strength: Number(strength.toFixed(3)),
  };
}

// ================================
// EXPORTS
// ================================

export const quantApi = new QuantApi();
export default quantApi;
