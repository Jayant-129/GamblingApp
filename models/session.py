"""
UC4: Game Session Management — Models
SessionStatus, SessionEndReason enums, GameRecord, SessionParameters,
PauseRecord, GamingSession.
"""

from enum import Enum
from datetime import datetime


class SessionStatus(Enum):
    INITIALIZED = "INITIALIZED"
    ACTIVE = "ACTIVE"
    PAUSED = "PAUSED"
    ENDED_WIN = "ENDED_WIN"
    ENDED_LOSS = "ENDED_LOSS"
    ENDED_MANUAL = "ENDED_MANUAL"
    ENDED_TIMEOUT = "ENDED_TIMEOUT"


class SessionEndReason(Enum):
    UPPER_LIMIT_REACHED = "UPPER_LIMIT_REACHED"
    LOWER_LIMIT_REACHED = "LOWER_LIMIT_REACHED"
    MANUAL_STOP = "MANUAL_STOP"
    TIMEOUT = "TIMEOUT"
    NOT_ENDED = "NOT_ENDED"


class SessionParameters:
    """Configurable session limits — min/max bet, boundaries, duration."""

    def __init__(self, lower_limit=100.0, upper_limit=2000.0,
                 min_bet=10.0, max_bet=500.0, default_win_probability=0.5,
                 max_session_minutes=120, max_games=100, strict_mode=True):
        self.lower_limit = lower_limit
        self.upper_limit = upper_limit
        self.min_bet = min_bet
        self.max_bet = max_bet
        self.default_win_probability = default_win_probability
        self.max_session_minutes = max_session_minutes
        self.max_games = max_games
        self.strict_mode = strict_mode

    def is_valid(self):
        return self.upper_limit > self.lower_limit and self.max_bet >= self.min_bet

    @classmethod
    def from_db_row(cls, row: dict):
        if not row:
            return None
        return cls(
            lower_limit=float(row.get('lower_limit', 100)),
            upper_limit=float(row.get('upper_limit', 2000)),
            min_bet=float(row.get('min_bet', 10)),
            max_bet=float(row.get('max_bet', 500)),
            default_win_probability=float(row.get('default_win_probability', 0.5)),
            max_session_minutes=int(row.get('max_session_minutes', 120)),
            strict_mode=bool(row.get('strict_mode', True)),
        )


class GameRecord:
    """Records each individual game played."""

    def __init__(self, game_id=None, session_id=None, bet_id=None,
                 odds_config_id=None, outcome='LOSS', payout_amount=0.0,
                 loss_amount=0.0, net_change=0.0, stake_before=0.0,
                 stake_after=0.0, consecutive_win_streak=0,
                 consecutive_loss_streak=0, game_duration_ms=0, resolved_at=None):
        self.game_id = game_id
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
        self.resolved_at = resolved_at or datetime.now()

    @classmethod
    def from_db_row(cls, row: dict):
        if not row:
            return None
        return cls(
            game_id=row.get('game_id'), session_id=row.get('session_id'),
            bet_id=row.get('bet_id'), odds_config_id=row.get('odds_config_id'),
            outcome=row.get('outcome', 'LOSS'),
            payout_amount=float(row.get('payout_amount', 0)),
            loss_amount=float(row.get('loss_amount', 0)),
            net_change=float(row.get('net_change', 0)),
            stake_before=float(row.get('stake_before', 0)),
            stake_after=float(row.get('stake_after', 0)),
            consecutive_win_streak=int(row.get('consecutive_win_streak', 0)),
            consecutive_loss_streak=int(row.get('consecutive_loss_streak', 0)),
            game_duration_ms=int(row.get('game_duration_ms', 0)),
            resolved_at=row.get('resolved_at'),
        )

    def __repr__(self):
        return (
            f"GameRecord(#{self.game_id}, {self.outcome}, "
            f"net={self.net_change:+.2f}, stake={self.stake_after:.2f})"
        )


class PauseRecord:
    """Tracks each pause/resume cycle with duration."""

    def __init__(self, pause_id=None, session_id=None, pause_reason="",
                 paused_at=None, resumed_at=None, pause_seconds=None):
        self.pause_id = pause_id
        self.session_id = session_id
        self.pause_reason = pause_reason
        self.paused_at = paused_at or datetime.now()
        self.resumed_at = resumed_at
        self.pause_seconds = pause_seconds

    def resume(self):
        self.resumed_at = datetime.now()
        delta = self.resumed_at - self.paused_at
        self.pause_seconds = int(delta.total_seconds())

    @classmethod
    def from_db_row(cls, row: dict):
        if not row:
            return None
        return cls(
            pause_id=row.get('pause_id'), session_id=row.get('session_id'),
            pause_reason=row.get('pause_reason', ''),
            paused_at=row.get('paused_at'), resumed_at=row.get('resumed_at'),
            pause_seconds=row.get('pause_seconds'),
        )


class GamingSession:
    """Represents a single gaming session with full lifecycle management."""

    def __init__(self, session_id=None, gambler_id=None,
                 status=SessionStatus.INITIALIZED, end_reason=None,
                 starting_stake=0.0, ending_stake=None, peak_stake=0.0,
                 lowest_stake=0.0, lower_limit=0.0, upper_limit=0.0,
                 max_games=100, games_played=0, total_pause_seconds=0,
                 started_at=None, ended_at=None):
        self.session_id = session_id
        self.gambler_id = gambler_id
        self.status = status
        self.end_reason = end_reason
        self.starting_stake = starting_stake
        self.ending_stake = ending_stake
        self.peak_stake = peak_stake or starting_stake
        self.lowest_stake = lowest_stake or starting_stake
        self.lower_limit = lower_limit
        self.upper_limit = upper_limit
        self.max_games = max_games
        self.games_played = games_played
        self.total_pause_seconds = total_pause_seconds
        self.started_at = started_at or datetime.now()
        self.ended_at = ended_at
        self.game_records: list = []
        self.pause_records: list = []

    @property
    def is_active(self):
        return self.status in (SessionStatus.ACTIVE, SessionStatus.PAUSED)

    @property
    def total_duration_seconds(self):
        end = self.ended_at or datetime.now()
        return int((end - self.started_at).total_seconds())

    @property
    def active_duration_seconds(self):
        return self.total_duration_seconds - self.total_pause_seconds

    @classmethod
    def from_db_row(cls, row: dict):
        if not row:
            return None
        return cls(
            session_id=row.get('session_id'), gambler_id=row.get('gambler_id'),
            status=SessionStatus(row.get('status', 'INITIALIZED')),
            end_reason=SessionEndReason(row['end_reason']) if row.get('end_reason') else None,
            starting_stake=float(row.get('starting_stake', 0)),
            ending_stake=float(row['ending_stake']) if row.get('ending_stake') else None,
            peak_stake=float(row.get('peak_stake', 0)),
            lowest_stake=float(row.get('lowest_stake', 0)),
            lower_limit=float(row.get('lower_limit', 0)),
            upper_limit=float(row.get('upper_limit', 0)),
            max_games=int(row.get('max_games', 100)),
            games_played=int(row.get('games_played', 0)),
            total_pause_seconds=int(row.get('total_pause_seconds', 0)),
            started_at=row.get('started_at'), ended_at=row.get('ended_at'),
        )

    def __repr__(self):
        return (
            f"GamingSession(#{self.session_id}, gambler={self.gambler_id}, "
            f"status={self.status.value}, games={self.games_played})"
        )
