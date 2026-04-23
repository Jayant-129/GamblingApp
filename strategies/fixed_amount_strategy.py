"""Fixed Amount Strategy — always bets the same amount."""

from strategies.base_strategy import BaseStrategy


class FixedAmountStrategy(BaseStrategy):
    """Always bet the same fixed amount regardless of history."""

    def __init__(self, fixed_amount: float = None, min_bet: float = 10.0, max_bet: float = 500.0):
        super().__init__(min_bet, max_bet)
        self.fixed_amount = fixed_amount or min_bet

    def calculate_bet_amount(self, current_stake: float, bet_history: list) -> float:
        return self._clamp(self.fixed_amount)
