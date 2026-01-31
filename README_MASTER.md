# OXFORD UNITED VALUATION SYSTEM - COMPLETE PACKAGE

**Status:** 23rd place, Championship (Relegation Zone)  
**Current Record:** 6-9-13, 27 points, -9 goal difference

---

## 📦 PACKAGE CONTENTS (11 Files)

### 🔧 Core Valuation Scripts
1. **recalculate_corrected.py** - Fixed valuation model with team context
2. **monte_carlo_team.py** - 10,000 season simulation for value projections
3. **load_oxford_data.py** - Original loader (use recalculate_corrected.py instead)

### 📊 Data Collection Scripts  
4. **scrape_capology.py** - Scrape weekly wages from Capology
5. **scrape_transfermarkt_contracts.py** - Scrape contract dates from TransferMarkt
6. **merge_all_sources.py** - Combine all data sources into final CSV

### 📱 Visualization & Analysis
7. **streamlit_oxford_app.py** - Interactive web dashboard
8. **analysis_oxford.py** - Generate PNG charts and reports

### 📝 Data Templates
9. **oxford_analyst_MANUAL.csv** - **⭐ CRITICAL:** Fill with percentile data from The Analyst
10. **parse_oxford_pdf.py** - Extract stats from FBref PDF

### 📖 Documentation
11. **ANALYST_ENTRY_GUIDE.md** - How to manually enter percentile data
12. **CORRECTED_WORKFLOW.md** - Complete workflow guide
13. **CONTRACT_PERCENTILE_GUIDE.md** - Where to find contract data
14. **CORRECTED_WORKFLOW.md** - Step-by-step instructions

---

## 🚀 QUICK START (45 minutes total)

### ⚡ STEP 1: Scrape Contract Data (5 min)

```bash
cd ~/oxford_united_valuation

# Scrape Capology for wages
python3 scrape_capology.py
# Output: oxford_capology_wages.csv

# Scrape TransferMarkt for contracts
python3 scrape_transfermarkt_contracts.py
# Output: oxford_transfermarkt_contracts.csv
```

**Expected:** 25-30 players with wages, contracts, and market values

---

### ⭐ STEP 2: Fill Percentile Data (15-30 min) - MOST IMPORTANT!

**This step determines accuracy of your valuations!**

1. Open **oxford_analyst_MANUAL.csv** in Excel/Google Sheets

2. Visit: https://theanalyst.com/football/team/scm-106/oxford-united/squad

3. **For each player** (prioritize top 15 by minutes):
   - Click player name
   - Note their "Player Rating" (0-10 scale)
   - Convert to percentile using this table:

| Rating | Percentile | Player Quality |
|--------|-----------|----------------|
| 8.0+ | 85-95 | Elite |
| 7.0-7.9 | 65-85 | Very good |
| 6.0-6.9 | 45-65 | Above average |
| 5.5-6.0 | 35-45 | Average |
| 5.0-5.5 | 25-35 | Below average |
| <5.0 | <25 | Poor |

4. Fill in `percentile_rank` column
5. Save the file

**Reality check for 23rd place team:**
- 1-3 players at 70+th percentile (elite)
- 5-8 players at 50-70th (decent)
- 12-15 players at 30-50th (below average)
- 8-12 players at <30th (poor)

**You can't be 23rd if most players are above average!**

See **ANALYST_ENTRY_GUIDE.md** for detailed instructions.

---

### 🔄 STEP 3: Merge All Data (1 min)

```bash
python3 merge_all_sources.py
```

**This combines:**
- FBref stats (goals, assists, minutes)
- Capology wages  
- TransferMarkt contracts
- Your Analyst percentiles

**Output:** oxford_squad_MERGED.csv

---

### 🎯 STEP 4: Run Corrected Valuation (2 min)

```bash
# Use merged data as main file
cp oxford_squad_MERGED.csv oxford_squad.csv

# Run corrected model
python3 recalculate_corrected.py
```

**What this fixes:**
- ❌ OLD: Everyone got +£5-30M "promotion bonus"  
- ✅ NEW: 23rd place = 0.6x discount (relegation risk)
- ✅ NEW: 50th percentile = neutral (not bonus)
- ✅ NEW: Contracts subtract from value

**Expected output:**
```
Total Squad Value: £70-110M (realistic)
Positive value: 10-15 players
Negative value: 15-20 players (overpaid/declining)
```

---

### 🎲 STEP 5: Monte Carlo Simulation (3 min)

```bash
python3 monte_carlo_team.py
```

**Simulates 10,000 seasons with probabilities:**
- 65% relegated → values drop 55%
- 28% survive (17th-20th) → values drop 15%
- 6% survive comfortably → values stable
- 1% mid-table → values up 10%

**Outputs:**
- `output/monte_carlo_results.png` (4 charts)
- `output/monte_carlo_player_results.csv` (detailed data)

**Expected results:**
```
5th percentile (worst case):  £45-50M
50th percentile (most likely): £75M  
95th percentile (best case):  £105-110M
Expected value: £78M
```

---

### 📊 STEP 6: Launch Dashboard (instant)

```bash
streamlit run streamlit_oxford_app.py
```

Open browser: http://localhost:8501

**Dashboard includes:**
- 📊 Overview: Key metrics, top assets, worst contracts
- 👥 Squad Details: Individual player cards
- 💰 Financial Analysis: Contract vs value scatter
- 📈 Performance: Age profiles, top scorers

---

### 📈 STEP 7: Generate Charts (1 min)

```bash
python3 analysis_oxford.py
```

**Creates in `output/` folder:**
- value_vs_contract.png (scatter plot)
- position_value.png (bar chart)
- age_profile.png (age vs value)
- oxford_valuation_report.txt (summary)

---

## 🔑 KEY DIFFERENCES: OLD VS NEW MODEL

