"""
Merge FBref scraped data with TransferMarkt market values
Creates final oxford_squad.csv ready for valuation
"""

import pandas as pd
import numpy as np
import unicodedata

def clean_player_name(name):
    """Normalize player names for matching - removes accents and normalizes"""
    # Remove accents
    name = unicodedata.normalize('NFD', name)
    name = ''.join(char for char in name if unicodedata.category(char) != 'Mn')
    return name.strip().lower()

def find_best_match(name, name_list):
    """Find best matching name from a list"""
    name_clean = clean_player_name(name)
    
    # Try exact match first
    for idx, candidate in enumerate(name_list):
        if clean_player_name(candidate) == name_clean:
            return idx
    
    # Try matching last name
    name_parts = name_clean.split()
    last_name = name_parts[-1] if name_parts else ""
    
    for idx, candidate in enumerate(name_list):
        candidate_parts = clean_player_name(candidate).split()
        candidate_last = candidate_parts[-1] if candidate_parts else ""
        if last_name and last_name == candidate_last:
            return idx
    
    # Try first name match (for unique first names)
    first_name = name_parts[0] if name_parts else ""
    if len(first_name) > 3:  # Only if first name is substantial
        for idx, candidate in enumerate(name_list):
            if first_name in clean_player_name(candidate):
                return idx
    
    return None

