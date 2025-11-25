"""CLVR Transaction Ordering Algorithm Implementation"""

import numpy as np
from typing import List
from dataclasses import dataclass

@dataclass
class Transaction:
    """Represents a single swap transaction"""
    tx_id: str
    direction: str  # 'buy' or 'sell'
    amount: float
    sender: str
    timestamp: int
    gas_price: float

class CLVROrderingAlgorithm:
    """
    Clever Look-ahead Volatility Reduction (CLVR) Algorithm.

    Key Innovation:
    At each step, select the transaction that minimizes the local
    one-step price volatility from the status-quo price.

    Time Complexity: O(n^2) where n is the number of pending transactions

    Theoretical Guarantee:
    Protects against 3-transaction sandwich attacks and achieves
    near-optimal price stability in most cases.
    """

    def __init__(self, amm_pool, status_quo_price):
        """
        Args:
            amm_pool: Instance of CPMM with current reserves
            status_quo_price: Reference price (opening block price)
        """
        self.amm = amm_pool
        self.p0 = status_quo_price
        self.sequence = []
        self.price_history = [status_quo_price]

    def order_transactions(self, pending_txs: List[Transaction]) -> List[Transaction]:
        """
        Order transactions to minimize price volatility.

        Algorithm:
        1. Initialize empty sequence
        2. While pending transactions remain:
            a. For each pending tx, calculate resulting price
            b. Select tx with minimum |log(p0) - log(p_result)|^2
            c. Add to sequence and execute on AMM
            d. Remove from pending
        3. Return ordered sequence
        """
        remaining = pending_txs.copy()
        ordered_sequence = []

        while remaining:
            best_tx = None
            min_volatility = float('inf')

            # Try each remaining transaction
            for tx in remaining:
                # Simulate execution
                next_price = self._simulate_tx_execution(tx)

                # Calculate local volatility
                local_vol = (np.log(self.p0) - np.log(next_price)) ** 2

                # Track minimum
                if local_vol < min_volatility:
                    min_volatility = local_vol
                    best_tx = tx

            # Execute best transaction
            if best_tx:
                ordered_sequence.append(best_tx)
                self._execute_transaction(best_tx)
                remaining.remove(best_tx)

        self.sequence = ordered_sequence
        return ordered_sequence

    def _simulate_tx_execution(self, tx: Transaction) -> float:
        """
        Simulate transaction execution and return resulting price.
        Does not modify AMM state.
        """
        if tx.direction == 'buy':
            amount_out = self.amm.get_amount_out(
                tx.amount,
                self.amm.reserve_x,
                self.amm.reserve_y
            )
            new_reserve_x = self.amm.reserve_x + tx.amount
            new_reserve_y = self.amm.reserve_y - amount_out
        else:  # sell
            amount_out = self.amm.get_amount_out(
                tx.amount,
                self.amm.reserve_y,
                self.amm.reserve_x
            )
            new_reserve_y = self.amm.reserve_y + tx.amount
            new_reserve_x = self.amm.reserve_x - amount_out

        new_price = new_reserve_y / new_reserve_x
        return new_price

    def _execute_transaction(self, tx: Transaction):
        """Execute transaction on AMM (modifies state)"""
        if tx.direction == 'buy':
            self.amm.swap(tx.amount, 'x_to_y')
        else:
            self.amm.swap(tx.amount, 'y_to_x')

        current_price = self.amm.get_spot_price()
        self.price_history.append(current_price)

    def calculate_total_volatility(self) -> float:
        """
        Calculate total price volatility for the sequence.

        Volatility = (1/n) * sum_{i=1}^{n} [log(p0) - log(p_i)]^2
        """
        n = len(self.price_history) - 1
        if n == 0:
            return 0.0

        volatility = sum(
            (np.log(self.p0) - np.log(p)) ** 2 
            for p in self.price_history[1:]
        )

        return volatility / n

    def detect_sandwich_protection(self) -> bool:
        """
        Verify that ordering protects against sandwich attacks.

        A sandwich attack pattern:
        1. Attacker buy (frontrun)
        2. Victim buy
        3. Attacker sell (backrun)

        Returns:
            True if no sandwich patterns detected
        """
        for i in range(len(self.sequence) - 2):
            tx1 = self.sequence[i]
            tx2 = self.sequence[i + 1]
            tx3 = self.sequence[i + 2]

            is_sandwich = (
                tx1.direction == 'buy' and
                tx2.direction == 'buy' and
                tx3.direction == 'sell' and
                tx1.sender == tx3.sender and
                tx1.sender != tx2.sender
            )

            if is_sandwich:
                return False

        return True
