# ♠ Gambling Simulation App

A modular Python gambling simulation app using **`mysql-connector-python`** (no ORM).

---

## Implementation Progress

| Branch | Use Case | Status |
|--------|----------|--------|
| `feature/UC1-GamblingApp` | UC1 — Gambler Profile Management | ✅ Merged |
| `feature/UC2-GamblingApp` | UC2 — Stake Management Operations | ✅ Merged |
| `feature/UC3-GamblingApp` | UC3 — Betting Mechanism | ✅ Merged |
| `feature/UC4-GamblingApp` | UC4 — Game Session Management | ⬜ Pending |
| `feature/UC5-GamblingApp` | UC5 — Win/Loss Calculation | ⬜ Pending |
| `feature/UC6-GamblingApp` | UC6 — Input Validation & Error Handling | ⬜ Pending |
| `feature/UC7-GamblingApp` | UC7 — User Interaction | ⬜ Pending |

---

## UC3 — Betting Mechanism

### Files Added
```
models/
└── bet.py                    # Bet entity, BettingSession

services/
└── betting_service.py        # place_bet, determine_outcome, settle_bet,
                              # place_bet_with_strategy, place_consecutive_bets

strategies/
├── base_strategy.py          # Abstract base class (BaseStrategy)
├── fixed_amount_strategy.py  # Always bet same fixed amount
├── percentage_strategy.py    # Bet 5% of current stake
├── martingale_strategy.py    # Double on loss, reset on win
├── reverse_martingale_strategy.py  # Double on win, reset on loss
├── fibonacci_strategy.py     # Fibonacci sequence on losses
└── dalembert_strategy.py     # +1 unit on loss, -1 unit on win
```

### Use Case Operations
- **Place Single Bet** — `place_bet()` with validation against current stake
- **Determine Outcome** — `determine_bet_outcome()` probability-based random simulation
- **Apply to Stake** — `settle_bet()` auto-updates stake and BETS table
- **Strategy Betting** — `place_bet_with_strategy()` computes amount via chosen strategy
- **Consecutive Bets** — `place_consecutive_bets()` session-based multi-game loop

### Betting Strategies
| Strategy | Behaviour |
|----------|-----------|
| `FIXED` | Always bets the same fixed amount |
| `PERCENTAGE` | Bets 5% of current stake each game |
| `MARTINGALE` | Doubles bet after each loss, resets after win |
| `REVERSE_MARTINGALE` | Doubles bet after each win, resets after loss |
| `FIBONACCI` | Steps through Fibonacci sequence on losses |
| `DALEMBERT` | +1 unit on loss, −1 unit on win |

### Key Classes
| Class | Location |
|-------|----------|
| `Bet` | `models/bet.py` |
| `BettingSession` | `models/bet.py` |
| `BettingService` | `services/betting_service.py` |
| `BaseStrategy` | `strategies/base_strategy.py` |
| 6 strategy classes | `strategies/*.py` |

---

## UC2 — Stake Management Operations ✅

Files: `models/stake.py` · `services/stake_management_service.py`  
Operations: initialize · track · calculate · monitor · validate · report

## UC1 — Gambler Profile Management ✅

Files: `config/` · `database/` · `models/gambler_profile.py` · `services/gambler_profile_service.py`  
Operations: create · update · retrieve · validate · reset

---

## Setup

```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # set your MySQL credentials
python main.py
```
