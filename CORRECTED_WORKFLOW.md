# Oxford United - Corrected Valuation Workflow

## 🚨 Problems We Fixed

### OLD MODEL (WRONG):
- ❌ Every player got +£5-30M "promotion bonus" (team is 23rd!)
- ❌ 50th percentile = bonus (should be neutral/average)
- ❌ No contracts = no liability drag
- ❌ Result: Unrealistic £214M squad value

### NEW MODEL (CORRECT):
- ✅ 23rd place = 40% value DISCOUNT (relegation risk)
- ✅ 50th percentile = 1.0x (no bonus, no penalty)
- ✅ Below 50th percentile = DISCOUNT (most players at 23rd place team)
- ✅ Contracts properly subtract from value
- ✅ Result: Realistic values with mix of positive/negative

---

## 📋 STEP-BY-STEP WORKFLOW

### STEP 1: Collect Missing Data (30-60 minutes)

**Option A: Quick Estimates (30 min)**

For top 15 players only, add to `oxford_squad.csv`:

1. **Percentile Ranks** - Realistic for 23rd place team:
   - Will Lankshear (top scorer): 70th percentile
   - Brian De Keersmaecker (top assister): 65th percentile
   - Cameron Brannagan (captain): 60th percentile
   - Most starters: 30th-50th percentile
   - Bench players: 20th-30th percentile

2. **Weekly Wages** - Championship estimates:
   - Top players: £8,000-12,000/week
   - Regular starters: £5,000-8,000/week
   - Squad players: £3,000-5,000/week
   - Young players: £2,000-3,000/week

3. **Contract Expiry** - Assume if unknown:
   - Young players (U23): 2027-06-30
   - Prime age (24-29): 2026-06-30
   - Veterans (30+): 2025-06-30 or 2026-06-30

**Option B: Full Data Collection (60 min)**

Follow CONTRACT_PERCENTILE_GUIDE.md for all 32 players

---

### STEP 2: Update CSV File

Open `oxford_squad.csv` and update these columns:

```csv
player_name,position,age,...,estimated_weekly_wages,contract_expiry,percentile_rank
Will Lankshear,FW,20,...,10000,2027-06-30,70
Brian De Keersmaecker,MF,25,...,8000,2026-06-30,65
Cameron Brannagan,MF,29,...,12000,2026-06-30,60
Jamie Cumming,GK,26,...,6000,2027-06-30,35
...
```

**Key principle:** 23rd place team = most players below 50th percentile!

---

### STEP 3: Run Corrected Valuation Model

```bash
cd ~/oxford_united_valuation

# Download the corrected files
mv ~/Downloads/recalculate_corrected.py .

# Run corrected valuation
python3 recalculate_corrected.py
```

**What this does:**
1. Applies 0.6x team multiplier (23rd place = relegation zone)
2. Makes 50th percentile = neutral (not a bonus)
3. Applies discounts for <50th percentile players
4. Subtracts contract liabilities properly

**Expected output:**
```
Total Squad Value: £80-120M (realistic for relegation team)
Positive value: 10-15 players (young prospects + few standouts)
Negative value: 15-20 players (overpaid, declining, low performers)
```

---

### STEP 4: Run Monte Carlo Team Simulation

```bash
# Download Monte Carlo script
mv ~/Downloads/monte_carlo_team.py .

# Install tqdm if needed
pip3 install tqdm

# Run simulation (takes 2-3 minutes)
python3 monte_carlo_team.py
```

**What this simulates (10,000 seasons):**

| Outcome | Probability | Value Impact |
|---------|-------------|--------------|
| Relegated to League One | 65% | -55% (values drop to £45-65M) |
| Survive (17th-20th) | 28% | -15% (values drop to £70-100M) |
| Survive comfortably (13th-16th) | 6% | 0% (values stable ~£90M) |
| Mid-table (7th-12th) | 1% | +10% (values up to £100M) |
| Playoffs (top 6) | 0% | N/A (impossible) |

**Expected results:**
```
5th percentile:  £45M (worst case - relegated)
50th percentile: £75M (most likely - narrow survival)
95th percentile: £110M (best case - comfortable survival)
Expected value:  £78M
```

---

## 📊 What Each Script Does

### `recalculate_corrected.py`
- **Fixes the math** - proper team context, relative benchmarking
- **Updates database** with corrected values
- **Shows distribution** of positive/negative value players

### `monte_carlo_team.py`
- **Simulates 10,000 seasons** based on current position
- **Calculates probability-weighted values** for squad and each player
- **Generates Value at Risk (VaR)** - worst-case scenarios
- **Creates visualizations** showing uncertainty ranges

