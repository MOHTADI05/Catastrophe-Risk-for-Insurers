"""
Visualization functions for catastrophe risk pooling analysis.

Creates publication-quality plots using Plotly.
"""

import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from typing import Dict, List


def plot_risk_comparison(
    standalone_risks: np.ndarray,
    pooled_risks: np.ndarray,
    participant_labels: List[str] = None
) -> go.Figure:
    """
    Compare standalone vs pooled risk for each participant.
    
    Bar chart showing risk reduction from pooling.
    """
    n = len(standalone_risks)
    
    if participant_labels is None:
        participant_labels = [f"Participant {i+1}" for i in range(n)]
    
    fig = go.Figure()
    
    # Standalone risk bars
    fig.add_trace(go.Bar(
        name='Standalone Risk',
        x=participant_labels,
        y=standalone_risks,
        marker_color='rgba(200, 200, 200, 0.7)',  # Light gray
        text=np.round(standalone_risks, 2),
        textposition='outside'
    ))
    
    # Pooled risk bars
    fig.add_trace(go.Bar(
        name='Pooled Risk',
        x=participant_labels,
        y=pooled_risks,
        marker_color='rgba(57, 255, 20, 0.7)',  # Neon green
        text=np.round(pooled_risks, 2),
        textposition='outside'
    ))
    
    fig.update_layout(
        title='Risk Comparison: Standalone vs Pooled',
        xaxis_title='Participants',
        yaxis_title='Risk Level (VaR or ES)',
        barmode='group',
        template='plotly_dark',
        paper_bgcolor='rgba(10, 31, 11, 0.8)',
        plot_bgcolor='rgba(18, 53, 19, 0.3)',
        font=dict(size=12, color='#e0e0e0'),
        height=500
    )
    
    return fig


def plot_diversification_ratios(
    diversification_ratios: np.ndarray,
    participant_labels: List[str] = None
) -> go.Figure:
    """
    Plot diversification ratios for each participant.
    
    DR < 1 indicates benefit from pooling.
    """
    n = len(diversification_ratios)
    
    if participant_labels is None:
        participant_labels = [f"Participant {i+1}" for i in range(n)]
    
    # Color code: neon green if DR < 1, orange if DR >= 1
    colors = ['rgba(57, 255, 20, 0.8)' if dr < 1 else 'rgba(255, 165, 0, 0.8)' for dr in diversification_ratios]
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=participant_labels,
        y=diversification_ratios,
        marker_color=colors,
        text=np.round(diversification_ratios, 3),
        textposition='outside',
        name='Diversification Ratio'
    ))
    
    # Add reference line at DR = 1
    fig.add_hline(
        y=1.0,
        line_dash="dash",
        line_color="black",
        annotation_text="No benefit (DR=1)",
        annotation_position="right"
    )
    
    fig.update_layout(
        title='Diversification Ratios by Participant',
        xaxis_title='Participants',
        yaxis_title='Diversification Ratio (DR)',
        template='plotly_dark',
        paper_bgcolor='rgba(10, 31, 11, 0.8)',
        plot_bgcolor='rgba(18, 53, 19, 0.3)',
        font=dict(size=12, color='#e0e0e0'),
        height=500
    )
    
    return fig


def plot_allocation_weights(
    weights: np.ndarray,
    participant_labels: List[str] = None
) -> go.Figure:
    """
    Plot optimal allocation weights as pie chart.
    """
    n = len(weights)
    
    if participant_labels is None:
        participant_labels = [f"Participant {i+1}" for i in range(n)]
    
    # Generate green-based color palette
    green_colors = [
        f'rgba({int(57 + i*30)}, {int(255 - i*40)}, {int(20 + i*35)}, 0.8)'
        for i in range(n)
    ]
    
    fig = go.Figure(data=[go.Pie(
        labels=participant_labels,
        values=weights,
        textinfo='label+percent',
        textposition='inside',
        marker=dict(
            colors=green_colors,
            line=dict(color='rgba(57, 255, 20, 0.5)', width=2)
        ),
        hoverinfo='label+percent+value'
    )])
    
    fig.update_layout(
        title='Optimal Pool Allocation Weights',
        height=500,
        font=dict(size=12, color='#e0e0e0'),
        paper_bgcolor='rgba(10, 31, 11, 0.8)',
        showlegend=True
    )
    
    return fig


