"""
UC2: Stake Management Operations — Service
initialize / track / calculate / monitor / validate / report; raw SQL.
"""

import uuid
from database.connection import execute_query
from models.stake import (StakeTransaction, TransactionType,
                           StakeBoundary, StakeMonitor, StakeHistoryReport)


class StakeManagementService:
    """Implements all six Stake Management use cases."""

    # UC2-1: Initialize
    def initialize_stake(self, gambler_id: int, amount: float,
                         lower_limit: float, upper_limit: float,
                         session_id: int = None) -> StakeTransaction:
        """Validates initial stake against boundaries and persists transaction."""
        boundary = StakeBoundary(lower_limit, upper_limit)
        if not boundary.is_within_bounds(amount):
            raise ValueError(
                f"Initial stake {amount:.2f} is outside bounds "
                f"[{lower_limit:.2f} – {upper_limit:.2f}]."
            )
        execute_query(
            "UPDATE GAMBLERS SET current_stake = %s WHERE gambler_id = %s",
            (amount, gambler_id)
        )
        ref = f"TXN-{uuid.uuid4().hex[:12].upper()}"
        txn_id = execute_query(
            """
            INSERT INTO STAKE_TRANSACTIONS
                (session_id, gambler_id, transaction_type, amount,
                 balance_before, balance_after, transaction_ref)
            VALUES (%s, %s, 'INITIAL_STAKE', %s, 0.00, %s, %s)
            """,
            (session_id, gambler_id, amount, amount, ref)
        )
        return StakeTransaction(
            transaction_id=txn_id, session_id=session_id, gambler_id=gambler_id,
            transaction_type=TransactionType.INITIAL_STAKE, amount=amount,
            balance_before=0.0, balance_after=amount, transaction_ref=ref,
        )

    # UC2-2: Track
    def track_balance(self, gambler_id: int) -> StakeMonitor:
        """Real-time balance monitoring."""
        row = execute_query(
            "SELECT current_stake FROM GAMBLERS WHERE gambler_id = %s",
            (gambler_id,), fetch_one=True
        )
        if not row:
            raise ValueError(f"Gambler #{gambler_id} not found.")
        history_rows = execute_query(
            """
            SELECT balance_after FROM STAKE_TRANSACTIONS
            WHERE gambler_id = %s ORDER BY created_at ASC
            """,
            (gambler_id,), fetch=True
        )
        monitor = StakeMonitor(float(row['current_stake']))
        for h in history_rows:
            monitor.update(float(h['balance_after']))
        return monitor

    # UC2-3: Calculate after bet
    def calculate_after_bet(self, gambler_id: int, session_id: int,
                             bet_id: int, game_id: int, won: bool,
                             bet_amount: float, payout: float) -> StakeTransaction:
        """Processes bet outcome, updates stake, records transaction."""
        row = execute_query(
            "SELECT current_stake FROM GAMBLERS WHERE gambler_id = %s",
            (gambler_id,), fetch_one=True
        )
        balance_before = float(row['current_stake'])
        txn_type = TransactionType.BET_WIN if won else TransactionType.BET_LOSS
        change = payout if won else -bet_amount
        balance_after = max(0.0, balance_before + change)

        execute_query(
            "UPDATE GAMBLERS SET current_stake = %s WHERE gambler_id = %s",
            (balance_after, gambler_id)
        )
        ref = f"TXN-{uuid.uuid4().hex[:12].upper()}"
        txn_id = execute_query(
            """
            INSERT INTO STAKE_TRANSACTIONS
                (session_id, gambler_id, bet_id, game_id, transaction_type,
                 amount, balance_before, balance_after, transaction_ref)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (session_id, gambler_id, bet_id, game_id,
             txn_type.value, abs(change), balance_before, balance_after, ref)
        )
        return StakeTransaction(
            transaction_id=txn_id, session_id=session_id, gambler_id=gambler_id,
            bet_id=bet_id, game_id=game_id, transaction_type=txn_type,
            amount=abs(change), balance_before=balance_before,
            balance_after=balance_after, transaction_ref=ref,
        )

    # UC2-4: Monitor fluctuations
    def monitor_fluctuations(self, gambler_id: int, session_id: int = None) -> dict:
        """Provides fluctuation analysis: peak, low, volatility, changes."""
        query = """
            SELECT balance_after FROM STAKE_TRANSACTIONS
            WHERE gambler_id = %s
        """
        params = [gambler_id]
        if session_id:
            query += " AND session_id = %s"
            params.append(session_id)
        query += " ORDER BY created_at ASC"
        rows = execute_query(query, tuple(params), fetch=True)
        balances = [float(r['balance_after']) for r in rows]
        if not balances:
            return {}
        monitor = StakeMonitor(balances[0])
        for b in balances[1:]:
            monitor.update(b)
        return {
            'peak_stake': monitor.peak_stake,
            'lowest_stake': monitor.lowest_stake,
            'current_stake': monitor.current_stake,
            'volatility': round(monitor.volatility, 4),
            'change_count': monitor.change_count,
            'net_change': round(monitor.net_change, 2),
        }

    # UC2-5: Validate boundaries
    def validate_boundaries(self, gambler_id: int, lower_limit: float,
                             upper_limit: float) -> dict:
        """Checks boundaries and issues warnings when approaching limits."""
        row = execute_query(
            "SELECT current_stake FROM GAMBLERS WHERE gambler_id = %s",
            (gambler_id,), fetch_one=True
        )
        stake = float(row['current_stake'])
        boundary = StakeBoundary(lower_limit, upper_limit)
        return {
            'stake': stake, 'status': boundary.get_status(stake),
            'within_bounds': boundary.is_within_bounds(stake),
            'near_lower': boundary.is_near_lower(stake),
            'near_upper': boundary.is_near_upper(stake),
        }

    # UC2-6: Generate report
    def generate_report(self, gambler_id: int, session_id: int = None,
                        transaction_type: str = None) -> StakeHistoryReport:
        """Generates detailed history report with optional filters."""
        query = "SELECT * FROM STAKE_TRANSACTIONS WHERE gambler_id = %s"
        params = [gambler_id]
        if session_id:
            query += " AND session_id = %s"; params.append(session_id)
        if transaction_type:
            query += " AND transaction_type = %s"; params.append(transaction_type)
        query += " ORDER BY created_at ASC"
        rows = execute_query(query, tuple(params), fetch=True)
        transactions = [StakeTransaction.from_db_row(r) for r in rows]
        return StakeHistoryReport(gambler_id=gambler_id, transactions=transactions)

    def deposit(self, gambler_id: int, amount: float, session_id: int = None) -> StakeTransaction:
        row = execute_query(
            "SELECT current_stake FROM GAMBLERS WHERE gambler_id = %s",
            (gambler_id,), fetch_one=True
        )
        before = float(row['current_stake'])
        after = before + amount
        execute_query(
            "UPDATE GAMBLERS SET current_stake = %s WHERE gambler_id = %s",
            (after, gambler_id)
        )
        ref = f"TXN-{uuid.uuid4().hex[:12].upper()}"
        txn_id = execute_query(
            """
            INSERT INTO STAKE_TRANSACTIONS
                (session_id, gambler_id, transaction_type, amount,
                 balance_before, balance_after, transaction_ref)
            VALUES (%s, %s, 'DEPOSIT', %s, %s, %s, %s)
            """,
            (session_id, gambler_id, amount, before, after, ref)
        )
        return StakeTransaction(
            transaction_id=txn_id, session_id=session_id, gambler_id=gambler_id,
            transaction_type=TransactionType.DEPOSIT, amount=amount,
            balance_before=before, balance_after=after, transaction_ref=ref,
        )
