# ♠ Gambling Simulation App

A modular Python gambling simulation app using **`mysql-connector-python`** (no ORM).

---

## Implementation Progress

| Branch | Use Case | Status |
|--------|----------|--------|
| `feature/UC1-GamblingApp` | UC1 — Gambler Profile Management | ✅ Merged |
| `feature/UC2-GamblingApp` | UC2 — Stake Management Operations | ⬜ Pending |
| `feature/UC3-GamblingApp` | UC3 — Betting Mechanism | ⬜ Pending |
| `feature/UC4-GamblingApp` | UC4 — Game Session Management | ⬜ Pending |
| `feature/UC5-GamblingApp` | UC5 — Win/Loss Calculation | ⬜ Pending |
| `feature/UC6-GamblingApp` | UC6 — Input Validation & Error Handling | ⬜ Pending |
| `feature/UC7-GamblingApp` | UC7 — User Interaction | ⬜ Pending |

---

## UC1 — Gambler Profile Management

### Files Added
```
config/
├── __init__.py
├── db_config.py          # Reads MySQL credentials from .env
└── settings.py           # App-wide constants and defaults

database/
├── __init__.py
├── connection.py         # MySQL connection helper (no ORM)
└── schema_initializer.py # Creates DB + all 12 tables on startup

models/
├── __init__.py
└── gambler_profile.py    # GamblerProfile, BettingPreferences, GamblerStatistics

services/
├── __init__.py
└── gambler_profile_service.py  # create, update, retrieve, validate, reset

strategies/__init__.py
ui/__init__.py
requirements.txt
.env.example
.gitignore
```

### Use Case Operations
- **Create** — validate minimum stake and thresholds, persist to `GAMBLERS` + `BETTING_PREFERENCES`
- **Update** — update personal info, preferences, and win/loss thresholds
- **Retrieve** — return `GamblerStatistics` DTO with win rate, net profit, threshold status
- **Validate** — check eligibility: active account, stake ≥ min, within thresholds
- **Reset** — reset stake with proportional threshold scaling

### Key Classes
| Class | Location |
|-------|----------|
| `GamblerProfile` | `models/gambler_profile.py` |
| `BettingPreferences` | `models/gambler_profile.py` |
| `GamblerStatistics` | `models/gambler_profile.py` |
| `GamblerProfileService` | `services/gambler_profile_service.py` |

---

## Setup

### 1. Prerequisites
- Python 3.10+ and MySQL 8.0+

### 2. Install dependencies
```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure credentials
```bash
cp .env.example .env   # then edit with your MySQL details
```

### 4. Run
```bash
python main.py   # auto-creates DB + all tables, then launches CLI
```

---

## Database Tables Created on Startup

| # | Table | Purpose |
|---|-------|---------|
| 1 | `GAMBLERS` | Core gambler accounts |
| 2 | `BETTING_PREFERENCES` | Per-gambler betting settings |
| 3 | `SESSIONS` | Gaming session lifecycle |
| 4 | `SESSION_PARAMETERS` | Session configuration snapshot |
| 5 | `BETTING_STRATEGIES` | Strategy reference data (seeded) |
| 6 | `ODDS_CONFIGURATIONS` | Odds types (seeded) |
| 7 | `BETS` | Individual bet records |
| 8 | `GAME_RECORDS` | Resolved game outcomes |
| 9 | `PAUSE_RECORDS` | Session pause/resume audit |
| 10 | `STAKE_TRANSACTIONS` | Full financial audit trail |
| 11 | `RUNNING_TOTALS_SNAPSHOTS` | Per-game cumulative stats |
| 12 | `VALIDATION_EVENTS` | Validation error log |
