import pandas as pd
import numpy as np
from backend.trading.engine import BacktestEngine

class StrategyValidator:
    """
    Validates a trading strategy through out-of-sample testing and stress testing.
    """
    def __init__(self, data: pd.DataFrame, signal_column: str, price_column: str):
        self.data = data.copy()
        self.signal_column = signal_column
        self.price_column = price_column

    def out_of_sample_test(self, train_ratio=0.7, **engine_kwargs) -> dict:
        """
        Splits data chronologically into in-sample (train) and out-of-sample (test) sets.
        Runs backtest on both to compare performance degradation.
        """
        split_idx = int(len(self.data) * train_ratio)
        in_sample = self.data.iloc[:split_idx]
        out_of_sample = self.data.iloc[split_idx:]

        # In-sample backtest
        is_engine = BacktestEngine(in_sample, self.signal_column, self.price_column)
        is_metrics = is_engine.run_backtest(**engine_kwargs)

        # Out-of-sample backtest
        oos_engine = BacktestEngine(out_of_sample, self.signal_column, self.price_column)
        oos_metrics = oos_engine.run_backtest(**engine_kwargs)

        degradation = 0.0
        if is_metrics["sharpe_ratio"] != 0:
            degradation = (is_metrics["sharpe_ratio"] - oos_metrics["sharpe_ratio"]) / abs(is_metrics["sharpe_ratio"])

        return {
            "in_sample": is_metrics,
            "out_of_sample": oos_metrics,
            "sharpe_degradation_pct": degradation * 100
        }

    def stress_test(self, noise_std=0.1, **engine_kwargs) -> dict:
        """
        Stress tests the strategy by adding Gaussian noise to the causal signals.
        If the strategy is robust, minor noise shouldn't completely destroy the Sharpe ratio.
        """
        # Run baseline
        baseline_engine = BacktestEngine(self.data, self.signal_column, self.price_column)
        baseline_metrics = baseline_engine.run_backtest(**engine_kwargs)

        # Run stressed
        stressed_data = self.data.copy()
        # Add random noise proportional to the signal's standard deviation
        signal_std = stressed_data[self.signal_column].std()
        noise = np.random.normal(0, signal_std * noise_std, len(stressed_data))
        stressed_data[self.signal_column] += noise

        stressed_engine = BacktestEngine(stressed_data, self.signal_column, self.price_column)
        stressed_metrics = stressed_engine.run_backtest(**engine_kwargs)

        return {
            "baseline": baseline_metrics,
            "stressed": stressed_metrics,
            "survived_stress": stressed_metrics["sharpe_ratio"] > 0.5  # Arbitrary survival threshold
        }
