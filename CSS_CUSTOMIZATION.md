#  CSS Customization Guide

## Overview

This project uses a **custom dark theme with neon green accents**, replacing Streamlit's default red primary color (#FF4B4B) with a professional green theme based on modern portfolio design principles.

## Color Palette

### Primary Colors
```css
--neon-green: #39ff14          /* Main accent color */
--dark-bg: #0a1f0b             /* Main background */
--darker-bg: #061108            /* Darker sections */
--glass-bg: rgba(18, 53, 19, 0.3)  /* Glass-morphism effect */
```

### Text Colors
```css
--text-primary: #e0e0e0        /* Main text */
--text-secondary: #a0a0a0      /* Secondary text */
```

### Effects
```css
--border-color: rgba(57, 255, 20, 0.2)      /* Subtle borders */
--shadow-glow: 0 0 20px rgba(57, 255, 20, 0.3)  /* Glowing effect */
```

## Theme Configuration

### Streamlit Config (`.streamlit/config.toml`)

```toml
[theme]
primaryColor = "#39ff14"      # Neon Green (NO RED!)
backgroundColor = "#0a1f0b"   # Dark background
secondaryBackgroundColor = "#123513"  # Card backgrounds
textColor = "#e0e0e0"         # Light text
font = "sans serif"
```

### Custom CSS Integration

The custom CSS is loaded in `app.py` via the `load_css()` function, which injects styles directly into the Streamlit app using `st.markdown()`.

## CSS Files Reference

The project includes CSS files from a professional portfolio design:

### `css/style.css` (2226 lines)
- Main stylesheet with dark theme
- Parallax animations
- AI-thinking loader
- Navigation styles
- Section layouts

### `css/interactive-cards.css` (405 lines)
- Flip card animations
- Crypto-style cards
- Interactive hover effects
- Responsive grid layouts

### `css/language-switcher.css` (201 lines)
- Multi-language support
- RTL (right-to-left) compatibility
- Fixed position switcher
- Mobile-responsive

### `css/project-detail.css` (544 lines)
- Project showcase layouts
- Hero sections
- Gallery grids
- Detail pages

## How the Styling Works

### 1. Streamlit Components

All Streamlit components are restyled using CSS selectors:

```css
/* Example: Button styling */
.stButton > button {
    background: var(--gradient-primary);
    color: var(--neon-green);
    border: 1px solid var(--neon-green);
    box-shadow: var(--shadow-glow);
}
```

### 2. Plotly Charts

All visualizations use the dark theme:

```python
fig.update_layout(
    template='plotly_dark',
    paper_bgcolor='rgba(10, 31, 11, 0.8)',
    plot_bgcolor='rgba(18, 53, 19, 0.3)',
    font=dict(color='#e0e0e0')
)
```

### 3. Color Mappings

