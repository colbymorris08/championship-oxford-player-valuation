"""
Parse Oxford United FBref PDF
Extracts player stats from the uploaded PDF document
"""

import pandas as pd
import re

def parse_oxford_pdf():
    """
    Parse the Oxford United FBref PDF stats
    Manual extraction since PDF parsing can be tricky
    """
    
    print("📊 Parsing Oxford United Stats from FBref PDF...")
    print("="*60)
    
    # Data from the PDF - Standard Stats table
    players_data = [
        # Player, Nation, Pos, Age, MP, Starts, Min, Goals, Assists
        ["Tom Bradshaw", "WAL", "FW", 33, 7, 1, 138, 0, 1],
        ["Cameron Brannagan", "ENG", "MF", 29, 22, 22, 1829, 4, 1],
        ["Ciaron Brown", "NIR", "DF", 28, 19, 19, 1700, 1, 1],
        ["Jamie Cumming", "ENG", "GK", 26, 29, 29, 2610, 0, 0],
        ["Jack Currie", "ENG", "DF", 23, 26, 21, 1915, 0, 1],
        ["Ben Davies", "ENG", "DF", 30, 9, 7, 672, 0, 0],
        ["Brian De Keersmaecker", "BEL", "MF", 25, 28, 25, 2325, 1, 5],
        ["Siriki Dembélé", "CIV", "MF", 29, 20, 6, 789, 0, 0],
        ["Jamie Donley", "NIR", "MF", 21, 1, 1, 16, 0, 0],
        ["Yunus Emre Konak", "TUR", "MF", 20, 1, 1, 45, 0, 0],
        ["Brodie Gilmore", "NIR", "DF", 21, 17, 15, 1286, 0, 0],
        ["Tyler Goodhram", "ENG", "MF", 22, 14, 10, 770, 2, 1],
        ["Luke Harris", "WAL", "MF", 20, 17, 7, 650, 1, 0],
        ["Mark Harris", "WAL", "FW", 27, 24, 9, 840, 2, 0],
        ["Michał Helik", "POL", "DF", 30, 29, 29, 2595, 0, 2],
        ["Matt Ingram", "ENG", "GK", 32, 2, 2, 210, 0, 0],
        ["Filip Krastev", "BUL", "MF", 24, 17, 10, 910, 1, 1],
        ["Will Lankshear", "ENG", "FW", 20, 29, 21, 1796, 7, 1],
        ["Greg Leigh", "JAM", "DF", 31, 16, 10, 892, 1, 0],
        ["Sam Long", "ENG", "DF", 31, 25, 21, 2059, 1, 1],
        ["Jamie McDonnell", "NIR", "MF", 21, 2, 1, 111, 0, 0],
        ["Stanley Mills", "ENG", "MF", 22, 28, 16, 1456, 2, 1],
        ["Elliott Moore", "ENG", "DF", 28, 4, 3, 256, 0, 0],
        ["Gatlin O'Donkor", "ENG", "FW", 21, 2, 0, 33, 0, 0],
        ["Myles Peart-Harris", "ENG", "MF", 23, 4, 3, 346, 0, 0],
        ["Matt Phillips", "SCO", "FW", 34, 10, 4, 380, 0, 0],
        ["Przemysław Płacheta", "POL", "MF", 27, 20, 12, 950, 3, 1],
        ["Nik Prelec", "SVN", "FW", 24, 19, 12, 1076, 1, 1],
        ["Ole Romeny", "IDN", "MF", 25, 9, 2, 269, 0, 0],
        ["Louie Sibley", "ENG", "MF", 24, 5, 0, 87, 0, 0],
        ["Hidde ter Avest", "NED", "DF", 28, 8, 6, 466, 0, 0],
        ["Will Vaulks", "WAL", "MF", 32, 26, 16, 1543, 0, 0],
    ]
    
    # Create DataFrame
    df = pd.DataFrame(players_data, columns=[
        'player_name', 'nationality', 'position', 'age', 
        'appearances', 'starts', 'minutes', 'goals', 'assists'
    ])
    
    # Calculate per 90 stats
    df['goals_per90'] = ((df['goals'] / df['minutes']) * 90).round(3)
    df['assists_per90'] = ((df['assists'] / df['minutes']) * 90).round(3)
    
    # Handle division by zero (players with 0 minutes)
    df['goals_per90'] = df['goals_per90'].fillna(0)
    df['assists_per90'] = df['assists_per90'].fillna(0)
    
    # Add placeholder columns for data we don't have yet
    df['xg_per90'] = 0  # PDF says "advanced data removed from FBref"
    df['xa_per90'] = 0  # PDF says "advanced data removed from FBref"
    df['market_value_euros'] = 0  # Will merge from TransferMarkt
    df['contract_expiry'] = '2026-06-30'  # Default
    df['estimated_weekly_wages'] = 0  # Will estimate
    df['transfer_fee_paid'] = 0  # Default
    df['percentile_rank'] = 50  # Default average
    
    # Reorder columns to match our schema
    df = df[[
        'player_name', 'position', 'age', 'nationality',
        'appearances', 'minutes', 'goals', 'assists',
        'goals_per90', 'assists_per90', 'xg_per90', 'xa_per90',
        'market_value_euros', 'contract_expiry', 'estimated_weekly_wages',
        'transfer_fee_paid', 'percentile_rank'
    ]]
    
    print(f"✅ Extracted {len(df)} players from PDF")
    
    return df


def main():
    """Main execution"""
    
    # Parse PDF
    df = parse_oxford_pdf()
    
    # Save to CSV
    output_file = 'oxford_squad_fbref_parsed.csv'
    df.to_csv(output_file, index=False)
    
    print(f"\n✅ Saved to: {output_file}")
    print(f"\n📊 Summary:")
    print(f"   Total players: {len(df)}")
    print(f"   Total goals: {df['goals'].sum()}")
    print(f"   Total assists: {df['assists'].sum()}")
    print(f"   Players with >1000 mins: {len(df[df['minutes'] > 1000])}")
    
    # Show top scorers
    print(f"\n⚽ Top 5 Scorers:")
    top_scorers = df.nlargest(5, 'goals')[['player_name', 'position', 'goals', 'assists', 'minutes']]
    for idx, row in top_scorers.iterrows():
        print(f"   {row['player_name']:25s} {row['position']:3s} {row['goals']:2.0f}G {row['assists']:2.0f}A ({row['minutes']:.0f} mins)")
    
    print("\n" + "="*60)
    print("NEXT STEPS:")
    print("="*60)
    print("\n1. Run: python3 merge_oxford_data_v2.py")
    print("   (Merges with TransferMarkt market values)")
    print("\n2. Optional: Update percentile_rank column for top players")
    print("   (Go to FBref player page → Scouting Report)")
    print("\n3. Optional: Fill injury data in oxford_injuries_BLANK_FULL.csv")
    print("\n4. Run: python3 load_oxford_data.py")
    print("   (Creates database and calculates valuations)")
    print()


if __name__ == "__main__":
    main()
