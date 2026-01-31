# Goalkeeper Heatmap Analysis System

## 🎯 Overview

This system provides advanced goalkeeper analysis using **smooth blended heatmaps** and **FBref PSxG scraping**. It replaces discrete 3-zone grids with continuous heat gradients for better visualization of save performance.

## ✨ Key Features

### 1. **Smooth Save Rate Heatmaps**
- Replaces 3x3 zone grids with continuous gradients
- Uses Gaussian smoothing (σ=2.0) for natural blending
- Color-coded: 🔴 Red (weak) → 🟡 Yellow (average) → 🟢 Green (strong)
- Masks low-density areas automatically

### 2. **Individual Shot Visualization**
- Scatter plots showing each shot outcome
- Green circles = Saves
- Red X's = Goals
- Easy visual comprehension of patterns

### 3. **FBref PSxG Scraping**
- Automated scraping of Post-Shot xG data
- Supports all major leagues (UCL, EPL, La Liga, etc.)
- Comparison across competitions
- CSV export for analysis

## 📁 Files Included

### Python Scripts

1. **`gk_heatmap_psxg_pipeline.py`** - Main pipeline (requires StatsBomb API)
   - Loads Women's Euros 2025 data
   - Trains PSxG model
   - Generates smooth heatmaps
   - Exports JSON for dashboard

2. **`demo_gk_heatmap_pipeline.py`** - Demo version with synthetic data
   - No network access required
   - Shows full system capabilities
   - 5 example goalkeepers

3. **`fbref_psxg_scraper.py`** - Standalone FBref scraper
   - Command-line interface
   - Multi-league support
   - Automatic CSV export

### React Dashboard

**`GoalkeeperHeatmapDashboard.jsx`** - Interactive visualization
- Dropdown keeper selection
- Smooth canvas-based heatmaps
- Shot scatter plots
- Performance metrics
- Tournament comparisons

## 🚀 Quick Start

### Option 1: Run Demo (No Setup Required)

```bash
python demo_gk_heatmap_pipeline.py
```

This generates example heatmaps using synthetic data.

### Option 2: Real Women's Euros 2025 Data

```bash
# Install dependencies
pip install statsbombpy scikit-learn scipy matplotlib seaborn pandas numpy

# Run pipeline
python gk_heatmap_psxg_pipeline.py
```

**What it does:**
1. Loads Women's Euros 2025 from StatsBomb
2. Trains PSxG model on shot end locations
3. Generates smooth heatmaps for top 5 keepers (15+ shots)
4. Creates comparison to tournament average
5. Exports JSON for React dashboard

### Option 3: FBref PSxG Scraping

```bash
# Single competition
python fbref_psxg_scraper.py --competition "Champions-League" --year "2024-2025"

# Multiple competitions
python fbref_psxg_scraper.py --multiple "Premier-League" "La-Liga" "Bundesliga"

# All top leagues
python fbref_psxg_scraper.py --all-top
```

**Available competitions:**
- Champions-League
- Premier-League
- La-Liga
- Bundesliga
- Serie-A
- Ligue-1
- MLS
- Womens-Super-League
- NWSL
- Womens-Champions-League

## 📊 Output Files

The pipeline generates:

1. **PNG Heatmaps** - `gk_heatmap_{keeper_name}.png`
   - 6-panel visualization per keeper
   - Save rate heatmap
   - Shot outcomes scatter
   - PSxG distribution
   - Zone breakdown
   - vs Average comparison
   - Performance metrics

2. **JSON Data** - `keeper_heatmap_data.json`
   - 30×30 heatmap grids (save rates 0-1)
   - Individual shot coordinates (normalized)
   - Summary statistics
   - Ready for React dashboard

3. **FBref CSV** - `fbref_{competition}_{year}_keepers.csv`
   - PSxG, PSxG+/-, Save%
   - Goals Against, Shots on Target
   - Can compare with your model

## 🎨 Heatmap Details

### How Smooth Heatmaps Work

1. **Grid Creation**: Goal face divided into 30×30 grid
2. **Shot Binning**: Each shot placed in appropriate cell
3. **Save Rate Calculation**: Saves / Total shots per cell
4. **Gaussian Smoothing**: Applied with σ=2.0 for blending
5. **Masking**: Low-density areas (<5% max) are hidden

### Color Scale

```
0.0-0.3  🔴 Red      (Poor - needs work)
0.3-0.5  🟠 Orange   (Below average)
0.5-0.7  🟡 Yellow   (Average)
0.7-0.9  🟢 Green    (Good)
0.9-1.0  🟩 Dark Green (Elite)
```

## 🔧 React Dashboard Setup

### Local Development

```bash
# Save GoalkeeperHeatmapDashboard.jsx to your React project
# Place keeper_heatmap_data.json in public/ folder

# The component will:
# 1. Auto-load JSON data
# 2. Render smooth heatmaps on canvas
# 3. Show interactive scatter plots
# 4. Allow keeper selection via dropdown
```

### Data Format

