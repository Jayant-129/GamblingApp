"""
UC6: Input Validation and Error Handling — Service
All six validation use cases + SafeInputHandler; raw SQL for logging.
"""

import math
import json
from database.connection import execute_query
from models.validation import (
    ValidationResult, ValidationConfig, ValidationErrorType,
    StakeValidationException, BetValidationException,
    LimitValidationException, ProbabilityValidationException, ValidationException
)


class InputValidator:
    """Implements all six Input Validation use cases."""

    def __init__(self, config: ValidationConfig = None):
        self.config = config or ValidationConfig()

    # UC6-1: Validate initial stake
    def validate_initial_stake(self, value) -> ValidationResult:
        result = ValidationResult()
        parsed = self._parse_numeric(value, result, "initial_stake")
        if not result.is_valid:
            return result
        if parsed < 0:
            result.add_error("Stake cannot be negative.", ValidationErrorType.STAKE_ERROR,
                             "initial_stake", parsed)
        elif parsed == 0 and not self.config.allow_zero_stake:
            result.add_error("Stake must be greater than zero.", ValidationErrorType.STAKE_ERROR,
                             "initial_stake", parsed)
        elif parsed < self.config.min_stake:
            result.add_error(
                f"Stake {parsed:.2f} is below minimum {self.config.min_stake:.2f}.",
                ValidationErrorType.RANGE_ERROR, "initial_stake", parsed
            )
        elif parsed > self.config.max_stake:
            result.add_error(
                f"Stake {parsed:.2f} exceeds maximum {self.config.max_stake:.2f}.",
                ValidationErrorType.RANGE_ERROR, "initial_stake", parsed
            )
        return result

    # UC6-2: Ensure bet <= current stake
    def validate_bet_amount(self, bet_amount, current_stake: float) -> ValidationResult:
        result = ValidationResult()
        parsed = self._parse_numeric(bet_amount, result, "bet_amount")
        if not result.is_valid:
            return result
        if parsed <= 0:
            result.add_error("Bet amount must be positive.", ValidationErrorType.BET_ERROR,
                             "bet_amount", parsed)
            return result
        if parsed > current_stake:
            result.add_error(
                f"Bet {parsed:.2f} exceeds current stake {current_stake:.2f}.",
                ValidationErrorType.BET_ERROR, "bet_amount", parsed
            )
        if parsed < self.config.min_bet:
            result.add_error(
                f"Bet {parsed:.2f} is below minimum {self.config.min_bet:.2f}.",
                ValidationErrorType.RANGE_ERROR, "bet_amount", parsed
            )
        if parsed > self.config.max_bet:
            result.add_error(
                f"Bet {parsed:.2f} exceeds maximum {self.config.max_bet:.2f}.",
                ValidationErrorType.RANGE_ERROR, "bet_amount", parsed
            )
        return result

    # UC6-3: Verify upper > lower limit
    def validate_limits(self, lower_limit, upper_limit,
                        initial_stake: float = None) -> ValidationResult:
        result = ValidationResult()
        low = self._parse_numeric(lower_limit, result, "lower_limit")
        high = self._parse_numeric(upper_limit, result, "upper_limit")
        if not result.is_valid:
            return result
        if low < 0:
            result.add_error("Lower limit cannot be negative.", ValidationErrorType.LIMIT_ERROR,
                             "lower_limit", low)
        if high <= low:
            result.add_error(
                f"Upper limit {high:.2f} must be greater than lower limit {low:.2f}.",
                ValidationErrorType.LIMIT_ERROR, "upper_limit", high
            )
        if initial_stake is not None:
            if initial_stake < low or initial_stake > high:
                result.add_error(
                    f"Initial stake {initial_stake:.2f} must be between limits "
                    f"[{low:.2f} – {high:.2f}].",
                    ValidationErrorType.STAKE_ERROR, "initial_stake", initial_stake
                )
        return result

    # UC6-4: Handle invalid numeric inputs
    def parse_and_validate_numeric(self, raw_value, field: str = "value") -> tuple:
        """Returns (float_value, ValidationResult)."""
        result = ValidationResult()
        val = self._parse_numeric(raw_value, result, field)
        return val, result

    # UC6-5: Prevent negative stakes
    def validate_stake_non_negative(self, stake, strict: bool = None) -> ValidationResult:
        result = ValidationResult()
        val = self._parse_numeric(stake, result, "stake")
        if not result.is_valid:
            return result
        use_strict = strict if strict is not None else self.config.strict_mode
        if val < 0:
            result.add_error("Stake cannot be negative.", ValidationErrorType.STAKE_ERROR, "stake", val)
        elif val == 0 and use_strict:
            result.add_error("Stake is zero — strict mode disallows this.",
                             ValidationErrorType.STAKE_ERROR, "stake", val)
        return result

    # UC6-6: Validate probability 0–1
    def validate_probability(self, value, field: str = "probability") -> ValidationResult:
        result = ValidationResult()
        val = self._parse_numeric(value, result, field)
        if not result.is_valid:
            return result
        if val < self.config.min_probability or val > self.config.max_probability:
            result.add_error(
                f"Probability {val} must be between "
                f"{self.config.min_probability} and {self.config.max_probability}.",
                ValidationErrorType.PROBABILITY_ERROR, field, val
            )
        return result

    # ─── Helper ────────────────────────────────────────────────────────
    def _parse_numeric(self, value, result: ValidationResult, field: str) -> float:
        if value is None:
            result.add_error(f"'{field}' is None.", ValidationErrorType.NULL_ERROR, field, None)
            return 0.0
        try:
            val = float(value)
        except (ValueError, TypeError):
            result.add_error(
                f"'{field}' has invalid value: '{value}'.",
                ValidationErrorType.NUMERIC_ERROR, field, value
            )
            return 0.0
        if math.isnan(val):
            result.add_error(f"'{field}' is NaN.", ValidationErrorType.NUMERIC_ERROR, field, value)
            return 0.0
        if math.isinf(val):
            result.add_error(f"'{field}' is Infinite.", ValidationErrorType.NUMERIC_ERROR, field, value)
            return 0.0
        return val

    def log_validation_event(self, operation: str, service: str, method: str,
                              severity: str, result: ValidationResult,
                              context: dict = None):
        """Persist validation events to DB for audit trail."""
        for err in result.errors:
            execute_query(
                """
                INSERT INTO VALIDATION_EVENTS
                    (operation_name, service_name, method_name, severity,
                     error_type, field_name, attempted_value, message, is_recoverable, context_json)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (operation, service, method, 'ERROR',
                 err['error_type'], err['field'],
                 str(err['attempted_value']) if err['attempted_value'] is not None else None,
                 err['message'], False,
                 json.dumps(context) if context else None)
            )
        for warn in result.warnings:
            execute_query(
                """
                INSERT INTO VALIDATION_EVENTS
                    (operation_name, service_name, method_name, severity,
                     message, is_recoverable, context_json)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (operation, service, method, 'WARNING',
                 warn['message'], True,
                 json.dumps(context) if context else None)
            )


