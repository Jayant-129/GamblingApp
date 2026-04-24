"""
UC7: User Interaction — Display
GameStatusDisplay with colorama-powered rich console output.
"""

from config.settings import SEPARATOR_LINE


class GameStatusDisplay:
    """Visual display methods for status, outcomes, and summaries."""

    @staticmethod
    def display_current_status(gambler, session=None, stats=None):
        """Display current stake and game status."""
        print(f"\n{SEPARATOR_LINE}")
        print(f"  CURRENT STATUS")
        print(f"{SEPARATOR_LINE}")
        print(f"  👤 Player      : {gambler.username} ({gambler.full_name})")
        print(f"  💰 Stake       : ${gambler.current_stake:,.2f}")
        if gambler.win_threshold:
            print(f"  🎯 Win Target  : ${gambler.win_threshold:,.2f}")
        if gambler.loss_threshold:
            print(f"  🛑 Loss Limit  : ${gambler.loss_threshold:,.2f}")
        if session:
            print(f"  🎲 Session     : #{session.session_id} — "
                  f"{session.status.value}")
            print(f"  📊 Games Played: {session.games_played} / {session.max_games}")
            print(f"  📈 Peak Stake  : ${session.peak_stake:,.2f}")
            print(f"  📉 Lowest Stake: ${session.lowest_stake:,.2f}")
        if stats:
            print(f"\n  Stats:")
            print(f"    Wins  : {stats.total_wins}  |  "
                  f"Losses: {stats.total_losses}  |  "
                  f"Win Rate: {stats.win_rate:.1f}%")
            print(f"    Net   : {stats.net_profit:+,.2f}")
        print(f"{SEPARATOR_LINE}\n")

    @staticmethod
    def display_game_outcome(won: bool, bet_amount: float,
                             stake_before: float, stake_after: float):
        """Show game outcome and updated stake."""
        print(f"\n  {'─' * 40}")
        if won:
            profit = stake_after - stake_before
            print(f"    ✔  YOU WIN!  ")
            print(f"  Bet:    ${bet_amount:,.2f}")
            print(f"  Profit: +${profit:,.2f}")
        else:
            print(f"    ✘  YOU LOSE  ")
            print(f"  Bet:    ${bet_amount:,.2f}")
            print(f"  Lost:   -${bet_amount:,.2f}")
        print(f"  Stake:  ${stake_after:,.2f}")
        print(f"  {'─' * 40}\n")

    @staticmethod
    def display_banner(title: str):
        print(f"\n{'═' * 60}")
        print(f"  {title}")
        print(f"{'═' * 60}\n")

    @staticmethod
    def display_info(message: str):
        print(f"  ℹ  {message}")

    @staticmethod
    def display_success(message: str):
        print(f"  ✔  {message}")

    @staticmethod
    def display_warning(message: str):
        print(f"  ⚠  {message}")

    @staticmethod
    def display_error(message: str):
        print(f"  ✘  {message}")
