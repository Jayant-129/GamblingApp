"""
UC2: Stake Management Operations — Models
StakeTransaction, TransactionType, StakeBoundary, StakeMonitor, StakeHistoryReport.
"""

from enum import Enum
from datetime import datetime
import uuid


class TransactionType(Enum):
    """Categorises all transaction types."""
    INITIAL_STAKE = "INITIAL_STAKE"
    BET_PLACED = "BET_PLACED"
    BET_WIN = "BET_WIN"
    BET_LOSS = "BET_LOSS"
    DEPOSIT = "DEPOSIT"
    WITHDRAWAL = "WITHDRAWAL"
    ADJUSTMENT = "ADJUSTMENT"
    RESET = "RESET"


class StakeTransaction:
    """
    Records every stake change with full audit trail.
    Tracks transaction type, amounts, timestamps, and balance changes.
    """

    def __init__(
        self,
        transaction_id: int = None,
        session_id: int = None,
        gambler_id: int = None,
        bet_id: int = None,
        game_id: int = None,
        transaction_type: TransactionType = TransactionType.INITIAL_STAKE,
        amount: float = 0.0,
        balance_before: float = 0.0,
        balance_after: float = 0.0,
        transaction_ref: str = None,
        created_at: datetime = None,
    ):
        self.transaction_id = transaction_id
        self.session_id = session_id
        self.gambler_id = gambler_id
        self.bet_id = bet_id
        self.game_id = game_id
        self.transaction_type = transaction_type
        self.amount = amount
        self.balance_before = balance_before
        self.balance_after = balance_after
        self.transaction_ref = transaction_ref or f"TXN-{uuid.uuid4().hex[:12].upper()}"
        self.created_at = created_at or datetime.now()

    @classmethod
    def from_db_row(cls, row: dict) -> 'StakeTransaction':
        if not row:
            return None
        return cls(
            transaction_id=row.get('transaction_id'),
            session_id=row.get('session_id'),
            gambler_id=row.get('gambler_id'),
            bet_id=row.get('bet_id'),
            game_id=row.get('game_id'),
            transaction_type=TransactionType(row.get('transaction_type', 'INITIAL_STAKE')),
            amount=float(row.get('amount', 0)),
            balance_before=float(row.get('balance_before', 0)),
            balance_after=float(row.get('balance_after', 0)),
            transaction_ref=row.get('transaction_ref'),
            created_at=row.get('created_at'),
        )

    def __repr__(self):
        return (
            f"StakeTransaction({self.transaction_type.value}: "
            f"{self.balance_before:.2f} → {self.balance_after:.2f}, "
            f"amount={self.amount:+.2f})"
        )


class StakeBoundary:
    """
    Manages upper and lower stake limits.
    Configurable warning thresholds (20 % above min, 80 % of max).
    """

    def __init__(
        self,
        lower_limit: float = 0.0,
        upper_limit: float = 0.0,
        warning_lower_factor: float = 0.20,
        warning_upper_factor: float = 0.80,
    ):
        self.lower_limit = lower_limit
        self.upper_limit = upper_limit
        self.warning_lower = lower_limit + (lower_limit * warning_lower_factor)
        self.warning_upper = upper_limit * warning_upper_factor

    def is_within_bounds(self, stake: float) -> bool:
        return self.lower_limit <= stake <= self.upper_limit

    def is_near_lower(self, stake: float) -> bool:
        return stake <= self.warning_lower

    def is_near_upper(self, stake: float) -> bool:
        return stake >= self.warning_upper

    def get_status(self, stake: float) -> str:
        if stake >= self.upper_limit:
            return "UPPER_LIMIT_REACHED"
        if stake <= self.lower_limit:
            return "LOWER_LIMIT_REACHED"
        if self.is_near_upper(stake):
            return "NEAR_UPPER_LIMIT"
        if self.is_near_lower(stake):
            return "NEAR_LOWER_LIMIT"
        return "WITHIN_BOUNDS"

    def __repr__(self):
        return f"StakeBoundary(lower={self.lower_limit:.2f}, upper={self.upper_limit:.2f})"


class StakeMonitor:
    """
    Real-time tracking of stake changes.
    Monitors peak/lowest stake values and calculates volatility.
    """

    def __init__(self, initial_stake: float = 0.0):
        self.initial_stake = initial_stake
        self.current_stake = initial_stake
        self.peak_stake = initial_stake
        self.lowest_stake = initial_stake
        self.stake_history: list[float] = [initial_stake]
        self.change_count = 0

    def update(self, new_stake: float):
        """Record a new stake value."""
        self.current_stake = new_stake
        self.peak_stake = max(self.peak_stake, new_stake)
        self.lowest_stake = min(self.lowest_stake, new_stake)
        self.stake_history.append(new_stake)
        self.change_count += 1

    @property
    def volatility(self) -> float:
        """Standard deviation of stake changes as a rough volatility measure."""
        if len(self.stake_history) < 2:
            return 0.0
        mean = sum(self.stake_history) / len(self.stake_history)
        variance = sum((s - mean) ** 2 for s in self.stake_history) / len(self.stake_history)
        return variance ** 0.5

    @property
    def net_change(self) -> float:
        return self.current_stake - self.initial_stake

    def __repr__(self):
        return (
            f"StakeMonitor(current={self.current_stake:.2f}, "
            f"peak={self.peak_stake:.2f}, low={self.lowest_stake:.2f}, "
            f"volatility={self.volatility:.2f})"
        )


class StakeHistoryReport:
    """
    Comprehensive reporting with summary statistics, transaction-type
    breakdowns, net profit/loss, and detailed transaction history.
    """

    def __init__(self, gambler_id: int, transactions: list[StakeTransaction] = None):
        self.gambler_id = gambler_id
        self.transactions = transactions or []

    @property
    def total_transactions(self) -> int:
        return len(self.transactions)

    @property
    def net_profit_loss(self) -> float:
        if not self.transactions:
            return 0.0
        return self.transactions[-1].balance_after - self.transactions[0].balance_before

    def get_breakdown_by_type(self) -> dict:
        breakdown = {}
        for txn in self.transactions:
            key = txn.transaction_type.value
            if key not in breakdown:
                breakdown[key] = {'count': 0, 'total_amount': 0.0}
            breakdown[key]['count'] += 1
            breakdown[key]['total_amount'] += txn.amount
        return breakdown

    def get_summary(self) -> str:
        lines = [
            f"Stake History Report — Gambler #{self.gambler_id}",
            f"  Total Transactions : {self.total_transactions}",
            f"  Net Profit/Loss    : {self.net_profit_loss:+.2f}",
            "  Breakdown:",
        ]
        for ttype, info in self.get_breakdown_by_type().items():
            lines.append(f"    {ttype}: {info['count']} txn(s), total {info['total_amount']:+.2f}")
        return "\n".join(lines)
