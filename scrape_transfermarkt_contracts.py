"""
TransferMarkt Contract Scraper - Oxford United
https://www.transfermarkt.com/oxford-united/startseite/verein/1237
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import re

def scrape_transfermarkt_contracts():
    """Scrape Oxford United contract data from TransferMarkt"""
    
    url = "https://www.transfermarkt.com/oxford-united/startseite/verein/1237"
    
    print("📅 TRANSFERMARKT CONTRACT SCRAPER")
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
        
        # Find squad table
        table = soup.find('table', {'class': 'items'})
        
        if not table:
            print("❌ No squad table found")
            return None
        
        print("📋 Parsing squad table...\n")
        
        players_data = []
        rows = table.find_all('tr', {'class': ['odd', 'even']})
        
        for row in rows:
            try:
                # Player name
                name_cell = row.find('td', {'class': 'hauptlink'})
                if not name_cell:
                    continue
                
                name_tag = name_cell.find('a')
                if not name_tag:
                    continue
                    
                player_name = name_tag.get_text(strip=True)
                
                # Get player page URL
                player_url = "https://www.transfermarkt.com" + name_tag['href']
                
                # Scrape individual player page for contract
                contract_date = scrape_player_contract(player_url, headers)
                
                # Market value from main table
                value_cell = row.find('td', {'class': 'rechts hauptlink'})
                market_value = parse_market_value(value_cell.get_text(strip=True)) if value_cell else 0
                
                players_data.append({
                    'player_name': player_name,
                    'contract_expiry': contract_date,
                    'market_value_euros': market_value
                })
                
                print(f"  {player_name:<30s} → {contract_date if contract_date else 'Unknown':<12s} €{market_value:>10,}")
                
            except Exception as e:
                continue
        
        if players_data:
            df = pd.DataFrame(players_data)
            df.to_csv('oxford_transfermarkt_contracts.csv', index=False)
            
            print(f"\n✅ Scraped {len(df)} players")
            print(f"📁 Saved: oxford_transfermarkt_contracts.csv")
            print(f"\n📊 Contracts found: {df['contract_expiry'].notna().sum()}/{len(df)}")
            
            return df
        else:
            print("❌ No player data extracted")
            return None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def scrape_player_contract(url, headers):
    """Scrape individual player page for contract expiry"""
    try:
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Look for contract expiry info
        spans = soup.find_all('span', string=re.compile('Contract expires:', re.I))
        
        for span in spans:
            # Find the date in the next sibling
            parent = span.parent
            if parent:
                date_text = parent.get_text()
                # Extract date pattern (e.g., "Jun 30, 2026")
                date_match = re.search(r'(\w{3}\s+\d{1,2},\s+\d{4})', date_text)
                if date_match:
                    return convert_date(date_match.group(1))
        
        return None
        
    except:
        return None

def convert_date(date_str):
    """Convert 'Jun 30, 2026' to '2026-06-30'"""
    from datetime import datetime
    try:
        dt = datetime.strptime(date_str, '%b %d, %Y')
        return dt.strftime('%Y-%m-%d')
    except:
        return None

def parse_market_value(value_str):
    """Parse market value string to euros"""
    value_str = value_str.strip().lower()
    
    if 'm' in value_str:
        num = re.findall(r'[\d.]+', value_str)
        if num:
            return int(float(num[0]) * 1_000_000)
    elif 'k' in value_str:
        num = re.findall(r'[\d.]+', value_str)
        if num:
            return int(float(num[0]) * 1_000)
    
    return 0

if __name__ == "__main__":
    scrape_transfermarkt_contracts()
