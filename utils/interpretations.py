"""
Automated interpretation and explanation generation.

Provides human-readable insights from optimization results.
"""

import numpy as np
from typing import Dict, List


def generate_pool_interpretation(results: Dict, alphas: np.ndarray, scales: np.ndarray) -> str:
    """
    Generate comprehensive interpretation of pooling results.
    
    Returns:
    --------
    interpretation : str
        Multi-paragraph explanation of results
    """
    n = len(results['weights'])
    drs = results['diversification_ratios']
    weights = results['weights']
    
    interpretation = []
    
    # Overall assessment
    avg_dr = np.mean(drs)
    total_benefit = results['total_benefit_percent']
    
    interpretation.append(f"### Overall Pool Performance\n")
    interpretation.append(
        f"The catastrophe risk pool achieves an **aggregate risk reduction of {total_benefit:.1f}%**. "
        f"The average diversification ratio is **{avg_dr:.3f}**, indicating that participants "
        f"retain only {avg_dr*100:.1f}% of their original risk on average.\n"
    )
    
    # Fairness assessment
    dr_std = np.std(drs)
    if dr_std < 0.05:
        fairness = "**highly equitable** — all participants benefit nearly equally"
    elif dr_std < 0.15:
        fairness = "**reasonably fair** — benefits are well-distributed"
    else:
        fairness = "**heterogeneous** — some participants benefit more than others"
    
    interpretation.append(f"The allocation is {fairness}.\n")
    
    # Participant-specific insights
    interpretation.append(f"\n### Participant-Specific Analysis\n")
    
    best_idx = np.argmin(drs)
    worst_idx = np.argmax(drs)
    
    interpretation.append(
        f"**Participant {best_idx + 1}** benefits most with DR = {drs[best_idx]:.3f} "
        f"({(1-drs[best_idx])*100:.1f}% risk reduction). "
    )
    
    # Explain why
    if alphas[best_idx] < np.mean(alphas):
        interpretation.append(
            f"This is because they have a heavier tail risk (α = {alphas[best_idx]:.2f}), "
            f"which benefits more from diversification.\n"
        )
    elif scales[best_idx] > np.mean(scales):
        interpretation.append(
            f"This is due to their higher baseline risk scale (λ = {scales[best_idx]:.2f}), "
            f"making diversification more valuable.\n"
        )
    else:
        interpretation.append("due to the specific characteristics of their loss distribution.\n")
    
    interpretation.append(
        f"\n**Participant {worst_idx + 1}** gains least with DR = {drs[worst_idx]:.3f} "
        f"({(1-drs[worst_idx])*100:.1f}% risk reduction). "
    )
    
    if alphas[worst_idx] > np.mean(alphas):
        interpretation.append(
            f"Their lighter tail (α = {alphas[worst_idx]:.2f}) already exhibits less extreme risk, "
            f"so pooling provides moderate additional benefit.\n"
        )
    else:
        interpretation.append(
            f"However, they still achieve substantial risk reduction through the pool.\n"
        )
    
    # Allocation logic
    interpretation.append(f"\n### Allocation Logic\n")
    interpretation.append(
        f"The optimal weights are determined by the **asymptotic analysis** from the paper. "
    )
    
    max_weight_idx = np.argmax(weights)
    interpretation.append(
        f"Participant {max_weight_idx + 1} receives the highest allocation ({weights[max_weight_idx]*100:.1f}%) "
        f"because they contribute the most to the aggregate pool risk.\n"
    )
    
    return "\n".join(interpretation)


def explain_diversification_benefit(dr: float) -> str:
    """
    Explain what a specific DR value means in plain language.
    
    Parameters:
    -----------
    dr : float
        Diversification ratio
        
    Returns:
    --------
    explanation : str
    """
    if dr < 0.5:
        return (f"**Excellent diversification** — This participant's risk is cut by more than half "
                f"({(1-dr)*100:.1f}% reduction). Pooling is highly beneficial.")
    elif dr < 0.7:
        return (f"**Strong diversification** — Risk is substantially reduced by {(1-dr)*100:.1f}%. "
                f"The pool provides significant protection.")
    elif dr < 0.85:
        return (f"**Moderate diversification** — Risk decreases by {(1-dr)*100:.1f}%. "
                f"Pooling is worthwhile but not transformative.")
    elif dr < 1.0:
        return (f"**Limited diversification** — Only {(1-dr)*100:.1f}% risk reduction. "
                f"Pooling helps, but consider if costs outweigh benefits.")
    else:
        return (f"**No benefit or worse** — DR ≥ 1 means pooling doesn't help this participant. "
                f"This shouldn't occur in an optimal pool.")


