"""
UC6: Input Validation and Error Handling — Models
Custom exception hierarchy, ValidationResult, ValidationConfig, ValidationErrorType.
"""

from enum import Enum
from datetime import datetime


# ═══════════════════════════════ Enums ═══════════════════════════════════

class ValidationErrorType(Enum):
    """Categorises all validation errors."""
    STAKE_ERROR = "STAKE_ERROR"
    BET_ERROR = "BET_ERROR"
    LIMIT_ERROR = "LIMIT_ERROR"
    PROBABILITY_ERROR = "PROBABILITY_ERROR"
    NUMERIC_ERROR = "NUMERIC_ERROR"
    RANGE_ERROR = "RANGE_ERROR"
    NULL_ERROR = "NULL_ERROR"


# ═══════════════════════════ Custom Exceptions ═══════════════════════════

class ValidationException(Exception):
    """Base exception with error type, field, and attempted-value tracking."""

    def __init__(self, message: str, error_type: ValidationErrorType,
                 field: str = None, attempted_value=None):
        super().__init__(message)
        self.error_type = error_type
        self.field = field
        self.attempted_value = attempted_value
        self.timestamp = datetime.now()

    def __str__(self):
        parts = [f"[{self.error_type.value}]"]
        if self.field:
            parts.append(f"Field: {self.field}")
        parts.append(str(self.args[0]))
        if self.attempted_value is not None:
            parts.append(f"(attempted: {self.attempted_value})")
        return " | ".join(parts)


class StakeValidationException(ValidationException):
    """Specific to stake-related errors."""

    def __init__(self, message: str, field: str = "stake", attempted_value=None):
        super().__init__(message, ValidationErrorType.STAKE_ERROR, field, attempted_value)


class BetValidationException(ValidationException):
    """Specific to bet amount errors."""

    def __init__(self, message: str, field: str = "bet_amount", attempted_value=None):
        super().__init__(message, ValidationErrorType.BET_ERROR, field, attempted_value)


class LimitValidationException(ValidationException):
    """Specific to limit boundary errors."""

    def __init__(self, message: str, field: str = "limit", attempted_value=None):
        super().__init__(message, ValidationErrorType.LIMIT_ERROR, field, attempted_value)


class ProbabilityValidationException(ValidationException):
    """Specific to probability range errors."""

    def __init__(self, message: str, field: str = "probability", attempted_value=None):
        super().__init__(message, ValidationErrorType.PROBABILITY_ERROR, field, attempted_value)


# ═══════════════════════════ ValidationResult ════════════════════════════

class ValidationResult:
    """Tracks validation success/failure with multiple errors and warnings."""

    def __init__(self):
        self.is_valid = True
        self.errors: list[dict] = []
        self.warnings: list[dict] = []

    def add_error(self, message: str, error_type: ValidationErrorType,
                  field: str = None, attempted_value=None):
        """Add a critical error — marks result as invalid."""
        self.is_valid = False
        self.errors.append({
            'message': message,
            'error_type': error_type.value,
            'field': field,
            'attempted_value': attempted_value,
            'timestamp': datetime.now().isoformat(),
        })

    def add_warning(self, message: str, field: str = None):
        """Add a non-critical warning — does NOT invalidate result."""
        self.warnings.append({
            'message': message,
            'field': field,
            'timestamp': datetime.now().isoformat(),
        })

    def get_summary(self) -> str:
        """Human-readable summary of validation outcome."""
        if self.is_valid and not self.warnings:
            return "✔ Validation passed — no issues."
        lines = []
        if not self.is_valid:
            lines.append(f"✘ Validation FAILED — {len(self.errors)} error(s):")
            for e in self.errors:
                lines.append(f"   • [{e['error_type']}] {e['message']}")
        if self.warnings:
            lines.append(f"⚠ {len(self.warnings)} warning(s):")
            for w in self.warnings:
                lines.append(f"   • {w['message']}")
        return "\n".join(lines)

    def __bool__(self):
        return self.is_valid


# ═══════════════════════════ ValidationConfig ════════════════════════════

class ValidationConfig:
    """Configurable validation rules — centralised configuration management."""

    def __init__(
        self,
        min_stake: float = 1.00,
        max_stake: float = 1_000_000.00,
        min_bet: float = 0.01,
        max_bet: float = 100_000.00,
        min_probability: float = 0.0,
        max_probability: float = 1.0,
        strict_mode: bool = True,
        allow_zero_stake: bool = False,
    ):
        self.min_stake = min_stake
        self.max_stake = max_stake
        self.min_bet = min_bet
        self.max_bet = max_bet
        self.min_probability = min_probability
        self.max_probability = max_probability
        self.strict_mode = strict_mode
        self.allow_zero_stake = allow_zero_stake

    def __repr__(self):
        return (
            f"ValidationConfig(stake=[{self.min_stake}–{self.max_stake}], "
            f"bet=[{self.min_bet}–{self.max_bet}], "
            f"prob=[{self.min_probability}–{self.max_probability}], "
            f"strict={self.strict_mode})"
        )
