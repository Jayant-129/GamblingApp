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
| `feature/UC6-GamblingApp` | UC6 — Input Validation & Error Handling | ⬜ Pending |
| `feature/UC7-GamblingApp` | UC7 — User Interaction | ⬜ Pending |

---

## UC6 — Input Validation & Error Handling

### Files Added
```
models/
└── validation.py             # ValidationException hierarchy, ValidationErrorType,
                              # ValidationResult, ValidationConfig

services/
└── input_validator.py        # InputValidator, SafeInputHandler
```

### Use Case Operations
- **Validate Initial Stake** — bounds checking, positivity checks
- **Ensure Bet ≤ Current Stake** — bet range validation against max allowed stake
- **Verify Upper > Lower Limit** — limit validation ordering
- **Handle Invalid Numeric Inputs** — NaN/Infinity catching and type coercion
- **Prevent Negative Stakes** — negative value blocking
- **Validate Probability** — constraint checking (0.0 - 1.0)

### Key Classes
| Class | Location |
|-------|----------|
| `ValidationException` | `models/validation.py` |
| `ValidationResult` | `models/validation.py` |
| `ValidationConfig`| `models/validation.py` |
| `ValidationErrorType` | `models/validation.py` |
| `InputValidator` | `services/input_validator.py` |
| `SafeInputHandler` | `services/input_validator.py` |

---

## UC5 — Win/Loss Calculation ✅

Files: `models/win_loss.py` · `services/win_loss_calculator.py`  
Operations: determine outcomes · calculate winnings/loss · running totals · win-loss ratio · streaks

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