def recommend_pool_structure(results: Dict, alphas: np.ndarray) -> str:
    """
    Provide actionable recommendations based on optimization results.
    
    Returns:
    --------
    recommendations : str
    """
    recommendations = []
    
    recommendations.append("### Recommendations\n")
    
    # Check if homogeneous or heterogeneous
    alpha_cv = np.std(alphas) / np.mean(alphas)
    
    if alpha_cv < 0.1:
        recommendations.append(
            "[OK] **Pool composition**: Participants have similar tail risks (homogeneous). "
            "This is ideal for stable, predictable pooling arrangements.\n"
        )
    else:
        recommendations.append(
            "[WARNING] **Pool composition**: Significant heterogeneity in tail risks detected. "
            "Consider tiered structures or reinsurance for very heavy-tailed participants.\n"
        )
    
    # Check fairness
    drs = results['diversification_ratios']
    if np.max(drs) / np.min(drs) > 1.5:
        recommendations.append(
            "[WARNING] **Fairness concern**: Large disparity in diversification benefits. "
            "You may want to introduce side payments or adjust premiums to ensure participation.\n"
        )
    else:
        recommendations.append(
            "[OK] **Fairness**: Benefits are well-distributed. This allocation should be acceptable to all parties.\n"
        )
    
    # Practical implementation
    recommendations.append(
        "\n**Implementation Steps:**\n"
        "1. Use the optimal weights for loss-sharing agreements\n"
        "2. Set premiums proportional to allocated weights\n"
        "3. Establish clear triggers and payout rules\n"
        "4. Monitor tail risk parameters annually and reoptimize\n"
        "5. Consider catastrophe bonds or reinsurance for extreme scenarios\n"
    )
    
    return "\n".join(recommendations)


def sensitivity_insight(param: str, sensitivity_results: List[Dict]) -> str:
    """
    Interpret sensitivity analysis results.
    
    Parameters:
    -----------
    param : str
        "alpha" or "scale"
    sensitivity_results : list
        Results from sensitivity analysis
        
    Returns:
    --------
    insight : str
    """
    drs = [r['dr'] for r in sensitivity_results]
    params = [r['param_value'] for r in sensitivity_results]
    
    dr_range = max(drs) - min(drs)
    
    insights = []
    
    if param == "alpha":
        insights.append(
            f"**Tail Index Sensitivity**: As α varies from {min(params):.2f} to {max(params):.2f}, "
            f"the diversification ratio changes by {dr_range:.3f}.\n"
        )
        
        if dr_range > 0.2:
            insights.append(
                "[WARNING] **High sensitivity** — Small changes in tail heaviness significantly impact benefits. "
                "Accurate estimation of α is critical.\n"
            )
        else:
            insights.append(
                "[OK] **Robust** — Benefits are relatively stable across reasonable α values.\n"
            )
    
    else:  # scale
        insights.append(
            f"**Scale Sensitivity**: As λ varies from {min(params):.2f} to {max(params):.2f}, "
            f"DR changes by {dr_range:.3f}.\n"
        )
        
        if dr_range > 0.15:
            insights.append(
                "[WARNING] **Sensitive to exposure** — Larger losses substantially affect pool dynamics.\n"
            )
    
    return "\n".join(insights)


def risk_level_interpretation(confidence: float, risk_measure: str) -> str:
    """
    Explain what the chosen confidence level means.
    
    Parameters:
    -----------
    confidence : float
        Confidence level (e.g., 0.995)
    risk_measure : str
        "VaR" or "ES"
        
    Returns:
    --------
    interpretation : str
    """
    exceedance_prob = 1 - confidence
    
    if risk_measure.upper() == "VAR":
        return (
            f"**Risk Measure**: Value-at-Risk at {confidence*100:.2f}% confidence.\n\n"
            f"**Interpretation**: The loss level that will be exceeded only {exceedance_prob*100:.3f}% of the time. "
            f"This is roughly a 1-in-{int(1/exceedance_prob)} event.\n\n"
            f"For catastrophe insurance, this represents very rare but severe losses."
        )
    else:
        return (
            f"**Risk Measure**: Expected Shortfall at {confidence*100:.2f}% confidence.\n\n"
            f"**Interpretation**: The average loss in the worst {exceedance_prob*100:.3f}% of scenarios. "
            f"This accounts for tail risk beyond VaR.\n\n"
            f"ES is more conservative and captures extreme tail events better than VaR."
        )

