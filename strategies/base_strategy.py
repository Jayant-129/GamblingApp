"""Base abstract class for all betting strategies."""

from abc import ABC, abstractmethod


class BaseStrategy(ABC):
    """Abstract base — all strategies implement calculate_bet_amount."""

    def __init__(self, min_bet: float = 10.0, max_bet: float = 500.0):
        self.min_bet = min_bet
        self.max_bet = max_bet

    @abstractmethod
    def calculate_bet_amount(self, current_stake: float, bet_history: list) -> float:
        """Return the next bet amount."""

    def _clamp(self, amount: float) -> float:
        """Clamp bet between min and current stake."""
        return max(self.min_bet, min(self.max_bet, amount))
