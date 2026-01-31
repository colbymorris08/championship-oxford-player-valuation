"""
Merge All Data Sources for Oxford United
Combines: FBref stats + Capology wages + TransferMarkt contracts + The Analyst percentiles
"""

import pandas as pd
import unicodedata
import re

def clean_name(name):
    """Normalize player names for matching"""
    # Remove accents
    name = unicodedata.normalize('NFD', name)
    name = ''.join(char for char in name if unicodedata.category(char) != 'Mn')
    # Remove special characters, lowercase
    name = re.sub(r'[^\w\s]', '', name).lower().strip()
    return name

def find_match(name, name_list, original_names):
    """Find best matching name from list"""
    name_clean = clean_name(name)
    
    # Try exact match
    for i, candidate in enumerate(name_list):
        if candidate == name_clean:
            return i
    
    # Try last name match
    name_parts = name_clean.split()
    last_name = name_parts[-1] if name_parts else ""
    
    for i, candidate in enumerate(name_list):
        candidate_parts = candidate.split()
        candidate_last = candidate_parts[-1] if candidate_parts else ""
        if last_name and last_name == candidate_last and len(last_name) > 3:
            return i
    
    # Try first name match for unique names
    first_name = name_parts[0] if name_parts else ""
    if len(first_name) > 4:  # Only substantial first names
        for i, candidate in enumerate(name_list):
            if first_name in candidate:
                return i
    
    return None

