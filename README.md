# ♠ Gambling Simulation App

A modular Python gambling simulation app using **`mysql-connector-python`** (no ORM).

---

## Implementation Progress

| Branch | Use Case | Status |
|--------|----------|--------|
| `feature/UC1-GamblingApp` | UC1 — Gambler Profile Management | ✅ Merged |
| `feature/UC2-GamblingApp` | UC2 — Stake Management Operations | ✅ Merged |
| `feature/UC3-GamblingApp` | UC3 — Betting Mechanism | ⬜ Pending |
| `feature/UC4-GamblingApp` | UC4 — Game Session Management | ⬜ Pending |
| `feature/UC5-GamblingApp` | UC5 — Win/Loss Calculation | ⬜ Pending |
| `feature/UC6-GamblingApp` | UC6 — Input Validation & Error Handling | ⬜ Pending |
| `feature/UC7-GamblingApp` | UC7 — User Interaction | ⬜ Pending |

---

## UC2 — Stake Management Operations

### Files Added
```
models/
└── stake.py              # StakeTransaction, TransactionType, StakeBoundary,
                          # StakeMonitor, StakeHistoryReport

services/
└── stake_management_service.py  # initialize, track, calculate, monitor,
                                 # validate, report, deposit
```

### Use Case Operations
- **Initialize** — validate initial stake against boundaries, persist `INITIAL_STAKE` transaction
- **Track** — real-time balance monitoring with peak/lowest/volatility via `StakeMonitor`
- **Calculate** — process bet outcome (`BET_WIN` / `BET_LOSS`) and update stake
- **Monitor** — fluctuation analysis: peak, low, volatility, net change
- **Validate** — boundary check with 20%/80% warning thresholds via `StakeBoundary`
- **Report** — generate `StakeHistoryReport` with transaction-type breakdown and net P/L

### Key Classes
| Class | Location |
|-------|----------|
| `StakeTransaction` | `models/stake.py` |
| `TransactionType` (enum) | `models/stake.py` |
| `StakeBoundary` | `models/stake.py` |
| `StakeMonitor` | `models/stake.py` |
| `StakeHistoryReport` | `models/stake.py` |
| `StakeManagementService` | `services/stake_management_service.py` |

---

## UC1 — Gambler Profile Management ✅

### Files Added (in UC1 branch)
```
config/db_config.py · config/settings.py
database/connection.py · database/schema_initializer.py
models/gambler_profile.py
services/gambler_profile_service.py
requirements.txt · .env.example · .gitignore
```

### Operations: create · update · retrieve · validate · reset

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
cp .env.example .env   # then edit with your MySQL host/user/password
```

### 4. Run
```bash
python main.py   # auto-creates DB + all tables, then launches CLI
```
