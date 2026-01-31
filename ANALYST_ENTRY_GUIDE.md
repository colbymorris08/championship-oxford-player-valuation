# THE ANALYST MANUAL DATA ENTRY GUIDE

## 📋 File: oxford_analyst_MANUAL.csv

This is the MOST IMPORTANT file for accurate valuations!

---

## 🎯 What to Do

1. **Open:** oxford_analyst_MANUAL.csv in Excel/Google Sheets

2. **Visit:** https://theanalyst.com/football/team/scm-106/oxford-united/squad

3. **For each player** (prioritize top 15 by minutes):
   - Click on their name
   - Look for their "Player Rating" or "Performance Score"
   - Note their league ranking (if shown)
   - Fill in percentile_rank column

---

## 📊 How to Convert Ratings to Percentiles

### If The Analyst Shows RATINGS (0-10 scale):

| Rating | Percentile | Description |
|--------|------------|-------------|
| 8.5+ | 95 | World class |
| 8.0-8.5 | 85-90 | Elite Championship |
| 7.5-8.0 | 75-85 | Very good |
| 7.0-7.5 | 65-75 | Good |
| 6.5-7.0 | 55-65 | Above average |
| 6.0-6.5 | 45-55 | Average |
| 5.5-6.0 | 35-45 | Below average |
| 5.0-5.5 | 25-35 | Poor |
| <5.0 | <25 | Very poor |

### If The Analyst Shows RANKINGS (e.g., "15th best midfielder"):

**Forwards** (~100 Championship forwards):
- 1st-10th → 90-95th percentile
- 11th-20th → 80-90th percentile
- 21st-40th → 60-80th percentile
- 41st-60th → 40-60th percentile
- 61st+ → <40th percentile

**Midfielders** (~200 Championship midfielders):
- 1st-20th → 90-95th percentile
- 21st-50th → 75-90th percentile
- 51st-100th → 50-75th percentile
- 101st-150th → 30-50th percentile
- 151st+ → <30th percentile

**Defenders** (~180 Championship defenders):
- 1st-18th → 90-95th percentile
- 19th-45th → 75-90th percentile
- 46th-90th → 50-75th percentile
- 91st-135th → 30-50th percentile
- 136th+ → <30th percentile

**Goalkeepers** (~50 Championship goalkeepers):
- 1st-5th → 90-95th percentile
- 6th-10th → 80-90th percentile
- 11th-20th → 60-80th percentile
- 21st-30th → 40-60th percentile
- 31st+ → <40th percentile

---

## 🚨 REALITY CHECK for Oxford United (23rd place)

**Expected distribution** (if data is accurate):

```
Elite (80-100th):        1-2 players MAX
Very Good (65-80th):     3-5 players
Above Average (50-65th): 5-8 players
Below Average (30-50th): 10-15 players
Poor (<30th):            8-12 players
```

**Why?** You can't be 23rd place if most players are above average!

---

## 💡 Example Entry

**Will Lankshear** (7 goals, top scorer):
- The Analyst Rating: 7.3
- League Rank: 12th among Championship forwards
- → **Enter: 82** (in percentile_rank column)

**Jamie Cumming** (GK, 36 goals conceded):
- The Analyst Rating: 5.8
- League Rank: 31st among Championship goalkeepers
- → **Enter: 38** (in percentile_rank column)

---

## ⚡ Quick Method (If No Time for All Players)

**Priority List** - Do these 15 first:

1. Will Lankshear (FW) - 7 goals
2. Brian De Keersmaecker (MF) - 5 assists
3. Cameron Brannagan (MF) - Captain
4. Jamie Cumming (GK) - Starting GK
5. Michał Helik (DF) - Most minutes
6. Przemysław Płacheta (MF) - 3 goals
7. Ciaron Brown (DF) - Regular starter
8. Sam Long (DF) - Regular starter
9. Jack Currie (DF) - Regular starter
10. Stanley Mills (MF) - 2 goals
11. Will Vaulks (MF) - Experienced
12. Mark Harris (FW) - 2 goals
13. Filip Krastev (MF) - Regular
14. Nik Prelec (FW) - Regular
15. Tyler Goodhram (MF) - 2 goals

**For the rest:** Leave blank (will default to 50th percentile)

---

## 📝 Tips

1. **Be honest:** If a player looks average on The Analyst, they're average (40th-60th percentile)

2. **Most players will be below 50th:** That's normal for a 23rd place team!

3. **Save frequently:** Don't lose your work

4. **Check spelling:** Player names must match exactly

5. **Use notes column:** Add context like "Loan player" or "Just signed"

---

## ✅ When Done

1. Save oxford_analyst_MANUAL.csv
2. Run: `python3 merge_all_sources.py`
3. This combines:
   - FBref stats
   - Capology wages
   - TransferMarkt contracts
   - Your Analyst percentiles

---

## 🎯 Success Criteria

After filling in data, you should see:

- **1-3 players** at 70th+ percentile (your best)
- **5-10 players** at 50th-70th percentile (decent)
- **10-15 players** at 30th-50th percentile (below average)
- **5-10 players** at <30th percentile (poor)

This distribution is REALISTIC for 23rd place!

---

Good luck! This data is the foundation of accurate valuations.
