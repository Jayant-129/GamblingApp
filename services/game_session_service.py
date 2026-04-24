"""
UC4: Game Session Management — Service
start / continue / pause / resume / end; raw SQL.
"""

import time
from datetime import datetime
from database.connection import execute_query
from models.session import (GamingSession, SessionStatus, SessionEndReason,
                             SessionParameters, PauseRecord, GameRecord)
from services.betting_service import BettingService


class GameSessionService:
    """Implements all Game Session Management use cases."""

    def __init__(self):
        self._betting = BettingService()

    # UC4-1: Start new session
    def start_new_session(self, gambler_id: int, params: SessionParameters) -> GamingSession:
        """Initialize session with parameters and validate."""
        if not params.is_valid():
            raise ValueError("Invalid session parameters: upper_limit must exceed lower_limit.")
        gambler = execute_query(
            "SELECT current_stake FROM GAMBLERS WHERE gambler_id = %s",
            (gambler_id,), fetch_one=True
        )
        if not gambler:
            raise ValueError(f"Gambler #{gambler_id} not found.")
        stake = float(gambler['current_stake'])
        if stake < params.lower_limit or stake > params.upper_limit:
            raise ValueError(
                f"Current stake {stake:.2f} is outside session limits "
                f"[{params.lower_limit:.2f} – {params.upper_limit:.2f}]."
            )
        # Check for active session
        active = execute_query(
            """
            SELECT session_id FROM SESSIONS
            WHERE gambler_id = %s AND status IN ('ACTIVE','PAUSED','INITIALIZED')
            """,
            (gambler_id,), fetch_one=True
        )
        if active:
            raise ValueError(f"Gambler #{gambler_id} already has an active session.")

        session_id = execute_query(
            """
            INSERT INTO SESSIONS
                (gambler_id, status, starting_stake, peak_stake, lowest_stake,
                 lower_limit, upper_limit, max_games)
            VALUES (%s, 'ACTIVE', %s, %s, %s, %s, %s, %s)
            """,
            (gambler_id, stake, stake, stake,
             params.lower_limit, params.upper_limit, params.max_games)
        )
        execute_query(
            """
            INSERT INTO SESSION_PARAMETERS
                (session_id, lower_limit, upper_limit, min_bet, max_bet,
                 default_win_probability, max_session_minutes, strict_mode)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (session_id, params.lower_limit, params.upper_limit,
             params.min_bet, params.max_bet, params.default_win_probability,
             params.max_session_minutes, params.strict_mode)
        )
        return self.get_session(session_id)

    # UC4-2: Continue session (play multiple games)
    def continue_session(self, session_id: int, games_to_play: int,
                         strategy_code: str = "FIXED") -> dict:
        """Plays games while checking boundaries after each one."""
        session = self.get_session(session_id)
        if session.status != SessionStatus.ACTIVE:
            raise ValueError(f"Session #{session_id} is not active (status={session.status.value}).")
        params_row = execute_query(
            "SELECT * FROM SESSION_PARAMETERS WHERE session_id = %s",
            (session_id,), fetch_one=True
        )
        win_prob = float(params_row['default_win_probability']) if params_row else 0.5
        results = []
        for _ in range(games_to_play):
            session = self.get_session(session_id)
            if session.status != SessionStatus.ACTIVE:
                break
            if session.games_played >= session.max_games:
                self._end_session(session_id, SessionStatus.ENDED_MANUAL, SessionEndReason.MANUAL_STOP)
                break
            gambler_row = execute_query(
                "SELECT current_stake FROM GAMBLERS WHERE gambler_id = %s",
                (session.gambler_id,), fetch_one=True
            )
            stake = float(gambler_row['current_stake'])
            if stake >= session.upper_limit:
                self._end_session(session_id, SessionStatus.ENDED_WIN, SessionEndReason.UPPER_LIMIT_REACHED)
                break
            if stake <= session.lower_limit:
                self._end_session(session_id, SessionStatus.ENDED_LOSS, SessionEndReason.LOWER_LIMIT_REACHED)
                break
            bet = self._betting.place_bet_with_strategy(
                session_id, session.gambler_id, strategy_code, win_prob
            )
            won = self._betting.determine_bet_outcome(win_prob)
            bet = self._betting.settle_bet(bet, won)
            self._record_game(session_id, bet, won)
            execute_query(
                """
                UPDATE SESSIONS
                SET games_played = games_played + 1,
                    peak_stake = GREATEST(peak_stake, %s),
                    lowest_stake = LEAST(lowest_stake, %s)
                WHERE session_id = %s
                """,
                (bet.stake_after, bet.stake_after, session_id)
            )
            results.append({'won': won, 'stake_after': bet.stake_after, 'bet_amount': bet.bet_amount})
        return {'games_played': len(results), 'results': results, 'session': self.get_session(session_id)}

    # UC4-3: Pause
    def pause_session(self, session_id: int, reason: str = "Manual pause") -> PauseRecord:
        session = self.get_session(session_id)
        if session.status != SessionStatus.ACTIVE:
            raise ValueError("Only active sessions can be paused.")
        execute_query(
            "UPDATE SESSIONS SET status = 'PAUSED' WHERE session_id = %s", (session_id,)
        )
        pause_id = execute_query(
            "INSERT INTO PAUSE_RECORDS (session_id, pause_reason, paused_at) VALUES (%s, %s, NOW())",
            (session_id, reason)
        )
        return PauseRecord(pause_id=pause_id, session_id=session_id, pause_reason=reason)

    # UC4-3: Resume
    def resume_session(self, session_id: int) -> bool:
        execute_query(
            "UPDATE SESSIONS SET status = 'ACTIVE' WHERE session_id = %s AND status = 'PAUSED'",
            (session_id,)
        )
        pause_row = execute_query(
            """
            SELECT pause_id, paused_at FROM PAUSE_RECORDS
            WHERE session_id = %s AND resumed_at IS NULL
            ORDER BY paused_at DESC LIMIT 1
            """,
            (session_id,), fetch_one=True
        )
        if pause_row:
            paused_at = pause_row['paused_at']
            now = datetime.now()
            secs = int((now - paused_at).total_seconds())
            execute_query(
                "UPDATE PAUSE_RECORDS SET resumed_at = %s, pause_seconds = %s WHERE pause_id = %s",
                (now, secs, pause_row['pause_id'])
            )
            execute_query(
                "UPDATE SESSIONS SET total_pause_seconds = total_pause_seconds + %s WHERE session_id = %s",
                (secs, session_id)
            )
        return True

    # UC4-4/5: End session
    def end_session(self, session_id: int) -> GamingSession:
        self._end_session(session_id, SessionStatus.ENDED_MANUAL, SessionEndReason.MANUAL_STOP)
        return self.get_session(session_id)

    def _end_session(self, session_id: int, status: SessionStatus, reason: SessionEndReason):
        session = self.get_session(session_id)
        gambler_row = execute_query(
            "SELECT current_stake FROM GAMBLERS WHERE gambler_id = %s",
            (session.gambler_id,), fetch_one=True
        )
        stake = float(gambler_row['current_stake'])
        execute_query(
            """
            UPDATE SESSIONS
            SET status = %s, end_reason = %s, ending_stake = %s, ended_at = NOW()
            WHERE session_id = %s
            """,
            (status.value, reason.value, stake, session_id)
        )

    def _record_game(self, session_id: int, bet, won: bool):
        outcome = 'WIN' if won else 'LOSS'
        payout = bet.potential_win if won else 0.0
        loss = bet.bet_amount if not won else 0.0
        net = payout - bet.bet_amount if won else -bet.bet_amount
        game_id = execute_query(
            """
            INSERT INTO GAME_RECORDS
                (session_id, bet_id, outcome, payout_amount, loss_amount,
                 net_change, stake_before, stake_after)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (session_id, bet.bet_id, outcome, payout, loss, net,
             bet.stake_before, bet.stake_after)
        )
        import uuid
        txn_type = 'BET_WIN' if won else 'BET_LOSS'
        execute_query(
            """
            INSERT INTO STAKE_TRANSACTIONS
                (session_id, gambler_id, bet_id, game_id, transaction_type,
                 amount, balance_before, balance_after, transaction_ref)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (session_id, bet.gambler_id, bet.bet_id, game_id, txn_type,
             abs(net), bet.stake_before, bet.stake_after, f"TXN-{uuid.uuid4().hex[:12].upper()}")
        )

    def get_session(self, session_id: int) -> GamingSession:
        row = execute_query(
            "SELECT * FROM SESSIONS WHERE session_id = %s", (session_id,), fetch_one=True
        )
        return GamingSession.from_db_row(row)

    def get_active_session(self, gambler_id: int) -> GamingSession:
        row = execute_query(
            """
            SELECT * FROM SESSIONS
            WHERE gambler_id = %s AND status IN ('ACTIVE','PAUSED')
            ORDER BY started_at DESC LIMIT 1
            """,
            (gambler_id,), fetch_one=True
        )
        return GamingSession.from_db_row(row) if row else None
