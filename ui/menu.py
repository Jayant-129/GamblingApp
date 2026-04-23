"""
UC7: User Interaction — Interactive Menu
Full interactive menu system for the Gambling App.
"""

from colorama import Fore, Style, init as colorama_init
from config.settings import APP_NAME, APP_VERSION, SEPARATOR_LINE
from services.gambler_profile_service import GamblerProfileService
from services.stake_management_service import StakeManagementService
from services.game_session_service import GameSessionService
from services.betting_service import BettingService
from services.win_loss_calculator import WinLossCalculator
from services.input_validator import InputValidator, SafeInputHandler
from models.session import SessionParameters
from models.validation import ValidationConfig
from ui.display import GameStatusDisplay
from ui.session_summary import SessionSummary

colorama_init(autoreset=True)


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
        print(f"\n{Fore.MAGENTA}{'♠' * 60}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}  {APP_NAME}  v{APP_VERSION}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}{'♠' * 60}{Style.RESET_ALL}\n")

    def _main_menu(self) -> int:
        print(f"\n{Fore.CYAN}{SEPARATOR_LINE}{Style.RESET_ALL}")
        if self._gambler:
            print(f"  Player: {Fore.YELLOW}{self._gambler.username}{Style.RESET_ALL}  "
                  f"| Stake: {Fore.GREEN}${self._gambler.current_stake:,.2f}{Style.RESET_ALL}")
            print(f"{Fore.CYAN}{'─' * 60}{Style.RESET_ALL}")
        print(f"  {Fore.WHITE}1{Style.RESET_ALL}. Start New Session")
        print(f"  {Fore.WHITE}2{Style.RESET_ALL}. View Status")
        print(f"  {Fore.WHITE}3{Style.RESET_ALL}. Place Bet")
        print(f"  {Fore.WHITE}4{Style.RESET_ALL}. Auto-Play (multiple games)")
        print(f"  {Fore.WHITE}5{Style.RESET_ALL}. Pause Session")
        print(f"  {Fore.WHITE}6{Style.RESET_ALL}. End Session")
        print(f"  {Fore.WHITE}7{Style.RESET_ALL}. Stake History Report")
        print(f"  {Fore.RED}0{Style.RESET_ALL}. Exit")
        print(f"{Fore.CYAN}{SEPARATOR_LINE}{Style.RESET_ALL}")
        return self._handler.get_int_choice("  Choose: ", list(range(8)) + [0])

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
              f"{Fore.GREEN}${self._gambler.current_stake:,.2f}{Style.RESET_ALL}")

        lower = self._handler.get_positive_float(
            f"  Lower limit (loss stop, default={self._gambler.loss_threshold:.2f}): ",
            "lower_limit"
        )
        upper = self._handler.get_positive_float(
            f"  Upper limit (win stop, default={self._gambler.win_threshold:.2f}): ",
            "upper_limit"
        )
        result = self._validator.validate_limits(lower, upper, self._gambler.current_stake)
        if not result:
            print(result.get_summary())
            return

        params = SessionParameters(
            lower_limit=lower, upper_limit=upper,
            min_bet=10.0, max_bet=min(500.0, self._gambler.current_stake),
            default_win_probability=0.5, max_session_minutes=120, max_games=100
        )
        self._session = self._session_svc.start_new_session(self._gambler.gambler_id, params)
        self._display.display_success(
            f"Session #{self._session.session_id} started! "
            f"Limits: [{lower:.2f} – {upper:.2f}]"
        )

    def _create_or_load_gambler(self):
        print(f"\n  {Fore.CYAN}1{Style.RESET_ALL}. Create new player")
        print(f"  {Fore.CYAN}2{Style.RESET_ALL}. Load existing player")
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
        print(f"\n  Current stake: {Fore.GREEN}${self._gambler.current_stake:,.2f}{Style.RESET_ALL}")

        bet_amount = self._handler.get_positive_float("  Bet amount ($): ", "bet_amount")
        result = self._validator.validate_bet_amount(bet_amount, self._gambler.current_stake)
        if not result:
            print(result.get_summary())
            return

        bet = self._betting_svc.place_bet(
            self._session.session_id, self._gambler.gambler_id, bet_amount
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
            f"Played {played} games — {Fore.GREEN}{wins} wins{Style.RESET_ALL}, "
            f"{Fore.RED}{played - wins} losses{Style.RESET_ALL}"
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
        print(f"\n{Fore.CYAN}{report.get_summary()}{Style.RESET_ALL}\n")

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
        print(f"\n{Fore.MAGENTA}  Thanks for playing! Goodbye. ♠{Style.RESET_ALL}\n")
