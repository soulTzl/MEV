"""Performance Metrics and Comparison"""

import time
import numpy as np
from scipy.stats import ttest_rel
from src.ordering.clvr_algorithm import CLVROrderingAlgorithm
from src.ordering.vhgsr_baseline import VHGSRBaselineAlgorithm

class OrderingPerformanceEvaluator:
    """Comprehensive evaluation of transaction ordering algorithms"""

    def __init__(self):
        self.results = {}

    def compare_algorithms(self, pending_txs, amm_pool, n_trials=100):
        """
        Compare CLVR vs VHGSR vs Random.

        Metrics:
        - Average price volatility
        - Transaction failure rate
        - Execution time
        """
        algorithms = {
            'CLVR': CLVROrderingAlgorithm,
            'VHGSR': VHGSRBaselineAlgorithm,
            'Random': self._random_ordering
        }

        results = {}

        for name, algo_class in algorithms.items():
            print(f"Evaluating {name}...")

            metrics = self._run_algorithm(
                algo_class, 
                pending_txs, 
                amm_pool, 
                n_trials
            )

            results[name] = metrics

        # Statistical significance testing
        self._perform_statistical_tests(results)

        return results

    def _run_algorithm(self, algo_class, pending_txs, amm_pool, n_trials):
        """Run algorithm multiple times and collect metrics"""
        volatilities = []
        execution_times = []

        for trial in range(n_trials):
            # Reset AMM
            amm = amm_pool.copy()
            p0 = amm.get_spot_price()

            # Initialize algorithm
            if callable(algo_class) and algo_class == self._random_ordering:
                ordering = self._random_ordering(pending_txs)
                execution_time = 0.001
            else:
                algo = algo_class(amm, p0)

                # Measure execution time
                start_time = time.time()
                ordering = algo.order_transactions(pending_txs)
                execution_time = time.time() - start_time

                # Calculate volatility
                volatility = algo.calculate_total_volatility() if hasattr(algo, 'calculate_total_volatility') else 0
                volatilities.append(volatility)
                execution_times.append(execution_time)

        return {
            'mean_volatility': np.mean(volatilities) if volatilities else 0,
            'std_volatility': np.std(volatilities) if volatilities else 0,
            'mean_execution_time': np.mean(execution_times),
            'volatility_distribution': volatilities
        }

    def _random_ordering(self, pending_txs):
        """Random ordering baseline"""
        import random
        shuffled = pending_txs.copy()
        random.shuffle(shuffled)
        return shuffled

    def _perform_statistical_tests(self, results):
        """Perform paired t-tests"""
        if 'CLVR' not in results or 'VHGSR' not in results:
            return

        clvr_vols = results['CLVR']['volatility_distribution']
        vhgsr_vols = results['VHGSR']['volatility_distribution']

        if len(clvr_vols) > 1 and len(vhgsr_vols) > 1:
            t_stat, p_value = ttest_rel(clvr_vols, vhgsr_vols)

            print(f"\nStatistical Test Results:")
            print(f"t-statistic: {t_stat:.4f}")
            print(f"p-value: {p_value:.4f}")
            print(f"Significant at 5% level: {p_value < 0.05}")
