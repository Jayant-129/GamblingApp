"""
UC7: Session Summary — comprehensive end-of-session report.
"""

from config.settings import SEPARATOR_LINE


class SessionSummary:
    """Renders a full end-of-session report to the console."""

    def display(self, session, gambler, stats=None, rt=None):
        sep = "═" * 60
        print(f"\n{sep}")
        print(f"  ♠  SESSION SUMMARY  ♠")
        print(f"{sep}")

        # Session status
        print(f"\n  Result    : {session.status.value}")
        if session.end_reason:
            print(f"  End Reason: {session.end_reason.value}")

        # Financials
        print(f"\n  {'─' * 40}")
        print(f"  FINANCIALS")
        print(f"  Starting Stake : ${session.starting_stake:,.2f}")
        ending = session.ending_stake or gambler.current_stake
        net = ending - session.starting_stake
        print(f"  Ending Stake   : ${ending:,.2f}")
        print(f"  Net P/L        : {net:+,.2f}")
        print(f"  Peak Stake     : ${session.peak_stake:,.2f}")
        print(f"  Lowest Stake   : ${session.lowest_stake:,.2f}")

        # Game stats
        print(f"\n  {'─' * 40}")
        print(f"  GAME STATISTICS")
        print(f"  Games Played   : {session.games_played}")
        if stats:
            win_pct = f"{stats.win_rate:.1f}%"
            print(f"  Wins / Losses  : {stats.total_wins} / "
                  f"{stats.total_losses}  ({win_pct})")
            print(f"  Longest W Streak: {stats.longest_win_streak}")
            print(f"  Longest L Streak: {stats.longest_loss_streak}")
            print(f"  Profit Factor  : {stats.profit_factor:.4f}")

        # Duration
        print(f"\n  {'─' * 40}")
        print(f"  DURATION")
        total_secs = session.total_duration_seconds
        active_secs = session.active_duration_seconds
        print(f"  Total Duration : {total_secs // 60}m {total_secs % 60}s")
        print(f"  Active Time    : {active_secs // 60}m {active_secs % 60}s")
        print(f"  Paused Time    : {session.total_pause_seconds}s")

        print(f"\n{sep}\n")
