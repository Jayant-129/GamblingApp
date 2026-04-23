"""Fibonacci Strategy — progress through Fibonacci sequence on losses."""

from strategies.base_strategy import BaseStrategy


class FibonacciStrategy(BaseStrategy):
    """
    Progress forward through Fibonacci sequence on losses;
    step back two positions on a win.
    """

    def __init__(self, min_bet: float = 10.0, max_bet: float = 500.0):
        super().__init__(min_bet, max_bet)
        self._sequence = [1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233]

    def _get_index(self, bet_history: list) -> int:
        """Compute current index from history."""
        idx = 0
        for h in bet_history:
            if h.get('won'):
                idx = max(0, idx - 2)
            else:
                idx = min(idx + 1, len(self._sequence) - 1)
        return idx

    def calculate_bet_amount(self, current_stake: float, bet_history: list) -> float:
        idx = self._get_index(bet_history)
        amount = self._sequence[idx] * self.min_bet
        return self._clamp(amount)
