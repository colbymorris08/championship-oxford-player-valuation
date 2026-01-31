"""
FBref Scraper for Oxford United
Pulls current squad stats and performance data
"""

import pandas as pd
import requests
from bs4 import BeautifulSoup
import time
import re

def scrape_oxford_squad():
    """
    Scrape Oxford United squad from FBref
    Returns DataFrame with player stats
    """
    
    # Oxford United's FBref team page
    # You'll need to find the current season URL
    # Example: https://fbref.com/en/squads/TEAM_ID/2024-2025/Oxford-United-Stats
    
    base_url = "https://fbref.com/en/squads/8602292e/2024-2025/Oxford-United-Stats"
    
    print("Scraping Oxford United squad from FBref...")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    try:
        response = requests.get(base_url, headers=headers)
        response.raise_for_status()
        
        # Parse HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find the standard stats table
        stats_table = soup.find('table', {'id': 'stats_standard_9'})
        
        if not stats_table:
            print("Could not find stats table. Checking page structure...")
            # Try to find any stats table
            all_tables = soup.find_all('table')
            print(f"Found {len(all_tables)} tables on page")
            if all_tables:
                stats_table = all_tables[0]  # Use first table as fallback
        
        # Convert table to DataFrame
        df = pd.read_html(str(stats_table))[0]
        
        # Clean up multi-level columns if present
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = ['_'.join(col).strip() if col[1] else col[0] for col in df.columns.values]
        
        # Clean and standardize columns
        df.columns = df.columns.str.lower().str.replace(' ', '_')
        
        # Basic cleanup
        df = df[df['player'] != 'Player']  # Remove header rows
        df = df.dropna(subset=['player'])
        
        # Keep relevant columns (adjust based on actual column names)
        columns_to_keep = [
            'player', 'nation', 'pos', 'age', 'mp', 'starts', 'min',
            'gls', 'ast', 'g+a', 'pk', 'pkatt', 'crdy', 'crdr'
        ]
        
        # Filter to available columns
        available_cols = [col for col in columns_to_keep if col in df.columns]
        df = df[available_cols]
        
        # Rename to match our schema
        column_mapping = {
            'player': 'player_name',
            'nation': 'nationality',
            'pos': 'position',
            'mp': 'appearances',
            'min': 'minutes',
            'gls': 'goals',
            'ast': 'assists'
        }
        df = df.rename(columns=column_mapping)
        
        # Convert numeric columns
        numeric_cols = ['age', 'appearances', 'minutes', 'goals', 'assists']
        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # Clean nationality (remove country code)
        if 'nationality' in df.columns:
            df['nationality'] = df['nationality'].str.extract(r'([A-Z]{3})')[0]
        
        # Calculate per 90 stats
        if 'minutes' in df.columns and 'goals' in df.columns:
            df['goals_per90'] = (df['goals'] / df['minutes'] * 90).round(2)
            df['assists_per90'] = (df['assists'] / df['minutes'] * 90).round(2)
        
        print(f"Successfully scraped {len(df)} players")
        return df
        
    except Exception as e:
        print(f"Error scraping FBref: {e}")
        return None


def scrape_advanced_stats(wait_time=3):
    """
    Scrape shooting and passing stats for xG, xA
    Note: FBref rate limits, so we add delays
    """
    
    print("Scraping advanced stats (xG, xA)...")
    
    # Shooting stats page
    shooting_url = "https://fbref.com/en/squads/8602292e/2024-2025/shooting/Oxford-United-Stats"
    
    # Passing stats page  
    passing_url = "https://fbref.com/en/squads/8602292e/2024-2025/passing/Oxford-United-Stats"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    dfs = []
    
    try:
        # Get shooting stats for xG
        print("  - Fetching shooting stats...")
        time.sleep(wait_time)  # Respect rate limits
        response = requests.get(shooting_url, headers=headers)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        shooting_table = soup.find('table', {'id': 'stats_shooting_9'})
        if shooting_table:
            df_shooting = pd.read_html(str(shooting_table))[0]
            if isinstance(df_shooting.columns, pd.MultiIndex):
                df_shooting.columns = ['_'.join(col).strip() if col[1] else col[0] for col in df_shooting.columns.values]
            df_shooting.columns = df_shooting.columns.str.lower()
            df_shooting = df_shooting[df_shooting['player'] != 'Player']
            dfs.append(df_shooting[['player', 'xg', 'npxg']])
        
        # Get passing stats for xA
        print("  - Fetching passing stats...")
        time.sleep(wait_time)
        response = requests.get(passing_url, headers=headers)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        passing_table = soup.find('table', {'id': 'stats_passing_9'})
        if passing_table:
            df_passing = pd.read_html(str(passing_table))[0]
            if isinstance(df_passing.columns, pd.MultiIndex):
                df_passing.columns = ['_'.join(col).strip() if col[1] else col[0] for col in df_passing.columns.values]
            df_passing.columns = df_passing.columns.str.lower()
            df_passing = df_passing[df_passing['player'] != 'Player']
            dfs.append(df_passing[['player', 'xa']])
        
        print("Successfully scraped advanced stats")
        return dfs
        
    except Exception as e:
        print(f"Error scraping advanced stats: {e}")
        return []


def combine_stats(basic_df, advanced_dfs):
    """
    Merge basic and advanced stats
    """
    if not advanced_dfs:
        return basic_df
    
    df = basic_df.copy()
    
    for adv_df in advanced_dfs:
        df = df.merge(adv_df, left_on='player_name', right_on='player', how='left')
        if 'player_y' in df.columns:
            df = df.drop(columns=['player_y'])
        if 'player_x' in df.columns:
            df = df.rename(columns={'player_x': 'player_name'})
    
    # Calculate per 90 for xG and xA
    if 'minutes' in df.columns:
        if 'xg' in df.columns:
            df['xg'] = pd.to_numeric(df['xg'], errors='coerce')
            df['xg_per90'] = (df['xg'] / df['minutes'] * 90).round(3)
        if 'xa' in df.columns:
            df['xa'] = pd.to_numeric(df['xa'], errors='coerce')
            df['xa_per90'] = (df['xa'] / df['minutes'] * 90).round(3)
    
    return df


if __name__ == "__main__":
    # Scrape basic stats
    squad_df = scrape_oxford_squad()
    
    if squad_df is not None:
        # Scrape advanced stats
        advanced_dfs = scrape_advanced_stats()
        
        # Combine
        final_df = combine_stats(squad_df, advanced_dfs)
        
        # Add placeholder columns for TransferMarkt data
        final_df['market_value_euros'] = 0  # Will fill from TransferMarkt
        final_df['contract_expiry'] = None
        final_df['estimated_weekly_wages'] = 0
        final_df['transfer_fee_paid'] = 0
        final_df['percentile_rank'] = 0  # Will calculate later
        
        # Save to CSV
        output_file = 'oxford_united_squad.csv'
        final_df.to_csv(output_file, index=False)
        print(f"\n✅ Saved to {output_file}")
        print(f"Scraped {len(final_df)} players")
        print("\nSample data:")
        print(final_df[['player_name', 'position', 'age', 'appearances', 'goals', 'assists']].head())
        
        print("\n⚠️  Note: You'll need to manually add TransferMarkt data:")
        print("   - market_value_euros")
        print("   - contract_expiry")  
        print("   - estimated_weekly_wages")
        print("   - transfer_fee_paid")
    else:
        print("❌ Failed to scrape squad data")
        print("\n💡 Alternative: Manually create CSV with these columns:")
        print("player_name,position,age,nationality,appearances,minutes,goals,assists,xg_per90,xa_per90")
