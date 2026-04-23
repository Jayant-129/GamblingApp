"""Percentage Strategy — bets a percentage of current stake."""

from strategies.base_strategy import BaseStrategy


class PercentageStrategy(BaseStrategy):
    """Bet a fixed percentage (default 5%) of the current stake."""

    def __init__(self, percentage: float = 0.05, min_bet: float = 10.0, max_bet: float = 500.0):
        super().__init__(min_bet, max_bet)
        self.percentage = percentage

    def calculate_bet_amount(self, current_stake: float, bet_history: list) -> float:
        amount = current_stake * self.percentage
        return self._clamp(amount)
