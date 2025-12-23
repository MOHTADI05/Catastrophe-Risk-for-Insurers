#  Quick Start Guide

## Installation & Running

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

### 3. Expected Appearance

The app features a **professional dark theme with neon green accents**:
-  Dark background (not white)
-  Neon green (#39ff14) primary color
-  Glass-morphism effects
-  Glowing buttons and metrics
-  **NO red colors** (#FF4B4B removed)

### 3. Test the Backend

```bash
python test_app.py
```

Expected output:
```
Testing Catastrophe Risk Pool Optimizer

1. Creating Pareto distributions...
   [OK] Success: Created 3 participants

...

All tests completed successfully!
```

##  Basic Usage

### Step 1: Configure Parameters (Sidebar)

1. **Number of Participants**: Choose 2-10 insurers/regions
2. **Model Type**: 
   - Model 1: All same tail index (homogeneous)
   - Model 2: Different tail indices (heterogeneous)
3. **Risk Measure**: VaR or Expected Shortfall
4. **Confidence Level**: 90% - 99.9% (e.g., 99.5% = 1-in-200 year event)

### Step 2: Set Participant Parameters

**Option A: Individual Input**
- For each participant, set:
  - **α (Tail Index)**: 1.5-3.0 (lower = heavier tail, more extreme risk)
  - **λ (Scale)**: 50-500 (baseline loss intensity)

**Option B: Preset Scenarios**
- Choose from predefined scenarios:
  - Homogeneous Pool (same risks, different scales)
  - Heterogeneous pools (varied tail indices)
  - NFIP-Style (US flood insurance inspired)

### Step 3: Optimize

Click **" Optimize Pool"** button

### Step 4: Analyze Results

Navigate through tabs:
- ** Risk Analysis**: Compare standalone vs pooled risk
- ** Allocation**: See optimal weights and parameters
- ** Distributions**: Visualize loss distributions
- ** Interpretation**: Read automated insights
- ** Export**: Download results as CSV/TXT

##  Example Scenarios

### Scenario 1: Three States Flood Pool

**Setup:**
- Participants: 3
- Model: Different Alpha
- Confidence: 99.5%

**Parameters:**
| State | α (tail) | λ (scale) | Interpretation |
|-------|----------|-----------|----------------|
| Florida | 1.8 | 200 | Heavy tail, high exposure |
| California | 2.1 | 120 | Moderate tail, medium exposure |
| New York | 2.5 | 90 | Light tail, lower exposure |

**Expected Results:**
- Florida gets lowest DR (benefits most due to heavy tail)
- Total risk reduction: ~30-40%
- Fair allocation based on risk contribution

### Scenario 2: Insurance Company Consortium

**Setup:**
- Participants: 5
- Model: Same Alpha
- Confidence: 99%

**Parameters:**
- All α = 2.0 (same risk type, e.g., earthquake)
- λ varies: [100, 150, 200, 120, 180] (different exposures)

**Expected Results:**
- All participants get same DR (perfect fairness)
- Weights proportional to scales
- Significant diversification benefit

##  Understanding the Results

### Key Metrics

1. **Diversification Ratio (DR)**
   - DR < 0.5: Excellent (>50% risk reduction)
   - DR 0.5-0.7: Strong (30-50% reduction)
   - DR 0.7-0.85: Moderate (15-30% reduction)
   - DR > 0.85: Limited (<15% reduction)

2. **Allocation Weights**
   - Sum to 100%
   - Determined by asymptotic optimal formula
   - Reflect each participant's contribution to pool risk

3. **Aggregate Benefit**
   - Total risk reduction from pooling
   - Typically 20-50% for heterogeneous pools

### Interpreting Visualizations

**Risk Comparison Chart:**
- Red bars (standalone) should be taller than orange bars (pooled)
- Gap = diversification benefit

**Diversification Ratio Chart:**
- All bars should be below the DR=1 line (benefits everyone)
- Green = good, red = no benefit

**Allocation Pie Chart:**
- Shows fair sharing of pooled losses
- Larger participants typically get higher weights

##  Customization

### Adding New Distributions

Edit `models/loss_distributions.py`:

```python
class YourDistribution:
    def quantile(self, p):
        # Implement inverse CDF
        pass
    
    def expected_shortfall(self, p):
        # Implement ES
        pass
```

### Adding New Risk Measures

Edit `models/risk_measures.py`:

```python
def compute_your_risk_measure(distribution, params):
    # Implement your measure
    pass
```

### Customizing UI

Edit `app.py`:
- Modify sidebar parameters
- Add new visualizations
- Change color schemes

##  Troubleshooting

### Issue: Application won't start

**Solution:** Ensure all dependencies installed:
```bash
pip install -r requirements.txt --upgrade
```

### Issue: Encoding errors in terminal

**Solution:** Set UTF-8 encoding:
```bash
# Windows PowerShell
$env:PYTHONIOENCODING="utf-8"
streamlit run app.py

# Command Prompt
set PYTHONIOENCODING=utf-8
streamlit run app.py
```

### Issue: DR values > 1 (no benefit)

**Possible causes:**
1. Participants too similar (no diversification potential)
2. Very high confidence level (>99.9%)
3. Model mismatch (check if alphas really are same/different)

**Solution:** Try heterogeneous scenario with varied alphas

### Issue: Plots not displaying

**Solution:** 
1. Clear Streamlit cache: Click menu → "Clear cache"
2. Refresh browser
3. Check browser console for errors

##  Further Reading

- **Paper**: arXiv:2512.18790v1
- **Heavy-Tailed Distributions**: [Wikipedia - Pareto](https://en.wikipedia.org/wiki/Pareto_distribution)
- **Value-at-Risk**: [Wikipedia - VaR](https://en.wikipedia.org/wiki/Value_at_risk)
- **Streamlit Docs**: https://docs.streamlit.io

##  Tips for Best Results

1. **Start Simple**: Begin with 2-3 participants to understand the mechanics
2. **Use Presets**: Try preset scenarios before custom parameters
3. **Vary α First**: Tail heterogeneity drives most diversification benefit
4. **Compare Models**: Run both Model 1 and 2 to see the effect of heterogeneity
5. **Export Results**: Save configurations for reporting and comparison
6. **Read Interpretations**: The automated explanations provide valuable insights

##  Educational Use

This tool is ideal for:
- Actuarial science courses
- Risk management training
- Insurance regulation workshops
- Research on catastrophe risk

Students can:
- Experiment with parameters
- Visualize heavy-tailed risks
- Understand Pareto optimality
- Learn about diversification

---

**Need Help?** Check the README.md for more details or the paper for mathematical background.