```json
[
  {
    "name": "Mary Earps",
    "heatmap": [[0.0, 0.1, ...], ...],  // 30x30 grid
    "n_shots": 55,
    "saved_y": [0.23, 0.45, ...],       // Normalized 0-1
    "saved_z": [0.67, 0.12, ...],
    "goals_y": [0.89, 0.34, ...],
    "goals_z": [0.91, 0.15, ...],
    "n_saved": 46,
    "n_goals": 9
  }
]
```

## 📈 Analysis Tips

### Interpreting Heatmaps

- **Hot spots (green)**: Keeper's strongest zones
- **Cold spots (red)**: Vulnerable areas
- **Gradient flow**: Shows transition strengths
- **Comparison view**: Reveals unique profile vs average

### Key Metrics

**GSAE (Goals Saved Above Expected)**
```
GSAE = Expected Goals (PSxG) - Actual Goals Conceded
```
- Positive = Better than expected
- Negative = Worse than expected

**Save Rate by Zone**
```
Zone Save% = (Saves in Zone) / (Shots in Zone)
```

**PSxG+/- (FBref metric)**
```
PSxG+/- = PSxG - Goals Conceded
```
Similar to GSAE, FBref's proprietary calculation

## 🛠️ Customization

### Adjust Heatmap Smoothing

```python
# In pipeline file
heatmap_data = create_smooth_save_rate_heatmap(
    df, 
    keeper_name,
    grid_size=50,      # Higher = more detail
    sigma=3.0          # Higher = more blending
)
```

### Change Color Scheme

```python
# In React dashboard
const interpolateColor = (value) => {
  const colors = [
    { pos: 0, r: 185, g: 28, b: 28 },    // Red
    { pos: 0.5, r: 251, g: 191, b: 36 }, // Yellow
    { pos: 1, r: 34, g: 197, b: 94 }     // Green
  ];
  // ... interpolation logic
};
```

### Modify Shot Visualization

```python
# Add shot type markers
shot_types = {
    'header': 'D',    # Diamond
    'foot': 'o',      # Circle
    'penalty': 's'    # Square
}
```

## 🔬 Technical Details

### PSxG Model Features

- **Shot distance**: Euclidean distance to goal
- **Shot angle**: Angle from goal center
- **End location Y**: Horizontal position (normalized)
- **End location Z**: Vertical position (normalized)
- **Distance from center**: Radial distance on goal face

### Model Performance

- Logistic Regression with StandardScaler
- Typical ROC AUC: 0.75-0.85
- Calibration checked via reliability diagrams

### Smoothing Algorithm

Uses `scipy.ndimage.gaussian_filter`:
- Kernel size: Auto-determined by sigma
- Boundary: Reflected padding
- Mode: Constant

## 📝 Example Workflow

### Full Analysis Pipeline

```bash
# 1. Generate heatmaps from StatsBomb
python gk_heatmap_psxg_pipeline.py

# 2. Scrape FBref for comparison
python fbref_psxg_scraper.py --competition "Womens-Champions-League"

# 3. Open React dashboard
# Place keeper_heatmap_data.json in public/
npm start

# 4. Analyze results
# - Compare smooth heatmaps
# - Identify zone strengths/weaknesses
# - Cross-reference with FBref PSxG+/-
```

## 🎓 Research Applications

### Use Cases

1. **Scouting**: Identify undervalued keepers with zone-specific strengths
2. **Training**: Target weak zones with custom drills
3. **Match Prep**: Exploit opponent keeper vulnerabilities
4. **Contract Valuation**: Quantify shot-stopping value
5. **Academic**: Study positioning vs reaction time effects

### Extensions

- Add positioning data (Model A vs Model B)
- Incorporate shot type (foot, header, volley)
- Track performance over time
- Compare to league/tournament averages
- Predict future performance

## ⚠️ Important Notes

### StatsBomb Data

- Free tier includes major tournaments
- Women's Euros 2025 should be available
- Requires internet connection
- Rate limits apply

### FBref Scraping

- Be respectful: 2-second delays between requests
- Data structure may change
- Some competitions behind paywall
- Check robots.txt

### Network Access

- Demo works offline
- Real data needs API access
- Scraping needs web access
- Consider caching for development

## 🤝 Contributing Ideas

- Add keeper positioning analysis
- Implement xG model comparison
- Create mobile-responsive dashboard
- Add video clip integration
- Export PDF reports

## 📞 Support

If you encounter issues:

1. Check Python version (3.8+)
2. Verify package versions
3. Test with demo data first
4. Check StatsBomb API status
5. Confirm network connectivity

## 🎉 What's New vs Previous Version

### Improvements

✅ **Smooth heatmaps** replace discrete 3×3 zones  
✅ **Canvas rendering** for better performance  
✅ **Individual shot scatter** plots  
✅ **FBref PSxG scraping** for validation  
✅ **Tournament-wide comparisons**  
✅ **Better masking** of sparse data  
✅ **Responsive** React dashboard  

### Migration

Old zone-based code still works, but new smooth heatmaps provide:
- More granular analysis
- Natural visual flow
- Better presentation quality
- Easier pattern recognition

---

**Built with:** Python, React, StatsBomb, FBref, Matplotlib, SciPy  
**Data:** Women's Euros 2025 (StatsBomb), Champions League 2024-25 (FBref)  
**License:** Use freely for analysis, research, and education

🚀 **Ready to analyze goalkeeper performance like never before!**
