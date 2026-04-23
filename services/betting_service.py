"""
UC3: Betting Mechanism — Service
place / determine outcome / settle / strategy / consecutive bets; raw SQL.
"""

import random
import time
from database.connection import execute_query
from models.bet import Bet, BettingSession
from strategies.fixed_amount_strategy import FixedAmountStrategy
from strategies.percentage_strategy import PercentageStrategy
from strategies.martingale_strategy import MartingaleStrategy
from strategies.reverse_martingale_strategy import ReverseMartingaleStrategy
from strategies.fibonacci_strategy import FibonacciStrategy
from strategies.dalembert_strategy import DAlembertStrategy


STRATEGY_MAP = {
    'FIXED': FixedAmountStrategy,
    'PERCENTAGE': PercentageStrategy,
    'MARTINGALE': MartingaleStrategy,
    'REVERSE_MARTINGALE': ReverseMartingaleStrategy,
    'FIBONACCI': FibonacciStrategy,
    'DALEMBERT': DAlembertStrategy,
}


class BettingService:
    """Implements all Betting Mechanism use cases."""

    # UC3-1: Place single bet
    def place_bet(self, session_id: int, gambler_id: int, bet_amount: float,
                  win_probability: float = 0.5, odds_type: str = "FIXED",
                  odds_value: float = 2.0, strategy_id: int = None) -> Bet:
        """Places a bet with validation and persists to DB."""
        gambler = execute_query(
            "SELECT current_stake FROM GAMBLERS WHERE gambler_id = %s",
            (gambler_id,), fetch_one=True
        )
        if not gambler:
            raise ValueError(f"Gambler #{gambler_id} not found.")
        stake = float(gambler['current_stake'])
        if bet_amount <= 0:
            raise ValueError("Bet amount must be positive.")
        if bet_amount > stake:
            raise ValueError(f"Bet {bet_amount:.2f} exceeds stake {stake:.2f}.")

        game_index_row = execute_query(
            "SELECT COUNT(*) AS cnt FROM BETS WHERE session_id = %s",
            (session_id,), fetch_one=True
        )
        game_index = int(game_index_row['cnt']) + 1
        potential_win = bet_amount * odds_value

        bet_id = execute_query(
            """
            INSERT INTO BETS
                (session_id, gambler_id, strategy_id, game_index, bet_amount,
                 win_probability, odds_type, odds_value, potential_win, stake_before)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (session_id, gambler_id, strategy_id, game_index, bet_amount,
             win_probability, odds_type, odds_value, potential_win, stake)
        )
        return Bet(
            bet_id=bet_id, session_id=session_id, gambler_id=gambler_id,
            strategy_id=strategy_id, game_index=game_index,
            bet_amount=bet_amount, win_probability=win_probability,
            odds_type=odds_type, odds_value=odds_value,
            potential_win=potential_win, stake_before=stake,
        )

    # UC3-2: Determine outcome
    def determine_bet_outcome(self, win_probability: float = 0.5) -> bool:
        """Probability-based outcome determination."""
        return random.random() < win_probability

    # UC3-3: Settle bet
    def settle_bet(self, bet: Bet, won: bool) -> Bet:
        """Applies outcome, updates stake, marks bet as settled."""
        bet.settle(won)
        execute_query(
            "UPDATE BETS SET stake_after = %s, is_settled = TRUE WHERE bet_id = %s",
            (bet.stake_after, bet.bet_id)
        )
        execute_query(
            "UPDATE GAMBLERS SET current_stake = %s WHERE gambler_id = %s",
            (bet.stake_after, bet.gambler_id)
        )
        return bet

    # UC3-4/5: Place bet with strategy
    def place_bet_with_strategy(self, session_id: int, gambler_id: int,
                                 strategy_code: str, win_probability: float = 0.5,
                                 bet_history: list = None) -> Bet:
        """Uses the specified betting strategy to compute bet amount."""
        gambler = execute_query(
            "SELECT current_stake FROM GAMBLERS WHERE gambler_id = %s",
            (gambler_id,), fetch_one=True
        )
        prefs = execute_query(
            "SELECT min_bet, max_bet FROM BETTING_PREFERENCES WHERE gambler_id = %s",
            (gambler_id,), fetch_one=True
        )
        strategy_cls = STRATEGY_MAP.get(strategy_code.upper(), FixedAmountStrategy)
        min_bet = float(prefs['min_bet']) if prefs else 10.0
        max_bet = float(prefs['max_bet']) if prefs else 500.0
        strategy = strategy_cls(min_bet=min_bet, max_bet=max_bet)
        current_stake = float(gambler['current_stake'])
        bet_amount = strategy.calculate_bet_amount(current_stake, bet_history or [])

        strat_row = execute_query(
            "SELECT strategy_id FROM BETTING_STRATEGIES WHERE strategy_code = %s",
            (strategy_code.upper(),), fetch_one=True
        )
        strategy_id = strat_row['strategy_id'] if strat_row else None
        return self.place_bet(session_id, gambler_id, bet_amount,
                              win_probability, strategy_id=strategy_id)

    # UC3-6: Multiple consecutive bets
    def place_consecutive_bets(self, session_id: int, gambler_id: int,
                                count: int, strategy_code: str = "FIXED",
                                win_probability: float = 0.5) -> list:
        """Handles a sequence of bets in a session."""
        results = []
        bet_history = []
        for _ in range(count):
            gambler = execute_query(
                "SELECT current_stake FROM GAMBLERS WHERE gambler_id = %s",
                (gambler_id,), fetch_one=True
            )
            if not gambler or float(gambler['current_stake']) <= 0:
                break
            bet = self.place_bet_with_strategy(
                session_id, gambler_id, strategy_code,
                win_probability, bet_history
            )
            won = self.determine_bet_outcome(win_probability)
            bet = self.settle_bet(bet, won)
            bet_history.append({'won': won, 'amount': bet.bet_amount})
            results.append({'bet': bet, 'won': won})
        return results
