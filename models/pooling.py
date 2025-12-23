"""
Optimal catastrophe risk pooling based on asymptotic analysis.

Implements the methodology from arXiv:2512.18790v1:
- Diversification Ratio (DR) computation
- Asymptotic optimal allocation
- Pareto-optimal pool structures
"""

import numpy as np
from typing import List, Dict, Tuple, Union
from .loss_distributions import ParetoDistribution
from .risk_measures import compute_standalone_risk, compute_pooled_risk


def compute_diversification_ratio(
    standalone_risk: Union[float, np.ndarray],
    pooled_risk: Union[float, np.ndarray]
) -> Union[float, np.ndarray]:
    """
    Compute Diversification Ratio (DR) for each participant.
    
    DR_i = Risk_i^pooled / Risk_i^standalone
    
    Interpretation:
    - DR < 1: Participant benefits from pooling (risk reduced)
    - DR = 1: No benefit
    - DR > 1: Participant worse off (shouldn't happen in optimal pool)
    
    Lower DR = better diversification benefit
    
    Parameters:
    -----------
    standalone_risk : float or array
        Risk before pooling
    pooled_risk : float or array
        Risk after pooling
        
    Returns:
    --------
    DR : float or array
        Diversification ratio(s)
    """
    # Avoid division by zero
    with np.errstate(divide='ignore', invalid='ignore'):
        dr = np.where(standalone_risk > 0, pooled_risk / standalone_risk, 1.0)
    
    return dr