def plot_sensitivity_heatmap(
    alphas_range: np.ndarray,
    scales_range: np.ndarray,
    dr_matrix: np.ndarray,
    participant_idx: int = 0
) -> go.Figure:
    """
    Heatmap showing how DR varies with tail index and scale.
    
    Parameters:
    -----------
    alphas_range : array
        Range of tail index values
    scales_range : array
        Range of scale values
    dr_matrix : 2D array
        DR values for each (alpha, scale) combination
    participant_idx : int
        Which participant this analysis is for
    """
    fig = go.Figure(data=go.Heatmap(
        z=dr_matrix,
        x=alphas_range,
        y=scales_range,
        colorscale=[
            [0, 'rgba(57, 255, 20, 0.9)'],      # Low DR (good) - bright green
            [0.5, 'rgba(200, 200, 100, 0.7)'],  # Medium DR - yellow
            [1, 'rgba(255, 165, 0, 0.9)']       # High DR (bad) - orange
        ],
        colorbar=dict(title="DR", titlefont=dict(color='#e0e0e0'), tickfont=dict(color='#e0e0e0')),
        text=np.round(dr_matrix, 3),
        texttemplate='%{text}',
        textfont={"size": 10, "color": "#0a1f0b"}
    ))
    
    fig.update_layout(
        title=f'Sensitivity Analysis: Diversification Ratio<br>Participant {participant_idx + 1}',
        xaxis_title='Tail Index (α)',
        yaxis_title='Scale Parameter (λ)',
        template='plotly_dark',
        paper_bgcolor='rgba(10, 31, 11, 0.8)',
        plot_bgcolor='rgba(18, 53, 19, 0.3)',
        font=dict(size=12, color='#e0e0e0'),
        height=600
    )
    
    return fig


def plot_pareto_frontier(
    frontier_data: Dict,
    optimal_idx: int
) -> go.Figure:
    """
    Plot Pareto frontier of allocations.
    
    Shows trade-offs between participants' DRs.
    Highlights the asymptotic optimal solution.
    """
    drs = frontier_data['drs']
    n_participants = drs.shape[1]
    
    # For 2 participants: simple 2D plot
    if n_participants == 2:
        fig = go.Figure()
        
        # Plot all allocations
        fig.add_trace(go.Scatter(
            x=drs[:, 0],
            y=drs[:, 1],
            mode='markers',
            marker=dict(size=6, color='lightblue', opacity=0.6),
            name='Allocations'
        ))
        
        # Highlight optimal
        fig.add_trace(go.Scatter(
            x=[drs[optimal_idx, 0]],
            y=[drs[optimal_idx, 1]],
            mode='markers',
            marker=dict(size=15, color='red', symbol='star'),
            name='Asymptotic Optimal'
        ))
        
        fig.update_layout(
            title='Pareto Frontier: Trade-off Between Participants',
            xaxis_title='DR - Participant 1',
            yaxis_title='DR - Participant 2',
            template='plotly_dark',
            paper_bgcolor='rgba(10, 31, 11, 0.8)',
            plot_bgcolor='rgba(18, 53, 19, 0.3)',
            font=dict(size=12, color='#e0e0e0'),
            height=600
        )
    
    else:
        # For 3+ participants: parallel coordinates plot
        fig = go.Figure(data=
            go.Parcoords(
                line=dict(
                    color=np.arange(len(drs)),
                    colorscale='Viridis',
                    showscale=True
                ),
                dimensions=[
                    dict(
                        label=f'Participant {i+1} DR',
                        values=drs[:, i]
                    )
                    for i in range(n_participants)
                ]
            )
        )
        
        fig.update_layout(
            title='Pareto Frontier: Multi-Participant Trade-offs',
            height=600,
            paper_bgcolor='rgba(10, 31, 11, 0.8)',
            font=dict(color='#e0e0e0')
        )
    
    return fig


