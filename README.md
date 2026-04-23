# ♠ Gambling Simulation App

A modular Python gambling simulation app using **`mysql-connector-python`** (no ORM).

---

## Implementation Progress

| Branch | Use Case | Status |
|--------|----------|--------|
| `feature/UC1-GamblingApp` | UC1 — Gambler Profile Management | ✅ Merged |
| `feature/UC2-GamblingApp` | UC2 — Stake Management Operations | ✅ Merged |
| `feature/UC3-GamblingApp` | UC3 — Betting Mechanism | ✅ Merged |
| `feature/UC4-GamblingApp` | UC4 — Game Session Management | ✅ Merged |
| `feature/UC5-GamblingApp` | UC5 — Win/Loss Calculation | ⬜ Pending |
| `feature/UC6-GamblingApp` | UC6 — Input Validation & Error Handling | ⬜ Pending |
| `feature/UC7-GamblingApp` | UC7 — User Interaction | ⬜ Pending |

---

## UC5 — Win/Loss Calculation

### Files Added
```
models/
└── win_loss.py               # OddsConfig, GameResult, WinLossStatistics,
                              # RunningTotals

services/
└── win_loss_calculator.py    # determine_outcome_random, determine_outcome_weighted,
                              # calculate_winnings, calculate_loss,
                              # get_running_totals, get_win_loss_statistics,
                              # get_streaks, save_running_totals_snapshot
```

### Use Case Operations
- **Determine Outcomes** — random/weighted probability outcomes (with house edge)
- **Calculate Winnings** — dynamic payout calculation via `OddsConfig` (Fixed, Decimal, American, Probability)
- **Calculate Losses** — pure loss amount calculations
- **Running Totals** — track session balance history and net profit
- **Compute Win/Loss Ratio** — statistical reporting via `WinLossStatistics`
- **Track Streaks** — current and longest consecutive win/loss streaks

### Key Classes
| Class | Location |
|-------|----------|
| `OddsConfig` | `models/win_loss.py` |
| `GameResult` | `models/win_loss.py` |
| `WinLossStatistics`| `models/win_loss.py` |
| `RunningTotals` | `models/win_loss.py` |
| `WinLossCalculator` | `services/win_loss_calculator.py` |

---

## UC4 — Game Session Management ✅

Files: `models/session.py` · `services/game_session_service.py`  
Operations: start · continue · pause/resume · end

## UC3 — Betting Mechanism ✅

Files: `models/bet.py` · `services/betting_service.py` · `strategies/` (7 files)  

## UC2 — Stake Management Operations ✅

Files: `models/stake.py` · `services/stake_management_service.py`

## UC1 — Gambler Profile Management ✅

Files: `config/` · `database/` · `models/gambler_profile.py` · `services/gambler_profile_service.py`

---

## Setup

```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # set your MySQL credentials
python main.py
```