def merge_oxford_data():
    print("🔄 Merging Oxford United Data Sources")
    print("="*60)
    
    # ============================================================
    # 1. Load FBref parsed data (from PDF)
    # ============================================================
    print("\n1️⃣ Loading FBref parsed data...")
    try:
        fbref_df = pd.read_csv('oxford_squad_fbref_parsed.csv')
        print(f"   ✅ Loaded {len(fbref_df)} players from FBref PDF")
    except FileNotFoundError:
        print("   ❌ oxford_squad_fbref_parsed.csv not found!")
        print("   Run the PDF parser first: python3 parse_oxford_pdf.py")
        return
    
    # ============================================================
    # 2. Load TransferMarkt market values
    # ============================================================
    print("\n2️⃣ Loading TransferMarkt market values...")
    try:
        tm_df = pd.read_csv('oxford_transfermarkt_values.csv')
        print(f"   ✅ Loaded {len(tm_df)} players from TransferMarkt")
    except FileNotFoundError:
        print("   ❌ oxford_transfermarkt_values.csv not found!")
        print("   TransferMarkt scrape didn't work - will use default values")
        tm_df = None
    
    # ============================================================
    # 3. Merge market values into FBref data
    # ============================================================
    print("\n3️⃣ Merging market values...")
    
    merged_df = fbref_df.copy()
    
    # Ensure market_value_euros column exists and is numeric
    if 'market_value_euros' not in merged_df.columns:
        merged_df['market_value_euros'] = 0
    merged_df['market_value_euros'] = pd.to_numeric(merged_df['market_value_euros'], errors='coerce').fillna(0)
    
    if tm_df is not None:
        matches = 0
        for idx, row in merged_df.iterrows():
            player_name = row['player_name']
            
            # Try to find matching player in TransferMarkt data
            match_idx = find_best_match(player_name, tm_df['player_name'].tolist())
            
            if match_idx is not None:
                tm_value = tm_df.iloc[match_idx]['market_value_euros']
                if pd.notna(tm_value) and tm_value > 0:
                    merged_df.at[idx, 'market_value_euros'] = tm_value
                    matches += 1
                    print(f"   ✅ {player_name:30s} → £{tm_value:>10,.0f}")
        
        print(f"\n   Matched {matches}/{len(merged_df)} players with TransferMarkt values")
        
        # For unmatched players, estimate market value based on performance
        unmatched = merged_df[merged_df['market_value_euros'] == 0]
        if len(unmatched) > 0:
            print(f"\n   Estimating values for {len(unmatched)} unmatched players...")
            for idx, row in unmatched.iterrows():
                estimated_value = estimate_market_value(
                    row['position'], 
                    row['goals'], 
                    row['assists'], 
                    row['minutes']
                )
                merged_df.at[idx, 'market_value_euros'] = estimated_value
                print(f"   📊 {row['player_name']:30s} → £{estimated_value:>10,.0f} (estimated)")
    else:
        # Use default values based on position and performance
        print("   Using estimated market values based on stats...")
        merged_df['market_value_euros'] = merged_df.apply(
            lambda x: estimate_market_value(x['position'], x['goals'], x['assists'], x['minutes']),
            axis=1
        )
    
    # ============================================================
    # 4. Estimate wages based on market value
    # ============================================================
    print("\n4️⃣ Estimating weekly wages...")
    
    # Rough estimate: weekly wage ≈ market value / 1000
    # Example: £2M player ≈ £2,000/week
    merged_df['estimated_weekly_wages'] = (merged_df['market_value_euros'] / 1000).round(0).astype(int)
    merged_df['estimated_weekly_wages'] = merged_df['estimated_weekly_wages'].clip(lower=2000, upper=25000)
    
    # ============================================================
    # 5. Save final merged data
    # ============================================================
    print("\n5️⃣ Saving final dataset...")
    
    merged_df.to_csv('oxford_squad.csv', index=False)
    print(f"   ✅ Saved {len(merged_df)} players to oxford_squad.csv")
    
    # ============================================================
    # 6. Summary Report
    # ============================================================
    print("\n" + "="*60)
    print("📊 FINAL DATASET SUMMARY")
    print("="*60)
    
    print(f"\nTotal players: {len(merged_df)}")
    print(f"Total market value: £{merged_df['market_value_euros'].sum():,.0f}")
    print(f"Average market value: £{merged_df['market_value_euros'].mean():,.0f}")
    print(f"Total goals: {merged_df['goals'].sum()}")
    print(f"Total assists: {merged_df['assists'].sum()}")
    
    print("\n🌟 Top 10 by Market Value:")
    top10 = merged_df.nlargest(10, 'market_value_euros')[
        ['player_name', 'position', 'market_value_euros', 'goals', 'assists']
    ]
    for idx, row in top10.iterrows():
        print(f"   {row['player_name']:25s} {row['position']:3s} £{row['market_value_euros']:>10,.0f}  "
              f"({row['goals']}G, {row['assists']}A)")
    
    print("\n⚽ Top 5 Goal Scorers:")
    top_scorers = merged_df.nlargest(5, 'goals')[
        ['player_name', 'position', 'goals', 'xg_per90']
    ]
    for idx, row in top_scorers.iterrows():
        print(f"   {row['player_name']:25s} {row['position']:3s} {row['goals']:2.0f} goals  "
              f"(xG: {row['xg_per90']:.2f} per 90)")
    
    print("\n" + "="*60)
    print("✅ DATA READY FOR VALUATION!")
    print("="*60)
    print("\nNext steps:")
    print("1. Optional: Fill in oxford_injuries_BLANK_FULL.csv")
    print("2. Run: python3 load_oxford_data.py")
    print()
    
    return merged_df

def estimate_market_value(position, goals, assists, minutes):
    """Estimate market value if TransferMarkt data not available"""
    # Base values by position
    base_values = {
        'GK': 800000,
        'DF': 1000000,
        'MF': 1200000,
        'FW': 1500000
    }
    
    base = base_values.get(position, 1000000)
    
    # Adjust for performance
    if minutes > 1500:  # Regular starter
        multiplier = 1.5
        if goals > 10 or assists > 10:
            multiplier = 2.5
        elif goals > 5 or assists > 5:
            multiplier = 2.0
    elif minutes > 500:  # Squad player
        multiplier = 1.0
    else:  # Fringe player
        multiplier = 0.5
    
    return int(base * multiplier)

if __name__ == "__main__":
    merge_oxford_data()
