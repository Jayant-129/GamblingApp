"""
UC7: User Interaction — Interactive Menu
Full interactive menu system for the Gambling App.
"""

from config.settings import APP_NAME, APP_VERSION, SEPARATOR_LINE
from services.gambler_profile_service import GamblerProfileService
from services.stake_management_service import StakeManagementService
from services.game_session_service import GameSessionService
from services.betting_service import BettingService
from services.win_loss_calculator import WinLossCalculator
from services.input_validator import InputValidator, SafeInputHandler
from models.session import SessionParameters
from models.validation import ValidationConfig
from models.win_loss import OddsConfig
from database.connection import execute_query
from ui.display import GameStatusDisplay
from ui.session_summary import SessionSummary


class InteractiveMenu:
    """
    Main interactive menu — orchestrates all 7 use cases.
    UC7-5: Provide interactive menu for operations.
    """

    def __init__(self):
        self._gambler_svc = GamblerProfileService()
        self._stake_svc = StakeManagementService()
        self._session_svc = GameSessionService()
        self._betting_svc = BettingService()
        self._calc = WinLossCalculator()
        self._validator = InputValidator()
        self._handler = SafeInputHandler(self._validator)
        self._display = GameStatusDisplay()
        self._summary = SessionSummary()

        self._gambler = None       # active GamblerProfile
        self._session = None       # active GamingSession
        self._active_odds = None   # active OddsConfig for the session

    # ────────────────────────── Main Loop ────────────────────────────────
    def run(self):
        self._print_welcome()
        while True:
            try:
                choice = self._main_menu()
                if choice == 1:
                    self._start_new_session()
                elif choice == 2:
                    self._view_status()
                elif choice == 3:
                    self._place_bet()
                elif choice == 4:
                    self._auto_play()
                elif choice == 5:
                    self._pause_session()
                elif choice == 6:
                    self._end_session()
                elif choice == 7:
                    self._display_stake_report()
                elif choice == 8:
                    self._update_profile()
                elif choice == 0:
                    self._exit()
                    break
            except KeyboardInterrupt:
                print("\n")
                self._display.display_warning("Interrupted — returning to menu.")
            except Exception as e:
                self._display.display_error(str(e))

    # ─────────────────────── Menu Display ────────────────────────────────
    def _print_welcome(self):
        print(f"\n{'♠' * 60}")
        print(f"  {APP_NAME}  v{APP_VERSION}")
        print(f"{'♠' * 60}\n")

    def _main_menu(self) -> int:
        print(f"\n{SEPARATOR_LINE}")
        if self._gambler:
            print(f"  Player: {self._gambler.username}  "
                  f"| Stake: ${self._gambler.current_stake:,.2f}")
            print(f"{'─' * 60}")
        print(f"  1. Start New Session")
        print(f"  2. View Status")
        print(f"  3. Place Bet")
        print(f"  4. Auto-Play (multiple games)")
        print(f"  5. Pause Session")
        print(f"  6. End Session")
        print(f"  7. Stake History Report")
        print(f"  8. Update Player Profile")
        print(f"  0. Exit")
        print(f"{SEPARATOR_LINE}")
        return self._handler.get_int_choice("  Choose: ", list(range(9)) + [0])

    # ─────────────────────── Actions ─────────────────────────────────────

    def _start_new_session(self):
        self._display.display_banner("Start New Session")
        if not self._gambler:
            self._gambler = self._create_or_load_gambler()
        if not self._gambler:
            return

        # Refresh stake from DB
        self._gambler = self._gambler_svc.get_gambler_by_id(self._gambler.gambler_id)

        print(f"\n  Configure session limits for stake: "
              f"${self._gambler.current_stake:,.2f}")

        lower = self._handler.get_optional_float(
            f"  Lower limit (loss stop) [default={self._gambler.loss_threshold:.2f}]: ",
            self._gambler.loss_threshold, "lower_limit"
        )
        upper = self._handler.get_optional_float(
            f"  Upper limit (win stop) [default={self._gambler.win_threshold:.2f}]: ",
            self._gambler.win_threshold, "upper_limit"
        )
        min_bet = self._handler.get_optional_float("  Min bet [default=10.0]: ", 10.0, "min_bet")
        max_bet = self._handler.get_optional_float(f"  Max bet [default={min(500.0, self._gambler.current_stake):.2f}]: ", min(500.0, self._gambler.current_stake), "max_bet")
        max_minutes = self._handler.get_optional_int("  Max session minutes [default=120]: ", 120, "max_minutes")
        max_games = self._handler.get_optional_int("  Max games [default=100]: ", 100, "max_games")

        result = self._validator.validate_limits(lower, upper, self._gambler.current_stake)
        if not result:
            print(result.get_summary())
            return

        # Choose odds config
        odds_list = execute_query("SELECT * FROM ODDS_CONFIGURATIONS", fetch=True)
        print("\n  Available Odds Configurations:")
        for idx, oc in enumerate(odds_list, 1):
            name = oc['odds_type']
            is_def = " (DEFAULT)" if oc['is_default'] else ""
            print(f"  {idx}. {name}{is_def}")
        
        choice_idx = self._handler.get_optional_int(f"  Choose odds configuration (1-{len(odds_list)}) [Leave blank for default]: ", 0)
        
        if 0 < choice_idx <= len(odds_list):
            selected_odds = odds_list[choice_idx - 1]
        else:
            selected_odds = next((o for o in odds_list if o['is_default']), odds_list[0])
            
        self._active_odds = OddsConfig.from_db_row(selected_odds)
        print(f"  Selected Odds: {self._active_odds.odds_type}")

        params = SessionParameters(
            lower_limit=lower, upper_limit=upper,
            min_bet=min_bet, max_bet=max_bet,
            default_win_probability=0.5, max_session_minutes=max_minutes, max_games=max_games
        )
        self._session = self._session_svc.start_new_session(self._gambler.gambler_id, params)
        self._display.display_success(
            f"Session #{self._session.session_id} started! "
            f"Limits: [{lower:.2f} – {upper:.2f}]"
        )

    def _create_or_load_gambler(self):
        print(f"\n  1. Create new player")
        print(f"  2. Load existing player")
        choice = self._handler.get_int_choice("  Choose: ", [1, 2])
        if choice == 1:
            username = input("  Username: ").strip()
            full_name = input("  Full name: ").strip()
            email = input("  Email: ").strip()
            stake = self._handler.get_positive_float("  Initial stake ($): ", "initial_stake")
            win_t = self._handler.get_positive_float("  Win threshold ($): ", "win_threshold")
            loss_t = self._handler.get_positive_float("  Loss threshold ($): ", "loss_threshold")
            gambler = self._gambler_svc.create_gambler(
                username, full_name, email, stake, win_t, loss_t
            )
            self._display.display_success(f"Player '{username}' created! ID: #{gambler.gambler_id}")
            return gambler
        else:
            username = input("  Username: ").strip()
            gambler = self._gambler_svc.get_gambler_by_username(username)
            if not gambler:
                self._display.display_error(f"Player '{username}' not found.")
                return None
            self._display.display_success(f"Loaded '{gambler.username}'.")
            return gambler

    def _view_status(self):
        """UC7-1: Display current stake and game status."""
        if not self._gambler:
            self._display.display_warning("No player loaded. Start a session first.")
            return
        self._gambler = self._gambler_svc.get_gambler_by_id(self._gambler.gambler_id)
        if self._session:
            self._session = self._session_svc.get_session(self._session.session_id)
        stats = None
        if self._session:
            stats = self._calc.get_win_loss_statistics(self._session.session_id)
        self._display.display_current_status(self._gambler, self._session, stats)

    def _place_bet(self):
        """UC7-2/3: Prompt for bet, show outcome and updated stake."""
        if not self._session or self._session.status.value != 'ACTIVE':
            self._display.display_warning("No active session. Start a session first.")
            return
        self._gambler = self._gambler_svc.get_gambler_by_id(self._gambler.gambler_id)
        print(f"\n  Current stake: ${self._gambler.current_stake:,.2f}")

        bet_amount = self._handler.get_positive_float("  Bet amount ($): ", "bet_amount")
        result = self._validator.validate_bet_amount(bet_amount, self._gambler.current_stake)
        if not result:
            print(result.get_summary())
            return

        odds_val = 2.0
        if self._active_odds:
            if self._active_odds.odds_type == 'FIXED':
                odds_val = self._active_odds.fixed_multiplier
            elif self._active_odds.odds_type == 'DECIMAL':
                odds_val = self._active_odds.decimal_odds
            elif self._active_odds.odds_type == 'PROBABILITY_BASED':
                odds_val = self._active_odds.probability_payout_factor
                
        bet = self._betting_svc.place_bet(
            self._session.session_id, self._gambler.gambler_id, bet_amount,
            odds_type=self._active_odds.odds_type if self._active_odds else 'FIXED',
            odds_value=odds_val
        )
        won = self._betting_svc.determine_bet_outcome(0.5)
        bet = self._betting_svc.settle_bet(bet, won)
        self._session_svc._record_game(self._session.session_id, bet, won)

        # Update session stats
        from database.connection import execute_query
        execute_query(
            """
            UPDATE SESSIONS
            SET games_played = games_played + 1,
                peak_stake = GREATEST(peak_stake, %s),
                lowest_stake = LEAST(lowest_stake, %s)
            WHERE session_id = %s
            """,
            (bet.stake_after, bet.stake_after, self._session.session_id)
        )
        self._display.display_game_outcome(won, bet_amount, bet.stake_before, bet.stake_after)
        self._check_boundaries(bet.stake_after)

    def _auto_play(self):
        """Play multiple games automatically."""
        if not self._session or self._session.status.value != 'ACTIVE':
            self._display.display_warning("No active session.")
            return
        count = int(self._handler.get_positive_float("  Number of games: ", "games"))
        strategy_map = {
            1: 'FIXED', 2: 'PERCENTAGE', 3: 'MARTINGALE',
            4: 'REVERSE_MARTINGALE', 5: 'FIBONACCI', 6: 'DALEMBERT'
        }
        print("\n  Strategy: 1=Fixed  2=Percentage  3=Martingale  "
              "4=ReverseMartingale  5=Fibonacci  6=DAlembert")
        sc = self._handler.get_int_choice("  Choose strategy: ", list(strategy_map.keys()))
        strategy = strategy_map[sc]
        self._display.display_info(f"Auto-playing {count} games with {strategy} strategy...")
        result = self._session_svc.continue_session(
            self._session.session_id, int(count), strategy
        )
        played = result['games_played']
        wins = sum(1 for r in result['results'] if r.get('won'))
        self._display.display_success(
            f"Played {played} games — {wins} wins, "
            f"{played - wins} losses"
        )
        self._session = result['session']
        self._gambler = self._gambler_svc.get_gambler_by_id(self._gambler.gambler_id)
        if self._gambler:
            self._check_boundaries(self._gambler.current_stake)

    def _pause_session(self):
        """UC7: Pause session."""
        if not self._session:
            self._display.display_warning("No active session.")
            return
        if self._session.status.value == 'PAUSED':
            self._session_svc.resume_session(self._session.session_id)
            self._session = self._session_svc.get_session(self._session.session_id)
            self._display.display_success("Session resumed.")
        else:
            reason = input("  Pause reason (optional): ").strip() or "Manual pause"
            self._session_svc.pause_session(self._session.session_id, reason)
            self._session = self._session_svc.get_session(self._session.session_id)
            self._display.display_success("Session paused. Choose '5' again to resume.")

    def _end_session(self):
        """UC7-4: Present session summary at conclusion."""
        if not self._session:
            self._display.display_warning("No active session.")
            return
        self._session_svc.end_session(self._session.session_id)
        self._session = self._session_svc.get_session(self._session.session_id)
        self._gambler = self._gambler_svc.get_gambler_by_id(self._gambler.gambler_id)
        stats = self._calc.get_win_loss_statistics(self._session.session_id)
        rt = self._calc.get_running_totals(self._session.session_id)
        self._summary.display(self._session, self._gambler, stats, rt)
        self._session = None

    def _display_stake_report(self):
        if not self._gambler:
            self._display.display_warning("No player loaded.")
            return
        sid = self._session.session_id if self._session else None
        report = self._stake_svc.generate_report(self._gambler.gambler_id, sid)
        print(f"\n{report.get_summary()}\n")

    def _update_profile(self):
        if not self._gambler:
            self._display.display_warning("No player loaded. Load a player first.")
            return
        print(f"\n{SEPARATOR_LINE}")
        print(f"  Update Player Profile: {self._gambler.username}")
        print(f"{SEPARATOR_LINE}")
        
        full_name = input(f"  New full name (current: {self._gambler.full_name}) [Leave blank to skip]: ").strip()
        email = input(f"  New email (current: {self._gambler.email}) [Leave blank to skip]: ").strip()
        
        win_t_str = input(f"  New win threshold (current: {self._gambler.win_threshold}) [Leave blank to skip]: ").strip()
        win_t = float(win_t_str) if win_t_str else None
        
        loss_t_str = input(f"  New loss threshold (current: {self._gambler.loss_threshold}) [Leave blank to skip]: ").strip()
        loss_t = float(loss_t_str) if loss_t_str else None
        
        deposit_str = input("  Deposit additional funds ($) [Leave blank to skip]: ").strip()
        deposit = float(deposit_str) if deposit_str else 0.0

        if deposit > 0:
            self._stake_svc.deposit(self._gambler.gambler_id, deposit, self._session.session_id if self._session else None)
            self._display.display_success(f"Deposited ${deposit:,.2f}!")

        if any([full_name, email, win_t is not None, loss_t is not None]):
            self._gambler_svc.update_gambler(
                self._gambler.gambler_id, 
                full_name=full_name if full_name else None,
                email=email if email else None,
                win_threshold=win_t,
                loss_threshold=loss_t
            )
            self._display.display_success("Profile updated successfully!")
            
        self._gambler = self._gambler_svc.get_gambler_by_id(self._gambler.gambler_id)

    def _check_boundaries(self, current_stake: float):
        if not self._session:
            return
        if current_stake >= self._session.upper_limit:
            self._display.display_success(
                f"🏆 WIN THRESHOLD REACHED! Stake: ${current_stake:,.2f}"
            )
            self._end_session()
        elif current_stake <= self._session.lower_limit:
            self._display.display_error(
                f"💸 LOSS THRESHOLD REACHED. Stake: ${current_stake:,.2f}"
            )
            self._end_session()

    def _exit(self):
        if self._session and self._session.status.value == 'ACTIVE':
            self._end_session()
        print(f"\n  Thanks for playing! Goodbye. ♠\n")
