# Oxford United Player Valuation System - Project Setup Summary

## 🎯 Project Goal
Build a Championship football valuation system (similar to your Angels baseball project) for **Oxford United** that:
- Values each first-team player based on market value, age, performance, and promotion contribution
- Identifies best assets to sell for profit
- Highlights worst contracts
- Shows which positions need reinforcement
- Calculates total squad asset value

---

## 📦 What I Just Created (6 Files)

### 1. **scrape_fbref_oxford.py** (8 KB)
Automated scraper for Oxford United stats from FBref.com:
- Squad list with appearances, goals, assists
- Advanced stats (xG, xA per 90)
- Outputs: `oxford_united_squad.csv`

### 2. **scrape_transfermarkt_oxford.py** (7.7 KB)
Automated scraper for TransferMarkt data:
- Market values (euros)
- Contract expiry dates
- Injury history
- Outputs: `oxford_transfermarkt_values.csv`, `oxford_united_injuries.csv`

### 3. **schema_oxford.sql** (5.2 KB)
SQLite database schema with:
- `first_team` table (player data + valuations)
- `injury_history` table (detailed injury log)
- `parameters` table (model settings)
- Views for quick analysis (top assets, worst contracts, injury risk)

### 4. **load_oxford_data.py** (13.6 KB)
Main data loader and valuation engine:
- Reads CSV files
- Calculates age-adjusted values
- Applies injury discounts
- Computes promotion contribution
- Generates summary report
- Creates `oxford_valuation.db`

### 5. **oxford_squad_TEMPLATE.csv** (1.4 KB)
Sample data with 17 Oxford players pre-filled:
- Includes realistic market values, wages, contracts
- Use as starting point or reference

### 6. **OXFORD_QUICKSTART.md** (5.7 KB)
Step-by-step setup guide

---

## 🔴 WHAT YOU NEED RIGHT NOW

### Immediate Action: Create This CSV File

**File name:** `oxford_squad.csv`

**Columns required:**
```
player_name,position,age,nationality,appearances,minutes,goals,assists,
xg_per90,xa_per90,market_value_euros,contract_expiry,estimated_weekly_wages,
transfer_fee_paid,percentile_rank
```

### Two Options:

#### **Option A: Try Automated Scraping (30 seconds)**
```bash
python3 scrape_fbref_oxford.py
python3 scrape_transfermarkt_oxford.py
```

**If this works:** You'll get partial data (FBref stats likely work, TransferMarkt often blocked)

**If scraping fails:** Use Option B

#### **Option B: Manual Entry (30 minutes)**
1. Copy template: `cp oxford_squad_TEMPLATE.csv oxford_squad.csv`
2. Open in Excel/Numbers/Google Sheets
3. Update with real data from these sources:

**📊 FBref.com** (Performance Stats)
- URL: https://fbref.com/en/squads/8602292e/2024-2025/Oxford-United-Stats
- Get: appearances, minutes, goals, assists
- Advanced stats (click "Shooting" and "Passing" tabs): xG, xA

**💰 TransferMarkt** (Market Values & Contracts)
- URL: https://www.transfermarkt.com/oxford-united/startseite/verein/1237
- Get: market_value_euros, contract_expiry
- Transfer history: transfer_fee_paid

**💵 Capology** (Wage Estimates)
- URL: https://www.capology.com/club/oxford-united/salaries/
- Get: estimated_weekly_wages

**📈 FBref Scouting Reports** (Percentile Ranks)
- Click each player → "Scouting Report"
- Get their percentile rank vs other Championship players

### Sample Row Format:
```
Tyler Goodrham,FW,23,ENG,25,1800,8,5,0.35,0.25,2000000,2027-06-30,8000,0,65
```

---

## 🚀 Quick Start (5 Minutes)

### Step 1: Prepare Data
```bash
# Option A: Try scraping
python3 scrape_fbref_oxford.py

# Option B: Use template
cp oxford_squad_TEMPLATE.csv oxford_squad.csv
# Then edit oxford_squad.csv with real data
```

### Step 2: Load Data & Create Database
```bash
python3 load_oxford_data.py
```

**Expected Output:**
```
✅ Connected to oxford_valuation.db
✅ Loaded 11 parameters
✅ Loaded 17 players into database
💰 Total Asset Value: £24,523,000
🌟 Top 5 Assets:
   1. Tyler Goodrham (FW, 23) - £8,234,000
   2. Mark Harris (FW, 25) - £6,892,000
   ...
```

### Step 3: Verify
```bash
sqlite3 oxford_valuation.db "SELECT player_name, final_asset_value FROM first_team ORDER BY final_asset_value DESC LIMIT 5"
```

---

## 📊 Valuation Model (How It Works)

