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

## UC4 — Game Session Management

### Files Added
```
models/
└── session.py               # SessionStatus, SessionEndReason enums,
                             # GamingSession, SessionParameters, GameRecord,
                             # PauseRecord

services/
└── game_session_service.py  # start_new_session, continue_session,
                             # pause_session, resume_session, end_session
```

### Use Case Operations
- **Start New Session** — validates stake within limits, prevents duplicate active sessions, persists to `SESSIONS` + `SESSION_PARAMETERS`
- **Continue Session** — plays N games in loop, checks boundaries after each game, auto-ends on WIN/LOSS limit
- **Pause / Resume** — full pause cycle with duration tracking; records to `PAUSE_RECORDS`
- **End on Upper Limit** — auto-detects win threshold → sets `ENDED_WIN` + `UPPER_LIMIT_REACHED`
- **End on Lower Limit** — auto-detects loss threshold → sets `ENDED_LOSS` + `LOWER_LIMIT_REACHED`
- **Track Duration** — total, active, and paused duration tracked separately

### Session Lifecycle
```
INITIALIZED → ACTIVE → PAUSED ↔ ACTIVE → ENDED_WIN
                                        → ENDED_LOSS
                                        → ENDED_MANUAL
                                        → ENDED_TIMEOUT
```

### Key Classes
| Class | Location |
|-------|----------|
| `GamingSession` | `models/session.py` |
| `SessionStatus` (enum) | `models/session.py` |
| `SessionEndReason` (enum) | `models/session.py` |
| `SessionParameters` | `models/session.py` |
| `GameRecord` | `models/session.py` |
| `PauseRecord` | `models/session.py` |
| `GameSessionService` | `services/game_session_service.py` |

---

## UC3 — Betting Mechanism ✅

Files: `models/bet.py` · `services/betting_service.py` · `strategies/` (7 files)  
Strategies: Fixed · Percentage · Martingale · ReverseMartingale · Fibonacci · D'Alembert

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
