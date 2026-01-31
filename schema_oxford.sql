-- Oxford United Player Valuation System Database Schema
-- Championship soccer adaptation of Angels baseball valuation

-- Model parameters table
CREATE TABLE IF NOT EXISTS parameters (
    param_name TEXT PRIMARY KEY,
    param_value REAL NOT NULL,
    description TEXT
);

-- Insert default parameters
INSERT OR REPLACE INTO parameters VALUES
    ('peak_age', 27, 'Peak performance age for soccer players'),
    ('age_improvement_rate', 0.03, 'Annual improvement rate before peak (3% per year)'),
    ('age_decline_rate', 0.05, 'Annual decline rate after peak (5% per year)'),
    ('discount_rate', 0.08, 'NPV discount rate (8% for soccer vs 5% for baseball due to higher risk)'),
    ('injury_baseline', 0.10, 'Baseline injury risk (10% games missed)'),
    ('muscle_injury_multiplier', 1.5, 'Multiplier for muscle injury history'),
    ('ligament_injury_multiplier', 2.0, 'Multiplier for ligament injury history'),
    ('promotion_value', 170000000, 'EPL promotion financial value (£170M)'),
    ('relegation_cost', 50000000, 'League One relegation cost (£50M)'),
    ('resale_probability', 0.60, 'Probability of selling player before contract ends'),
    ('championship_avg_percentile', 50, 'Average Championship player percentile rank');

-- First team players table
CREATE TABLE IF NOT EXISTS first_team (
    player_id INTEGER PRIMARY KEY AUTOINCREMENT,
    player_name TEXT NOT NULL UNIQUE,
    position TEXT,
    age REAL,
    nationality TEXT,
    
    -- Performance stats
    appearances INTEGER DEFAULT 0,
    minutes INTEGER DEFAULT 0,
    goals INTEGER DEFAULT 0,
    assists INTEGER DEFAULT 0,
    goals_per90 REAL DEFAULT 0,
    assists_per90 REAL DEFAULT 0,
    xg_per90 REAL DEFAULT 0,
    xa_per90 REAL DEFAULT 0,
    percentile_rank REAL DEFAULT 50,
    
    -- Financial data
    market_value_euros REAL DEFAULT 0,
    transfer_fee_paid REAL DEFAULT 0,
    contract_start DATE,
    contract_expiry DATE,
    estimated_weekly_wages REAL DEFAULT 0,
    
    -- Calculated contract values
    years_remaining REAL,
    total_contract_value REAL,
    remaining_contract_value REAL,
    
    -- Injury history
    total_injuries INTEGER DEFAULT 0,
    days_missed_24mo INTEGER DEFAULT 0,
    muscle_injuries INTEGER DEFAULT 0,
    ligament_injuries INTEGER DEFAULT 0,
    
    -- Calculated valuation fields
    age_adjusted_value REAL,
    injury_adjusted_value REAL,
    promotion_contribution REAL,
    contract_liability REAL,
    final_asset_value REAL,
    
    -- Metadata
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Injury history table (detailed log)
CREATE TABLE IF NOT EXISTS injury_history (
    injury_id INTEGER PRIMARY KEY AUTOINCREMENT,
    player_name TEXT NOT NULL,
    injury_date DATE,
    return_date DATE,
    days_out INTEGER,
    injury_type TEXT,
    games_missed INTEGER,
    season TEXT,
    FOREIGN KEY (player_name) REFERENCES first_team(player_name)
);

-- Position value analysis
CREATE TABLE IF NOT EXISTS position_analysis (
    position TEXT PRIMARY KEY,
    avg_market_value REAL,
    avg_percentile REAL,
    total_players INTEGER,
    total_asset_value REAL,
    avg_age REAL
);

-- Create indexes for common queries
CREATE INDEX IF NOT EXISTS idx_player_position ON first_team(position);
CREATE INDEX IF NOT EXISTS idx_player_age ON first_team(age);
CREATE INDEX IF NOT EXISTS idx_player_value ON first_team(final_asset_value);
CREATE INDEX IF NOT EXISTS idx_injury_player ON injury_history(player_name);

-- Create a view for quick asset summary
CREATE VIEW IF NOT EXISTS asset_summary AS
SELECT 
    position,
    COUNT(*) as player_count,
    ROUND(AVG(age), 1) as avg_age,
    ROUND(SUM(market_value_euros), 0) as total_market_value,
    ROUND(SUM(remaining_contract_value), 0) as total_contract_liability,
    ROUND(SUM(final_asset_value), 0) as total_asset_value,
    ROUND(AVG(percentile_rank), 1) as avg_percentile
FROM first_team
GROUP BY position
ORDER BY total_asset_value DESC;

-- View for top assets
CREATE VIEW IF NOT EXISTS top_assets AS
SELECT 
    player_name,
    position,
    age,
    market_value_euros,
    remaining_contract_value,
    final_asset_value,
    percentile_rank,
    total_injuries
FROM first_team
ORDER BY final_asset_value DESC
LIMIT 10;

-- View for worst contracts
CREATE VIEW IF NOT EXISTS worst_contracts AS
SELECT 
    player_name,
    position,
    age,
    market_value_euros,
    remaining_contract_value,
    final_asset_value,
    percentile_rank,
    total_injuries
FROM first_team
ORDER BY final_asset_value ASC
LIMIT 10;

-- View for injury risk
CREATE VIEW IF NOT EXISTS injury_risk_analysis AS
SELECT 
    CASE 
        WHEN total_injuries = 0 THEN '0 injuries'
        WHEN total_injuries = 1 THEN '1 injury'
        WHEN total_injuries = 2 THEN '2 injuries'
        ELSE '3+ injuries'
    END as injury_category,
    COUNT(*) as player_count,
    ROUND(AVG(final_asset_value), 0) as avg_asset_value,
    ROUND(AVG(percentile_rank), 1) as avg_percentile,
    ROUND(AVG(days_missed_24mo), 0) as avg_days_missed
FROM first_team
GROUP BY injury_category
ORDER BY 
    CASE injury_category
        WHEN '0 injuries' THEN 1
        WHEN '1 injury' THEN 2
        WHEN '2 injuries' THEN 3
        ELSE 4
    END;
