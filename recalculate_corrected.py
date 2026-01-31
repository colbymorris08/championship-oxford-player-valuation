"""
CORRECTED Oxford United Valuation Model
Fixes issues with unrealistic positive values
"""

import pandas as pd
import sqlite3
from datetime import datetime, date
import numpy as np

class OxfordValuationCorrected:
    def __init__(self, db_path='oxford_valuation.db'):
        self.db_path = db_path
        self.conn = None
        self.params = {}
        
        # Team context (CRITICAL!)
        self.team_position = 23  # Current league position
        self.team_points_per_game = 0.96  # From 6-9-13 record
        self.goal_difference = -9
        
    def connect(self):
        """Connect to database"""
        self.conn = sqlite3.connect(self.db_path)
        print(f"✅ Connected to {self.db_path}")
        
    def load_parameters(self):
        """Load model parameters"""
        query = "SELECT param_name, param_value FROM parameters"
        df = pd.read_sql_query(query, self.conn)
        self.params = dict(zip(df['param_name'], df['param_value']))
        print(f"✅ Loaded {len(self.params)} parameters")
        
    def calculate_age_factor(self, age):
        """Age adjustment - same as before"""
        peak_age = self.params['peak_age']
        
        if age < peak_age:
            years_to_peak = peak_age - age
            factor = 1.0 + (years_to_peak * self.params['age_improvement_rate'])
        else:
            years_past_peak = age - peak_age
            factor = 1.0 - (years_past_peak * self.params['age_decline_rate'])
        
        return max(0.3, min(1.3, factor))
    
    def calculate_performance_multiplier(self, percentile_rank, position):
        """
        FIXED: Relative to Championship average
        50th percentile = 1.0 (no bonus, no penalty)
        Above 50th = premium
        Below 50th = discount
        """
        
        # Position-specific baseline adjustments
        position_scarcity = {
            'GK': 0.95,  # Less valuable (only need 1-2)
            'DF': 1.0,   # Standard
            'MF': 1.05,  # Slightly more valuable (need more)
            'FW': 1.1    # Most valuable (goals win games)
        }
        
        base_multiplier = position_scarcity.get(position, 1.0)
        
        # Percentile-based adjustment (exponential curve)
        if percentile_rank >= 90:
            # Elite (top 10%) - massive premium
            performance_factor = 1.8
        elif percentile_rank >= 70:
            # Very good (top 30%) - significant premium
            performance_factor = 1.4
        elif percentile_rank >= 50:
            # Above average (50th-70th) - moderate premium
            performance_factor = 1.0 + (percentile_rank - 50) * 0.02
        elif percentile_rank >= 30:
            # Below average (30th-50th) - moderate discount
            performance_factor = 0.7 + (percentile_rank - 30) * 0.015
        else:
            # Poor (bottom 30%) - heavy discount
            performance_factor = 0.4 + (percentile_rank * 0.01)
        
        return base_multiplier * performance_factor
    
    def calculate_team_context_multiplier(self):
        """
        CRITICAL FIX: Team in relegation zone
        23rd place = values DROP significantly
        """
        
        # League position impact
        if self.team_position >= 23:
            # Relegation zone (bottom 3)
            position_factor = 0.6  # 40% discount (panic selling, relegation risk)
        elif self.team_position >= 20:
            # Danger zone (20th-22nd)
            position_factor = 0.75  # 25% discount
        elif self.team_position >= 17:
            # Lower mid-table (safe but not attractive)
            position_factor = 0.9
        elif self.team_position >= 7:
            # Mid-table
            position_factor = 1.0
        elif self.team_position >= 3:
            # Playoff contention
            position_factor = 1.15
        else:
            # Promotion favorites (top 2)
            position_factor = 1.3
        
        # Points per game adjustment
        if self.team_points_per_game < 1.0:
            ppg_factor = 0.95  # Additional discount for poor form
        elif self.team_points_per_game < 1.3:
            ppg_factor = 1.0
        else:
            ppg_factor = 1.05
        
        return position_factor * ppg_factor
    
    def calculate_contract_liability(self, weekly_wages, contract_expiry):
        """
        Calculate remaining contract value
        FIXED: Now properly subtracts from value
        """
        if pd.isna(weekly_wages) or weekly_wages == 0:
            return 0
        
        if pd.isna(contract_expiry):
            # Assume 2 years remaining if unknown
            years_remaining = 2.0
        else:
            if isinstance(contract_expiry, str):
                expiry = datetime.strptime(contract_expiry, '%Y-%m-%d').date()
            else:
                expiry = contract_expiry
            
            today = date.today()
            days_remaining = (expiry - today).days
            years_remaining = max(0, days_remaining / 365.25)
        
        # Total liability
        weeks_per_year = 52
        total_liability = weekly_wages * weeks_per_year * years_remaining
        
        return total_liability
    
    def calculate_player_value(self, player):
        """
        CORRECTED VALUATION FORMULA
        
        Value = (Market Value × Age Factor × Performance Multiplier × Team Context) 
                - Contract Liability
        """
        
        # Base market value (from TransferMarkt)
        market_value = player['market_value_euros']
        
        if market_value == 0:
            # If no market value, estimate from performance
            market_value = self.estimate_market_value(player)
        
        # Age adjustment
        age_factor = self.calculate_age_factor(player['age'])
        
        # Performance multiplier (relative to Championship avg)
        performance_mult = self.calculate_performance_multiplier(
            player['percentile_rank'],
            player['position']
        )
        
        # Team context (CRITICAL - relegation discount)
        team_context = self.calculate_team_context_multiplier()
        
        # Injury discount
        injury_factor = self.calculate_injury_factor(player)
        
        # Calculate adjusted value
        adjusted_value = (
            market_value * 
            age_factor * 
            performance_mult * 
            team_context * 
            injury_factor
        )
        
        # Contract liability (SUBTRACT from value)
        contract_liability = self.calculate_contract_liability(
            player['estimated_weekly_wages'],
            player['contract_expiry']
        )
        
        # Final asset value
        final_value = adjusted_value - contract_liability
        
        return {
            'market_value': market_value,
            'age_factor': age_factor,
            'performance_multiplier': performance_mult,
            'team_context_multiplier': team_context,
            'injury_factor': injury_factor,
            'adjusted_value': adjusted_value,
            'contract_liability': contract_liability,
            'final_asset_value': final_value
        }
    
    def calculate_injury_factor(self, player):
        """Injury discount factor"""
        total_injuries = player.get('total_injuries', 0)
        muscle_injuries = player.get('muscle_injuries', 0)
        ligament_injuries = player.get('ligament_injuries', 0)
        
        base_risk = 0.10
        muscle_risk = muscle_injuries * 0.05
        ligament_risk = ligament_injuries * 0.10
        
        total_risk = min(0.8, base_risk + muscle_risk + ligament_risk)
        return 1.0 - total_risk
    
    def estimate_market_value(self, player):
        """Estimate market value if missing"""
        base_values = {
            'GK': 500000,
            'DF': 800000,
            'MF': 1000000,
            'FW': 1200000
        }
        
        base = base_values.get(player['position'], 800000)
        
        # Adjust for performance
        if player['minutes'] > 1500:
            if player['goals'] > 5 or player['assists'] > 5:
                return base * 2.5
            elif player['goals'] > 2 or player['assists'] > 2:
                return base * 1.5
            else:
                return base
        elif player['minutes'] > 500:
            return base * 0.8
        else:
            return base * 0.5
    
    def recalculate_squad(self):
        """Recalculate all player values with corrected model"""
        print("\n🔧 RECALCULATING WITH CORRECTED MODEL")
        print("="*60)
        
        # Load current squad
        query = "SELECT * FROM first_team"
        df = pd.read_sql_query(query, self.conn)
        
        print(f"\n📊 Team Context:")
        print(f"   League Position: {self.team_position}rd (RELEGATION ZONE)")
        print(f"   Points/Game: {self.team_points_per_game:.2f}")
        print(f"   Team Multiplier: {self.calculate_team_context_multiplier():.2f}x")
        print(f"   → All values reduced by {(1-self.calculate_team_context_multiplier())*100:.0f}%")
        
        print(f"\n🔄 Recalculating {len(df)} players...")
        
        # Recalculate each player
        for idx, player in df.iterrows():
            values = self.calculate_player_value(player)
            
            # Update dataframe
            for key, val in values.items():
                if key in df.columns:
                    df.at[idx, key] = val
        
        # Update database
        df.to_sql('first_team', self.conn, if_exists='replace', index=False)
        self.conn.commit()
        
        print(f"✅ Recalculation complete!")
        
        return df
    
    def generate_corrected_summary(self):
        """Generate summary with corrected values"""
        query = "SELECT SUM(final_asset_value) as total FROM first_team"
        total = pd.read_sql_query(query, self.conn)['total'][0]
        
        print("\n" + "="*60)
        print("CORRECTED OXFORD UNITED VALUATION")
        print("="*60)
        print(f"\n💰 Total Squad Value: £{total:,.0f}")
        
        # Distribution
        query = """
        SELECT 
            COUNT(*) as players,
            SUM(CASE WHEN final_asset_value > 0 THEN 1 ELSE 0 END) as positive,
            SUM(CASE WHEN final_asset_value < 0 THEN 1 ELSE 0 END) as negative
        FROM first_team
        """
        dist = pd.read_sql_query(query, self.conn)
        
        print(f"\n📊 Value Distribution:")
        print(f"   Positive value: {dist['positive'][0]} players")
        print(f"   Negative value: {dist['negative'][0]} players")
        
        # Top 5
        print(f"\n🌟 Top 5 Assets:")
        top5 = pd.read_sql_query("""
            SELECT player_name, position, age, 
                   ROUND(final_asset_value, 0) as value,
                   percentile_rank
            FROM first_team
            ORDER BY final_asset_value DESC
            LIMIT 5
        """, self.conn)
        
        for idx, row in top5.iterrows():
            print(f"   {idx+1}. {row['player_name']} ({row['position']}, {row['age']}) - "
                  f"£{row['value']:,.0f} ({row['percentile_rank']:.0f}th percentile)")
        
        # Bottom 5
        print(f"\n⚠️  Bottom 5 (Worst Values):")
        bottom5 = pd.read_sql_query("""
            SELECT player_name, position, age,
                   ROUND(final_asset_value, 0) as value,
                   percentile_rank
            FROM first_team
            ORDER BY final_asset_value ASC
            LIMIT 5
        """, self.conn)
        
        for idx, row in bottom5.iterrows():
            print(f"   {idx+1}. {row['player_name']} ({row['position']}, {row['age']}) - "
                  f"£{row['value']:,.0f} ({row['percentile_rank']:.0f}th percentile)")
    
    def close(self):
        """Close connection"""
        if self.conn:
            self.conn.close()


def main():
    """Main execution"""
    print("🔧 OXFORD UNITED CORRECTED VALUATION")
    print("="*60)
    
    valuation = OxfordValuationCorrected()
    valuation.connect()
    valuation.load_parameters()
    
    # Recalculate with corrected model
    df = valuation.recalculate_squad()
    
    # Generate summary
    valuation.generate_corrected_summary()
    
    valuation.close()
    
    print("\n" + "="*60)
    print("✅ CORRECTED VALUATION COMPLETE")
    print("="*60)
    print("\n💡 Next steps:")
    print("   1. Update percentile_rank in oxford_squad.csv")
    print("   2. Update estimated_weekly_wages")
    print("   3. Update contract_expiry dates")
    print("   4. Re-run: python3 recalculate_corrected.py")
    print("   5. Then: python3 monte_carlo_team.py")


if __name__ == "__main__":
    main()
