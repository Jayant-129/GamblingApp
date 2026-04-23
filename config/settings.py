"""
Application-wide settings and constants for the Gambling App.
"""

# ──────────────────────────────── Defaults ────────────────────────────────

DEFAULT_INITIAL_STAKE = 1000.00
DEFAULT_WIN_THRESHOLD = 2000.00
DEFAULT_LOSS_THRESHOLD = 100.00
DEFAULT_MIN_REQUIRED_STAKE = 10.00

# ──────────────────────────────── Betting ────────────────────────────────

DEFAULT_MIN_BET = 10.00
DEFAULT_MAX_BET = 500.00
DEFAULT_WIN_PROBABILITY = 0.50

# ──────────────────────────────── Session ────────────────────────────────

DEFAULT_MAX_GAMES = 100
DEFAULT_MAX_SESSION_MINUTES = 120

# ──────────────────────────── Boundary Warnings ──────────────────────────

LOWER_WARNING_THRESHOLD_FACTOR = 0.20   # warn at 20% above min
UPPER_WARNING_THRESHOLD_FACTOR = 0.80   # warn at 80% of max

# ──────────────────────────────── Odds ───────────────────────────────────

DEFAULT_FIXED_MULTIPLIER = 2.0
DEFAULT_HOUSE_EDGE = 0.02

# ──────────────────────────────── Validation ─────────────────────────────

MIN_STAKE_RANGE = (1.00, 1_000_000.00)
MIN_BET_RANGE = (0.01, 100_000.00)
PROBABILITY_RANGE = (0.0, 1.0)

# ──────────────────────────────── Display ────────────────────────────────

APP_NAME = "♠ Gambling Simulation App ♠"
APP_VERSION = "1.0.0"
SEPARATOR_LINE = "═" * 60
