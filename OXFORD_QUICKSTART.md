# Oxford United Valuation System - Quick Start Guide

## What I Just Created For You

✅ **5 Python Scripts Ready to Run:**
1. `scrape_fbref_oxford.py` - Scrapes Oxford squad stats from FBref
2. `scrape_transfermarkt_oxford.py` - Scrapes market values from TransferMarkt
3. `load_oxford_data.py` - Main data loader and valuation calculator
4. `schema_oxford.sql` - Database schema (SQLite)
5. `oxford_squad_TEMPLATE.csv` - Template with sample data

## Data You Need (3 CSV Files)

### Option A: Try Scraping (Automated)
```bash
# Try to scrape FBref
python3 scrape_fbref_oxford.py

# Try to scrape TransferMarkt
python3 scrape_transfermarkt_oxford.py
```

⚠️ **If scraping fails** (TransferMarkt often blocks bots), use Option B:

### Option B: Manual Data Entry (Recommended)

I've created `oxford_squad_TEMPLATE.csv` with 17 players already filled in.

**You need to add/update:**

1. **Current squad stats** - Get from FBref:
   - Go to: https://fbref.com/en/squads/8602292e/2024-2025/Oxford-United-Stats
   - Update: appearances, minutes, goals, assists
   - Add xG and xA data from advanced stats pages

2. **Market values & contracts** - Get from TransferMarkt:
   - Go to: https://www.transfermarkt.com/oxford-united/startseite/verein/1237
   - Update: market_value_euros, contract_expiry
   
3. **Wage estimates** - Get from Capology:
   - Go to: https://www.capology.com/club/oxford-united/salaries/
   - Update: estimated_weekly_wages

4. **Transfer fees** - From TransferMarkt history:
   - Update: transfer_fee_paid (what Oxford paid to sign them)

5. **Percentile ranks** - Get from FBref:
   - Click each player → "Scouting Report"
   - Their overall percentile rank vs Championship players

### CSV Format Required

**oxford_squad.csv** (main file):
```
player_name,position,age,nationality,appearances,minutes,goals,assists,
xg_per90,xa_per90,market_value_euros,contract_expiry,estimated_weekly_wages,
transfer_fee_paid,percentile_rank
```

**oxford_united_injuries.csv** (optional):
```
player_name,injury_date,return_date,days_out,injury_type,games_missed
```

## Step-by-Step Setup (5 Minutes)

### Step 1: Prepare Your Data
```bash
# If you scraped successfully:
# Rename output files to match expected names

# If manual entry:
# Copy template and fill in real data
cp oxford_squad_TEMPLATE.csv oxford_squad.csv
nano oxford_squad.csv  # Or open in Excel/Numbers
```

### Step 2: Create Database and Load Data
```bash
python3 load_oxford_data.py
```

**Expected output:**
```
✅ Connected to oxford_valuation.db
✅ Loaded 11 parameters
✅ Loaded 17 players into database
💰 Total Asset Value: £X,XXX,XXX
🌟 Top 5 Assets: ...
```

### Step 3: Verify Data Loaded
```bash
python3 -c "import sqlite3, pandas as pd; conn = sqlite3.connect('oxford_valuation.db'); print(pd.read_sql_query('SELECT player_name, position, final_asset_value FROM first_team ORDER BY final_asset_value DESC', conn))"
```

## What Happens Next

Once data is loaded, you can:

1. **Generate visualizations** (I'll create `analysis_oxford.py` next)
2. **Build Streamlit dashboard** (I'll create `streamlit_oxford_app.py` next)
3. **Run Monte Carlo simulations** (for risk analysis)
4. **Create transfer target database** (find undervalued players)

## Key Formulas Used

### Asset Value Calculation:
```python
Final Asset Value = 
    (Market Value × Age Factor × Injury Factor) +
    Promotion Contribution - 
    Remaining Contract Value
```

### Age Factor:
- Players < 27: Improving 3% per year
- Players > 27: Declining 5% per year
- Peak age: 27 (vs 29 for baseball)

### Promotion Contribution:
- 80th+ percentile: +£25M-30M (major impact)
- 60-80th percentile: +£10M-15M
- 40-60th percentile: +£5M
- <40th percentile: £0 (don't help promotion)

### Injury Discount:
- 0 injuries: 90% of value (baseline 10% risk)
- 1-2 muscle injuries: 75-80% of value
- Ligament injuries: 60-70% of value
- Multiple major injuries: 50% or less

## Files Created

```
.
├── scrape_fbref_oxford.py          # FBref scraper
├── scrape_transfermarkt_oxford.py  # TransferMarkt scraper
├── load_oxford_data.py             # Main loader
├── schema_oxford.sql               # Database schema
├── oxford_squad_TEMPLATE.csv       # Data template
└── OXFORD_QUICKSTART.md           # This file
```

## Common Issues

### "File not found: oxford_squad.csv"
→ Rename your file or copy template: `cp oxford_squad_TEMPLATE.csv oxford_squad.csv`

### "ImportError: No module named pandas"
→ Install dependencies: `pip3 install pandas numpy sqlite3`

### "Scraping returned 0 players"
→ TransferMarkt blocks bots. Use manual entry (Option B above)

### "All player values are 0"
→ Check that market_value_euros and percentile_rank columns have data

## Data Sources Reference

**📊 FBref (Free):**
- Squad stats: https://fbref.com/en/squads/8602292e/2024-2025/Oxford-United-Stats
- Advanced stats: Click "Passing", "Shooting" tabs for xG/xA

**💰 TransferMarkt (Free):**
- Market values: https://www.transfermarkt.com/oxford-united/startseite/verein/1237
- Transfers: Click player → "Transfer history"
- Injuries: https://www.transfermarkt.com/oxford-united/verletzungen/verein/1237

**💵 Capology (Free):**
- Wages: https://www.capology.com/club/oxford-united/salaries/

**📈 FBref Scouting (Free):**
- Percentile ranks: Click player → "Scouting Report"

## Next Steps After Data Load

1. ✅ Load data (you're here)
2. 📊 Create visualizations
3. 🎯 Build Streamlit dashboard
4. 🎲 Add Monte Carlo simulation
5. 🔍 Create transfer target scanner

---

**Ready to load data?**
```bash
python3 load_oxford_data.py
```

Let me know if you hit any issues!
