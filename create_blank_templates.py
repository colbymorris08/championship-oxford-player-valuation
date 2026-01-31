"""
Generate blank CSV templates with all players from TransferMarkt scrape
"""

import pandas as pd

def create_full_templates():
    print("📋 Creating blank templates with all Oxford United players...")
    
    # Load the TransferMarkt data (28 players)
    try:
        tm_df = pd.read_csv('oxford_transfermarkt_values.csv')
        print(f"\n✅ Loaded {len(tm_df)} players from TransferMarkt scrape")
    except FileNotFoundError:
        print("❌ oxford_transfermarkt_values.csv not found!")
        print("Make sure you're in the directory where the scrape output is saved")
        return
    
    # Create blank squad CSV with all players
    squad_template = []
    
    for _, player in tm_df.iterrows():
        squad_template.append({
            'player_name': player['player_name'],
            'position': player.get('position', 'MF'),  # Get from TM if available
            'age': 0,  # Fill from FBref
            'nationality': 'ENG',  # Fill from FBref
            'appearances': 0,
            'minutes': 0,
            'goals': 0,
            'assists': 0,
            'goals_per90': 0,
            'assists_per90': 0,
            'xg_per90': 0,
            'xa_per90': 0,
            'market_value_euros': player['market_value_euros'],  # Already have this
            'contract_expiry': '2026-06-30',  # Default
            'estimated_weekly_wages': 0,  # Fill later
            'transfer_fee_paid': 0,  # Fill later
            'percentile_rank': 50  # Fill from FBref
        })
    
    squad_df = pd.DataFrame(squad_template)
    squad_df.to_csv('oxford_squad_BLANK_FULL.csv', index=False)
    print(f"✅ Created oxford_squad_BLANK_FULL.csv with {len(squad_df)} players")
    
    # Create blank injury CSV with all players
    injury_template = []
    
    for _, player in tm_df.iterrows():
        injury_template.append({
            'player_name': player['player_name'],
            'total_injuries': 0,
            'muscle_injuries': 0,
            'ligament_injuries': 0,
            'days_missed_24mo': 0
        })
    
    injury_df = pd.DataFrame(injury_template)
    injury_df.to_csv('oxford_injuries_BLANK_FULL.csv', index=False)
    print(f"✅ Created oxford_injuries_BLANK_FULL.csv with {len(injury_df)} players")
    
    # Show player list
    print(f"\n📋 Player list ({len(squad_df)} players):")
    print("="*60)
    for idx, player in enumerate(squad_df['player_name'], 1):
        market_val = squad_df.loc[idx-1, 'market_value_euros']
        print(f"{idx:2d}. {player:30s} £{market_val:>10,.0f}")
    
    print("\n" + "="*60)
    print("NEXT STEPS:")
    print("="*60)
    print("\n1. Open oxford_squad_BLANK_FULL.csv in Excel/Google Sheets")
    print("2. Go to FBref and fill in for each player:")
    print("   - age, nationality")
    print("   - appearances, minutes, goals, assists")
    print("   - xg_per90, xa_per90 (for attackers)")
    print("   - percentile_rank (for top players)")
    print("\n3. Open oxford_injuries_BLANK_FULL.csv")
    print("4. Go to TransferMarkt injuries and fill in counts")
    print("\n5. Save both as:")
    print("   - oxford_squad_manual.csv")
    print("   - oxford_injuries_manual.csv")
    print("\n6. Then I'll create merge script!")
    
    return squad_df, injury_df


if __name__ == "__main__":
    create_full_templates()