def plot_tail_comparison(
    alphas: np.ndarray,
    scales: np.ndarray,
    participant_labels: List[str] = None
) -> go.Figure:
    """
    Visualize tail heaviness across participants.
    
    Lower α = heavier tail = more extreme risk
    """
    n = len(alphas)
    
    if participant_labels is None:
        participant_labels = [f"Participant {i+1}" for i in range(n)]
    
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=('Tail Index (α)', 'Scale Parameter (λ)')
    )
    
    # Tail indices
    fig.add_trace(
        go.Bar(
            x=participant_labels,
            y=alphas,
            name='Tail Index',
            marker_color='rgba(57, 200, 20, 0.7)',  # Green variant
            text=np.round(alphas, 2),
            textposition='outside'
        ),
        row=1, col=1
    )
    
    # Scales
    fig.add_trace(
        go.Bar(
            x=participant_labels,
            y=scales,
            name='Scale',
            marker_color='rgba(100, 255, 150, 0.7)',  # Lighter green
            text=np.round(scales, 2),
            textposition='outside'
        ),
        row=1, col=2
    )
    
    fig.update_xaxes(title_text="Participants", row=1, col=1)
    fig.update_xaxes(title_text="Participants", row=1, col=2)
    fig.update_yaxes(title_text="α (lower = heavier tail)", row=1, col=1)
    fig.update_yaxes(title_text="λ (scale)", row=1, col=2)
    
    fig.update_layout(
        title='Distribution Parameters by Participant',
        template='plotly_dark',
        paper_bgcolor='rgba(10, 31, 11, 0.8)',
        plot_bgcolor='rgba(18, 53, 19, 0.3)',
        font=dict(color='#e0e0e0'),
        height=400,
        showlegend=False
    )
    
    return fig


def plot_loss_distributions(
    participants: List,
    confidence: float = 0.995,
    n_points: int = 1000
) -> go.Figure:
    """
    Plot probability density functions for all participants.
    """
    fig = go.Figure()
    
    for i, dist in enumerate(participants):
        # Generate points for PDF
        x_min = dist.scale
        x_max = dist.quantile(confidence) * 2
        x = np.linspace(x_min, x_max, n_points)
        
        # Pareto PDF: f(x) = α * λ^α / x^(α+1)
        pdf = dist.alpha * (dist.scale ** dist.alpha) / (x ** (dist.alpha + 1))
        
        fig.add_trace(go.Scatter(
            x=x,
            y=pdf,
            mode='lines',
            name=f'Participant {i+1} (α={dist.alpha:.2f})',
            line=dict(width=2)
        ))
    
    fig.update_layout(
        title='Loss Probability Densities',
        xaxis_title='Loss Amount',
        yaxis_title='Probability Density',
        template='plotly_dark',
        paper_bgcolor='rgba(10, 31, 11, 0.8)',
        plot_bgcolor='rgba(18, 53, 19, 0.3)',
        font=dict(color='#e0e0e0'),
        height=500,
        xaxis_type='log',
        yaxis_type='log'
    )
    
    return fig


def create_summary_table(results: Dict, participant_labels: List[str] = None) -> go.Figure:
    """
    Create formatted summary table of optimization results.
    """
    n = len(results['weights'])
    
    if participant_labels is None:
        participant_labels = [f"Participant {i+1}" for i in range(n)]
    
    # Prepare data
    table_data = {
        'Participant': participant_labels,
        'Weight (%)': np.round(results['weights'] * 100, 2),
        'Standalone Risk': np.round(results['standalone_risks'], 2),
        'Pooled Risk': np.round(results['pooled_risks'], 2),
        'DR': np.round(results['diversification_ratios'], 3),
        'Benefit (%)': np.round((1 - results['diversification_ratios']) * 100, 1)
    }
    
    fig = go.Figure(data=[go.Table(
        header=dict(
            values=list(table_data.keys()),
            fill_color='rgba(57, 255, 20, 0.3)',
            font=dict(color='#e0e0e0', size=12),
            align='center',
            line=dict(color='rgba(57, 255, 20, 0.5)', width=1)
        ),
        cells=dict(
            values=list(table_data.values()),
            fill_color='rgba(18, 53, 19, 0.3)',
            font=dict(color='#e0e0e0', size=11),
            align='center',
            line=dict(color='rgba(57, 255, 20, 0.2)', width=1)
        )
    )])
    
    fig.update_layout(
        title='Optimization Results Summary',
        height=300 + n * 30,
        paper_bgcolor='rgba(10, 31, 11, 0.8)',
        font=dict(color='#e0e0e0')
    )
    
    return fig

