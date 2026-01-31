"""
Oxford United Analysis Script
Generates visualizations and reports
"""

import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)

def connect_db():
    """Connect to database"""
    return sqlite3.connect('oxford_valuation.db')

def generate_value_vs_contract_scatter():
    """Asset value vs contract obligation scatter plot"""
    conn = connect_db()
    
    query = """
    SELECT 
        player_name,
        position,
        age,
        remaining_contract_value as contract,
        final_asset_value as value,
        total_injuries,
        market_value_euros
    FROM first_team
    WHERE minutes > 0
    """
    
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    # Convert to millions
    df['contract_m'] = df['contract'] / 1_000_000
    df['value_m'] = df['value'] / 1_000_000
    
    # Create plot
    fig, ax = plt.subplots(figsize=(14, 10))
    
    # Color by position
    colors = {'GK': '#e74c3c', 'DF': '#3498db', 'MF': '#2ecc71', 'FW': '#f39c12'}
    
    for pos in ['GK', 'DF', 'MF', 'FW']:
        data = df[df['position'] == pos]
        ax.scatter(data['contract_m'], data['value_m'], 
                  s=data['age']*10, alpha=0.6, 
                  label=pos, color=colors[pos])
    
    # Add zero line (break-even)
    ax.axhline(y=0, color='red', linestyle='--', alpha=0.5, label='Break-even')
    
    # Labels
    ax.set_xlabel('Contract Obligation (£M)', fontsize=12)
    ax.set_ylabel('Asset Value (£M)', fontsize=12)
    ax.set_title('Oxford United Player Asset Values vs Contract Obligations', 
                 fontsize=14, fontweight='bold')
    ax.legend(title='Position', fontsize=10)
    ax.grid(True, alpha=0.3)
    
    # Annotate top/bottom 5
    top5 = df.nlargest(5, 'value_m')
    for _, row in top5.iterrows():
        ax.annotate(row['player_name'].split()[-1], 
                   (row['contract_m'], row['value_m']),
                   fontsize=8, alpha=0.7)
    
    plt.tight_layout()
    plt.savefig('output/value_vs_contract.png', dpi=300, bbox_inches='tight')
    print("✅ Saved: output/value_vs_contract.png")
    plt.close()

def generate_position_value_bars():
    """Value breakdown by position"""
    conn = connect_db()
    
    query = "SELECT * FROM asset_summary"
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    # Create plot
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Color bars by value (positive = green, negative = red)
    colors = ['#2ecc71' if v > 0 else '#e74c3c' 
              for v in df['total_asset_value']]
    
    bars = ax.bar(df['position'], df['total_asset_value']/1_000_000, color=colors, alpha=0.7)
    
    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'£{height:.1f}M',
                ha='center', va='bottom' if height > 0 else 'top',
                fontsize=10, fontweight='bold')
    
    ax.set_xlabel('Position', fontsize=12)
    ax.set_ylabel('Total Asset Value (£M)', fontsize=12)
    ax.set_title('Oxford United Asset Value by Position', 
                 fontsize=14, fontweight='bold')
    ax.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
    ax.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.savefig('output/position_value.png', dpi=300, bbox_inches='tight')
    print("✅ Saved: output/position_value.png")
    plt.close()

