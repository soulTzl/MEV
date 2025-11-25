"""VHGSR Baseline Algorithm"""

from typing import List
from .clvr_algorithm import Transaction

class VHGSRBaselineAlgorithm:
    """
    Volume Heuristic Greedy Sequencing Rule (VHGSR).

    Rules:
    1. Alternate between buy and sell transactions
    2. Among eligible direction, prioritize smaller transactions
    3. Start with direction that moves price toward initial price
    """

    def __init__(self, amm_pool, initial_price):
        self.amm = amm_pool
        self.p0 = initial_price
        self.sequence = []

    def order_transactions(self, pending_txs: List[Transaction]) -> List[Transaction]:
        """Order transactions using VHGSR rules"""
        remaining = pending_txs.copy()
        ordered_sequence = []

        # Determine starting direction
        current_price = self.amm.get_spot_price()

        if current_price > self.p0:
            next_direction = 'sell'
        else:
            next_direction = 'buy'

        while remaining:
            # Filter by direction
            eligible = [tx for tx in remaining if tx.direction == next_direction]

            if not eligible:
                next_direction = 'buy' if next_direction == 'sell' else 'sell'
                eligible = [tx for tx in remaining if tx.direction == next_direction]

            if not eligible:
                break

            # Select smallest
            best_tx = min(eligible, key=lambda tx: tx.amount)

            ordered_sequence.append(best_tx)
            self._execute_transaction(best_tx)
            remaining.remove(best_tx)

            # Alternate
            next_direction = 'buy' if next_direction == 'sell' else 'sell'

        self.sequence = ordered_sequence
        return ordered_sequence

    def _execute_transaction(self, tx: Transaction):
        """Execute transaction"""
        if tx.direction == 'buy':
            self.amm.swap(tx.amount, 'x_to_y')
        else:
            self.amm.swap(tx.amount, 'y_to_x')