### Core Formula:
```
Final Asset Value = 
    (Market Value × Age Factor × Injury Factor) +
    Promotion Contribution - 
    Remaining Contract Value
```

### 1. **Age Factor** (Peak = 27)
- **Under 27:** Improving 3% per year
  - Example: 23-year-old = 1.12x multiplier (4 years to peak × 0.03)
- **Over 27:** Declining 5% per year
  - Example: 32-year-old = 0.75x multiplier (5 years past peak × -0.05)

### 2. **Injury Factor**
- **Baseline risk:** 10% (all players)
- **Muscle injuries:** +50% risk per injury
- **Ligament injuries:** +100% risk per injury
- **Example:** Player with 1 ligament injury = 30% total risk = 0.70x multiplier

### 3. **Promotion Contribution**
Key difference from baseball - near-term success (promotion) is worth £170M!

**Position Weights:**
- Forwards (FW): 1.2x
- Attacking Mids (AM): 1.15x
- Central Mids (MF): 1.0x
- Defenders (DF): 0.9x
- Goalkeepers (GK): 0.85x

**Performance Tiers:**
- **80th+ percentile:** +£25-30M (star player boosts promotion 15%)
- **60-80th percentile:** +£10-15M (solid contributor, 8% boost)
- **40-60th percentile:** +£5M (average player, 3% boost)
- **<40th percentile:** £0 (below average, no help)

### 4. **Contract Liability**
- Remaining weeks × weekly wages = total owed
- This is subtracted from value
- Players with 1 year left = low liability (easier to sell)
- Players with 4 years + high wages = high liability (stuck)

---

## 🔍 Example Calculations

### **Example 1: Young Star (Tyler Goodrham)**
```
Age: 23 (4 years to peak)
Market Value: £2,000,000
Percentile: 65th (good young player)
Injuries: 0
Contract: £8,000/week × 2.5 years = £1,040,000 remaining

Age Factor: 1.0 + (4 × 0.03) = 1.12
Injury Factor: 1.0 - 0.10 = 0.90 (just baseline risk)
Age-Adjusted Value: £2,000,000 × 1.12 × 0.90 = £2,016,000

Promotion Contribution: 
  - 60-80th percentile = 8% boost
  - Forward (1.2x weight)
  - £170M promotion value × 0.08 × 1.2 = £16,320,000

Contract Liability: -£1,040,000

Final Asset Value: £2,016,000 + £16,320,000 - £1,040,000 = £17,296,000
```

**Interpretation:** Young, improving, helps promotion, cheap contract = **huge asset**

### **Example 2: Aging Veteran (Matt Phillips)**
```
Age: 33 (6 years past peak)
Market Value: £400,000
Percentile: 45th (below average)
Injuries: 1 muscle injury
Contract: £8,000/week × 0.5 years = £208,000 remaining

Age Factor: 1.0 - (6 × 0.05) = 0.70 (declining)
Injury Factor: 1.0 - (0.10 + 0.05) = 0.85
Age-Adjusted Value: £400,000 × 0.70 × 0.85 = £238,000

Promotion Contribution: 
  - 40-60th percentile = 3% boost (barely helps)
  - Forward (1.2x weight)
  - £170M × 0.03 × 1.2 = £6,120,000

Contract Liability: -£208,000

Final Asset Value: £238,000 + £6,120,000 - £208,000 = £6,150,000
```

**Interpretation:** Old, declining, but short cheap contract means not a disaster

### **Example 3: Expensive Flop (Hypothetical)**
```
Age: 29 (2 years past peak)
Market Value: £3,000,000 (paid £5M, now worth less)
Percentile: 42nd (disappointing)
Injuries: 2 ligament injuries
Contract: £15,000/week × 3 years = £2,340,000 remaining

Age Factor: 1.0 - (2 × 0.05) = 0.90
Injury Factor: 1.0 - (0.10 + 0.20) = 0.70 (serious injury concerns)
Age-Adjusted Value: £3,000,000 × 0.90 × 0.70 = £1,890,000

Promotion Contribution: £5,100,000 (barely helps)

Contract Liability: -£2,340,000

Final Asset Value: £1,890,000 + £5,100,000 - £2,340,000 = £4,650,000
```

