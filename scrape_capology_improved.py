"""
Improved Capology Scraper with Debugging
https://www.capology.com/club/oxford/salaries/
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import re

def scrape_capology_wages():
    """Scrape Oxford United wages from Capology"""
    
    url = "https://www.capology.com/club/oxford/salaries/"
    
    print("💰 CAPOLOGY WAGE SCRAPER (IMPROVED)")
    print("="*60)
    print(f"URL: {url}\n")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        
        print(f"✅ Connected (Status: {response.status_code})\n")
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Debug: Find all tables
        tables = soup.find_all('table')
        print(f"📋 Found {len(tables)} table(s)\n")
        
        if not tables:
            print("❌ No tables found on page")
            print("\n💡 Trying to find player data in other formats...")
            
            # Try to find player names and wages in divs/spans
            player_divs = soup.find_all(['div', 'tr'], class_=re.compile('player|salary|wage', re.I))
            print(f"Found {len(player_divs)} potential player elements")
            
            if len(player_divs) > 0:
                print("\n📊 First few elements:")
                for i, div in enumerate(player_divs[:5]):
                    print(f"  {i+1}. {div.get_text(strip=True)[:100]}")
            
            manual_instructions()
            return None
        
        # Try each table
        for idx, table in enumerate(tables):
            print(f"\n🔍 Analyzing Table {idx + 1}:")
            
            # Get headers
            headers_row = table.find('tr')
            if headers_row:
                headers = [th.get_text(strip=True) for th in headers_row.find_all(['th', 'td'])]
                print(f"   Headers: {headers}")
            
            # Get rows
            rows = table.find_all('tr')
            print(f"   Rows: {len(rows)}")
            
            # Try to parse data
            players_data = []
            
            for row in rows[1:]:  # Skip header
                cols = row.find_all('td')
                
                if len(cols) >= 2:
                    # First column usually has player name
                    name_cell = cols[0]
                    name = name_cell.get_text(strip=True)
                    
                    # Look for wage in any column
                    wage = 0
                    for col in cols:
                        text = col.get_text(strip=True)
                        # Look for patterns like "£5,000" or "5k"
                        if '£' in text or 'k' in text.lower() or re.search(r'\d+,?\d*', text):
                            parsed_wage = parse_wage(text)
                            if parsed_wage > 0:
                                wage = parsed_wage
                                break
                    
                    if name and len(name) > 2 and wage > 0:
                        players_data.append({
                            'player_name': name,
                            'weekly_wage': wage
                        })
                        print(f"   ✅ {name:<30s} £{wage:>7,}/week")
            
            if players_data:
                df = pd.DataFrame(players_data)
                df.to_csv('oxford_capology_wages.csv', index=False)
                
                print(f"\n✅ Successfully scraped {len(df)} players")
                print(f"📁 Saved: oxford_capology_wages.csv")
                print(f"\n💰 Total weekly: £{df['weekly_wage'].sum():,}")
                print(f"💰 Total annual: £{df['weekly_wage'].sum() * 52:,}")
                
                return df
        
        print("\n❌ Could not find player wage data in any table")
        manual_instructions()
        return None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        manual_instructions()
        return None

def parse_wage(wage_str):
    """Parse wage string to integer"""
    wage_str = wage_str.strip().upper()
    
    # Remove currency symbols
    wage_str = re.sub(r'[£$€,\s]', '', wage_str)
    
    # Handle "K" notation (thousands)
    if 'K' in wage_str:
        num = re.findall(r'[\d.]+', wage_str)
        if num:
            return int(float(num[0]) * 1000)
    
    # Handle "M" notation (millions) - convert to weekly
    if 'M' in wage_str:
        num = re.findall(r'[\d.]+', wage_str)
        if num:
            annual = int(float(num[0]) * 1_000_000)
            return int(annual / 52)  # Convert to weekly
    
    # Try direct number
    num = re.findall(r'\d+', wage_str)
    if num:
        return int(num[0])
    
    return 0

def manual_instructions():
    """Print manual extraction instructions"""
    
    print("\n" + "="*60)
    print("📝 MANUAL DATA COLLECTION REQUIRED")
    print("="*60)
    
    print("""
Capology has anti-scraping protection or dynamic content.

MANUAL COLLECTION METHOD (5 minutes):

1. Visit: https://www.capology.com/club/oxford/salaries/

2. You should see a table with players and wages

3. Select the entire table:
   - Click at top-left of table
   - Drag to bottom-right
   - Or Cmd+A to select all

4. Copy (Cmd+C)

5. Open Excel or Google Sheets

6. Paste (Cmd+V)

7. Clean up the data:
   - Keep only: Player Name | Weekly Wage columns
   - Remove any empty rows
   - Make sure weekly wage is just the number (e.g., 5000 not £5,000)

8. Save as CSV:
   File → Save As → oxford_capology_wages.csv
   
9. Move to project folder:
   mv ~/Downloads/oxford_capology_wages.csv ~/oxford_united_valuation/

10. Continue with: python3 scrape_transfermarkt_contracts.py

EXPECTED FORMAT:
player_name,weekly_wage
Cameron Brannagan,10000
Will Lankshear,8000
...

If wages are shown as annual, divide by 52 to get weekly.
""")

if __name__ == "__main__":
    result = scrape_capology_wages()
    
    if result is None:
        print("\n💡 TIP: Capology data is optional!")
        print("If you can't get it, the merge script will estimate wages")
        print("based on player minutes and performance.")