class SafeInputHandler:
    """Interactive console input with validation and retry loops."""

    def __init__(self, validator: InputValidator = None):
        self.validator = validator or InputValidator()

    def get_positive_float(self, prompt: str, field: str = "value",
                           max_retries: int = 3) -> float:
        for attempt in range(max_retries):
            raw = input(prompt).strip()
            val, result = self.validator.parse_and_validate_numeric(raw, field)
            if result.is_valid and val > 0:
                return val
            print(f"  ⚠ Invalid: {raw}. Please enter a positive number.")
        raise ValueError(f"Failed to get valid {field} after {max_retries} attempts.")

    def get_optional_float(self, prompt: str, default: float, field: str = "value",
                           max_retries: int = 3) -> float:
        for attempt in range(max_retries):
            raw = input(prompt).strip()
            if not raw:
                return default
            val, result = self.validator.parse_and_validate_numeric(raw, field)
            if result.is_valid and val > 0:
                return val
            print(f"  ⚠ Invalid: {raw}. Please enter a positive number or leave blank for default ({default}).")
        raise ValueError(f"Failed to get valid {field} after {max_retries} attempts.")

    def get_optional_int(self, prompt: str, default: int, field: str = "value",
                         max_retries: int = 3) -> int:
        for attempt in range(max_retries):
            raw = input(prompt).strip()
            if not raw:
                return default
            try:
                val = int(raw)
                if val > 0:
                    return val
            except ValueError:
                pass
            print(f"  ⚠ Invalid: {raw}. Please enter a positive integer or leave blank for default ({default}).")
        raise ValueError(f"Failed to get valid {field} after {max_retries} attempts.")

    def get_float_in_range(self, prompt: str, min_val: float, max_val: float,
                           field: str = "value", max_retries: int = 3) -> float:
        for attempt in range(max_retries):
            raw = input(prompt).strip()
            val, result = self.validator.parse_and_validate_numeric(raw, field)
            if result.is_valid and min_val <= val <= max_val:
                return val
            print(f"  ⚠ Must be between {min_val} and {max_val}.")
        raise ValueError(f"Failed to get valid {field} in range after {max_retries} attempts.")

    def get_int_choice(self, prompt: str, choices: list, max_retries: int = 5) -> int:
        for attempt in range(max_retries):
            raw = input(prompt).strip()
            try:
                val = int(raw)
                if val in choices:
                    return val
            except (ValueError, TypeError):
                pass
            print(f"  ⚠ Please enter one of: {choices}")
        raise ValueError("Invalid menu choice.")
