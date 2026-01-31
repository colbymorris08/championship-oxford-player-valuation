"""
TransferMarkt Scraper for Oxford United
Pulls market values, contract info, and transfer history
"""

import pandas as pd
import requests
from bs4 import BeautifulSoup
import time
import re

def scrape_transfermarkt_squad():
    """
    Scrape Oxford United market values and contract info from TransferMarkt
    """
    
    # Oxford United's TransferMarkt page
    base_url = "https://www.transfermarkt.com/oxford-united/startseite/verein/1237"
    
    print("Scraping Oxford United from TransferMarkt...")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    try:
        response = requests.get(base_url, headers=headers)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find the squad table
        # TransferMarkt structure: look for the responsive-table with player info
        players = []
        
        # Try to find player rows in the table
        rows = soup.find_all('tr', {'class': ['odd', 'even']})
        
        for row in rows:
            try:
                # Player name
                name_cell = row.find('td', {'class': 'hauptlink'})
                if not name_cell:
                    continue
                    
                player_name = name_cell.get_text(strip=True)
                
                # Position
                pos_cell = row.find('td', {'class': 'posrela'})
                position = pos_cell.get_text(strip=True) if pos_cell else ''
                
                # Market value
                value_cell = row.find('td', {'class': 'rechts hauptlink'})
                market_value = value_cell.get_text(strip=True) if value_cell else '0'
                
                # Parse market value (e.g., "€500k" or "€1.5m")
                market_value_euros = parse_market_value(market_value)
                
                players.append({
                    'player_name': player_name,
                    'position': position,
                    'market_value_euros': market_value_euros
                })
                
            except Exception as e:
                print(f"Error parsing row: {e}")
                continue
        
        if not players:
            print("❌ Could not find players in TransferMarkt page")
            print("This might be due to TransferMarkt's anti-scraping measures")
            print("Recommendation: Manually visit the page and copy data")
            return None
        
        df = pd.DataFrame(players)
        print(f"✅ Successfully scraped {len(df)} players from TransferMarkt")
        return df
        
    except Exception as e:
        print(f"❌ Error scraping TransferMarkt: {e}")
        return None


def parse_market_value(value_str):
    """
    Convert TransferMarkt value string to euros
    Examples: '€500k' -> 500000, '€1.5m' -> 1500000
    """
    value_str = value_str.strip()
    
    if not value_str or value_str == '-':
        return 0
    
    # Remove currency symbol
    value_str = value_str.replace('€', '').replace('£', '').replace('$', '')
    
    # Handle thousands (k)
    if 'k' in value_str.lower():
        return float(value_str.lower().replace('k', '')) * 1000
    
    # Handle millions (m)
    if 'm' in value_str.lower():
        return float(value_str.lower().replace('m', '')) * 1_000_000
    
    # Handle billions (just in case)
    if 'bn' in value_str.lower():
        return float(value_str.lower().replace('bn', '')) * 1_000_000_000
    
    # Plain number
    try:
        return float(value_str)
    except:
        return 0


def create_manual_template():
    """
    Create a template CSV for manual entry if scraping fails
    """
    
    template_data = {
        'player_name': [
            'Example Player 1',
            'Example Player 2',
            'Example Player 3'
        ],
        'market_value_euros': [500000, 1000000, 750000],
        'contract_expiry': ['2026-06-30', '2025-06-30', '2027-06-30'],
        'estimated_weekly_wages': [5000, 8000, 6000],
        'transfer_fee_paid': [0, 500000, 0]
    }
    
    df = pd.DataFrame(template_data)
    df.to_csv('oxford_transfermarkt_TEMPLATE.csv', index=False)
    
    print("\n📝 Created template: oxford_transfermarkt_TEMPLATE.csv")
    print("Fill this in manually with data from:")
    print("  - TransferMarkt: https://www.transfermarkt.com/oxford-united/startseite/verein/1237")
    print("  - Capology wages: https://www.capology.com/club/oxford-united/salaries/")


def scrape_injury_history():
    """
    Scrape injury history from TransferMarkt
    """
    
    injury_url = "https://www.transfermarkt.com/oxford-united/verletzungen/verein/1237"
    
    print("\nScraping injury history...")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    try:
        time.sleep(2)  # Rate limiting
        response = requests.get(injury_url, headers=headers)
        
        injuries = []
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # This is highly dependent on TransferMarkt's structure
        # May need adjustment
        rows = soup.find_all('tr', {'class': ['odd', 'even']})
        
        for row in rows:
            cells = row.find_all('td')
            if len(cells) >= 5:
                try:
                    player_name = cells[0].get_text(strip=True)
                    injury_type = cells[2].get_text(strip=True)
                    from_date = cells[3].get_text(strip=True)
                    to_date = cells[4].get_text(strip=True)
                    days_out = cells[5].get_text(strip=True) if len(cells) > 5 else ''
                    
                    injuries.append({
                        'player_name': player_name,
                        'injury_type': injury_type,
                        'injury_date': from_date,
                        'return_date': to_date,
                        'days_out': days_out
                    })
                except:
                    continue
        
        if injuries:
            df = pd.DataFrame(injuries)
            df.to_csv('oxford_united_injuries.csv', index=False)
            print(f"✅ Saved {len(df)} injury records")
            return df
        else:
            print("⚠️  No injury data found (or scraping blocked)")
            return None
            
    except Exception as e:
        print(f"❌ Error scraping injuries: {e}")
        return None


if __name__ == "__main__":
    # Try to scrape TransferMarkt
    transfermarkt_df = scrape_transfermarkt_squad()
    
    if transfermarkt_df is not None:
        transfermarkt_df.to_csv('oxford_transfermarkt_values.csv', index=False)
        print(f"\n✅ Saved market values to oxford_transfermarkt_values.csv")
    else:
        print("\n⚠️  TransferMarkt scraping failed (likely blocked)")
        print("Creating manual template instead...")
        create_manual_template()
        
    # Try to scrape injuries
    scrape_injury_history()
    
    print("\n" + "="*60)
    print("NEXT STEPS:")
    print("="*60)
    print("\n1. If scraping failed, manually fill in these CSVs:")
    print("   - oxford_transfermarkt_TEMPLATE.csv")
    print("\n2. Data sources:")
    print("   📊 Market Values: https://www.transfermarkt.com/oxford-united/startseite/verein/1237")
    print("   💰 Wages: https://www.capology.com/club/oxford-united/salaries/")
    print("   🏥 Injuries: https://www.transfermarkt.com/oxford-united/verletzungen/verein/1237")
    print("\n3. Then run: python3 merge_oxford_data.py")
