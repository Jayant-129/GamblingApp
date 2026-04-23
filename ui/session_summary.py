"""
UC7: Session Summary — comprehensive end-of-session report.
"""

from colorama import Fore, Style
from config.settings import SEPARATOR_LINE


class SessionSummary:
    """Renders a full end-of-session report to the console."""

    def display(self, session, gambler, stats=None, rt=None):
        sep = "═" * 60
        print(f"\n{Fore.MAGENTA}{sep}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}  ♠  SESSION SUMMARY  ♠{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}{sep}{Style.RESET_ALL}")

        # Session status
        status_color = Fore.GREEN if 'WIN' in session.status.value else Fore.RED
        print(f"\n  Result    : {status_color}{session.status.value}{Style.RESET_ALL}")
        if session.end_reason:
            print(f"  End Reason: {session.end_reason.value}")

        # Financials
        print(f"\n  {'─' * 40}")
        print(f"  {Fore.CYAN}FINANCIALS{Style.RESET_ALL}")
        print(f"  Starting Stake : ${session.starting_stake:,.2f}")
        ending = session.ending_stake or gambler.current_stake
        net = ending - session.starting_stake
        net_color = Fore.GREEN if net >= 0 else Fore.RED
        print(f"  Ending Stake   : ${ending:,.2f}")
        print(f"  Net P/L        : {net_color}{net:+,.2f}{Style.RESET_ALL}")
        print(f"  Peak Stake     : {Fore.GREEN}${session.peak_stake:,.2f}{Style.RESET_ALL}")
        print(f"  Lowest Stake   : {Fore.RED}${session.lowest_stake:,.2f}{Style.RESET_ALL}")

        # Game stats
        print(f"\n  {'─' * 40}")
        print(f"  {Fore.CYAN}GAME STATISTICS{Style.RESET_ALL}")
        print(f"  Games Played   : {session.games_played}")
        if stats:
            win_pct = f"{stats.win_rate:.1f}%"
            print(f"  Wins / Losses  : {Fore.GREEN}{stats.total_wins}{Style.RESET_ALL} / "
                  f"{Fore.RED}{stats.total_losses}{Style.RESET_ALL}  ({win_pct})")
            print(f"  Longest W Streak: {Fore.GREEN}{stats.longest_win_streak}{Style.RESET_ALL}")
            print(f"  Longest L Streak: {Fore.RED}{stats.longest_loss_streak}{Style.RESET_ALL}")
            print(f"  Profit Factor  : {stats.profit_factor:.4f}")

        # Duration
        print(f"\n  {'─' * 40}")
        print(f"  {Fore.CYAN}DURATION{Style.RESET_ALL}")
        total_secs = session.total_duration_seconds
        active_secs = session.active_duration_seconds
        print(f"  Total Duration : {total_secs // 60}m {total_secs % 60}s")
        print(f"  Active Time    : {active_secs // 60}m {active_secs % 60}s")
        print(f"  Paused Time    : {session.total_pause_seconds}s")

        print(f"\n{Fore.MAGENTA}{sep}{Style.RESET_ALL}\n")
