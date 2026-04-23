"""
UC1: Gambler Profile Management — Models
GamblerProfile entity, BettingPreferences, GamblerStatistics DTO.
"""

from datetime import datetime


class GamblerProfile:
    """
    Stores all gambler information including personal details,
    financial data, and betting history.
    """

    def __init__(
        self,
        gambler_id: int = None,
        username: str = "",
        full_name: str = "",
        email: str = "",
        is_active: bool = True,
        initial_stake: float = 0.0,
        current_stake: float = 0.0,
        win_threshold: float = 0.0,
        loss_threshold: float = 0.0,
        min_required_stake: float = 0.0,
        created_at: datetime = None,
        updated_at: datetime = None,
    ):
        self.gambler_id = gambler_id
        self.username = username
        self.full_name = full_name
        self.email = email
        self.is_active = is_active
        self.initial_stake = initial_stake
        self.current_stake = current_stake
        self.win_threshold = win_threshold
        self.loss_threshold = loss_threshold
        self.min_required_stake = min_required_stake
        self.created_at = created_at or datetime.now()
        self.updated_at = updated_at or datetime.now()

    @classmethod
    def from_db_row(cls, row: dict) -> 'GamblerProfile':
        """Create a GamblerProfile from a database row dictionary."""
        if not row:
            return None
        return cls(
            gambler_id=row.get('gambler_id'),
            username=row.get('username', ''),
            full_name=row.get('full_name', ''),
            email=row.get('email', ''),
            is_active=bool(row.get('is_active', True)),
            initial_stake=float(row.get('initial_stake', 0)),
            current_stake=float(row.get('current_stake', 0)),
            win_threshold=float(row.get('win_threshold', 0)),
            loss_threshold=float(row.get('loss_threshold', 0)),
            min_required_stake=float(row.get('min_required_stake', 0)),
            created_at=row.get('created_at'),
            updated_at=row.get('updated_at'),
        )

    def __repr__(self):
        return (
            f"GamblerProfile(id={self.gambler_id}, user='{self.username}', "
            f"stake={self.current_stake:.2f}, active={self.is_active})"
        )


class BettingPreferences:
    """
    Manages gambler's betting preferences: min/max bet amounts,
    preferred game type, auto-play settings, session limits.
    """

    def __init__(
        self,
        preference_id: int = None,
        gambler_id: int = None,
        min_bet: float = 10.0,
        max_bet: float = 500.0,
        preferred_game_type: str = "STANDARD",
        auto_play_enabled: bool = False,
        auto_play_max_games: int = 0,
        session_loss_limit: float = None,
        session_win_target: float = None,
        updated_at: datetime = None,
    ):
        self.preference_id = preference_id
        self.gambler_id = gambler_id
        self.min_bet = min_bet
        self.max_bet = max_bet
        self.preferred_game_type = preferred_game_type
        self.auto_play_enabled = auto_play_enabled
        self.auto_play_max_games = auto_play_max_games
        self.session_loss_limit = session_loss_limit
        self.session_win_target = session_win_target
        self.updated_at = updated_at or datetime.now()

    @classmethod
    def from_db_row(cls, row: dict) -> 'BettingPreferences':
        """Create BettingPreferences from a database row dictionary."""
        if not row:
            return None
        return cls(
            preference_id=row.get('preference_id'),
            gambler_id=row.get('gambler_id'),
            min_bet=float(row.get('min_bet', 10)),
            max_bet=float(row.get('max_bet', 500)),
            preferred_game_type=row.get('preferred_game_type', 'STANDARD'),
            auto_play_enabled=bool(row.get('auto_play_enabled', False)),
            auto_play_max_games=int(row.get('auto_play_max_games', 0)),
            session_loss_limit=float(row['session_loss_limit']) if row.get('session_loss_limit') else None,
            session_win_target=float(row['session_win_target']) if row.get('session_win_target') else None,
            updated_at=row.get('updated_at'),
        )

    def __repr__(self):
        return (
            f"BettingPreferences(gambler={self.gambler_id}, "
            f"bet=[{self.min_bet:.2f}–{self.max_bet:.2f}], "
            f"game='{self.preferred_game_type}')"
        )


class GamblerStatistics:
    """
    DTO providing comprehensive statistics: win rate, net profit/loss,
    average bet amount, threshold status.
    """

    def __init__(
        self,
        gambler_id: int = None,
        username: str = "",
        current_stake: float = 0.0,
        initial_stake: float = 0.0,
        total_bets: int = 0,
        total_wins: int = 0,
        total_losses: int = 0,
        total_winnings: float = 0.0,
        total_losses_amount: float = 0.0,
        win_threshold: float = 0.0,
        loss_threshold: float = 0.0,
    ):
        self.gambler_id = gambler_id
        self.username = username
        self.current_stake = current_stake
        self.initial_stake = initial_stake
        self.total_bets = total_bets
        self.total_wins = total_wins
        self.total_losses = total_losses
        self.total_winnings = total_winnings
        self.total_losses_amount = total_losses_amount
        self.win_threshold = win_threshold
        self.loss_threshold = loss_threshold

    @property
    def net_profit(self) -> float:
        return self.current_stake - self.initial_stake

    @property
    def win_rate(self) -> float:
        return (self.total_wins / self.total_bets * 100) if self.total_bets > 0 else 0.0

    @property
    def average_bet(self) -> float:
        total = self.total_winnings + self.total_losses_amount
        return (total / self.total_bets) if self.total_bets > 0 else 0.0

    @property
    def is_above_win_threshold(self) -> bool:
        return self.current_stake >= self.win_threshold

    @property
    def is_below_loss_threshold(self) -> bool:
        return self.current_stake <= self.loss_threshold

    def get_threshold_status(self) -> str:
        if self.is_above_win_threshold:
            return "WIN_THRESHOLD_REACHED"
        if self.is_below_loss_threshold:
            return "LOSS_THRESHOLD_REACHED"
        return "WITHIN_BOUNDS"

    def __repr__(self):
        return (
            f"GamblerStats(user='{self.username}', stake={self.current_stake:.2f}, "
            f"profit={self.net_profit:+.2f}, winRate={self.win_rate:.1f}%)"
        )