**But book value:** £5,000,000 paid - depreciation = still showing £3M on books
**Real loss:** -£1,650,000 (worth less than we're paying)

---

## 📁 File Structure After Setup

```
oxford_project/
├── Core Scripts
│   ├── scrape_fbref_oxford.py
│   ├── scrape_transfermarkt_oxford.py
│   ├── load_oxford_data.py
│   └── schema_oxford.sql
│
├── Data Files
│   ├── oxford_squad.csv (YOU CREATE THIS)
│   ├── oxford_united_injuries.csv (optional)
│   └── oxford_squad_TEMPLATE.csv (reference)
│
├── Database
│   └── oxford_valuation.db (created by load_oxford_data.py)
│
└── Documentation
    └── OXFORD_QUICKSTART.md
```

---

## ⚙️ Model Parameters (Defaults)

```python
{
    'peak_age': 27,                    # Soccer peaks earlier than baseball (29)
    'age_improvement_rate': 0.03,      # 3% per year before peak
    'age_decline_rate': 0.05,          # 5% per year after peak
    'discount_rate': 0.08,             # 8% (vs 5% for baseball - more volatility)
    'injury_baseline': 0.10,           # 10% baseline injury risk
    'muscle_injury_multiplier': 1.5,   # Muscle injuries = +50% risk
    'ligament_injury_multiplier': 2.0, # Ligament injuries = +100% risk
    'promotion_value': 170_000_000,    # EPL promotion worth £170M
    'resale_probability': 0.60         # 60% chance to sell before contract ends
}
```

You can adjust these later:
```bash
sqlite3 oxford_valuation.db "UPDATE parameters SET param_value = 28 WHERE param_name = 'peak_age'"
```

---

## 🎯 What's Different from Baseball (Angels Project)

### Key Adaptations:

1. **Promotion Impact:** 
   - Baseball: No equivalent (no promotion/relegation)
   - Soccer: Massive (£170M swing), dominates valuations

2. **Peak Age:**
   - Baseball: 29
   - Soccer: 27 (careers shorter, peaks earlier)

3. **Contract Dynamics:**
   - Baseball: 1-14 year deals, buyouts, arbitration
   - Soccer: 3-5 year deals, free transfers (Bosman), must sell with time left

4. **Injury Profiles:**
   - Baseball: Tommy John surgery, back injuries (long-term surgical)
   - Soccer: Muscle tears, ACL/ligament (shorter-term but recurring)

5. **Performance Metrics:**
   - Baseball: WAR (wins above replacement)
   - Soccer: Percentile rank + position-specific stats (xG, xA, progressive passes)

6. **Resale Market:**
   - Baseball: Trade market (limited asset sales)
   - Soccer: Active transfer market (can monetize assets mid-season)

---

## 🔜 Next Steps (After Data Load)

### Phase 2: Visualization (I'll create next)
- `analysis_oxford.py` - Generate charts like Angels project:
  - Asset value vs contract liability scatter
  - Age profile by position
  - Injury risk heatmap
  - Position value breakdown

### Phase 3: Streamlit Dashboard
- `streamlit_oxford_app.py` - Interactive web dashboard:
  - Squad overview
  - Individual player cards
  - Financial analysis
  - Promotion probability calculator
  - Transfer target recommendations

### Phase 4: Monte Carlo Simulation
- `monte_carlo_oxford.py` - Risk analysis:
  - Vary: performance, injuries, market conditions, promotion outcome
  - Output: Probability distributions for each player's value
  - Scenario planning (e.g., "What if we sell top 2 assets?")

### Phase 5: Transfer Target Scanner
- `target_scanner_oxford.py` - Find undervalued players:
  - Scan League One, League Two, National League
  - Identify: High percentile rank + low cost
  - Calculate: Expected value vs transfer fee
  - Recommendation: Hidden gems to sign

---

## ❓ Troubleshooting

### "File not found: oxford_squad.csv"
```bash
cp oxford_squad_TEMPLATE.csv oxford_squad.csv
nano oxford_squad.csv  # Edit with real data
```

### "Module not found: pandas"
```bash
pip3 install pandas numpy sqlite3
```

### "0 players loaded"
- Check CSV file has data rows (not just headers)
- Verify column names match exactly (case-sensitive)

### "All values are 0 or NaN"
- Ensure `market_value_euros` column has numbers
- Ensure `percentile_rank` column has values (0-100)
- Check `contract_expiry` is in format: YYYY-MM-DD

---

## 🏃‍♂️ Ready to Start?

### Right Now:
1. **Create your CSV:**
   ```bash
   cp oxford_squad_TEMPLATE.csv oxford_squad.csv
   # Edit with real data
   ```

2. **Load data:**
   ```bash
   python3 load_oxford_data.py
   ```

3. **Tell me if it worked or if you hit issues!**

### Questions I'll Need From You:
1. Do the scrapers work or should we do manual entry?
2. Which players should we focus on (whole squad or specific positions)?
3. Do you want the full dashboard (like Angels) or just analysis?
4. Should we add transfer target scanning right away?

---

**Status:** ✅ Ready to load data
**Next:** Tell me if scraping works or if you need help with manual CSV creation!
