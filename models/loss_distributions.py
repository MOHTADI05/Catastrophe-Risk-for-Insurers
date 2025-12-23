"""
Heavy-tailed loss distribution models for catastrophic events.

Implements:
- Pareto distribution (classical heavy-tailed model)
- Generalized Pareto Distribution (GPD) for extreme value theory
"""

import numpy as np
from scipy import stats
from typing import Union, List


class ParetoDistribution:
    """
    Pareto distribution for modeling heavy-tailed catastrophic losses.
    
    PDF: f(x) = α * λ^α / x^(α+1) for x >= λ
    
    Parameters:
    -----------
    alpha : float
        Tail index (shape parameter). Lower α = heavier tail.
        Typical values: 1.5 - 3.0 for catastrophes
    scale : float
        Scale parameter (minimum loss threshold)
    """
    
    def __init__(self, alpha: float, scale: float):
        if alpha <= 0:
            raise ValueError("Tail index α must be positive")
        if scale <= 0:
            raise ValueError("Scale parameter must be positive")
        
        self.alpha = alpha
        self.scale = scale
        self._dist = stats.pareto(b=alpha, scale=scale)
    
    def quantile(self, p: Union[float, np.ndarray]) -> Union[float, np.ndarray]:
        """
        Compute quantile (inverse CDF).
        
        For Pareto: Q(p) = λ * (1-p)^(-1/α)
        
        Parameters:
        -----------
        p : float or array
            Probability level (0 < p < 1)
            
        Returns:
        --------
        Quantile value(s)
        """
        return self.scale * ((1 - p) ** (-1 / self.alpha))
    
    def var(self, confidence: float) -> float:
        """
        Value-at-Risk at given confidence level.
        
        VaR_p(X) = Q(p)
        """
        return self.quantile(confidence)
    
    def expected_shortfall(self, confidence: float) -> float:
        """
        Expected Shortfall (Conditional VaR).
        
        ES_p(X) = E[X | X > VaR_p(X)]
        
        For Pareto: ES = (α / (α-1)) * VaR when α > 1
        """
        if self.alpha <= 1:
            return np.inf  # Undefined for α ≤ 1
        
        var_value = self.var(confidence)
        return (self.alpha / (self.alpha - 1)) * var_value
    
    def mean(self) -> float:
        """Expected value (exists only if α > 1)."""
        if self.alpha <= 1:
            return np.inf
        return (self.alpha * self.scale) / (self.alpha - 1)
    
    def variance(self) -> float:
        """Variance (exists only if α > 2)."""
        if self.alpha <= 2:
            return np.inf
        return (self.scale ** 2 * self.alpha) / ((self.alpha - 1) ** 2 * (self.alpha - 2))
    
    def sample(self, size: int = 1, random_state: int = None) -> np.ndarray:
        """Generate random samples from the distribution."""
        if random_state is not None:
            np.random.seed(random_state)
        return self._dist.rvs(size=size)
    
    def __repr__(self):
        return f"Pareto(α={self.alpha:.3f}, λ={self.scale:.2f})"


class GeneralizedParetoDistribution:
    """
    Generalized Pareto Distribution (GPD) for extreme value theory.
    
    Used in Peaks-Over-Threshold (POT) method for catastrophe modeling.
    
    CDF: F(x) = 1 - (1 + ξx/σ)^(-1/ξ) for ξ ≠ 0
    
    Parameters:
    -----------
    xi : float
        Shape parameter (tail index = 1/ξ for ξ > 0)
        ξ > 0: Heavy-tailed (Pareto-type)
        ξ = 0: Exponential tail
        ξ < 0: Bounded
    sigma : float
        Scale parameter
    threshold : float
        Threshold (location parameter)
    """
    
    def __init__(self, xi: float, sigma: float, threshold: float = 0.0):
        if sigma <= 0:
            raise ValueError("Scale σ must be positive")
        
        self.xi = xi
        self.sigma = sigma
        self.threshold = threshold
        self._dist = stats.genpareto(c=xi, scale=sigma, loc=threshold)
    
    @property
    def tail_index(self) -> float:
        """Equivalent Pareto tail index α = 1/ξ (for ξ > 0)."""
        if self.xi > 0:
            return 1.0 / self.xi
        return np.inf
    
    def quantile(self, p: Union[float, np.ndarray]) -> Union[float, np.ndarray]:
        """
        Compute quantile (inverse CDF).
        
        For GPD: Q(p) = threshold + (σ/ξ) * ((1-p)^(-ξ) - 1)
        """
        if self.xi == 0:
            return self.threshold - self.sigma * np.log(1 - p)
        return self.threshold + (self.sigma / self.xi) * ((1 - p) ** (-self.xi) - 1)
    
    def var(self, confidence: float) -> float:
        """Value-at-Risk at given confidence level."""
        return self.quantile(confidence)
    
    def expected_shortfall(self, confidence: float) -> float:
        """
        Expected Shortfall (Conditional VaR).
        
        ES_p(X) = VaR_p + (σ - ξ * VaR_p) / (1 - ξ)
        """
        var_value = self.var(confidence)
        
        if self.xi >= 1:
            return np.inf
        
        if self.xi == 0:
            return var_value + self.sigma
        
        return var_value + (self.sigma - self.xi * (var_value - self.threshold)) / (1 - self.xi)
    
    def mean(self) -> float:
        """Expected value (exists only if ξ < 1)."""
        if self.xi >= 1:
            return np.inf
        return self.threshold + self.sigma / (1 - self.xi)
    
    def sample(self, size: int = 1, random_state: int = None) -> np.ndarray:
        """Generate random samples from the distribution."""
        if random_state is not None:
            np.random.seed(random_state)
        return self._dist.rvs(size=size)
    
    def __repr__(self):
        return f"GPD(ξ={self.xi:.3f}, σ={self.sigma:.2f}, α_equiv={self.tail_index:.3f})"


def fit_pareto_from_data(data: np.ndarray, threshold: float = None) -> ParetoDistribution:
    """
    Fit Pareto distribution to empirical loss data.
    
    Uses Maximum Likelihood Estimation (MLE) for tail index.
    
    Parameters:
    -----------
    data : array
        Observed loss values
    threshold : float, optional
        Minimum threshold (if None, uses min(data))
        
    Returns:
    --------
    ParetoDistribution fitted to the data
    """
    if threshold is None:
        threshold = np.min(data)
    
    # Exceedances over threshold
    exceedances = data[data >= threshold]
    n = len(exceedances)
    
    if n == 0:
        raise ValueError("No data above threshold")
    
    # MLE for Pareto: α̂ = n / Σ log(x_i / λ)
    alpha_hat = n / np.sum(np.log(exceedances / threshold))
    
    return ParetoDistribution(alpha=alpha_hat, scale=threshold)


def fit_gpd_from_data(data: np.ndarray, threshold: float) -> GeneralizedParetoDistribution:
    """
    Fit Generalized Pareto Distribution to exceedances over threshold.
    
    Uses scipy's built-in MLE for GPD.
    
    Parameters:
    -----------
    data : array
        Observed loss values
    threshold : float
        Threshold for peaks-over-threshold method
        
    Returns:
    --------
    GeneralizedParetoDistribution fitted to exceedances
    """
    exceedances = data[data > threshold] - threshold
    
    if len(exceedances) == 0:
        raise ValueError("No exceedances above threshold")
    
    # Fit using MLE
    xi_hat, loc_hat, sigma_hat = stats.genpareto.fit(exceedances, floc=0)
    
    return GeneralizedParetoDistribution(xi=xi_hat, sigma=sigma_hat, threshold=threshold)

