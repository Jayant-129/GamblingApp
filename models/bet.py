"""
UC3: Betting Mechanism — Models
Bet entity, BettingSession.
"""

from datetime import datetime


class Bet:
    """Complete bet tracking with IDs, amounts, probabilities."""

    def __init__(self, bet_id=None, session_id=None, gambler_id=None,
                 strategy_id=None, game_index=0, bet_amount=0.0,
                 win_probability=0.5, odds_type="FIXED", odds_value=2.0,
                 potential_win=None, stake_before=0.0, stake_after=None,
                 is_settled=False, placed_at=None):
        self.bet_id = bet_id
        self.session_id = session_id
        self.gambler_id = gambler_id
        self.strategy_id = strategy_id
        self.game_index = game_index
        self.bet_amount = bet_amount
        self.win_probability = win_probability
        self.odds_type = odds_type
        self.odds_value = odds_value
        self.potential_win = potential_win if potential_win is not None else bet_amount * odds_value
        self.stake_before = stake_before
        self.stake_after = stake_after
        self.is_settled = is_settled
        self.placed_at = placed_at or datetime.now()

    def settle(self, won: bool):
        if won:
            self.stake_after = self.stake_before - self.bet_amount + self.potential_win
        else:
            self.stake_after = self.stake_before - self.bet_amount
        self.is_settled = True

    @classmethod
    def from_db_row(cls, row: dict):
        if not row:
            return None
        return cls(
            bet_id=row.get('bet_id'), session_id=row.get('session_id'),
            gambler_id=row.get('gambler_id'), strategy_id=row.get('strategy_id'),
            game_index=row.get('game_index', 0),
            bet_amount=float(row.get('bet_amount', 0)),
            win_probability=float(row.get('win_probability', 0.5)),
            odds_type=row.get('odds_type', 'FIXED'),
            odds_value=float(row.get('odds_value', 2.0)),
            potential_win=float(row.get('potential_win', 0)),
            stake_before=float(row.get('stake_before', 0)),
            stake_after=float(row['stake_after']) if row.get('stake_after') is not None else None,
            is_settled=bool(row.get('is_settled', False)),
            placed_at=row.get('placed_at'),
        )


class BettingSession:
    """Tracks all bets in a gaming session."""

    def __init__(self, session_id: int, gambler_id: int):
        self.session_id = session_id
        self.gambler_id = gambler_id
        self.bets = []
        self.started_at = datetime.now()
        self.ended_at = None

    def add_bet(self, bet: Bet):
        self.bets.append(bet)

    @property
    def total_bets(self):
        return len(self.bets)

    @property
    def total_wagered(self):
        return sum(b.bet_amount for b in self.bets)

    def get_summary(self):
        settled = [b for b in self.bets if b.is_settled]
        wins = sum(1 for b in settled if b.stake_after and b.stake_after > b.stake_before)
        losses = sum(1 for b in settled if b.stake_after and b.stake_after < b.stake_before)
        return {
            'session_id': self.session_id, 'total_bets': self.total_bets,
            'settled': len(settled), 'wins': wins, 'losses': losses,
            'total_wagered': self.total_wagered,
        }