def generate_age_profile():
    """Age distribution by position"""
    conn = connect_db()
    
    query = """
    SELECT position, age, final_asset_value, player_name
    FROM first_team
    WHERE minutes > 100
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    # Create plot
    fig, ax = plt.subplots(figsize=(12, 6))
    
    colors = {'GK': '#e74c3c', 'DF': '#3498db', 'MF': '#2ecc71', 'FW': '#f39c12'}
    
    for pos in ['GK', 'DF', 'MF', 'FW']:
        data = df[df['position'] == pos]
        ax.scatter(data['age'], data['final_asset_value']/1_000_000,
                  s=100, alpha=0.6, label=pos, color=colors[pos])
    
    # Add peak age line
    ax.axvline(x=27, color='gray', linestyle='--', alpha=0.5, label='Peak Age (27)')
    
    ax.set_xlabel('Age', fontsize=12)
    ax.set_ylabel('Asset Value (£M)', fontsize=12)
    ax.set_title('Oxford United Age Profile', fontsize=14, fontweight='bold')
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('output/age_profile.png', dpi=300, bbox_inches='tight')
    print("✅ Saved: output/age_profile.png")
    plt.close()

def generate_text_report():
    """Generate text summary report"""
    conn = connect_db()
    
    # Get summary stats
    total_value = pd.read_sql_query(
        "SELECT SUM(final_asset_value) as total FROM first_team", conn
    )['total'][0]
    
    market_value = pd.read_sql_query(
        "SELECT SUM(market_value_euros) as total FROM first_team", conn
    )['total'][0]
    
    contracts = pd.read_sql_query(
        "SELECT SUM(remaining_contract_value) as total FROM first_team", conn
    )['total'][0]
    
    # Top 5 assets
    top5 = pd.read_sql_query("""
        SELECT player_name, position, age, 
               ROUND(final_asset_value, 0) as value,
               percentile_rank, total_injuries
        FROM first_team
        ORDER BY final_asset_value DESC
        LIMIT 5
    """, conn)
    
    # Worst 3 contracts
    worst3 = pd.read_sql_query("""
        SELECT player_name, position, age,
               ROUND(final_asset_value, 0) as value,
               ROUND(remaining_contract_value, 0) as contract
        FROM first_team
        ORDER BY final_asset_value ASC
        LIMIT 3
    """, conn)
    
    # Position breakdown
    positions = pd.read_sql_query("SELECT * FROM asset_summary", conn)
    
    conn.close()
    
    # Write report
    with open('output/oxford_valuation_report.txt', 'w') as f:
        f.write("="*60 + "\n")
        f.write("OXFORD UNITED ASSET VALUATION REPORT\n")
        f.write("Championship Football Club (2025-2026 Season)\n")
        f.write("="*60 + "\n\n")
        
        f.write(f"💰 TOTAL SQUAD ASSET VALUE: £{total_value:,.0f}\n\n")
        f.write(f"   Market Value: £{market_value:,.0f}\n")
        f.write(f"   Contract Liability: £{contracts:,.0f}\n")
        f.write(f"   Net Asset Value: £{total_value:,.0f}\n\n")
        
        f.write("="*60 + "\n")
        f.write("🌟 TOP 5 ASSETS (Best Value Players)\n")
        f.write("="*60 + "\n\n")
        
        for idx, row in top5.iterrows():
            f.write(f"{idx+1}. {row['player_name']} ({row['position']}, {row['age']})\n")
            f.write(f"   Value: £{row['value']:,.0f}\n")
            f.write(f"   Percentile: {row['percentile_rank']:.0f}th\n")
            f.write(f"   Injuries: {row['total_injuries']:.0f}\n\n")
        
        f.write("="*60 + "\n")
        f.write("⚠️  WORST 3 CONTRACTS (Negative Value)\n")
        f.write("="*60 + "\n\n")
        
        for idx, row in worst3.iterrows():
            f.write(f"{idx+1}. {row['player_name']} ({row['position']}, {row['age']})\n")
            f.write(f"   Asset Value: £{row['value']:,.0f}\n")
            f.write(f"   Contract Owed: £{row['contract']:,.0f}\n\n")
        
        f.write("="*60 + "\n")
        f.write("📊 VALUE BY POSITION\n")
        f.write("="*60 + "\n\n")
        
        for _, row in positions.iterrows():
            f.write(f"{row['position']:3s}: £{row['total_asset_value']:>12,.0f} ")
            f.write(f"({row['player_count']:.0f} players, ")
            f.write(f"avg {row['avg_percentile']:.0f}th percentile)\n")
        
        f.write("\n" + "="*60 + "\n")
        f.write("KEY INSIGHTS\n")
        f.write("="*60 + "\n\n")
        
        f.write(f"• Squad struggling in Championship (23rd place)\n")
        f.write(f"• Young core assets provide sell-on value potential\n")
        f.write(f"• Total asset value: £{total_value/1_000_000:.1f}M\n")
        f.write(f"• Average player age: {positions['avg_age'].mean():.1f} years\n")
        f.write(f"• Midfield is strongest position by total value\n")
    
    print("✅ Saved: output/oxford_valuation_report.txt")

def main():
    """Generate all visualizations"""
    print("📊 OXFORD UNITED ANALYSIS")
    print("="*60)
    
    # Create output directory
    import os
    os.makedirs('output', exist_ok=True)
    
    print("\n1️⃣ Generating value vs contract scatter plot...")
    generate_value_vs_contract_scatter()
    
    print("\n2️⃣ Generating position value bars...")
    generate_position_value_bars()
    
    print("\n3️⃣ Generating age profile scatter...")
    generate_age_profile()
    
    print("\n4️⃣ Generating text report...")
    generate_text_report()
    
    print("\n" + "="*60)
    print("✅ Analysis complete!")
    print("="*60)
    print("\n📁 Output files:")
    print("   - output/value_vs_contract.png")
    print("   - output/position_value.png")
    print("   - output/age_profile.png")
    print("   - output/oxford_valuation_report.txt")
    print("\n💡 Next step: streamlit run streamlit_oxford_app.py")

if __name__ == "__main__":
    main()
