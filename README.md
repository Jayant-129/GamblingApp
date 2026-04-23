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
| `feature/UC5-GamblingApp` | UC5 — Win/Loss Calculation | ✅ Merged |
| `feature/UC6-GamblingApp` | UC6 — Input Validation & Error Handling | ✅ Merged |
| `feature/UC7-GamblingApp` | UC7 — User Interaction | ⬜ Pending |

---

## UC7 — User Interaction

### Files Added
```
ui/
├── display.py                # GameStatusDisplay (rich console output)
├── menu.py                   # InteractiveMenu (CLI loop)
└── session_summary.py        # SessionSummary (end-of-session reports)

main.py                       # Application Entry Point
```

### Use Case Operations
- **Display Current Status** — shows stake, targets, and live session stats
- **Prompt for Bet** — interactive prompts using `SafeInputHandler`
- **Show Game Outcome** — colored WIN/LOSS notifications
- **Present Session Summary** — prints comprehensive end-of-session report
- **Interactive Menu** — main loop to orchestrate all services

### Key Classes
| Class | Location |
|-------|----------|
| `GameStatusDisplay` | `ui/display.py` |
| `SessionSummary` | `ui/session_summary.py` |
| `InteractiveMenu` | `ui/menu.py` |

---

## UC6 — Input Validation & Error Handling ✅

Files: `models/validation.py` · `services/input_validator.py`

## UC5 — Win/Loss Calculation ✅

Files: `models/win_loss.py` · `services/win_loss_calculator.py`  

## UC4 — Game Session Management ✅

Files: `models/session.py` · `services/game_session_service.py`  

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