def merge_all_sources():
    """Merge all data sources"""
    
    print("🔄 MERGING ALL OXFORD UNITED DATA SOURCES")
    print("="*60)
    
    # ============================================================
    # 1. Load base FBref stats
    # ============================================================
    print("\n1️⃣ Loading FBref stats (base data)...")
    try:
        base_df = pd.read_csv('oxford_squad.csv')
        print(f"   ✅ Loaded {len(base_df)} players")
    except:
        print("   ❌ oxford_squad.csv not found!")
        return None
    
    # Initialize columns if they don't exist
    if 'estimated_weekly_wages' not in base_df.columns:
        base_df['estimated_weekly_wages'] = 0
    if 'contract_expiry' not in base_df.columns:
        base_df['contract_expiry'] = ''
    
    # ============================================================
    # 2. Merge Capology wages
    # ============================================================
    print("\n2️⃣ Merging Capology wages...")
    try:
        capology_df = pd.read_csv('oxford_capology_wages.csv')
        print(f"   ✅ Loaded {len(capology_df)} players from Capology\n")
        
        # Clean names for matching
        capology_clean = [clean_name(n) for n in capology_df['player_name']]
        
        wage_matches = 0
        for idx, row in base_df.iterrows():
            player = row['player_name']
            match_idx = find_match(player, capology_clean, capology_df['player_name'].tolist())
            
            if match_idx is not None:
                wage = capology_df.iloc[match_idx]['weekly_wage']
                base_df.at[idx, 'estimated_weekly_wages'] = wage
                wage_matches += 1
                print(f"   ✅ {player:<30s} → £{wage:>7,}/week")
        
        print(f"\n   Matched {wage_matches}/{len(base_df)} players with wages")
        
    except FileNotFoundError:
        print("   ⚠️  oxford_capology_wages.csv not found")
        print("   Run: python3 scrape_capology.py")
    except Exception as e:
        print(f"   ⚠️  Error: {e}")
    
    # ============================================================
    # 3. Merge TransferMarkt contracts
    # ============================================================
    print("\n3️⃣ Merging TransferMarkt contracts...")
    try:
        tm_df = pd.read_csv('oxford_transfermarkt_contracts.csv')
        print(f"   ✅ Loaded {len(tm_df)} players from TransferMarkt\n")
        
        # Clean names
        tm_clean = [clean_name(n) for n in tm_df['player_name']]
        
        contract_matches = 0
        value_updates = 0
        
        for idx, row in base_df.iterrows():
            player = row['player_name']
            match_idx = find_match(player, tm_clean, tm_df['player_name'].tolist())
            
            if match_idx is not None:
                # Contract expiry
                contract = tm_df.iloc[match_idx]['contract_expiry']
                if pd.notna(contract) and contract:
                    base_df.at[idx, 'contract_expiry'] = contract
                    contract_matches += 1
                
                # Market value (update if TM has better data)
                tm_value = tm_df.iloc[match_idx]['market_value_euros']
                if tm_value > 0:
                    base_df.at[idx, 'market_value_euros'] = tm_value
                    value_updates += 1
                
                status = f"{contract if pd.notna(contract) and contract else 'No date':<15s}"
                print(f"   ✅ {player:<30s} → {status} €{tm_value:>10,}")
        
        print(f"\n   Matched {contract_matches}/{len(base_df)} contracts")
        print(f"   Updated {value_updates}/{len(base_df)} market values")
        
    except FileNotFoundError:
        print("   ⚠️  oxford_transfermarkt_contracts.csv not found")
        print("   Run: python3 scrape_transfermarkt_contracts.py")
    except Exception as e:
        print(f"   ⚠️  Error: {e}")
    
    # ============================================================
    # 4. Merge The Analyst percentiles (MOST IMPORTANT!)
    # ============================================================
    print("\n4️⃣ Merging The Analyst percentiles...")
    try:
        analyst_df = pd.read_csv('oxford_analyst_MANUAL.csv')
        print(f"   ✅ Loaded {len(analyst_df)} players from The Analyst\n")
        
        # Clean names
        analyst_clean = [clean_name(n) for n in analyst_df['player_name']]
        
        percentile_matches = 0
        
        for idx, row in base_df.iterrows():
            player = row['player_name']
            match_idx = find_match(player, analyst_clean, analyst_df['player_name'].tolist())
            
            if match_idx is not None:
                percentile = analyst_df.iloc[match_idx]['percentile_rank']
                if pd.notna(percentile) and percentile > 0:
                    base_df.at[idx, 'percentile_rank'] = int(percentile)
                    percentile_matches += 1
                    print(f"   ✅ {player:<30s} → {int(percentile):>3d}th percentile")
        
        print(f"\n   Matched {percentile_matches}/{len(base_df)} percentile ranks")
        
        if percentile_matches == 0:
            print("\n   🚨 WARNING: NO PERCENTILES FOUND!")
            print("   This means ALL players will use 50th percentile default")
            print("   → Fill in oxford_analyst_MANUAL.csv for accurate valuations!")
        elif percentile_matches < 10:
            print(f"\n   ⚠️  Only {percentile_matches} percentiles entered")
            print("   → Consider filling more for better accuracy")
        
    except FileNotFoundError:
        print("   ⚠️  oxford_analyst_MANUAL.csv not found")
        print("   This is the MOST IMPORTANT data source!")
        print("   Follow: ANALYST_ENTRY_GUIDE.md")
    except Exception as e:
        print(f"   ⚠️  Error: {e}")
    
    # ============================================================
    # 5. Fill missing values with estimates
    # ============================================================
    print("\n5️⃣ Filling missing values...")
    
    # Estimate missing wages
    missing_wages = (base_df['estimated_weekly_wages'] == 0).sum()
    if missing_wages > 0:
        print(f"   Estimating {missing_wages} missing wages...")
        for idx, row in base_df[base_df['estimated_weekly_wages'] == 0].iterrows():
            if row['minutes'] > 2000:
                wage = 7000
            elif row['minutes'] > 1000:
                wage = 4500
            elif row['minutes'] > 500:
                wage = 3000
            else:
                wage = 2500
            base_df.at[idx, 'estimated_weekly_wages'] = wage
    
    # Default missing contracts
    missing_contracts = base_df['contract_expiry'].isna() | (base_df['contract_expiry'] == '')
    missing_count = missing_contracts.sum()
    if missing_count > 0:
        print(f"   Setting {missing_count} default contract dates...")
        for idx, row in base_df[missing_contracts].iterrows():
            if row['age'] <= 23:
                base_df.at[idx, 'contract_expiry'] = '2027-06-30'
            elif row['age'] <= 29:
                base_df.at[idx, 'contract_expiry'] = '2026-06-30'
            else:
                base_df.at[idx, 'contract_expiry'] = '2025-06-30'
    
    # Ensure percentile_rank exists
    if 'percentile_rank' not in base_df.columns:
        base_df['percentile_rank'] = 50
        print("   Set all percentiles to 50th (default average)")
    
    # ============================================================
    # 6. Save merged dataset
    # ============================================================
    print("\n6️⃣ Saving merged dataset...")
    
    output_file = 'oxford_squad_MERGED.csv'
    base_df.to_csv(output_file, index=False)
    
    print(f"   ✅ Saved {len(base_df)} players to {output_file}")
    
    # ============================================================
    # 7. Summary
    # ============================================================
    print("\n" + "="*60)
    print("📊 FINAL DATASET SUMMARY")
    print("="*60)
    
    print(f"\nTotal players: {len(base_df)}")
    
    print(f"\nData completeness:")
    print(f"  ✅ FBref stats: {len(base_df)}/{len(base_df)} (100%)")
    print(f"  {'✅' if wage_matches > 20 else '⚠️'} Capology wages: {(base_df['estimated_weekly_wages'] > 0).sum()}/{len(base_df)}")
    print(f"  {'✅' if contract_matches > 20 else '⚠️'} TransferMarkt contracts: {(base_df['contract_expiry'] != '').sum()}/{len(base_df)}")
    print(f"  {'✅' if percentile_matches > 10 else '🚨'} Analyst percentiles: {(base_df['percentile_rank'] != 50).sum()}/{len(base_df)} (custom)")
    
    print(f"\nFinancial summary:")
    print(f"  Weekly wages: £{base_df['estimated_weekly_wages'].sum():,}")
    print(f"  Annual wages: £{base_df['estimated_weekly_wages'].sum() * 52:,}")
    print(f"  Market value: €{base_df['market_value_euros'].sum():,.0f}")
    
    # Percentile distribution
    print(f"\nPercentile distribution:")
    bins = [0, 30, 50, 70, 90, 100]
    labels = ['Poor (<30)', 'Below Avg (30-50)', 'Above Avg (50-70)', 'Good (70-90)', 'Elite (90+)']
    base_df['perc_bin'] = pd.cut(base_df['percentile_rank'], bins=bins, labels=labels)
    
    for label in labels:
        count = (base_df['perc_bin'] == label).sum()
        pct = count / len(base_df) * 100
        emoji = '✅' if (label == 'Poor (<30)' and count > 5) or (label == 'Elite (90+)' and count < 3) else '  '
        print(f"  {emoji} {label:20s}: {count:2d} players ({pct:5.1f}%)")
    
    # Reality check
    print(f"\n🚨 Reality check for 23rd place team:")
    elite = (base_df['percentile_rank'] >= 70).sum()
    poor = (base_df['percentile_rank'] < 30).sum()
    
    if elite > 5:
        print(f"   ⚠️  WARNING: {elite} elite players seems high for 23rd place!")
    if poor < 5:
        print(f"   ⚠️  WARNING: Only {poor} poor players - expected more for 23rd place")
    if elite <= 3 and poor >= 8:
        print(f"   ✅ Distribution looks realistic for relegation-zone team")
    
    print("\n" + "="*60)
    print("✅ MERGE COMPLETE!")
    print("="*60)
    
    print(f"\n📁 Output: {output_file}")
    print(f"\n💡 Next steps:")
    print(f"   1. Review the merged data")
    print(f"   2. Replace main file: cp {output_file} oxford_squad.csv")
    print(f"   3. Run corrected model: python3 recalculate_corrected.py")
    print(f"   4. Run Monte Carlo: python3 monte_carlo_team.py")
    
    if percentile_matches < 10:
        print(f"\n🚨 IMPORTANT:")
        print(f"   Fill oxford_analyst_MANUAL.csv with percentile data!")
        print(f"   This is THE KEY to accurate valuations!")
    
    return base_df

if __name__ == "__main__":
    merge_all_sources()
