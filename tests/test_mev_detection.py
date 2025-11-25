"""Test MEV Detection"""

import pytest
from src.mev.detector import MEVDetectionEngine

def test_sandwich_detection():
    """Test sandwich attack detection"""
    detector = MEVDetectionEngine()

    # Create mock transactions
    transactions = [
        {'from': '0xattacker', 'action': 'buy', 'amount': 1000},
        {'from': '0xvictim', 'action': 'buy', 'amount': 500},
        {'from': '0xattacker', 'action': 'sell', 'amount': 1000},
    ]

    sandwiches = detector._detect_sandwiches(transactions)

    assert len(sandwiches) == 1
    assert sandwiches[0]['attacker'] == '0xattacker'
    assert sandwiches[0]['victim'] == '0xvictim'