**Removed colors:**
-  Red (#FF4B4B) - Streamlit's default
-  indianred, lightsalmon, coral
-  RdYlGn colorscale with red

**Replaced with:**
-  Neon green (#39ff14) - Primary
-  Green variants (rgba(57, 255, 20, ...))
-  Orange (#FFA500) - For warnings only
-  Gray (rgba(200, 200, 200, ...)) - For neutral data

## Key Features

### 1. Glass-morphism Effect
```css
background: var(--glass-bg);
backdrop-filter: blur(10px);
border: 1px solid var(--border-color);
```

Used on:
- Input fields
- Metric cards
- Sidebar panels
- Dropdown menus

### 2. Glow Effect
```css
box-shadow: var(--shadow-glow);
text-shadow: 0 0 10px rgba(57, 255, 20, 0.5);
```

Applied to:
- Primary buttons
- Metric values
- Active states
- Headers

### 3. Smooth Transitions
```css
transition: var(--transition-smooth);
/* equivalent to: all 0.3s cubic-bezier(0.4, 0, 0.2, 1); */
```

For:
- Hover effects
- State changes
- Animations

## Customization Options

### Change Primary Color

To change from green to another color:

1. **Update CSS variables in `app.py`:**
```css
--neon-green: #YOUR_COLOR;
```

2. **Update Streamlit config:**
```toml
[theme]
primaryColor = "#YOUR_COLOR"
```

3. **Update Plotly colors in `utils/visualizations.py`:**
```python
marker_color='rgba(YOUR_R, YOUR_G, YOUR_B, 0.7)'
```

### Adjust Dark/Light Mode

For a lighter theme:

```css
:root {
    --dark-bg: #f5f5f5;           /* Light background */
    --darker-bg: #e0e0e0;         /* Darker light */
    --text-primary: #1a1a1a;      /* Dark text */
    --text-secondary: #666666;    /* Gray text */
}
```

### Add Custom Animations

```css
@keyframes yourAnimation {
    from { /* starting state */ }
    to { /* ending state */ }
}

.your-element {
    animation: yourAnimation 1s ease-in-out;
}
```

## Responsive Design

The CSS includes breakpoints for different screen sizes:

```css
/* Tablets and small desktops */
@media (max-width: 768px) {
    .main-header {
        font-size: 2rem;
    }
}

/* Mobile phones */
@media (max-width: 480px) {
    .stButton > button {
        padding: 0.5rem 1rem;
    }
}
```

## Testing Your Styles

### Visual Inspection
1. Run `streamlit run app.py`
2. Check that:
   -  No red (#FF4B4B) appears anywhere
   -  Green accents are visible
   -  Dark backgrounds throughout
   -  Glass effects on cards
   -  Glow on hover

### Programmatic Test
```bash
python -c "from app import load_css; print('CSS loading: OK')"
```

## Browser Compatibility

The CSS works in:
-  Chrome/Edge (Chromium) 90+
-  Firefox 88+
-  Safari 14+
-  Opera 76+

**Note:** Some effects (like `backdrop-filter`) may not work in older browsers.

## Performance Considerations

### Optimizations Applied
1. **CSS Variables**: Centralized color management
2. **GPU Acceleration**: `transform` used over `top/left`
3. **Minimal Repaints**: Transitions on composite properties
4. **Lazy Loading**: CSS only loads when app starts

### Best Practices
- Avoid inline styles (use classes)
- Minimize DOM depth
- Use CSS animations over JavaScript
- Batch style updates

## Troubleshooting

### Issue: Colors not applying

**Solution:**
1. Clear browser cache (Ctrl+Shift+Delete)
2. Hard refresh (Ctrl+F5)
3. Restart Streamlit server
4. Check `.streamlit/config.toml` exists

### Issue: Glass effect not visible

**Solution:**
- Ensure browser supports `backdrop-filter`
- Check if hardware acceleration is enabled
- Try increasing blur value: `blur(20px)`

### Issue: Plotly charts still have default colors

**Solution:**
- Verify `utils/visualizations.py` updates
- Check `template='plotly_dark'` is set
- Confirm color strings use rgba format

## Integration with Existing CSS

The portfolio CSS files (`css/*.css`) are **referenced** but not directly loaded into Streamlit. Instead:

1. **Colors extracted** → CSS variables in `app.py`
2. **Patterns adapted** → Streamlit-specific selectors
3. **Effects preserved** → Glass-morphism, glows, transitions

This approach:
-  Maintains consistency
-  Avoids conflicts
-  Optimizes for Streamlit
-  Keeps bundle size small

## Future Enhancements

Potential improvements:

1. **Theme Switcher**: Toggle light/dark mode
2. **Color Picker**: User-customizable accents
3. **Animation Controls**: Enable/disable effects
4. **Accessibility Mode**: High contrast option
5. **Export Themes**: Save custom configurations

## Credits

CSS design inspired by modern portfolio aesthetics:
- Glass-morphism: iOS-style translucent effects
- Neon accents: Cyberpunk/terminal themes
- Dark mode: Developer-friendly color schemes

---

**Need Help?**
- Check `app.py` → `load_css()` function
- Review `utils/visualizations.py` → Plotly styling
- Examine `.streamlit/config.toml` → Theme config

**Report Issues:**
If you find any remaining red colors (#FF4B4B) or styling bugs, please document:
1. Component affected
2. Expected vs actual appearance
3. Browser and version