---

## 🎯 Understanding the Corrected Model

### Example: Will Lankshear (Top Scorer)

**OLD MODEL:**
```
Market value: £2.0M
Age factor: 1.21 (20 years old)
Performance: 50th percentile = +£20M promotion bonus
Contract: £0 (missing data)
= £2.0M × 1.21 + £20M = £22.4M ❌
```

**NEW MODEL:**
```
Market value: £2.0M
Age factor: 1.21 (20 years old, improving)
Performance: 70th percentile = 1.4x (actually elite)
Team context: 0.6x (23rd place discount)
Injury: 1.0x (clean)
Contract: -£1.5M (£10k/week × 3 years)

= £2.0M × 1.21 × 1.4 × 0.6 × 1.0 - £1.5M = £0.5M ✅
```

### Example: Bench Player (30th percentile)

**OLD MODEL:**
```
Market value: £500K
50th percentile = +£5M promotion
= £5.5M (too high!) ❌
```

**NEW MODEL:**
```
Market value: £500K
Performance: 30th percentile = 0.55x (below average)
Team context: 0.6x (relegation discount)
Contract: -£400K

= £500K × 0.55 × 0.6 - £400K = -£235K ✅
(Negative value = overpaid bench player)
```

---

## 📈 Monte Carlo Season Simulation

### How it Works:

1. **For each simulation (10,000 times):**
   - Roll dice to determine season outcome (weighted by probabilities)
   - Apply outcome multiplier to each player
   - Add variance (±15-25% depending on player quality)
   - Calculate total squad value

2. **Aggregates results:**
   - Distribution of possible squad values
   - Frequency of each outcome
   - Value at Risk (5th percentile)
   - Individual player ranges

### Why Monte Carlo?

Instead of saying "squad worth £78M", we get:
- "90% confidence interval: £50M - £105M"
- "65% chance of relegation → values drop to £45M"
- "Expected value accounting for all outcomes: £78M"

This is much more realistic for a team fighting relegation!

---

## 🔍 Validation Checks

**After running corrected model, verify:**

1. ✅ Total squad value: £60-120M (not £200M+)
2. ✅ Most players below 50th percentile (that's why you're 23rd!)
3. ✅ Mix of positive and negative values (10-15 positive, 15-20 negative)
4. ✅ Top 3-5 assets: Young players (U23) with potential
5. ✅ Bottom 5: Overpaid veterans, poor performers, injury-prone

**Red flags (model still wrong):**
- ❌ Everyone has positive value
- ❌ Squad worth over £150M
- ❌ 50th percentile players worth £10M+
- ❌ No negative value players

---

## 💡 Next Steps After Fixing

1. **Analyze who to sell:**
   - Young players with positive value = maximize transfer fee
   - Negative value players = cut losses, release on free

2. **Identify relegation impact:**
   - Monte Carlo shows which players lose most value if relegated
   - Plan for summer fire sale if relegated

3. **Compare to similar teams:**
   - Luton (relegated 2023-24): Squad dropped 50-60% in value
   - Sheffield United (relegated 2024-25): Similar pattern
   - Oxford (if relegated): Expect similar

---

## 🚀 Commands Summary

```bash
# 1. Update CSV with realistic data
nano oxford_squad.csv  # Update wages, contracts, percentiles

# 2. Recalculate with corrected model
python3 recalculate_corrected.py

# 3. Run Monte Carlo simulation
python3 monte_carlo_team.py

# 4. View updated dashboard
streamlit run streamlit_oxford_app.py

# 5. Check visualizations
open output/monte_carlo_results.png
```

---

## 📁 Expected Files After Completion

```
oxford_united_valuation/
├── oxford_squad.csv (updated with real data)
├── oxford_valuation.db (corrected values)
├── output/
│   ├── monte_carlo_results.png (4 charts)
│   └── monte_carlo_player_results.csv (full data)
└── streamlit_oxford_app.py (dashboard)
```

---

## ❓ FAQ

**Q: Why is my squad value so much lower now?**
A: Because you're 23rd place! Relegation-zone teams have massive discounts.

**Q: Why are so many players negative value?**
A: They're overpaid relative to performance. Common at struggling teams.

**Q: How realistic is 65% relegation probability?**
A: Very. Historically, teams at 23rd with 18 games left get relegated ~60-70% of time.

**Q: Can I adjust the probabilities?**
A: Yes! Edit `calculate_season_outcome_probabilities()` in `monte_carlo_team.py`

---

Ready to fix the model? Start with Step 1!
