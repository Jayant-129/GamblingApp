"""D'Alembert Strategy — increase by 1 unit on loss, decrease on win."""

from strategies.base_strategy import BaseStrategy


class DAlembertStrategy(BaseStrategy):
    """Gradually increase/decrease bet by one unit (min_bet) increment."""

    def calculate_bet_amount(self, current_stake: float, bet_history: list) -> float:
        if not bet_history:
            return self._clamp(self.min_bet)
        last_amount = bet_history[-1].get('amount', self.min_bet)
        if bet_history[-1].get('won'):
            amount = last_amount - self.min_bet
        else:
            amount = last_amount + self.min_bet
        return self._clamp(max(self.min_bet, amount))
