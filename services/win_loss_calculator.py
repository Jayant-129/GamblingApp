"""
UC5: Win/Loss Calculation — Service
determine outcomes / calculate winnings & losses / running totals /
win-loss ratio / streaks; raw SQL.
"""

import random
from database.connection import execute_query
from models.win_loss import OddsConfig, GameResult, WinLossStatistics, RunningTotals


class WinLossCalculator:
    """Implements all Win/Loss Calculation use cases."""

    # UC5-1: Determine outcome (two strategies)
    def determine_outcome_random(self, win_probability: float = 0.5) -> bool:
        """Pure random outcome based on probability."""
        return random.random() < win_probability

    def determine_outcome_weighted(self, win_probability: float = 0.5,
                                   house_edge: float = 0.02) -> bool:
        """Weighted probability with house edge applied."""
        adjusted = win_probability * (1 - house_edge)
        return random.random() < adjusted

    # UC5-2: Calculate winnings
    def calculate_winnings(self, bet_amount: float, odds_config: OddsConfig,
                           win_probability: float = 0.5) -> float:
        return odds_config.calculate_payout(bet_amount, win_probability)

    # UC5-3: Calculate losses (deduct from stake)
    def calculate_loss(self, bet_amount: float) -> float:
        return bet_amount

    # UC5-4: Running totals from DB
    def get_running_totals(self, session_id: int) -> RunningTotals:
        rows = execute_query(
            """
            SELECT gr.stake_before, gr.stake_after, b.bet_amount
            FROM GAME_RECORDS gr
            JOIN BETS b ON gr.bet_id = b.bet_id
            WHERE gr.session_id = %s
            ORDER BY gr.resolved_at ASC
            """,
            (session_id,), fetch=True
        )
        if not rows:
            sess = execute_query(
                "SELECT starting_stake FROM SESSIONS WHERE session_id = %s",
                (session_id,), fetch_one=True
            )
            init = float(sess['starting_stake']) if sess else 0.0
            return RunningTotals(init)
        init = float(rows[0]['stake_before'])
        rt = RunningTotals(init)
        for r in rows:
            rt.update(float(r['stake_after']), float(r['bet_amount']))
        return rt

    # UC5-5: Win/loss ratio and stats
    def get_win_loss_statistics(self, session_id: int) -> WinLossStatistics:
        rows = execute_query(
            """
            SELECT outcome, payout_amount, loss_amount
            FROM GAME_RECORDS WHERE session_id = %s
            ORDER BY resolved_at ASC
            """,
            (session_id,), fetch=True
        )
        stats = WinLossStatistics()
        for r in rows:
            if r['outcome'] == 'WIN':
                stats.record_win(float(r['payout_amount']))
            else:
                stats.record_loss(float(r['loss_amount']))
        return stats

    # UC5-6: Streak tracking (from DB snapshot)
    def get_streaks(self, session_id: int) -> dict:
        stats = self.get_win_loss_statistics(session_id)
        return {
            'current_win_streak': stats.current_win_streak,
            'current_loss_streak': stats.current_loss_streak,
            'longest_win_streak': stats.longest_win_streak,
            'longest_loss_streak': stats.longest_loss_streak,
        }

    # Persist snapshot
    def save_running_totals_snapshot(self, session_id: int, game_id: int,
                                     stats: WinLossStatistics, rt: RunningTotals):
        execute_query(
            """
            INSERT INTO RUNNING_TOTALS_SNAPSHOTS
                (session_id, game_id, total_games, total_wins, total_losses,
                 total_winnings, total_losses_amount, net_profit, win_rate,
                 profit_factor, roi, longest_win_streak, longest_loss_streak)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (session_id, game_id, stats.total_games, stats.total_wins,
             stats.total_losses, stats.total_winnings, stats.total_losses_amount,
             round(rt.net_profit, 2), round(stats.win_rate, 4),
             round(stats.profit_factor, 4), round(rt.roi, 4),
             stats.longest_win_streak, stats.longest_loss_streak)
        )

    def get_default_odds_config(self) -> OddsConfig:
        row = execute_query(
            "SELECT * FROM ODDS_CONFIGURATIONS WHERE is_default = TRUE LIMIT 1",
            fetch_one=True
        )
        return OddsConfig.from_db_row(row) if row else OddsConfig()
