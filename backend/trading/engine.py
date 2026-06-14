import pandas as pd
import numpy as np

class BacktestEngine:
    def __init__(self, data: pd.DataFrame, signal_column: str, price_column: str):
        """
        Initialize the backtest engine with historical data.
        :param data: DataFrame containing historical market data and causal signals.
        :param signal_column: The column containing the trading signal (e.g., predicted effect).
        :param price_column: The column containing the asset price.
        """
        self.data = data.copy()
        self.signal_column = signal_column
        self.price_column = price_column

    def generate_positions(self, threshold=0.0, use_effect_magnitude=False, causal_uncertainty_column=None):
        """
        Generate trading positions based on the causal signal.
        If use_effect_magnitude is True, positions are scaled by the effect size.
        If causal_uncertainty_column is provided, positions are inversely scaled by the standard error (Risk management).
        """
        self.data['position'] = 0
        
        if not use_effect_magnitude:
            # Simple binary signals
            self.data.loc[self.data[self.signal_column] > threshold, 'position'] = 1
            self.data.loc[self.data[self.signal_column] < -threshold, 'position'] = -1
        else:
            # Continuous position sizing based on causal effect magnitude
            raw_position = self.data[self.signal_column]
            
            # Risk management incorporating causal uncertainty
            if causal_uncertainty_column and causal_uncertainty_column in self.data.columns:
                # Penalize positions where causal uncertainty (standard error) is high
                uncertainty = self.data[causal_uncertainty_column].replace(0, np.nan) # prevent div by zero
                raw_position = raw_position / uncertainty
            
            # Normalize positions to max leverage of 1 (or -1) for safety
            max_pos = raw_position.abs().max()
            if max_pos > 0 and not np.isnan(max_pos):
                self.data['position'] = raw_position / max_pos
            else:
                self.data['position'] = 0

        # Shift position by 1 day to prevent look-ahead bias
        self.data['position'] = self.data['position'].shift(1).fillna(0)

    def calculate_returns(self):
        """Calculate daily strategy returns and cumulative returns."""
        self.data['market_return'] = self.data[self.price_column].pct_change()
        self.data['strategy_return'] = self.data['position'] * self.data['market_return']
        self.data['cumulative_market_return'] = (1 + self.data['market_return']).cumprod()
        self.data['cumulative_strategy_return'] = (1 + self.data['strategy_return']).cumprod()

    def get_sharpe_ratio(self, risk_free_rate=0.0) -> float:
        """Calculate the annualized Sharpe Ratio of the strategy."""
        mean_return = self.data['strategy_return'].mean()
        std_return = self.data['strategy_return'].std()
        
        if std_return == 0 or np.isnan(std_return):
            return 0.0
            
        # Assuming daily data, 252 trading days in a year
        annualized_return = (mean_return - risk_free_rate) * 252
        annualized_volatility = std_return * np.sqrt(252)
        
        return annualized_return / annualized_volatility

    def run_backtest(self, threshold=0.0, use_effect_magnitude=False, causal_uncertainty_column=None) -> dict:
        """Run the full backtesting pipeline and return metrics."""
        self.generate_positions(threshold, use_effect_magnitude, causal_uncertainty_column)
        self.calculate_returns()
        sharpe = self.get_sharpe_ratio()
        
        # Calculate maximum drawdown
        cumulative_returns = self.data['cumulative_strategy_return']
        rolling_max = cumulative_returns.cummax()
        drawdown = cumulative_returns / rolling_max - 1.0
        max_drawdown = drawdown.min()
        
        return {
            "sharpe_ratio": sharpe,
            "max_drawdown": max_drawdown if not np.isnan(max_drawdown) else 0.0,
            "total_return": self.data['cumulative_strategy_return'].iloc[-1] - 1 if not self.data.empty else 0.0,
            "market_return": self.data['cumulative_market_return'].iloc[-1] - 1 if not self.data.empty else 0.0
        }
