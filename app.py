"""
Catastrophe Risk Pool Optimizer - Interactive Web Application

Based on "Optimal Catastrophe Risk Pooling" (arXiv:2512.18790v1)

Run with: streamlit run app.py
"""

import streamlit as st
import numpy as np
import pandas as pd
from typing import List

# Import models
from models.loss_distributions import ParetoDistribution
from models.pooling import OptimalPool, standalone_benchmark
from utils.visualizations import (
    plot_risk_comparison,
    plot_diversification_ratios,
    plot_allocation_weights,
    plot_tail_comparison,
    plot_loss_distributions,
    create_summary_table
)
from utils.interpretations import (
    generate_pool_interpretation,
    explain_diversification_benefit,
    recommend_pool_structure,
    risk_level_interpretation
)


# Page configuration
st.set_page_config(
    page_title="Catastrophe Risk Pool Optimizer",
    page_icon="🌪️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Load custom CSS
def load_css():
    """Load custom CSS from file."""
    css_content = """
    <style>
    /* ============================================
       CATASTROPHE RISK POOL - CUSTOM THEME
       Based on Portfolio Dark Theme with Neon Green
       ============================================ */
    
    /* CSS Variables */
    :root {
        --neon-green: #39ff14;
        --dark-bg: #0a1f0b;
        --darker-bg: #061108;
        --glass-bg: rgba(18, 53, 19, 0.3);
        --text-primary: #e0e0e0;
        --text-secondary: #a0a0a0;
        --border-color: rgba(57, 255, 20, 0.2);
        --shadow-glow: 0 0 20px rgba(57, 255, 20, 0.3);
        --gradient-primary: linear-gradient(135deg, rgba(57, 255, 20, 0.2) 0%, rgba(18, 53, 19, 0.4) 100%);
        --transition-smooth: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    /* Main App Background */
    .stApp {
        background: linear-gradient(135deg, var(--darker-bg) 0%, var(--dark-bg) 100%);
        color: var(--text-primary);
    }
    
    /* Headers */
    .main-header {
        font-size: clamp(2rem, 5vw, 3rem);
        font-weight: 700;
        text-align: center;
        margin-bottom: 0.5rem;
        background: linear-gradient(135deg, var(--text-primary) 0%, var(--neon-green) 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-shadow: 0 0 30px rgba(57, 255, 20, 0.3);
        animation: glow 3s ease-in-out infinite alternate;
    }
    
    @keyframes glow {
        from {
            filter: drop-shadow(0 0 10px rgba(57, 255, 20, 0.3));
        }
        to {
            filter: drop-shadow(0 0 20px rgba(57, 255, 20, 0.6));
        }
    }
    
    .sub-header {
        font-size: 1.1rem;
        color: var(--text-secondary);
        text-align: center;
        margin-bottom: 2rem;
        font-weight: 300;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, var(--dark-bg) 0%, var(--darker-bg) 100%);
        border-right: 1px solid var(--border-color);
    }
    
    [data-testid="stSidebar"] .stMarkdown {
        color: var(--text-primary);
    }
    
    /* Buttons */
    .stButton > button {
        background: var(--gradient-primary);
        color: var(--neon-green);
        border: 1px solid var(--neon-green);
        border-radius: 12px;
        font-weight: 600;
        padding: 0.75rem 2rem;
        transition: var(--transition-smooth);
        box-shadow: var(--shadow-glow);
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, rgba(57, 255, 20, 0.3) 0%, rgba(18, 53, 19, 0.6) 100%);
        transform: translateY(-2px);
        box-shadow: 0 0 30px rgba(57, 255, 20, 0.5);
        border-color: var(--neon-green);
    }
    
    .stButton > button:active {
        transform: translateY(0);
    }
    
    /* Input Fields */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stSelectbox > div > div > div {
        background: var(--glass-bg);
        border: 1px solid var(--border-color);
        border-radius: 8px;
        color: var(--text-primary);
        backdrop-filter: blur(10px);
    }
    
    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus {
        border-color: var(--neon-green);
        box-shadow: 0 0 10px rgba(57, 255, 20, 0.3);
    }
    
    /* Sliders */
    .stSlider > div > div > div > div {
        background: var(--neon-green);
    }
    
    .stSlider > div > div > div {
        background: var(--glass-bg);
    }
    
    /* Radio Buttons */
    .stRadio > div {
        background: var(--glass-bg);
        border-radius: 12px;
        padding: 1rem;
        border: 1px solid var(--border-color);
    }
    
    /* Metrics */
    [data-testid="stMetricValue"] {
        color: var(--neon-green);
        font-size: 2rem;
        font-weight: 700;
        text-shadow: 0 0 10px rgba(57, 255, 20, 0.5);
    }
    
    [data-testid="stMetricLabel"] {
        color: var(--text-secondary);
        font-weight: 600;
    }
    
    [data-testid="stMetricDelta"] {
        color: var(--neon-green);
    }
    
    /* Metric Cards */
    .metric-card {
        background: var(--glass-bg);
        border: 1px solid var(--border-color);
        border-radius: 16px;
        padding: 1.5rem;
        margin: 0.5rem 0;
        backdrop-filter: blur(10px);
        transition: var(--transition-smooth);
    }
    
    .metric-card:hover {
        border-color: var(--neon-green);
        box-shadow: var(--shadow-glow);
        transform: translateY(-3px);
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: var(--glass-bg);
        border-radius: 12px;
        padding: 0.5rem;
        border: 1px solid var(--border-color);
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border-radius: 8px;
        color: var(--text-secondary);
        font-weight: 600;
        padding: 0.75rem 1.5rem;
        border: none;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background: rgba(57, 255, 20, 0.1);
        color: var(--neon-green);
    }
    
    .stTabs [aria-selected="true"] {
        background: var(--gradient-primary);
        color: var(--neon-green);
        box-shadow: var(--shadow-glow);
    }
    
    /* Info/Success/Warning Boxes */
    .stAlert {
        background: var(--glass-bg);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        color: var(--text-primary);
        backdrop-filter: blur(10px);
    }
    
    [data-testid="stNotificationContentInfo"] {
        background: var(--glass-bg);
        border-left: 4px solid var(--neon-green);
    }
    
    /* Divider */
    .stDivider {
        border-color: var(--border-color);
    }
    
    /* Dataframes */
    .stDataFrame {
        border: 1px solid var(--border-color);
        border-radius: 12px;
        overflow: hidden;
    }
    
    /* Download Buttons */
    .stDownloadButton > button {
        background: var(--gradient-primary);
        color: var(--neon-green);
        border: 1px solid var(--neon-green);
        border-radius: 12px;
        font-weight: 600;
        transition: var(--transition-smooth);
    }
    
    .stDownloadButton > button:hover {
        background: linear-gradient(135deg, rgba(57, 255, 20, 0.3) 0%, rgba(18, 53, 19, 0.6) 100%);
        box-shadow: var(--shadow-glow);
        transform: translateY(-2px);
    }
    
    /* Spinner */
    .stSpinner > div {
        border-top-color: var(--neon-green);
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background: var(--glass-bg);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        color: var(--text-primary);
        font-weight: 600;
    }
    
    .streamlit-expanderHeader:hover {
        border-color: var(--neon-green);
        background: rgba(57, 255, 20, 0.1);
    }
    
    /* Selectbox */
    [data-baseweb="select"] {
        background: var(--glass-bg);
        border: 1px solid var(--border-color);
    }
    
    [data-baseweb="select"]:hover {
        border-color: var(--neon-green);
    }
    
    /* Code blocks */
    code {
        background: var(--glass-bg);
        color: var(--neon-green);
        padding: 0.2rem 0.4rem;
        border-radius: 4px;
        font-family: 'Courier New', monospace;
    }
    
    /* Links */
    a {
        color: var(--neon-green);
        text-decoration: none;
        transition: var(--transition-smooth);
    }
    
    a:hover {
        color: var(--text-primary);
        text-shadow: 0 0 10px rgba(57, 255, 20, 0.5);
    }
    
    /* Markdown headers */
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
        color: var(--text-primary);
        font-weight: 700;
    }
    
    .stMarkdown h1 {
        background: linear-gradient(135deg, var(--text-primary) 0%, var(--neon-green) 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    /* Success/Error Messages */
    .stSuccess {
        background: rgba(57, 255, 20, 0.1);
        border: 1px solid rgba(57, 255, 20, 0.3);
        color: var(--neon-green);
    }
    
    .stError {
        background: rgba(255, 75, 75, 0.1);
        border: 1px solid rgba(255, 75, 75, 0.3);
        color: #ff6b6b;
    }
    
    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }
    
    ::-webkit-scrollbar-track {
        background: var(--dark-bg);
    }
    
    ::-webkit-scrollbar-thumb {
        background: var(--glass-bg);
        border-radius: 5px;
        border: 2px solid var(--dark-bg);
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: rgba(57, 255, 20, 0.4);
    }
    
    /* Animations */
    @keyframes fadeIn {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .stApp > div {
        animation: fadeIn 0.5s ease-out;
    }
    
    /* Responsive Design */
    @media (max-width: 768px) {
        .main-header {
            font-size: 2rem;
        }
        
        .sub-header {
            font-size: 1rem;
        }
        
        .stButton > button {
            padding: 0.5rem 1rem;
            font-size: 0.9rem;
        }
    }
    
    /* Footer */
    footer {
        color: var(--text-secondary);
        border-top: 1px solid var(--border-color);
        padding: 2rem 0;
        margin-top: 3rem;
    }
    
    /* Make sure no red colors appear */
    [style*="#FF4B4B"], [style*="#ff4b4b"], [style*="rgb(255, 75, 75)"] {
        color: var(--neon-green) !important;
        background-color: transparent !important;
        border-color: var(--neon-green) !important;
    }
    </style>
    """
    st.markdown(css_content, unsafe_allow_html=True)

# Load CSS
load_css()


def main():
    """Main application logic."""
    
    # Header
    st.markdown('<h1 class="main-header">🌪️ Catastrophe Risk Pool Optimizer</h1>', 
                unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Asymptotic Optimal Risk Pooling for Heavy-Tailed Losses</p>', 
                unsafe_allow_html=True)
    
    # Sidebar: Parameters
    with st.sidebar:
        st.header("Pool Configuration")
        
        # Number of participants
        n_participants = st.number_input(
            "Number of Participants",
            min_value=2,
            max_value=10,
            value=3,
            step=1,
            help="Number of insurers/regions in the pool"
        )
        
        st.divider()
        
        # Model type
        st.subheader("Model Selection")
        model_type = st.radio(
            "Pool Structure",
            options=["same_alpha", "different_alpha"],
            format_func=lambda x: "Model 1: Same Tail Index" if x == "same_alpha" 
                                 else "Model 2: Different Tail Indices",
            help="Model 1: All participants have same tail heaviness\n"
                 "Model 2: Heterogeneous tail indices (more realistic)"
        )
        
        st.divider()
        
        # Risk measure
        st.subheader("Risk Measure")
        risk_measure = st.selectbox(
            "Select Risk Metric",
            options=["VaR", "ES"],
            format_func=lambda x: "Value-at-Risk (VaR)" if x == "VaR" 
                                 else "Expected Shortfall (ES)",
            help="VaR: quantile-based measure\nES: average of tail losses"
        )
        
        # Confidence level
        confidence = st.slider(
            "Confidence Level",
            min_value=0.90,
            max_value=0.999,
            value=0.995,
            step=0.005,
            format="%.3f",
            help="Higher = more extreme tail (99.5% = 1-in-200 year event)"
        )
        
        st.info(f" {confidence*100:.2f}% confidence ≈ 1-in-{int(1/(1-confidence))} year event")
        
        st.divider()
        
        # Participant parameters
        st.subheader("Participant Parameters")
        
        # Initialize session state for parameters
        if 'alphas' not in st.session_state or len(st.session_state.alphas) != n_participants:
            st.session_state.alphas = [2.0] * n_participants
            st.session_state.scales = [100.0] * n_participants
        
        # Parameter input method
        input_method = st.radio(
            "Input Method",
            options=["Individual", "Preset Scenarios"],
            help="Individual: Set each participant separately\n"
                 "Preset: Use predefined scenarios"
        )
        
        alphas = []
        scales = []
        
        if input_method == "Individual":
            for i in range(n_participants):
                st.markdown(f"**Participant {i+1}**")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    if model_type == "same_alpha" and i > 0:
                        alpha = alphas[0]
                        st.metric("α (tail)", f"{alpha:.2f}", help="Same as Participant 1")
                    else:
                        alpha = st.number_input(
                            f"Tail Index α",
                            min_value=1.1,
                            max_value=5.0,
                            value=st.session_state.alphas[i],
                            step=0.1,
                            key=f"alpha_{i}",
                            help="Lower α = heavier tail (1.5-2.5 typical for catastrophes)"
                        )
                        st.session_state.alphas[i] = alpha
                
                with col2:
                    scale = st.number_input(
                        f"Scale λ",
                        min_value=10.0,
                        max_value=1000.0,
                        value=st.session_state.scales[i],
                        step=10.0,
                        key=f"scale_{i}",
                        help="Baseline loss intensity"
                    )
                    st.session_state.scales[i] = scale
                
                alphas.append(alpha)
                scales.append(scale)
        
        else:  # Preset scenarios
            scenario = st.selectbox(
                "Select Scenario",
                options=[
                    "Homogeneous Pool",
                    "Heterogeneous - Light Variation",
                    "Heterogeneous - Heavy Variation",
                    "NFIP-Style (US States)"
                ]
            )
            
            if scenario == "Homogeneous Pool":
                alphas = [2.0] * n_participants
                scales = [100.0 + i*20 for i in range(n_participants)]
            
            elif scenario == "Heterogeneous - Light Variation":
                alphas = [2.0, 2.2, 2.4][:n_participants]
                scales = [100, 120, 140][:n_participants]
            
            elif scenario == "Heterogeneous - Heavy Variation":
                alphas = [1.5, 2.0, 2.8][:n_participants]
                scales = [80, 150, 200][:n_participants]
            
            else:  # NFIP-Style
                # Approximate values inspired by real data
                alphas = [1.8, 2.1, 2.5][:n_participants]  # FL, CA, NY style
                scales = [200, 120, 90][:n_participants]
            
            # Pad if needed
            while len(alphas) < n_participants:
                alphas.append(2.0)
                scales.append(100.0)
            
            # Display preset values
            st.markdown("**Preset Values:**")
            for i in range(n_participants):
                st.text(f"P{i+1}: α={alphas[i]:.1f}, λ={scales[i]:.0f}")
        
        st.divider()
        
        # Action button
        compute_button = st.button("Optimize Pool", type="primary", use_container_width=True)
    
    # Main content area
    if compute_button or 'results' in st.session_state:
        
        if compute_button:
            # Create distributions
            participants = [
                ParetoDistribution(alpha=alphas[i], scale=scales[i])
                for i in range(n_participants)
            ]
            
            # Create optimal pool
            pool = OptimalPool(participants, model_type=model_type)
            
            # Optimize
            with st.spinner("Computing asymptotic optimal allocation..."):
                results = pool.optimize(confidence=confidence, risk_measure=risk_measure)
            
            # Store in session state
            st.session_state.results = results
            st.session_state.participants = participants
            st.session_state.alphas_array = np.array(alphas)
            st.session_state.scales_array = np.array(scales)
            st.session_state.model_type = model_type
            st.session_state.risk_measure = risk_measure
            st.session_state.confidence = confidence
            
            st.success("Optimization complete!")
        
        # Retrieve from session state
        results = st.session_state.results
        participants = st.session_state.participants
        alphas_array = st.session_state.alphas_array
        scales_array = st.session_state.scales_array
        
        participant_labels = [f"P{i+1}" for i in range(len(participants))]
        
        # Key metrics
        st.header("Key Results")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Aggregate Risk Reduction",
                f"{results['total_benefit_percent']:.1f}%",
                delta=f"{results['total_benefit_percent']:.1f}%",
                delta_color="normal"
            )
        
        with col2:
            avg_dr = np.mean(results['diversification_ratios'])
            st.metric(
                "Average DR",
                f"{avg_dr:.3f}",
                help="Lower is better"
            )
        
        with col3:
            best_dr = np.min(results['diversification_ratios'])
            best_idx = np.argmin(results['diversification_ratios'])
            st.metric(
                "Best Performer",
                f"P{best_idx+1}",
                f"DR={best_dr:.3f}"
            )
        
        with col4:
            dr_fairness = np.std(results['diversification_ratios'])
            st.metric(
                "DR Std Dev",
                f"{dr_fairness:.3f}",
                help="Lower = more equitable"
            )
        
        st.divider()
        
        # Tabs for different views
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "Risk Analysis",
            "Allocation",
            "Distributions",
            "Interpretation",
            "Export"
        ])
        
        with tab1:
            st.subheader("Risk Comparison")
            
            col1, col2 = st.columns(2)
            
            with col1:
                fig_risk = plot_risk_comparison(
                    results['standalone_risks'],
                    results['pooled_risks'],
                    participant_labels
                )
                st.plotly_chart(fig_risk, use_container_width=True)
            
            with col2:
                fig_dr = plot_diversification_ratios(
                    results['diversification_ratios'],
                    participant_labels
                )
                st.plotly_chart(fig_dr, use_container_width=True)
            
            st.subheader("Summary Table")
            fig_table = create_summary_table(results, participant_labels)
            st.plotly_chart(fig_table, use_container_width=True)
        
        with tab2:
            st.subheader("Optimal Allocation")
            
            col1, col2 = st.columns([1, 1])
            
            with col1:
                fig_weights = plot_allocation_weights(
                    results['weights'],
                    participant_labels
                )
                st.plotly_chart(fig_weights, use_container_width=True)
            
            with col2:
                st.markdown("### Allocation Details")
                
                for i, (label, weight) in enumerate(zip(participant_labels, results['weights'])):
                    st.metric(
                        f"{label}",
                        f"{weight*100:.2f}%",
                        f"DR={results['diversification_ratios'][i]:.3f}"
                    )
            
            st.subheader("Parameter Comparison")
            fig_tail = plot_tail_comparison(
                alphas_array,
                scales_array,
                participant_labels
            )
            st.plotly_chart(fig_tail, use_container_width=True)
        
        with tab3:
            st.subheader("Loss Distributions")
            
            fig_dist = plot_loss_distributions(participants, confidence)
            st.plotly_chart(fig_dist, use_container_width=True)
            
            st.info(
                "**How to Read**: Log-log plot shows probability densities. "
                "Lower α (flatter curve) = heavier tail = more extreme losses."
            )
        
        with tab4:
            st.subheader("Automated Interpretation")
            
            # Risk measure explanation
            st.markdown(risk_level_interpretation(confidence, risk_measure))
            
            st.divider()
            
            # Pool interpretation
            interpretation = generate_pool_interpretation(
                results,
                alphas_array,
                scales_array
            )
            st.markdown(interpretation)
            
            st.divider()
            
            # Recommendations
            recommendations = recommend_pool_structure(results, alphas_array)
            st.markdown(recommendations)
            
            st.divider()
            
            # Individual explanations
            st.subheader("Participant-Specific Insights")
            
            selected_participant = st.selectbox(
                "Select Participant",
                options=range(len(participants)),
                format_func=lambda x: f"Participant {x+1}"
            )
            
            explanation = explain_diversification_benefit(
                results['diversification_ratios'][selected_participant]
            )
            st.markdown(explanation)
        
        with tab5:
            st.subheader("Export Results")
            
            # Prepare export data
            export_df = pd.DataFrame({
                'Participant': participant_labels,
                'Tail_Index': alphas_array,
                'Scale': scales_array,
                'Weight': results['weights'],
                'Standalone_Risk': results['standalone_risks'],
                'Pooled_Risk': results['pooled_risks'],
                'Diversification_Ratio': results['diversification_ratios'],
                'Benefit_Percent': (1 - results['diversification_ratios']) * 100
            })
            
            st.dataframe(export_df, use_container_width=True)
            
            # Download button
            csv = export_df.to_csv(index=False)
            st.download_button(
                label="Download Results (CSV)",
                data=csv,
                file_name="catastrophe_pool_results.csv",
                mime="text/csv"
            )
            
            # Export configuration
            config_text = f"""
Catastrophe Risk Pool Configuration
====================================

Model Type: {model_type}
Risk Measure: {risk_measure}
Confidence Level: {confidence:.4f} ({confidence*100:.2f}%)
Number of Participants: {len(participants)}

Aggregate Risk Reduction: {results['total_benefit_percent']:.2f}%
Average Diversification Ratio: {np.mean(results['diversification_ratios']):.4f}

Participant Parameters:
{export_df.to_string()}
"""
            
            st.download_button(
                label="Download Configuration (TXT)",
                data=config_text,
                file_name="pool_configuration.txt",
                mime="text/plain"
            )
    
    else:
        # Welcome screen
        st.info("Configure pool parameters in the sidebar and click **Optimize Pool** to begin")
        
        st.markdown("""
        ## How to Use This Tool
        
        1. **Configure Pool**: Set number of participants and their loss characteristics
        2. **Choose Model**: Select whether participants have same or different tail indices
        3. **Set Risk Level**: Choose confidence level (e.g., 99.5% for 1-in-200 year events)
        4. **Optimize**: Click the button to compute asymptotic optimal allocation
        5. **Analyze Results**: Explore visualizations and interpretations
        6. **Export**: Download results for reporting
        
        ## About This Application
        
        This tool implements the methodology from:
        
        **"Optimal Catastrophe Risk Pooling"** (arXiv:2512.18790v1)
        
        ### Key Features:
        
        - **Heavy-Tailed Loss Modeling**: Uses Pareto distributions for catastrophic events
        - **Asymptotic Optimization**: Efficient computation via closed-form solutions
        - **Pareto Optimality**: Ensures fair, efficient risk allocation
        - **Multiple Risk Measures**: VaR and Expected Shortfall
        - **Interactive Visualizations**: Real-time plots and charts
        - **Automated Interpretations**: Plain-language explanations
        
        ### Use Cases:
        
        - **Flood Insurance Pools** (national or regional)
        - **Hurricane/Windstorm Consortiums**
        - **Wildfire Risk Sharing**
        - **Multi-Insurer Reinsurance Arrangements**
        - **Cross-Border Catastrophe Programs**
        
        ---
        
        **Tip**: Start with preset scenarios to see how the tool works!
        """)
        
        # Example scenarios
        st.subheader("Example Scenarios")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            **Homogeneous Pool**
            - Same risk types
            - Different exposures
            - Equal diversification
            """)
        
        with col2:
            st.markdown("""
            **Heterogeneous Pool**
            - Varied tail heaviness
            - Unequal benefits
            - Fair allocation needed
            """)
        
        with col3:
            st.markdown("""
            **NFIP-Style**
            - Real-world inspired
            - State-level data
            - Practical application
            """)
    
    # Footer
    st.divider()
    st.markdown("""
    <div style='text-align: center; color: #888; font-size: 0.9rem;'>
        Built with Streamlit • Based on arXiv:2512.18790v1 • For research and educational purposes
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()

