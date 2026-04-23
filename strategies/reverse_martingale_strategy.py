"""Reverse Martingale Strategy — double after win, reset after loss."""

from strategies.base_strategy import BaseStrategy


class ReverseMartingaleStrategy(BaseStrategy):
    """Double bet after each win, reset to base amount after a loss."""

    def calculate_bet_amount(self, current_stake: float, bet_history: list) -> float:
        if not bet_history:
            return self._clamp(self.min_bet)
        last = bet_history[-1]
        if not last.get('won', False):
            return self._clamp(self.min_bet)
        return self._clamp(last.get('amount', self.min_bet) * 2)