class OptimalPool:
    """
    Optimal catastrophe risk pool based on asymptotic analysis.
    
    Computes Pareto-optimal allocation weights that maximize
    diversification benefit fairly across all participants.
    
    Attributes:
    -----------
    participants : list of distributions
        Loss distributions for each participant
    alphas : array
        Tail indices
    scales : array
        Scale parameters
    model_type : str
        "same_alpha" or "different_alpha"
    """
    
    def __init__(
        self,
        participants: List[ParetoDistribution],
        model_type: str = "same_alpha"
    ):
        self.participants = participants
        self.n = len(participants)
        self.model_type = model_type
        
        # Extract parameters
        self.alphas = np.array([p.alpha for p in participants])
        self.scales = np.array([p.scale for p in participants])
        
        # Validate model type
        if model_type == "same_alpha":
            if not np.allclose(self.alphas, self.alphas[0]):
                raise ValueError("same_alpha model requires all tail indices to be equal")
        
        self.weights = None
        self.standalone_risks = None
        self.pooled_risks = None
        self.diversification_ratios = None
    
    def compute_asymptotic_optimal_weights(self) -> np.ndarray:
        """
        Compute asymptotic optimal allocation weights.
        
        From the paper:
        
        Model 1 (same α):
        Optimal weights minimize the maximum DR across participants,
        leading to proportional allocation based on standalone risk.
        
        Model 2 (different α):
        More complex - heavier tails get proportionally more benefit.
        
        Returns:
        --------
        weights : array
            Optimal allocation weights (sum to 1)
        """
        if self.model_type == "same_alpha":
            return self._optimal_weights_same_alpha()
        elif self.model_type == "different_alpha":
            return self._optimal_weights_different_alpha()
        else:
            raise ValueError(f"Unknown model type: {self.model_type}")
    
    def _optimal_weights_same_alpha(self) -> np.ndarray:
        """
        Optimal weights for Model 1 (same tail index).
        
        Asymptotic result: Proportional to standalone VaR
        w_i* = VaR_i / Σ VaR_j
        
        This ensures equal diversification ratios (fairness).
        """
        # Weights proportional to scales (since α is same)
        weights = self.scales / self.scales.sum()
        return weights
    
    def _optimal_weights_different_alpha(self) -> np.ndarray:
        """
        Optimal weights for Model 2 (different tail indices).
        
        More complex: Participants with heavier tails (lower α)
        benefit more from diversification, so optimal allocation
        gives them relatively higher shares.
        
        Asymptotic formula (simplified):
        w_i* ∝ λ_i * α_i^(-k)
        
        where k depends on the configuration.
        """
        # Simplified heuristic: Weight by scale and inverse tail index
        # This is a reasonable approximation; exact formula is more complex
        
        alpha_min = self.alphas.min()
        
        # Weight adjustment factor: heavier tails get more weight
        tail_adjustment = (alpha_min / self.alphas)
        
        # Combine with scale
        raw_weights = self.scales * tail_adjustment
        
        # Normalize
        weights = raw_weights / raw_weights.sum()
        
        return weights
    
    def optimize(
        self,
        confidence: float = 0.995,
        risk_measure: str = "VaR"
    ) -> Dict:
        """
        Run the complete optimization and compute all metrics.
        
        Parameters:
        -----------
        confidence : float
            Confidence level for risk measures
        risk_measure : str
            "VaR" or "ES"
            
        Returns:
        --------
        results : dict
            Complete optimization results including:
            - weights: optimal allocation
            - standalone_risks: risk before pooling
            - pooled_risks: risk after pooling
            - diversification_ratios: DR for each participant
            - total_benefit: aggregate risk reduction
        """
        # Compute optimal weights
        self.weights = self.compute_asymptotic_optimal_weights()
        
        # Standalone risks
        self.standalone_risks = compute_standalone_risk(
            self.participants,
            confidence,
            risk_measure
        )
        
        # Pooled risks
        self.pooled_risks = compute_pooled_risk(
            self.participants,
            self.weights,
            confidence,
            risk_measure
        )
        
        # Diversification ratios
        self.diversification_ratios = compute_diversification_ratio(
            self.standalone_risks,
            self.pooled_risks
        )
        
        # Aggregate benefit
        total_standalone = self.standalone_risks.sum()
        total_pooled = self.pooled_risks.sum()
        aggregate_dr = total_pooled / total_standalone
        
        results = {
            'weights': self.weights,
            'standalone_risks': self.standalone_risks,
            'pooled_risks': self.pooled_risks,
            'diversification_ratios': self.diversification_ratios,
            'aggregate_dr': aggregate_dr,
            'total_benefit_percent': (1 - aggregate_dr) * 100,
            'confidence': confidence,
            'risk_measure': risk_measure
        }
        
        return results
    
    def pareto_frontier_analysis(
        self,
        confidence: float = 0.995,
        n_points: int = 50
    ) -> Dict:
        """
        Analyze Pareto frontier of allocations.
        
        Tests multiple weight combinations to show that
        the asymptotic optimal solution lies on the Pareto frontier
        (no participant can improve without hurting another).
        
        Returns:
        --------
        frontier : dict
            Multiple allocation points and their DRs
        """
        # Generate random weight combinations
        np.random.seed(42)
        
        frontier_weights = []
        frontier_drs = []
        
        for _ in range(n_points):
            # Random Dirichlet weights (always sum to 1)
            w = np.random.dirichlet(np.ones(self.n))
            
            pooled = compute_pooled_risk(self.participants, w, confidence)
            dr = compute_diversification_ratio(self.standalone_risks, pooled)
            
            frontier_weights.append(w)
            frontier_drs.append(dr)
        
        # Add optimal solution
        frontier_weights.append(self.weights)
        frontier_drs.append(self.diversification_ratios)
        
        return {
            'weights': np.array(frontier_weights),
            'drs': np.array(frontier_drs),
            'optimal_idx': len(frontier_weights) - 1
        }
    
    def sensitivity_analysis(
        self,
        param: str,
        param_range: np.ndarray,
        participant_idx: int = 0,
        confidence: float = 0.995
    ) -> Dict:
        """
        Sensitivity analysis: vary one parameter and see effect on DR.
        
        Parameters:
        -----------
        param : str
            "alpha" or "scale"
        param_range : array
            Range of values to test
        participant_idx : int
            Which participant to vary
        confidence : float
            Confidence level
            
        Returns:
        --------
        sensitivity : dict
            Parameter values and corresponding DRs
        """
        original_value = (self.alphas[participant_idx] if param == "alpha" 
                         else self.scales[participant_idx])
        
        results = []
        
        for val in param_range:
            # Modify parameter
            if param == "alpha":
                self.alphas[participant_idx] = val
                self.participants[participant_idx].alpha = val
            else:
                self.scales[participant_idx] = val
                self.participants[participant_idx].scale = val
            
            # Reoptimize
            opt_results = self.optimize(confidence)
            
            results.append({
                'param_value': val,
                'dr': opt_results['diversification_ratios'][participant_idx],
                'weight': opt_results['weights'][participant_idx]
            })
        
        # Restore original
        if param == "alpha":
            self.alphas[participant_idx] = original_value
            self.participants[participant_idx].alpha = original_value
        else:
            self.scales[participant_idx] = original_value
            self.participants[participant_idx].scale = original_value
        
        return {
            'param': param,
            'participant': participant_idx,
            'results': results
        }


def equal_weights_baseline(n: int) -> np.ndarray:
    """
    Baseline: equal weights for all participants.
    
    This is often used in practice but is NOT optimal.
    """
    return np.ones(n) / n


def standalone_benchmark(
    participants: List[ParetoDistribution],
    confidence: float = 0.995
) -> Dict:
    """
    Benchmark: no pooling, each participant standalone.
    
    Returns:
    --------
    benchmark : dict
        Standalone metrics for comparison
    """
    standalone_risks = compute_standalone_risk(participants, confidence)
    
    return {
        'risks': standalone_risks,
        'total_risk': standalone_risks.sum(),
        'mean_risk': standalone_risks.mean(),
        'max_risk': standalone_risks.max()
    }

