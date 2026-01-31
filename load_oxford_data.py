"""
Oxford United Data Loader
Loads squad data and calculates player valuations
"""

import pandas as pd
import sqlite3
from datetime import datetime, date
import numpy as np

class OxfordValuation:
    def __init__(self, db_path='oxford_valuation.db'):
        self.db_path = db_path
        self.conn = None
        self.params = {}
        
    def connect(self):
        """Connect to database and create schema"""
        self.conn = sqlite3.connect(self.db_path)
        
        # Execute schema
        with open('schema_oxford.sql', 'r') as f:
            schema = f.read()
            self.conn.executescript(schema)
        
        print(f"✅ Connected to {self.db_path}")
        
    def load_parameters(self):
        """Load model parameters from database"""
        query = "SELECT param_name, param_value FROM parameters"
        df = pd.read_sql_query(query, self.conn)
        self.params = dict(zip(df['param_name'], df['param_value']))
        print(f"✅ Loaded {len(self.params)} parameters")
        
    def calculate_age_factor(self, age):
        """
        Calculate age adjustment factor
        Peak at 27, improve 3% per year before, decline 5% after
        """
        peak_age = self.params['peak_age']
        
        if age < peak_age:
            # Improving (younger players)
            years_to_peak = peak_age - age
            factor = 1.0 + (years_to_peak * self.params['age_improvement_rate'])
        else:
            # Declining (older players)
            years_past_peak = age - peak_age
            factor = 1.0 - (years_past_peak * self.params['age_decline_rate'])
        
        # Don't let it go below 0.3 or above 1.3
        return max(0.3, min(1.3, factor))
    
    def calculate_injury_factor(self, total_injuries, muscle_injuries, ligament_injuries):
        """
        Calculate injury discount factor
        More injuries = lower value
        """
        base_risk = self.params['injury_baseline']
        
        # Muscle injuries are moderately serious
        muscle_risk = muscle_injuries * (self.params['muscle_injury_multiplier'] - 1) * base_risk
        
        # Ligament injuries are very serious
        ligament_risk = ligament_injuries * (self.params['ligament_injury_multiplier'] - 1) * base_risk
        
        # Total risk (capped at 80%)
        total_risk = min(0.8, base_risk + muscle_risk + ligament_risk)
        
        # Return discount factor (1 - risk)
        return 1.0 - total_risk
    
    def calculate_promotion_contribution(self, percentile_rank, position):
        """
        Calculate how much a player contributes to promotion chances
        Better players in key positions = higher value
        """
        # Position weights (attackers and creative midfielders most valuable)
        position_weights = {
            'FW': 1.2,
            'AM': 1.15,
            'MF': 1.0,
            'DM': 0.95,
            'DF': 0.9,
            'GK': 0.85
        }
        
        # Default to 1.0 if position not recognized
        weight = position_weights.get(position, 1.0)
        
        # Calculate contribution based on percentile
        # Top players (80%+) = big impact
        # Average players (40-60%) = modest impact
        # Below average (<40%) = minimal/negative impact
        
        if percentile_rank >= 80:
            contribution_pct = 0.15  # Top players add 15% to promotion odds
        elif percentile_rank >= 60:
            contribution_pct = 0.08
        elif percentile_rank >= 40:
            contribution_pct = 0.03
        else:
            contribution_pct = 0.0  # Below average players don't help promotion
        
        # Calculate value: contribution × promotion value × position weight
        promotion_value = self.params['promotion_value']
        contribution = contribution_pct * promotion_value * weight
        
        return contribution
    
    def calculate_years_remaining(self, contract_expiry):
        """Calculate years remaining on contract"""
        if pd.isna(contract_expiry):
            return 0
        
        if isinstance(contract_expiry, str):
            expiry = datetime.strptime(contract_expiry, '%Y-%m-%d').date()
        else:
            expiry = contract_expiry
        
        today = date.today()
        days_remaining = (expiry - today).days
        years_remaining = max(0, days_remaining / 365.25)
        
        return years_remaining
    
    def calculate_contract_value(self, weekly_wages, years_remaining):
        """Calculate total remaining contract value"""
        if pd.isna(weekly_wages) or years_remaining <= 0:
            return 0
        
        weeks_per_year = 52
        total_value = weekly_wages * weeks_per_year * years_remaining
        return total_value
    
    def load_squad_data(self, csv_path='oxford_squad.csv'):
        """
        Load squad data from CSV and calculate valuations
        """
        print(f"\nLoading squad data from {csv_path}...")
        
        try:
            df = pd.read_csv(csv_path)
            print(f"  Found {len(df)} players")
        except FileNotFoundError:
            print(f"❌ File not found: {csv_path}")
            print("Using template file instead...")
            csv_path = 'oxford_squad_TEMPLATE.csv'
            df = pd.read_csv(csv_path)
            print(f"  Loaded {len(df)} players from template")
        
        # Calculate derived fields
        print("  Calculating valuations...")
        
        # Years remaining and contract values
        df['years_remaining'] = df['contract_expiry'].apply(self.calculate_years_remaining)
        df['total_contract_value'] = df.apply(
            lambda x: self.calculate_contract_value(x['estimated_weekly_wages'], x['years_remaining']),
            axis=1
        )
        df['remaining_contract_value'] = df['total_contract_value']  # Same for now
        
        # Age adjustment
        df['age_adjusted_value'] = df.apply(
            lambda x: x['market_value_euros'] * self.calculate_age_factor(x['age']),
            axis=1
        )
        
        # Fill NaN injury values with 0
        if 'total_injuries' not in df.columns:
            df['total_injuries'] = 0
        if 'muscle_injuries' not in df.columns:
            df['muscle_injuries'] = 0
        if 'ligament_injuries' not in df.columns:
            df['ligament_injuries'] = 0
        if 'days_missed_24mo' not in df.columns:
            df['days_missed_24mo'] = 0
        
        df['total_injuries'] = df['total_injuries'].fillna(0)
        df['muscle_injuries'] = df['muscle_injuries'].fillna(0)
        df['ligament_injuries'] = df['ligament_injuries'].fillna(0)
        df['days_missed_24mo'] = df['days_missed_24mo'].fillna(0)
        
        # Injury adjustment
        df['injury_factor'] = df.apply(
            lambda x: self.calculate_injury_factor(
                x['total_injuries'],
                x['muscle_injuries'],
                x['ligament_injuries']
            ),
            axis=1
        )
        df['injury_adjusted_value'] = df['age_adjusted_value'] * df['injury_factor']
        
        # Promotion contribution
        df['promotion_contribution'] = df.apply(
            lambda x: self.calculate_promotion_contribution(x['percentile_rank'], x['position']),
            axis=1
        )
        
        # Contract liability (negative)
        df['contract_liability'] = -df['remaining_contract_value']
        
        # Final asset value
        df['final_asset_value'] = (
            df['injury_adjusted_value'] + 
            df['promotion_contribution'] + 
            df['contract_liability']
        )
        
        # Add timestamp
        df['last_updated'] = datetime.now()
        
        # Load into database
        print("  Loading into database...")
        df.to_sql('first_team', self.conn, if_exists='replace', index=False)
        
        print(f"✅ Loaded {len(df)} players into database")
        
        return df
    
    def load_injury_history(self, csv_path='oxford_united_injuries.csv'):
        """Load detailed injury history"""
        print(f"\nLoading injury history from {csv_path}...")
        
        try:
            df = pd.read_csv(csv_path)
            
            # Load into database
            df.to_sql('injury_history', self.conn, if_exists='replace', index=False)
            print(f"✅ Loaded {len(df)} injury records")
            
            # Update injury counts in first_team table
            self.update_injury_counts()
            
        except FileNotFoundError:
            print(f"⚠️  File not found: {csv_path}")
            print("Skipping injury history (using defaults)")
    
    def update_injury_counts(self):
        """Update injury counts in first_team from injury_history"""
        query = """
        UPDATE first_team
        SET 
            total_injuries = (
                SELECT COUNT(*) 
                FROM injury_history 
                WHERE injury_history.player_name = first_team.player_name
            ),
            days_missed_24mo = (
                SELECT COALESCE(SUM(days_out), 0)
                FROM injury_history
                WHERE injury_history.player_name = first_team.player_name
            ),
            muscle_injuries = (
                SELECT COUNT(*)
                FROM injury_history
                WHERE injury_history.player_name = first_team.player_name
                AND injury_type LIKE '%Muscle%'
            ),
            ligament_injuries = (
                SELECT COUNT(*)
                FROM injury_history
                WHERE injury_history.player_name = first_team.player_name
                AND injury_type LIKE '%Ligament%'
            )
        """
        self.conn.execute(query)
        self.conn.commit()
        print("  Updated injury counts in first_team table")
    
    def generate_summary_report(self):
        """Generate text summary report"""
        print("\n" + "="*60)
        print("OXFORD UNITED ASSET VALUATION SUMMARY")
        print("="*60)
        
        # Total asset value
        query = "SELECT SUM(final_asset_value) as total FROM first_team"
        total = pd.read_sql_query(query, self.conn)['total'][0]
        print(f"\n💰 Total Asset Value: £{total:,.0f}")
        
        # Market value vs asset value
        query = "SELECT SUM(market_value_euros) as market, SUM(remaining_contract_value) as contracts FROM first_team"
        values = pd.read_sql_query(query, self.conn)
        market_val = values['market'][0]
        contracts = values['contracts'][0]
        print(f"   Market Value: £{market_val:,.0f}")
        print(f"   Contract Liability: £{contracts:,.0f}")
        print(f"   Net Asset Value: £{total:,.0f}")
        
        # Top 5 assets
        print("\n🌟 Top 5 Assets:")
        top5 = pd.read_sql_query("""
            SELECT player_name, position, age, 
                   ROUND(final_asset_value, 0) as value,
                   percentile_rank,
                   total_injuries
            FROM first_team
            ORDER BY final_asset_value DESC
            LIMIT 5
        """, self.conn)
        
        for idx, row in top5.iterrows():
            print(f"   {idx+1}. {row['player_name']} ({row['position']}, {row['age']}) - "
                  f"£{row['value']:,.0f} ({row['percentile_rank']}th percentile, "
                  f"{row['total_injuries']} injuries)")
        
        # Worst contracts
        print("\n⚠️  Worst 3 Contracts:")
        worst3 = pd.read_sql_query("""
            SELECT player_name, position, age,
                   ROUND(final_asset_value, 0) as value,
                   ROUND(remaining_contract_value, 0) as contract
            FROM first_team
            ORDER BY final_asset_value ASC
            LIMIT 3
        """, self.conn)
        
        for idx, row in worst3.iterrows():
            print(f"   {idx+1}. {row['player_name']} ({row['position']}, {row['age']}) - "
                  f"£{row['value']:,.0f} (£{row['contract']:,.0f} owed)")
        
        # Position breakdown
        print("\n📊 Value by Position:")
        position_summary = pd.read_sql_query("""
            SELECT * FROM asset_summary
        """, self.conn)
        
        for _, row in position_summary.iterrows():
            print(f"   {row['position']}: £{row['total_asset_value']:,.0f} "
                  f"({row['player_count']} players, avg {row['avg_percentile']:.0f}th percentile)")
        
        # Injury impact
        print("\n🏥 Injury Impact:")
        injury_analysis = pd.read_sql_query("""
            SELECT * FROM injury_risk_analysis
        """, self.conn)
        
        for _, row in injury_analysis.iterrows():
            print(f"   {row['injury_category']}: £{row['avg_asset_value']:,.0f} avg "
                  f"({row['player_count']} players)")
        
        print("\n" + "="*60)
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            print(f"✅ Closed database connection")


def main():
    """Main execution"""
    print("🟦 OXFORD UNITED PLAYER VALUATION SYSTEM")
    print("="*60)
    
    # Initialize
    valuation = OxfordValuation()
    valuation.connect()
    valuation.load_parameters()
    
    # Load data
    squad_df = valuation.load_squad_data('oxford_squad.csv')
    valuation.load_injury_history('oxford_united_injuries.csv')
    
    # Generate report
    valuation.generate_summary_report()
    
    # Close
    valuation.close()
    
    print("\n✅ Setup complete!")
    print(f"\n📁 Database: oxford_valuation.db")
    print(f"📊 Players loaded: {len(squad_df)}")
    print(f"\n💡 Next steps:")
    print(f"   1. Run: python3 analysis_oxford.py")
    print(f"   2. Run: streamlit run streamlit_oxford_app.py")


if __name__ == "__main__":
    main()
