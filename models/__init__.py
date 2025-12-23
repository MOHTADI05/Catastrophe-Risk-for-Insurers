"""
Models for optimal catastrophe risk pooling.
Based on arXiv:2512.18790v1
"""

from .loss_distributions import ParetoDistribution, GeneralizedParetoDistribution
from .risk_measures import RiskMeasure, compute_var, compute_expected_shortfall
from .pooling import OptimalPool, compute_diversification_ratio

__all__ = [
    'ParetoDistribution',
    'GeneralizedParetoDistribution',
    'RiskMeasure',
    'compute_var',
    'compute_expected_shortfall',
    'OptimalPool',
    'compute_diversification_ratio'
]

