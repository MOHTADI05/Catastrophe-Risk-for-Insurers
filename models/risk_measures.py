"""
Risk measures for catastrophe risk assessment.

Implements:
- Value-at-Risk (VaR)
- Expected Shortfall (ES / CVaR)
- Risk aggregation for pooling
"""

import numpy as np
from typing import List, Union, Callable
from enum import Enum


class RiskMeasure(Enum):
    """Supported risk measures."""
    VAR = "Value-at-Risk"
    ES = "Expected Shortfall"
    EXPECTED_SHORTFALL = "Expected Shortfall"
    CVAR = "Conditional VaR"


def compute_var(loss_distribution, confidence: float) -> float:
    """
    Compute Value-at-Risk (VaR) for a loss distribution.
    
    VaR_p(X) = inf{x : P(X ≤ x) ≥ p}
    
    Interpretation: Loss level that won't be exceeded with probability p
    
    Parameters:
    -----------
    loss_distribution : object
        Distribution object with .quantile() or .var() method
    confidence : float
        Confidence level (e.g., 0.99, 0.995)
        
    Returns:
    --------
    float : VaR value
    """
    if hasattr(loss_distribution, 'var'):
        return loss_distribution.var(confidence)
    elif hasattr(loss_distribution, 'quantile'):
        return loss_distribution.quantile(confidence)
    else:
        raise AttributeError("Distribution must have 'var' or 'quantile' method")


def compute_expected_shortfall(loss_distribution, confidence: float) -> float:
    """
    Compute Expected Shortfall (ES) / Conditional VaR.
    
    ES_p(X) = E[X | X > VaR_p(X)]
    
    Interpretation: Expected loss given that loss exceeds VaR
    
    Parameters:
    -----------
    loss_distribution : object
        Distribution object with .expected_shortfall() method
    confidence : float
        Confidence level (e.g., 0.99, 0.995)
        
    Returns:
    --------
    float : ES value
    """
    if hasattr(loss_distribution, 'expected_shortfall'):
        return loss_distribution.expected_shortfall(confidence)
    else:
        raise AttributeError("Distribution must have 'expected_shortfall' method")


def compute_pooled_risk(
    individual_losses: List,
    weights: np.ndarray,
    confidence: float,
    risk_measure: str = "VaR"
) -> np.ndarray:
    """
    Compute risk for each participant after pooling.
    
    In a pool, participant i's effective loss is weighted by allocation:
    L_i^pool = w_i * Σ_j L_j
    
    where w_i is the weight/share assigned to participant i.
    
    Key insight: Pooling creates diversification benefit because the aggregate
    quantile grows slower than the sum of individual quantiles for heavy tails.
    
    Parameters:
    -----------
    individual_losses : list of distributions
        Loss distribution for each participant
    weights : array
        Allocation weights (should sum to 1)
    confidence : float
        Confidence level
    risk_measure : str
        "VaR" or "ES"
        
    Returns:
    --------
    array : Risk measure for each participant after pooling
    """
    n = len(individual_losses)
    
    if len(weights) != n:
        raise ValueError("Number of weights must match number of participants")
    
    if not np.isclose(weights.sum(), 1.0):
        raise ValueError("Weights must sum to 1")
    
    # For heavy-tailed distributions, pooling creates diversification
    # The pooled quantile is less than the sum of individual quantiles
    
    if risk_measure.upper() in ["VAR", "VALUE-AT-RISK"]:
        # Compute standalone VaRs
        standalone_vars = np.array([compute_var(dist, confidence) for dist in individual_losses])
        
        # Extract tail indices and scales
        alphas = np.array([dist.alpha for dist in individual_losses])
        scales = np.array([dist.scale for dist in individual_losses])
        
        # For Pareto distributions, the pooled quantile follows:
        # Q_pool(p) ≈ (Σ_i λ_i^α)^(1/α) * (1-p)^(-1/α)
        # This gives sub-additive risk aggregation
        
        # Use minimum alpha as the dominant tail (most conservative)
        alpha_eff = np.min(alphas)
        
        # Pooled VaR using power mean formula (proper for heavy tails)
        # VaR_pool = (Σ VaR_i^α)^(1/α)
        # This naturally captures diversification benefit
        total_var_pooled = (np.sum(standalone_vars ** alpha_eff)) ** (1.0 / alpha_eff)
        
        # Each participant's share of pooled risk
        pooled_risks = weights * total_var_pooled
        
        return pooled_risks
    
    elif risk_measure.upper() in ["ES", "EXPECTED SHORTFALL", "CVAR"]:
        # Compute standalone ES
        standalone_es = np.array([compute_expected_shortfall(dist, confidence) 
                                  for dist in individual_losses])
        
        # Extract tail indices
        alphas = np.array([dist.alpha for dist in individual_losses])
        alpha_eff = np.min(alphas)
        
        # Similar power mean for ES
        total_es_pooled = (np.sum(standalone_es ** alpha_eff)) ** (1.0 / alpha_eff)
        
        # Each participant's share
        pooled_risks = weights * total_es_pooled
        
        return pooled_risks
    
    else:
        raise ValueError(f"Unsupported risk measure: {risk_measure}")


def compute_standalone_risk(
    individual_losses: List,
    confidence: float,
    risk_measure: str = "VaR"
) -> np.ndarray:
    """
    Compute standalone risk for each participant (before pooling).
    
    Parameters:
    -----------
    individual_losses : list of distributions
        Loss distribution for each participant
    confidence : float
        Confidence level
    risk_measure : str
        "VaR" or "ES"
        
    Returns:
    --------
    array : Standalone risk for each participant
    """
    if risk_measure.upper() in ["VAR", "VALUE-AT-RISK"]:
        return np.array([compute_var(dist, confidence) for dist in individual_losses])
    
    elif risk_measure.upper() in ["ES", "EXPECTED SHORTFALL", "CVAR"]:
        return np.array([compute_expected_shortfall(dist, confidence) 
                        for dist in individual_losses])
    
    else:
        raise ValueError(f"Unsupported risk measure: {risk_measure}")


def asymptotic_pooled_quantile(
    alphas: np.ndarray,
    scales: np.ndarray,
    weights: np.ndarray,
    confidence: float
) -> float:
    """
    Compute asymptotic pooled VaR for heavy-tailed distributions.
    
    From the paper: For participants with Pareto losses,
    the pooled quantile at extreme levels follows:
    
    Q_pool(p) ≈ Σ_i w_i * λ_i * (1-p)^(-1/α_i)
    
    Parameters:
    -----------
    alphas : array
        Tail indices for each participant
    scales : array
        Scale parameters for each participant
    weights : array
        Allocation weights
    confidence : float
        Confidence level
        
    Returns:
    --------
    float : Pooled quantile
    """
    n = len(alphas)
    
    # Individual quantiles
    individual_quantiles = scales * ((1 - confidence) ** (-1 / alphas))
    
    # Weighted sum (this is a simplification; actual formula depends on model)
    pooled_quantile = np.sum(weights * individual_quantiles)
    
    return pooled_quantile


def tail_diversification_index(alphas: np.ndarray) -> float:
    """
    Measure heterogeneity in tail heaviness across participants.
    
    Higher index = more diverse tail risks = better diversification potential
    
    Parameters:
    -----------
    alphas : array
        Tail indices
        
    Returns:
    --------
    float : Coefficient of variation of tail indices
    """
    if len(alphas) <= 1:
        return 0.0
    
    return np.std(alphas) / np.mean(alphas)

