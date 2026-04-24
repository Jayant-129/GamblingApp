"""
UC1: Gambler Profile Management — Service
create / update / retrieve / validate / reset using raw mysql-connector-python.
"""

from database.connection import execute_query, execute_transaction
from models.gambler_profile import GamblerProfile, BettingPreferences, GamblerStatistics
from models.validation import ValidationConfig, ValidationResult, ValidationErrorType
from config.settings import DEFAULT_MIN_BET, DEFAULT_MAX_BET


class GamblerProfileService:
    """Implements all five Gambler Profile use cases."""

    # ─────────────────────── UC1-1: Create ───────────────────────────────
    def create_gambler(self, username: str, full_name: str, email: str,
                       initial_stake: float, win_threshold: float,
                       loss_threshold: float, min_required_stake: float = 0.0,
                       min_bet: float = DEFAULT_MIN_BET,
                       max_bet: float = DEFAULT_MAX_BET,
                       preferred_game_type: str = "STANDARD") -> GamblerProfile:
        """Validates minimum stake and threshold requirements, then persists."""
        cfg = ValidationConfig()
        if initial_stake <= 0:
            raise ValueError("initial_stake must be positive.")
        if win_threshold <= loss_threshold:
            raise ValueError("win_threshold must be greater than loss_threshold.")
        if initial_stake < min_required_stake:
            raise ValueError(f"Stake {initial_stake:.2f} is below minimum {min_required_stake:.2f}.")

        queries = [
            (
                """
                INSERT INTO GAMBLERS (username, full_name, email, initial_stake,
                    current_stake, win_threshold, loss_threshold, min_required_stake)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (username, full_name, email, initial_stake, initial_stake,
                 win_threshold, loss_threshold, min_required_stake)
            ),
        ]
        ids = execute_transaction(queries)
        gambler_id = ids[0]

        import uuid
        execute_query(
            """
            INSERT INTO STAKE_TRANSACTIONS
                (gambler_id, transaction_type, amount, balance_before, balance_after, transaction_ref)
            VALUES (%s, 'INITIAL_STAKE', %s, 0.0, %s, %s)
            """,
            (gambler_id, initial_stake, initial_stake, f"TXN-{uuid.uuid4().hex[:12].upper()}")
        )

        execute_query(
            """
            INSERT INTO BETTING_PREFERENCES (gambler_id, min_bet, max_bet, preferred_game_type)
            VALUES (%s, %s, %s, %s)
            """,
            (gambler_id, min_bet, max_bet, preferred_game_type)
        )
        return self.get_gambler_by_id(gambler_id)

    # ─────────────────────── UC1-2: Update ───────────────────────────────
    def update_gambler(self, gambler_id: int, full_name: str = None,
                       email: str = None, win_threshold: float = None,
                       loss_threshold: float = None, min_bet: float = None,
                       max_bet: float = None, preferred_game_type: str = None,
                       auto_play_enabled: bool = None) -> bool:
        """Supports updating personal info, preferences, and thresholds."""
        if full_name or email or win_threshold or loss_threshold:
            fields, vals = [], []
            if full_name:
                fields.append("full_name = %s"); vals.append(full_name)
            if email:
                fields.append("email = %s"); vals.append(email)
            if win_threshold is not None:
                fields.append("win_threshold = %s"); vals.append(win_threshold)
            if loss_threshold is not None:
                fields.append("loss_threshold = %s"); vals.append(loss_threshold)
            if fields:
                vals.append(gambler_id)
                execute_query(
                    f"UPDATE GAMBLERS SET {', '.join(fields)} WHERE gambler_id = %s",
                    tuple(vals)
                )

        if any(v is not None for v in [min_bet, max_bet, preferred_game_type, auto_play_enabled]):
            pfields, pvals = [], []
            if min_bet is not None:
                pfields.append("min_bet = %s"); pvals.append(min_bet)
            if max_bet is not None:
                pfields.append("max_bet = %s"); pvals.append(max_bet)
            if preferred_game_type:
                pfields.append("preferred_game_type = %s"); pvals.append(preferred_game_type)
            if auto_play_enabled is not None:
                pfields.append("auto_play_enabled = %s"); pvals.append(auto_play_enabled)
            if pfields:
                pvals.append(gambler_id)
                execute_query(
                    f"UPDATE BETTING_PREFERENCES SET {', '.join(pfields)} WHERE gambler_id = %s",
                    tuple(pvals)
                )
        return True

    # ─────────────────────── UC1-3: Retrieve ─────────────────────────────
    def get_gambler_statistics(self, gambler_id: int) -> GamblerStatistics:
        """Returns detailed statistics and financial status."""
        row = execute_query(
            "SELECT * FROM GAMBLERS WHERE gambler_id = %s", (gambler_id,), fetch_one=True
        )
        if not row:
            raise ValueError(f"Gambler #{gambler_id} not found.")

        agg = execute_query(
            """
            SELECT
                COUNT(b.bet_id) AS total_bets,
                SUM(CASE WHEN gr.outcome = 'WIN' THEN 1 ELSE 0 END) AS wins,
                SUM(CASE WHEN gr.outcome = 'LOSS' THEN 1 ELSE 0 END) AS losses,
                COALESCE(SUM(gr.payout_amount), 0) AS total_winnings,
                COALESCE(SUM(gr.loss_amount), 0) AS total_losses_amount
            FROM BETS b
            LEFT JOIN GAME_RECORDS gr ON b.bet_id = gr.bet_id
            WHERE b.gambler_id = %s
            """,
            (gambler_id,), fetch_one=True
        )
        return GamblerStatistics(
            gambler_id=gambler_id,
            username=row['username'],
            current_stake=float(row['current_stake']),
            initial_stake=float(row['initial_stake']),
            total_bets=int(agg['total_bets'] or 0),
            total_wins=int(agg['wins'] or 0),
            total_losses=int(agg['losses'] or 0),
            total_winnings=float(agg['total_winnings'] or 0),
            total_losses_amount=float(agg['total_losses_amount'] or 0),
            win_threshold=float(row['win_threshold']),
            loss_threshold=float(row['loss_threshold']),
        )

    def get_gambler_by_id(self, gambler_id: int) -> GamblerProfile:
        row = execute_query(
            "SELECT * FROM GAMBLERS WHERE gambler_id = %s", (gambler_id,), fetch_one=True
        )
        return GamblerProfile.from_db_row(row)

    def get_gambler_by_username(self, username: str) -> GamblerProfile:
        row = execute_query(
            "SELECT * FROM GAMBLERS WHERE username = %s", (username,), fetch_one=True
        )
        return GamblerProfile.from_db_row(row)

    # ─────────────────────── UC1-4: Validate ─────────────────────────────
    def validate_eligibility(self, gambler_id: int) -> ValidationResult:
        """Checks eligibility based on stake, thresholds, and account status."""
        result = ValidationResult()
        row = execute_query(
            "SELECT * FROM GAMBLERS WHERE gambler_id = %s", (gambler_id,), fetch_one=True
        )
        if not row:
            result.add_error("Gambler not found.", ValidationErrorType.NULL_ERROR, "gambler_id", gambler_id)
            return result
        if not row['is_active']:
            result.add_error("Account is deactivated.", ValidationErrorType.STAKE_ERROR, "is_active")
        stake = float(row['current_stake'])
        min_req = float(row['min_required_stake'])
        if stake < min_req:
            result.add_error(
                f"Stake {stake:.2f} below minimum {min_req:.2f}.",
                ValidationErrorType.STAKE_ERROR, "current_stake", stake
            )
        if stake >= float(row['win_threshold']):
            result.add_warning("Win threshold already reached.")
        if stake <= float(row['loss_threshold']):
            result.add_error(
                "Loss threshold reached — cannot place more bets.",
                ValidationErrorType.STAKE_ERROR, "current_stake", stake
            )
        return result

    # ─────────────────────── UC1-5: Reset ────────────────────────────────
    def reset_profile(self, gambler_id: int, new_initial_stake: float = None) -> GamblerProfile:
        """Resets profile for new session with proportional threshold adjustments."""
        row = execute_query(
            "SELECT * FROM GAMBLERS WHERE gambler_id = %s", (gambler_id,), fetch_one=True
        )
        if not row:
            raise ValueError(f"Gambler #{gambler_id} not found.")

        orig_initial = float(row['initial_stake'])
        stake = new_initial_stake or orig_initial
        ratio = stake / orig_initial if orig_initial > 0 else 1.0
        new_win = float(row['win_threshold']) * ratio
        new_loss = float(row['loss_threshold']) * ratio

        execute_query(
            """
            UPDATE GAMBLERS
            SET initial_stake = %s, current_stake = %s,
                win_threshold = %s, loss_threshold = %s, is_active = TRUE
            WHERE gambler_id = %s
            """,
            (stake, stake, new_win, new_loss, gambler_id)
        )
        return self.get_gambler_by_id(gambler_id)

    def deactivate(self, gambler_id: int) -> bool:
        execute_query(
            "UPDATE GAMBLERS SET is_active = FALSE WHERE gambler_id = %s", (gambler_id,)
        )
        return True