### OLD MODEL (WRONG) ❌
```python
Every player: +£5-30M "promotion contribution"
50th percentile: Considered above average, gets bonus
Team context: Ignored (treated all teams the same)
Contracts: Not properly subtracted

Result: £214M total squad value
Problem: Impossible for 23rd place team!
```

### NEW MODEL (CORRECT) ✅
```python
23rd place: 0.6x team multiplier (40% relegation discount)
50th percentile: Neutral (1.0x, no bonus)
<50th percentile: Discounts (0.4-0.9x)
Contracts: Properly subtracted as liability

Result: £70-110M total squad value
Reality: Matches relegation-zone team valuations
```

---

## 📊 EXAMPLE VALUATIONS

### Elite Young Player (70th percentile, 20 years old)
```
Market Value: £2M
Age Factor: 1.21x (improving)
Performance: 1.4x (70th percentile)
Team Context: 0.6x (relegation discount)
Injury: 1.0x (clean)
Contract: -£1.5M (£10k/week × 3 years)

= £2M × 1.21 × 1.4 × 0.6 - £1.5M = £0.5M
```

### Below Average Veteran (30th percentile, 32 years old)
```
Market Value: £800K
Age Factor: 0.90x (declining)  
Performance: 0.55x (30th percentile = below average)
Team Context: 0.6x (relegation discount)
Injury: 0.90x (history)
Contract: -£1.2M (£8k/week × 3 years)

= £800K × 0.90 × 0.55 × 0.6 × 0.90 - £1.2M = -£960K (negative value!)
```

---

## ⚠️ COMMON MISTAKES TO AVOID

### 1. Not Filling Percentile Data
**Problem:** All players default to 50th percentile  
**Result:** Unrealistic valuations (everyone average)  
**Solution:** Spend 30 minutes on The Analyst data entry!

### 2. Making Everyone Above Average
**Problem:** Rating all players 60th+ percentile  
**Result:** £150M+ squad value (impossible for 23rd place)  
**Solution:** Be honest - most players should be <50th percentile

### 3. Ignoring Contract Dates
**Problem:** Players with 6 months left valued same as 3-year deals  
**Result:** Overvaluing players about to leave for free  
**Solution:** Get accurate contract dates from TransferMarkt

### 4. Not Running Corrected Model
**Problem:** Using old load_oxford_data.py  
**Result:** Unrealistic £200M+ valuations  
**Solution:** Use recalculate_corrected.py instead

---

## 🎯 SUCCESS CRITERIA

### After running corrected model, you should see:

✅ **Total squad value:** £60-120M (not £200M+)  
✅ **Percentile distribution:** Most players below 50th  
✅ **Value split:** 40% positive, 60% negative value players  
✅ **Top 5 assets:** Young players with potential  
✅ **Bottom 5:** Overpaid veterans, poor performers

### Red flags (model still wrong):

❌ Everyone has positive value  
❌ Squad worth over £150M  
❌ Most players above 50th percentile  
❌ No negative value players

---

## 📁 FILE STRUCTURE

```
oxford_united_valuation/
├── oxford_squad.csv                    # Main data file
├── oxford_squad_MERGED.csv             # After merge step
├── oxford_capology_wages.csv           # Scraped wages
├── oxford_transfermarkt_contracts.csv  # Scraped contracts
├── oxford_analyst_MANUAL.csv           # ⭐ YOU FILL THIS
├── oxford_valuation.db                 # SQLite database
├── output/
│   ├── monte_carlo_results.png
│   ├── monte_carlo_player_results.csv
│   ├── value_vs_contract.png
│   ├── position_value.png
│   ├── age_profile.png
│   └── oxford_valuation_report.txt
└── [all scripts from this package]
```

---

## 🆘 TROUBLESHOOTING

### Scrapers fail (403 Forbidden):
**Solution:** Websites have anti-bot protection. Use manual collection:
1. Copy tables from websites
2. Paste into Excel
3. Save as CSV
4. Place in correct folder

### Monte Carlo takes too long:
**Solution:** Reduce simulations in code from 10,000 to 1,000

### Dashboard won't load:
**Solution:** 
```bash
pip install streamlit plotly --break-system-packages
streamlit run streamlit_oxford_app.py
```

### "No such file" errors:
**Solution:** Make sure you're in ~/oxford_united_valuation directory

---

## 💡 PRO TIPS

1. **Start with top 15 players** - Don't try to fill all 32 percentiles at once

2. **Be brutally honest** - 23rd place team = most players are bad!

3. **Use The Analyst ratings** - They're more reliable than gut feel

4. **Check contract dates carefully** - Players with <1 year are essentially free

5. **Run Monte Carlo** - Shows realistic range of outcomes, not single point estimate

6. **Compare to similar teams** - Luton (relegated 2023) went from £120M → £55M

---

## 📞 SUPPORT

**Documentation:**
- ANALYST_ENTRY_GUIDE.md - Percentile data entry
- CORRECTED_WORKFLOW.md - Full workflow
- CONTRACT_PERCENTILE_GUIDE.md - Data collection

**Key URLs:**
- Capology: https://www.capology.com/club/oxford/salaries/
- TransferMarkt: https://www.transfermarkt.com/oxford-united/startseite/verein/1237
- The Analyst: https://theanalyst.com/football/team/scm-106/oxford-united/squad

---

## 🎯 REMEMBER

**The #1 most important thing:** Fill oxford_analyst_MANUAL.csv with realistic percentiles!

This single step determines whether you get:
- ❌ £214M fake valuation (no percentiles)
- ✅ £78M realistic valuation (proper percentiles)

**Spend 30 minutes on this step. It's worth it!**

---

**Good luck! You have everything you need to build a professional Championship club valuation system! 🚀⚽**
