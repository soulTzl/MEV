"""Synthetic Trade Generation"""

import numpy as np
import uuid
from src.ordering.clvr_algorithm import Transaction

def generate_synthetic_trades(n=50, mean_amount=1000, std_amount=500):
    """
    Generate synthetic trades for testing.

    Args:
        n: Number of trades to generate
        mean_amount: Mean trade size
        std_amount: Standard deviation of trade size

    Returns:
        List of Transaction objects
    """
    trades = []

    for i in range(n):
        # Random direction
        direction = np.random.choice(['buy', 'sell'])

        # Random amount (normal distribution, clipped to positive)
        amount = max(10, np.random.normal(mean_amount, std_amount))

        # Random sender
        sender = f"0x{uuid.uuid4().hex[:40]}"

        # Sequential timestamp
        timestamp = 1000000 + i

        # Random gas price (20-100 gwei)
        gas_price = np.random.uniform(20e9, 100e9)

        trade = Transaction(
            tx_id=f"tx_{i}",
            direction=direction,
            amount=amount,
            sender=sender,
            timestamp=timestamp,
            gas_price=gas_price
        )

        trades.append(trade)

    return trades
