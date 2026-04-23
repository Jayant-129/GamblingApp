"""
UC5: Win/Loss Calculation — Models
GameResult, WinLossStatistics, RunningTotals, OddsConfig.
"""

from datetime import datetime


class OddsConfig:
    """Represents an odds configuration row."""

    def __init__(self, odds_config_id=None, odds_type="FIXED",
                 fixed_multiplier=2.0, american_odds=None, decimal_odds=None,
                 probability_payout_factor=None, house_edge=0.02, is_default=False):
        self.odds_config_id = odds_config_id
        self.odds_type = odds_type
        self.fixed_multiplier = fixed_multiplier
        self.american_odds = american_odds
        self.decimal_odds = decimal_odds
        self.probability_payout_factor = probability_payout_factor
        self.house_edge = house_edge
        self.is_default = is_default

    def calculate_payout(self, bet_amount: float, win_probability: float = 0.5) -> float:
        """Calculate net payout (profit only) for a winning bet."""
        if self.odds_type == "FIXED":
            return bet_amount * (self.fixed_multiplier - 1)
        if self.odds_type == "DECIMAL":
            return bet_amount * (self.decimal_odds - 1)
        if self.odds_type == "AMERICAN":
            if self.american_odds > 0:
                return bet_amount * self.american_odds / 100
            return bet_amount * 100 / abs(self.american_odds)
        if self.odds_type == "PROBABILITY_BASED":
            factor = self.probability_payout_factor or (1 - self.house_edge)
            return bet_amount * (factor / win_probability - 1) if win_probability > 0 else 0
        return bet_amount

    @classmethod
    def from_db_row(cls, row: dict):
        if not row:
            return None
        return cls(
            odds_config_id=row.get('odds_config_id'),
            odds_type=row.get('odds_type', 'FIXED'),
            fixed_multiplier=float(row.get('fixed_multiplier') or 2.0),
            american_odds=row.get('american_odds'),
            decimal_odds=float(row.get('decimal_odds')) if row.get('decimal_odds') else None,
            probability_payout_factor=float(row.get('probability_payout_factor')) if row.get('probability_payout_factor') else None,
            house_edge=float(row.get('house_edge', 0.02)),
            is_default=bool(row.get('is_default', False)),
        )


class GameResult:
    """Records complete game information with computed winnings."""

    def __init__(self, session_id=None, bet_id=None, odds_config_id=None,
                 outcome='LOSS', payout_amount=0.0, loss_amount=0.0,
                 net_change=0.0, stake_before=0.0, stake_after=0.0,
                 consecutive_win_streak=0, consecutive_loss_streak=0,
                 game_duration_ms=0):
        self.session_id = session_id
        self.bet_id = bet_id
        self.odds_config_id = odds_config_id
        self.outcome = outcome
        self.payout_amount = payout_amount
        self.loss_amount = loss_amount
        self.net_change = net_change
        self.stake_before = stake_before
        self.stake_after = stake_after
        self.consecutive_win_streak = consecutive_win_streak
        self.consecutive_loss_streak = consecutive_loss_streak
        self.game_duration_ms = game_duration_ms

    def __repr__(self):
        return (
            f"GameResult({self.outcome}, net={self.net_change:+.2f}, "
            f"stake={self.stake_after:.2f})"
        )


class WinLossStatistics:
    """Comprehensive statistical analysis of session outcomes."""

    def __init__(self):
        self.total_games = 0
        self.total_wins = 0
        self.total_losses = 0
        self.total_pushes = 0
        self.total_winnings = 0.0
        self.total_losses_amount = 0.0
        self.largest_win = 0.0
        self.largest_loss = 0.0
        self.current_win_streak = 0
        self.current_loss_streak = 0
        self.longest_win_streak = 0
        self.longest_loss_streak = 0

    @property
    def win_rate(self):
        return (self.total_wins / self.total_games) if self.total_games > 0 else 0.0

    @property
    def net_profit(self):
        return self.total_winnings - self.total_losses_amount

    @property
    def profit_factor(self):
        return (self.total_winnings / self.total_losses_amount) if self.total_losses_amount > 0 else 0.0

    @property
    def win_loss_ratio(self):
        return (self.total_wins / self.total_losses) if self.total_losses > 0 else float('inf')

    def record_win(self, amount: float):
        self.total_games += 1
        self.total_wins += 1
        self.total_winnings += amount
        self.largest_win = max(self.largest_win, amount)
        self.current_win_streak += 1
        self.current_loss_streak = 0
        self.longest_win_streak = max(self.longest_win_streak, self.current_win_streak)

    def record_loss(self, amount: float):
        self.total_games += 1
        self.total_losses += 1
        self.total_losses_amount += amount
        self.largest_loss = max(self.largest_loss, amount)
        self.current_loss_streak += 1
        self.current_win_streak = 0
        self.longest_loss_streak = max(self.longest_loss_streak, self.current_loss_streak)

    def get_summary(self) -> dict:
        return {
            'total_games': self.total_games, 'wins': self.total_wins,
            'losses': self.total_losses, 'win_rate': round(self.win_rate * 100, 2),
            'net_profit': round(self.net_profit, 2),
            'profit_factor': round(self.profit_factor, 4),
            'win_loss_ratio': round(self.win_loss_ratio, 4),
            'longest_win_streak': self.longest_win_streak,
            'longest_loss_streak': self.longest_loss_streak,
            'current_win_streak': self.current_win_streak,
            'current_loss_streak': self.current_loss_streak,
            'largest_win': self.largest_win, 'largest_loss': self.largest_loss,
        }


class RunningTotals:
    """Real-time cumulative tracking with balance history."""

    def __init__(self, initial_balance: float = 0.0):
        self.initial_balance = initial_balance
        self.current_balance = initial_balance
        self.balance_history: list[float] = [initial_balance]
        self.total_wagered = 0.0
        self.game_count = 0

    def update(self, new_balance: float, wagered: float = 0.0):
        self.current_balance = new_balance
        self.balance_history.append(new_balance)
        self.total_wagered += wagered
        self.game_count += 1

    @property
    def net_profit(self):
        return self.current_balance - self.initial_balance

    @property
    def roi(self):
        return (self.net_profit / self.total_wagered * 100) if self.total_wagered > 0 else 0.0

    def __repr__(self):
        return (
            f"RunningTotals(balance={self.current_balance:.2f}, "
            f"net={self.net_profit:+.2f}, roi={self.roi:.2f}%)"
        )
