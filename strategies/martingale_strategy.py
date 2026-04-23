"""Martingale Strategy — double bet after each loss, reset after win."""

from strategies.base_strategy import BaseStrategy


class MartingaleStrategy(BaseStrategy):
    """Double bet after each loss, reset to base amount after a win."""

    def calculate_bet_amount(self, current_stake: float, bet_history: list) -> float:
        if not bet_history:
            return self._clamp(self.min_bet)
        last = bet_history[-1]
        if last.get('won', False):
            return self._clamp(self.min_bet)
        return self._clamp(last.get('amount', self.min_bet) * 2)
