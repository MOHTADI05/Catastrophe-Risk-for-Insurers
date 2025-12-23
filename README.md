# Catastrophe Risk Pool Optimizer

An interactive research tool implementing **"Optimal Catastrophe Risk Pooling"** (arXiv:2512.18790v1).

##  What This Does

This application helps insurance companies and policymakers design **optimal catastrophe risk pools** using asymptotic analysis of heavy-tailed loss distributions.

### Key Features:
-  **Heavy-Tailed Loss Modeling** (Pareto, Generalized Pareto)
-  **Risk Measures** (Value-at-Risk, Expected Shortfall)
-  **Diversification Ratio** calculation per participant
-  **Asymptotic Optimal Pooling** allocation
-  **Interactive Parameter Controls**
-  **Real-time Visualizations** (heatmaps, bar charts, Pareto frontiers)
-  **Automated Interpretations**

##  Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
streamlit run app.py
```

Then open your browser to `http://localhost:8501`

##  How It Works

### 1. Mathematical Foundation

The tool implements asymptotic optimal pooling for catastrophic risks:

- **Heavy-tailed distributions**: Models rare but massive losses
- **Diversification Ratio (DR)**: Measures risk reduction from pooling
  ```
  DR_i = Risk_i^pooled / Risk_i^standalone
  ```
- **Pareto Optimality**: Allocation where no participant can improve without hurting others

### 2. Models Supported

**Model 1**: Same tail heaviness (α), different scales
**Model 2**: Different tail indices (more general/realistic)

### 3. Architecture

```
/models
   loss_distributions.py    # Heavy-tailed models
   risk_measures.py          # VaR, ES calculations
   pooling.py                # Optimal allocation logic

/utils
   visualizations.py         # Charts and plots

app.py                          # Main Streamlit interface
```

##  Usage

1. **Set Parameters**:
   - Number of participants
   - Tail indices (α) - controls tail heaviness
   - Scale parameters (λ) - loss intensity
   - Confidence level (99%, 99.5%, etc.)

2. **Choose Model**:
   - Same tail index across all participants
   - Different tail indices (heterogeneous)

3. **View Results**:
   - Risk comparison (standalone vs pooled)
   - Diversification ratios per participant
   - Optimal allocation weights
   - Heatmaps and sensitivity analysis

4. **Interpret**:
   - Automated explanations
   - Economic insights
   - Download results

##  Scientific Basis

Based on the paper's methodology:
- Asymptotic analysis in extreme quantile regime
- Closed-form solutions (computationally efficient)
- Validated against numerical optimization (GSA)
- Applied to real NFIP data

##  Example Use Cases

- **Insurance Companies**: Design regional catastrophe pools
- **Government Programs**: Optimize national flood insurance
- **Reinsurance**: Fair allocation of catastrophic coverage
- **Academic Research**: Study risk-sharing mechanisms

##  Custom Styling

This application features a **professional dark theme with neon green accents** (no red!):

### Theme Colors
- **Primary**: Neon Green (#39ff14) - replaces Streamlit's default red (#FF4B4B)
- **Background**: Dark (#0a1f0b)
- **Effects**: Glass-morphism, glowing buttons, smooth animations

### Customization
- See `CSS_CUSTOMIZATION.md` for detailed styling guide
- Edit `.streamlit/config.toml` to change colors
- Modify `app.py` → `load_css()` for custom effects

### CSS Files
The `css/` folder contains professional portfolio CSS that inspired this theme:
- `style.css` - Main dark theme styles
- `interactive-cards.css` - Card animations
- `language-switcher.css` - Multi-language support
- `project-detail.css` - Project layouts

##  Extending This Project

### To Full Web App:
- Extract `models/` to FastAPI backend
- Build React frontend with API calls
- Add authentication and scenario storage
- Deploy with Docker

### To Add:
- Monte Carlo simulations
- Historical loss data import
- Multiple loss distributions (Burr, Frechet)
- Optimization constraints (budget, capacity)
- Export to PDF reports
- Theme switcher (light/dark mode)
- User-customizable color schemes

##  References

**Paper**: "Optimal Catastrophe Risk Pooling"  
**arXiv**: 2512.18790v1  
**Authors**: [from the paper]

##  Contact

[Your information here]

---

**Note**: This is a research tool. For production use, consult with actuarial professionals.

