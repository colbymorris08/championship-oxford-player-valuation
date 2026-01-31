"""
Capology Scraper - Oxford United Wages
https://www.capology.com/club/oxford/salaries/
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import re

def scrape_capology_wages():
    """Scrape Oxford United wages from Capology"""
    
    url = "https://www.capology.com/club/oxford/salaries/"
    
    print("💰 CAPOLOGY WAGE SCRAPER")
    print("="*60)
    print(f"URL: {url}\n")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        
        print(f"✅ Connected (Status: {response.status_code})\n")
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find salary table
        table = soup.find('table')
        
        if not table:
            print("❌ No table found")
            return None
        
        print("📋 Parsing salary table...\n")
        
        players_data = []
        rows = table.find_all('tr')[1:]  # Skip header
        
        for row in rows:
            cols = row.find_all('td')
            
            if len(cols) >= 2:
                # Player name (first column)
                name = cols[0].get_text(strip=True)
                
                # Weekly wage (second column)
                wage_text = cols[1].get_text(strip=True)
                weekly_wage = parse_wage(wage_text)
                
                players_data.append({
                    'player_name': name,
                    'weekly_wage': weekly_wage
                })
                
                print(f"  {name:<30s} £{weekly_wage:>7,}/week")
        
        if players_data:
            df = pd.DataFrame(players_data)
            df.to_csv('oxford_capology_wages.csv', index=False)
            
            print(f"\n✅ Scraped {len(df)} players")
            print(f"📁 Saved: oxford_capology_wages.csv")
            print(f"\n💰 Total weekly: £{df['weekly_wage'].sum():,}")
            print(f"💰 Total annual: £{df['weekly_wage'].sum() * 52:,}")
            
            return df
        else:
            print("❌ No player data extracted")
            return None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def parse_wage(wage_str):
    """Parse wage string to integer"""
    # Remove all non-numeric except decimal points
    wage_str = re.sub(r'[^\d.]', '', wage_str)
    
    try:
        # Capology shows in thousands
        return int(float(wage_str) * 1000) if wage_str else 0
    except:
        return 0

if __name__ == "__main__":
    scrape_capology_wages()
