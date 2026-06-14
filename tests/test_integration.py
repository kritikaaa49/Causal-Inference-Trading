import pytest
import pandas as pd
import numpy as np
from backend.causal.dag_builder import DAGBuilder
from backend.causal.estimators import TreatmentEffectEstimator
from backend.trading.validation import StrategyValidator

def test_end_to_end_causal_trading_pipeline():
    """
    Integration test simulating the full pipeline:
    1. Data generation
    2. DAG construction
    3. Effect Estimation (Stubbed logic for test)
    4. Strategy Validation
    """
    # 1. Generate Dummy Financial Data
    dates = pd.date_range(start='2020-01-01', periods=100, freq='D')
    np.random.seed(42)
    
    # Confounder: Market Regime (0 = bear, 1 = bull)
    market_regime = np.random.binomial(1, 0.5, 100)
    
    # Treatment: Interest Rate Cut Signal (biased by regime)
    rate_cut_signal = np.clip(np.random.normal(market_regime * 0.5, 1.0), -2, 2)
    
    # Outcome: Stock Returns (caused by both regime and rate cut)
    returns = 0.05 * rate_cut_signal + 0.1 * market_regime + np.random.normal(0, 0.02, 100)
    
    # Price
    price = np.cumprod(1 + returns) * 100
    
    df = pd.DataFrame({
        'date': dates,
        'market_regime': market_regime,
        'rate_cut_signal': rate_cut_signal,
        'returns': returns,
        'price': price
    }).set_index('date')

    # 2. Construct DAG
    builder = DAGBuilder()
    builder.add_node("market_regime")
    builder.add_node("rate_cut_signal")
    builder.add_node("returns")
    
    builder.add_edge("market_regime", "rate_cut_signal")
    builder.add_edge("market_regime", "returns")
    builder.add_edge("rate_cut_signal", "returns")
    
    assert builder.is_acyclic() == True
    assert "market_regime" in builder.get_confounders("rate_cut_signal", "returns")
    
    # Note: We won't run actual DoWhy estimation in a fast unit test due to overhead,
    # but we will validate the trading strategy engine using the generated signals.
    
    # 3. Strategy Validation (Using rate_cut_signal as our causal effect proxy)
    validator = StrategyValidator(data=df, signal_column="rate_cut_signal", price_column="price")
    
    # Out of sample test
    oos_results = validator.out_of_sample_test(train_ratio=0.7)
    
    assert "in_sample" in oos_results
    assert "out_of_sample" in oos_results
    assert isinstance(oos_results["in_sample"]["sharpe_ratio"], float)
    
    # Stress test
    stress_results = validator.stress_test(noise_std=0.2)
    
    assert "baseline" in stress_results
    assert "stressed" in stress_results
    assert "survived_stress" in stress_results
