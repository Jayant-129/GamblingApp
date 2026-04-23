# ♠ Gambling Simulation App

A modular Python gambling simulation app using **`mysql-connector-python`** (no ORM).  
The database schema is created **automatically on every startup**.

---

## Project Structure

```
GamblingApp/
├── config/
│   ├── db_config.py          # Reads MySQL credentials from .env
│   └── settings.py           # App-wide constants and defaults
├── database/
│   ├── connection.py         # MySQL connection helper (no ORM)
│   └── schema_initializer.py # ★ Creates DB + all 13 tables on startup
├── models/
│   ├── gambler_profile.py    # UC1: GamblerProfile, BettingPreferences, GamblerStatistics
│   ├── stake.py              # UC2: StakeTransaction, StakeBoundary, StakeMonitor
│   ├── bet.py                # UC3: Bet entity, BettingSession
│   ├── session.py            # UC4: GamingSession, SessionParameters, PauseRecord
│   ├── win_loss.py           # UC5: OddsConfig, GameResult, WinLossStatistics, RunningTotals
│   └── validation.py         # UC6: Custom exceptions, ValidationResult, ValidationConfig
├── services/
│   ├── gambler_profile_service.py    # UC1
│   ├── stake_management_service.py   # UC2
│   ├── betting_service.py            # UC3
│   ├── game_session_service.py       # UC4
│   ├── win_loss_calculator.py        # UC5
│   └── input_validator.py            # UC6
├── strategies/
│   ├── base_strategy.py              # Abstract base class
│   ├── fixed_amount_strategy.py
│   ├── percentage_strategy.py
│   ├── martingale_strategy.py
│   ├── reverse_martingale_strategy.py
│   ├── fibonacci_strategy.py
│   └── dalembert_strategy.py
├── ui/
│   ├── display.py            # UC7: Colorama-powered status display
│   ├── menu.py               # UC7: Full interactive CLI menu
│   └── session_summary.py    # UC7: End-of-session summary report
├── main.py                   # ★ Entry point
├── requirements.txt
├── .env                      # Your MySQL credentials (do not commit)
└── .env.example              # Template
```

---

## Setup

### 1. Prerequisites
- Python 3.10+
- MySQL 8.0+ running locally (or remote)

### 2. Install dependencies

```bash
cd GamblingApp

# Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate      # macOS/Linux
# venv\Scripts\activate       # Windows

# Install packages
pip install -r requirements.txt
```

### 3. Configure MySQL credentials

```bash
cp .env.example .env
```

Edit `.env` with your MySQL details:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password_here
DB_NAME=gambling_app
```

### 4. Run the app

```bash
python main.py
```

On first run the app will:
1. Create the `gambling_app` database (if it doesn't exist)
2. Create all **13 tables** in FK-dependency order
3. Seed reference data (6 betting strategies, 4 odds configurations)
4. Launch the interactive CLI menu

---

## Tables Created (13)

| # | Table | Purpose |
|---|-------|---------|
| 1 | `GAMBLERS` | Core gambler accounts |
| 2 | `BETTING_PREFERENCES` | Per-gambler betting settings |
| 3 | `SESSIONS` | Gaming session lifecycle |
| 4 | `SESSION_PARAMETERS` | Session configuration snapshot |
| 5 | `BETTING_STRATEGIES` | Strategy reference data |
| 6 | `ODDS_CONFIGURATIONS` | Odds types (Fixed, Decimal, American, Probability) |
| 7 | `BETS` | Individual bet records |
| 8 | `GAME_RECORDS` | Resolved game outcomes |
| 9 | `PAUSE_RECORDS` | Session pause/resume audit |
| 10 | `STAKE_TRANSACTIONS` | Full financial audit trail |
| 11 | `RUNNING_TOTALS_SNAPSHOTS` | Per-game cumulative stats |
| 12 | `VALIDATION_EVENTS` | Validation error log |

---

## Use Cases

| UC | Description |
|----|-------------|
| UC1 | Gambler Profile Management (create, update, retrieve, validate, reset) |
| UC2 | Stake Management Operations (initialize, track, calculate, monitor, validate, report) |
| UC3 | Betting Mechanism (place, determine outcome, settle, strategies, consecutive) |
| UC4 | Game Session Management (start, continue, pause/resume, end on limits) |
| UC5 | Win/Loss Calculation (outcomes, winnings, losses, running totals, streaks) |
| UC6 | Input Validation & Error Handling (stake, bet, limits, numeric, probability) |
| UC7 | User Interaction (status display, bet prompt, outcome, session summary, menu) |

## Betting Strategies

| Strategy | Description |
|----------|-------------|
| `FIXED` | Always bet the same fixed amount |
| `PERCENTAGE` | Bet 5% of current stake |
| `MARTINGALE` | Double after loss, reset after win |
| `REVERSE_MARTINGALE` | Double after win, reset after loss |
| `FIBONACCI` | Follow Fibonacci sequence on losses |
| `DALEMBERT` | +1 unit on loss, −1 unit on win |

---

## Verify Schema After First Run

```sql
USE gambling_app;
SHOW TABLES;
DESCRIBE GAMBLERS;
DESCRIBE SESSIONS;
SELECT * FROM BETTING_STRATEGIES;
SELECT * FROM ODDS_CONFIGURATIONS;
```
