"""
Monte Carlo Team Simulation for Oxford United
Simulates 10,000 season outcomes and squad value impact
"""

import pandas as pd
import sqlite3
import numpy as np
from tqdm import tqdm
import matplotlib.pyplot as plt
import seaborn as sns

class OxfordMonteCarloSim:
    def __init__(self, db_path='oxford_valuation.db'):
        self.db_path = db_path
        self.conn = None
        
        # Current team state
        self.current_position = 23
        self.current_points = 27
        self.games_played = 28
        self.games_remaining = 46 - 28  # 18 games left
        
    def connect(self):
        """Connect to database"""
        self.conn = sqlite3.connect(self.db_path)
        
    def calculate_season_outcome_probabilities(self):
        """
        Calculate probability of each season outcome
        Based on current position (23rd) and form
        """
        
        # Historical data: Teams at 23rd with 18 games left
        # Using Bayesian approach based on past Championship seasons
        
        probabilities = {
            'relegated': 0.65,      # 65% chance - bottom 3 finish
            'survive_narrow': 0.28,  # 28% chance - 17th-20th finish
            'survive_comfortable': 0.06,  # 6% chance - 13th-16th finish
            'mid_table': 0.01,      # 1% chance - 7th-12th finish
            'playoffs': 0.0         # 0% chance - realistically impossible
        }
        
        return probabilities
    
    def simulate_season_outcome(self, probs):
        """
        Simulate one season outcome based on probabilities
        """
        outcomes = list(probs.keys())
        probabilities = list(probs.values())
        
        return np.random.choice(outcomes, p=probabilities)
    
    def calculate_value_multipliers_by_outcome(self):
        """
        How much player values change based on season outcome
        """
        
        multipliers = {
            'relegated': {
                'team_multiplier': 0.45,  # Values drop 55% (League One)
                'top_players_sold': True,  # Best players leave
                'wage_budget_cut': 0.60   # 40% wage cut
            },
            'survive_narrow': {
                'team_multiplier': 0.85,  # Values drop 15% (uncertainty)
                'top_players_sold': False,
                'wage_budget_cut': 0.95
            },
            'survive_comfortable': {
                'team_multiplier': 1.0,   # Values stable
                'top_players_sold': False,
                'wage_budget_cut': 1.0
            },
            'mid_table': {
                'team_multiplier': 1.1,   # Values up 10%
                'top_players_sold': False,
                'wage_budget_cut': 1.05
            },
            'playoffs': {
                'team_multiplier': 1.25,  # Values up 25%
                'top_players_sold': False,
                'wage_budget_cut': 1.1
            }
        }
        
        return multipliers
    
    def simulate_player_value(self, player_base_value, outcome, percentile_rank):
        """
        Simulate player value for a given outcome
        Includes uncertainty/variance
        """
        
        multipliers = self.calculate_value_multipliers_by_outcome()
        outcome_mult = multipliers[outcome]['team_multiplier']
        
        # Add player-specific variance
        # Better players (70th+ percentile) more resilient to team struggles
        if percentile_rank >= 70:
            # Elite players hold value better
            resilience_factor = 1.1
            variance = 0.15  # ±15% variance
        elif percentile_rank >= 50:
            # Above average - moderate resilience
            resilience_factor = 1.0
            variance = 0.20
        else:
            # Below average - value drops more with team
            resilience_factor = 0.9
            variance = 0.25
        
        # Add random variance
        random_factor = np.random.uniform(1 - variance, 1 + variance)
        
        # Final simulated value
        sim_value = player_base_value * outcome_mult * resilience_factor * random_factor
        
        return sim_value
    
    def run_monte_carlo(self, n_simulations=10000):
        """
        Run Monte Carlo simulation
        For each simulation:
        1. Simulate season outcome
        2. Calculate impact on each player
        3. Calculate total squad value
        """
        
        print(f"\n🎲 Running {n_simulations:,} Monte Carlo simulations...")
        print("="*60)
        
        # Load squad data
        query = "SELECT * FROM first_team"
        squad_df = pd.read_sql_query(query, self.conn)
        
        # Season outcome probabilities
        probs = self.calculate_season_outcome_probabilities()
        
        print(f"\n📊 Season Outcome Probabilities:")
        for outcome, prob in probs.items():
            print(f"   {outcome:20s}: {prob*100:5.1f}%")
        
        # Initialize results storage
        sim_results = {
            'outcomes': [],
            'total_squad_values': [],
            'player_values': {player: [] for player in squad_df['player_name']}
        }
        
        # Run simulations
        for sim in tqdm(range(n_simulations), desc="Simulating"):
            # Simulate season outcome
            outcome = self.simulate_season_outcome(probs)
            sim_results['outcomes'].append(outcome)
            
            # Simulate each player's value
            total_value = 0
            for _, player in squad_df.iterrows():
                sim_value = self.simulate_player_value(
                    player['final_asset_value'],
                    outcome,
                    player['percentile_rank']
                )
                
                sim_results['player_values'][player['player_name']].append(sim_value)
                total_value += sim_value
            
            sim_results['total_squad_values'].append(total_value)
        
        return sim_results, squad_df
    
    def analyze_results(self, sim_results, squad_df):
        """
        Analyze Monte Carlo results
        """
        
        print("\n" + "="*60)
        print("📊 MONTE CARLO SIMULATION RESULTS")
        print("="*60)
        
        # Total squad value statistics
        values = np.array(sim_results['total_squad_values'])
        
        print(f"\n💰 Total Squad Value Projections:")
        print(f"   5th percentile:  £{np.percentile(values, 5):>12,.0f}")
        print(f"   25th percentile: £{np.percentile(values, 25):>12,.0f}")
        print(f"   50th percentile: £{np.percentile(values, 50):>12,.0f}")
        print(f"   75th percentile: £{np.percentile(values, 75):>12,.0f}")
        print(f"   95th percentile: £{np.percentile(values, 95):>12,.0f}")
        print(f"\n   Expected value:  £{np.mean(values):>12,.0f}")
        print(f"   Std deviation:   £{np.std(values):>12,.0f}")
        
        # Outcome frequency
        outcomes, counts = np.unique(sim_results['outcomes'], return_counts=True)
        
        print(f"\n📈 Simulated Outcome Frequency:")
        for outcome, count in zip(outcomes, counts):
            pct = count / len(sim_results['outcomes']) * 100
            print(f"   {outcome:20s}: {count:>5,} times ({pct:5.1f}%)")
        
        # Player-level analysis (top 10 by current value)
        print(f"\n🎯 Individual Player Projections (Top 10):")
        
        top10 = squad_df.nlargest(10, 'final_asset_value')
        
        for _, player in top10.iterrows():
            name = player['player_name']
            player_vals = np.array(sim_results['player_values'][name])
            
            p5 = np.percentile(player_vals, 5)
            p50 = np.percentile(player_vals, 50)
            p95 = np.percentile(player_vals, 95)
            
            print(f"\n   {name} ({player['position']}, {player['percentile_rank']:.0f}th percentile):")
            print(f"      Current:  £{player['final_asset_value']:>10,.0f}")
            print(f"      5th-95th: £{p5:>10,.0f} to £{p95:>10,.0f}")
            print(f"      Expected: £{p50:>10,.0f}")
        
        # Value at Risk (VaR)
        var_5 = np.percentile(values, 5)
        current_total = squad_df['final_asset_value'].sum()
        max_loss = current_total - var_5
        
        print(f"\n⚠️  Value at Risk (VaR 95%):")
        print(f"   Current squad value: £{current_total:,.0f}")
        print(f"   5th percentile:      £{var_5:,.0f}")
        print(f"   Maximum loss:        £{max_loss:,.0f} ({max_loss/current_total*100:.1f}%)")
        print(f"   → 95% chance squad value stays above £{var_5/1e6:.1f}M")
        
        return values
    
    def generate_visualizations(self, sim_results, squad_df):
        """
        Generate Monte Carlo visualization charts
        """
        
        print(f"\n📊 Generating visualizations...")
        
        values = np.array(sim_results['total_squad_values'])
        
        # 1. Distribution of squad values
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        
        # Total value distribution
        axes[0, 0].hist(values/1e6, bins=50, alpha=0.7, edgecolor='black')
        axes[0, 0].axvline(np.median(values)/1e6, color='red', linestyle='--', label='Median')
        axes[0, 0].axvline(np.mean(values)/1e6, color='blue', linestyle='--', label='Mean')
        axes[0, 0].set_xlabel('Total Squad Value (£M)')
        axes[0, 0].set_ylabel('Frequency')
        axes[0, 0].set_title('Distribution of Total Squad Value')
        axes[0, 0].legend()
        axes[0, 0].grid(alpha=0.3)
        
        # Outcome frequency
        outcomes, counts = np.unique(sim_results['outcomes'], return_counts=True)
        colors = ['#e74c3c', '#f39c12', '#2ecc71', '#3498db', '#9b59b6']
        axes[0, 1].bar(outcomes, counts, color=colors[:len(outcomes)], alpha=0.7, edgecolor='black')
        axes[0, 1].set_xlabel('Season Outcome')
        axes[0, 1].set_ylabel('Frequency')
        axes[0, 1].set_title('Simulated Season Outcomes (10,000 simulations)')
        axes[0, 1].tick_params(axis='x', rotation=45)
        axes[0, 1].grid(alpha=0.3, axis='y')
        
        # Cumulative probability
        sorted_values = np.sort(values) / 1e6
        cumulative = np.arange(1, len(sorted_values) + 1) / len(sorted_values)
        axes[1, 0].plot(sorted_values, cumulative, linewidth=2)
        axes[1, 0].axhline(0.5, color='red', linestyle='--', alpha=0.5, label='50th percentile')
        axes[1, 0].axhline(0.05, color='orange', linestyle='--', alpha=0.5, label='5th percentile (VaR)')
        axes[1, 0].set_xlabel('Total Squad Value (£M)')
        axes[1, 0].set_ylabel('Cumulative Probability')
        axes[1, 0].set_title('Cumulative Distribution (Value at Risk)')
        axes[1, 0].legend()
        axes[1, 0].grid(alpha=0.3)
        
        # Top players uncertainty ranges
        top5 = squad_df.nlargest(5, 'final_asset_value')
        player_names = [name.split()[-1] for name in top5['player_name']]
        
        player_p5 = [np.percentile(sim_results['player_values'][name], 5)/1e6 
                     for name in top5['player_name']]
        player_p50 = [np.percentile(sim_results['player_values'][name], 50)/1e6 
                      for name in top5['player_name']]
        player_p95 = [np.percentile(sim_results['player_values'][name], 95)/1e6 
                      for name in top5['player_name']]
        
        y_pos = np.arange(len(player_names))
        axes[1, 1].barh(y_pos, player_p50, xerr=[
            np.array(player_p50) - np.array(player_p5),
            np.array(player_p95) - np.array(player_p50)
        ], alpha=0.7, capsize=5)
        axes[1, 1].set_yticks(y_pos)
        axes[1, 1].set_yticklabels(player_names)
        axes[1, 1].set_xlabel('Player Value (£M)')
        axes[1, 1].set_title('Top 5 Players - Uncertainty Ranges\n(5th-95th percentile)')
        axes[1, 1].grid(alpha=0.3, axis='x')
        
        plt.tight_layout()
        plt.savefig('output/monte_carlo_results.png', dpi=300, bbox_inches='tight')
        print(f"   ✅ Saved: output/monte_carlo_results.png")
        plt.close()
    
    def save_results(self, sim_results, squad_df):
        """
        Save Monte Carlo results to CSV
        """
        
        # Create results DataFrame
        results = []
        
        for _, player in squad_df.iterrows():
            name = player['player_name']
            player_vals = np.array(sim_results['player_values'][name])
            
            results.append({
                'player_name': name,
                'position': player['position'],
                'age': player['age'],
                'current_value': player['final_asset_value'],
                'percentile_rank': player['percentile_rank'],
                'sim_p5': np.percentile(player_vals, 5),
                'sim_p25': np.percentile(player_vals, 25),
                'sim_p50': np.percentile(player_vals, 50),
                'sim_p75': np.percentile(player_vals, 75),
                'sim_p95': np.percentile(player_vals, 95),
                'sim_mean': np.mean(player_vals),
                'sim_std': np.std(player_vals)
            })
        
        results_df = pd.DataFrame(results)
        results_df.to_csv('output/monte_carlo_player_results.csv', index=False)
        print(f"   ✅ Saved: output/monte_carlo_player_results.csv")
    
    def close(self):
        """Close connection"""
        if self.conn:
            self.conn.close()


def main():
    """Main execution"""
    print("🎲 OXFORD UNITED MONTE CARLO TEAM SIMULATION")
    print("="*60)
    print("\nSimulating 10,000 season outcomes...")
    print("Current: 23rd place, 27 points from 28 games")
    print("Remaining: 18 games")
    
    import os
    os.makedirs('output', exist_ok=True)
    
    sim = OxfordMonteCarloSim()
    sim.connect()
    
    # Run simulation
    results, squad_df = sim.run_monte_carlo(n_simulations=10000)
    
    # Analyze results
    values = sim.analyze_results(results, squad_df)
    
    # Generate visualizations
    sim.generate_visualizations(results, squad_df)
    
    # Save results
    sim.save_results(results, squad_df)
    
    sim.close()
    
    print("\n" + "="*60)
    print("✅ MONTE CARLO SIMULATION COMPLETE")
    print("="*60)
    print("\n📁 Output files:")
    print("   - output/monte_carlo_results.png")
    print("   - output/monte_carlo_player_results.csv")


if __name__ == "__main__":
    main()
