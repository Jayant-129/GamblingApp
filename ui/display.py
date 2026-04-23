"""
UC7: User Interaction — Display
GameStatusDisplay with colorama-powered rich console output.
"""

from colorama import Fore, Back, Style
from config.settings import SEPARATOR_LINE


class GameStatusDisplay:
    """Visual display methods for status, outcomes, and summaries."""

    @staticmethod
    def display_current_status(gambler, session=None, stats=None):
        """Display current stake and game status."""
        print(f"\n{Fore.CYAN}{SEPARATOR_LINE}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}  CURRENT STATUS{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{SEPARATOR_LINE}{Style.RESET_ALL}")
        print(f"  👤 Player      : {Fore.WHITE}{gambler.username} ({gambler.full_name}){Style.RESET_ALL}")
        print(f"  💰 Stake       : {Fore.GREEN}${gambler.current_stake:,.2f}{Style.RESET_ALL}")
        if gambler.win_threshold:
            print(f"  🎯 Win Target  : {Fore.GREEN}${gambler.win_threshold:,.2f}{Style.RESET_ALL}")
        if gambler.loss_threshold:
            print(f"  🛑 Loss Limit  : {Fore.RED}${gambler.loss_threshold:,.2f}{Style.RESET_ALL}")
        if session:
            status_color = Fore.GREEN if session.status.value == 'ACTIVE' else Fore.YELLOW
            print(f"  🎲 Session     : #{session.session_id} — "
                  f"{status_color}{session.status.value}{Style.RESET_ALL}")
            print(f"  📊 Games Played: {session.games_played} / {session.max_games}")
            peak_color = Fore.GREEN if session.peak_stake > gambler.current_stake else Fore.WHITE
            print(f"  📈 Peak Stake  : {peak_color}${session.peak_stake:,.2f}{Style.RESET_ALL}")
            print(f"  📉 Lowest Stake: {Fore.RED}${session.lowest_stake:,.2f}{Style.RESET_ALL}")
        if stats:
            print(f"\n  {Fore.CYAN}Stats:{Style.RESET_ALL}")
            print(f"    Wins  : {Fore.GREEN}{stats.total_wins}{Style.RESET_ALL}  |  "
                  f"Losses: {Fore.RED}{stats.total_losses}{Style.RESET_ALL}  |  "
                  f"Win Rate: {Fore.YELLOW}{stats.win_rate:.1f}%{Style.RESET_ALL}")
            profit_color = Fore.GREEN if stats.net_profit >= 0 else Fore.RED
            print(f"    Net   : {profit_color}{stats.net_profit:+,.2f}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{SEPARATOR_LINE}{Style.RESET_ALL}\n")

    @staticmethod
    def display_game_outcome(won: bool, bet_amount: float,
                             stake_before: float, stake_after: float):
        """Show game outcome and updated stake."""
        print(f"\n  {'─' * 40}")
        if won:
            profit = stake_after - stake_before
            print(f"  {Back.GREEN}{Fore.BLACK}  ✔  YOU WIN!  {Style.RESET_ALL}")
            print(f"  Bet:    ${bet_amount:,.2f}")
            print(f"  Profit: {Fore.GREEN}+${profit:,.2f}{Style.RESET_ALL}")
        else:
            print(f"  {Back.RED}{Fore.WHITE}  ✘  YOU LOSE  {Style.RESET_ALL}")
            print(f"  Bet:    ${bet_amount:,.2f}")
            print(f"  Lost:   {Fore.RED}-${bet_amount:,.2f}{Style.RESET_ALL}")
        print(f"  Stake:  {Fore.YELLOW}${stake_after:,.2f}{Style.RESET_ALL}")
        print(f"  {'─' * 40}\n")

    @staticmethod
    def display_banner(title: str):
        print(f"\n{Fore.MAGENTA}{'═' * 60}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}  {title}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}{'═' * 60}{Style.RESET_ALL}\n")

    @staticmethod
    def display_info(message: str):
        print(f"  {Fore.CYAN}ℹ  {message}{Style.RESET_ALL}")

    @staticmethod
    def display_success(message: str):
        print(f"  {Fore.GREEN}✔  {message}{Style.RESET_ALL}")

    @staticmethod
    def display_warning(message: str):
        print(f"  {Fore.YELLOW}⚠  {message}{Style.RESET_ALL}")

    @staticmethod
    def display_error(message: str):
        print(f"  {Fore.RED}✘  {message}{Style.RESET_ALL}")
