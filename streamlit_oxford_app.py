"""
Oxford United Valuation Dashboard
Interactive Streamlit app for squad analysis
"""

import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go

# Page config
st.set_page_config(
    page_title="Oxford United Valuation",
    page_icon="⚽",
    layout="wide"
)

# Connect to database
@st.cache_resource
def get_connection():
    return sqlite3.connect('oxford_valuation.db', check_same_thread=False)

@st.cache_data
def load_squad_data():
    conn = get_connection()
    df = pd.read_sql_query("""
        SELECT * FROM first_team
        ORDER BY final_asset_value DESC
    """, conn)
    return df

@st.cache_data
def load_parameters():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM parameters", conn)
    return dict(zip(df['param_name'], df['param_value']))

# Load data
df = load_squad_data()
params = load_parameters()

# Sidebar
st.sidebar.title("⚽ Oxford United")
st.sidebar.markdown("**Championship Valuation System**")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigation",
    ["📊 Overview", "👥 Squad Details", "💰 Financial Analysis", "📈 Performance", "🎯 Team Valuation Scenarios", "💼 Franchise Value"]
)

st.sidebar.markdown("---")
st.sidebar.markdown("### Filters")
position_filter = st.sidebar.multiselect(
    "Position",
    options=['All'] + sorted(df['position'].unique().tolist()),
    default=['All']
)

min_minutes = st.sidebar.slider(
    "Minimum Minutes",
    0, int(df['minutes'].max()),
    0
)

# Apply filters
filtered_df = df.copy()
if 'All' not in position_filter and position_filter:
    filtered_df = filtered_df[filtered_df['position'].isin(position_filter)]
filtered_df = filtered_df[filtered_df['minutes'] >= min_minutes]

# OVERVIEW PAGE
if page == "📊 Overview":
    st.title("⚽ Oxford United Squad Valuation")
    st.markdown("**2025-2026 Championship Season**")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_value = df['final_asset_value'].sum()
        st.metric("Total Squad Value", f"£{total_value/1e6:.1f}M")
    
    with col2:
        avg_age = df['age'].mean()
        st.metric("Average Age", f"{avg_age:.1f}")
    
    with col3:
        total_goals = df['goals'].sum()
        st.metric("Total Goals", f"{total_goals:.0f}")
    
    with col4:
        league_pos = "23rd"
        st.metric("League Position", league_pos, delta="-9 GD", delta_color="inverse")
    
    st.markdown("---")
    
    # Top assets
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🌟 Top 5 Assets")
        top5 = df.nlargest(5, 'final_asset_value')[
            ['player_name', 'position', 'age', 'final_asset_value', 'market_value_euros']
        ]
        top5['Value'] = top5['final_asset_value'].apply(lambda x: f"£{x/1e6:.1f}M")
        top5['Market'] = top5['market_value_euros'].apply(lambda x: f"£{x/1e6:.1f}M")
        st.dataframe(
            top5[['player_name', 'position', 'age', 'Value', 'Market']],
            hide_index=True,
            use_container_width=True
        )
    
    with col2:
        st.subheader("⚠️ Worst 3 Contracts")
        worst3 = df.nsmallest(3, 'final_asset_value')[
            ['player_name', 'position', 'age', 'final_asset_value', 'remaining_contract_value']
        ]
        worst3['Value'] = worst3['final_asset_value'].apply(lambda x: f"£{x/1e6:.1f}M")
        worst3['Contract'] = worst3['remaining_contract_value'].apply(lambda x: f"£{x/1e6:.1f}M")
        st.dataframe(
            worst3[['player_name', 'position', 'age', 'Value', 'Contract']],
            hide_index=True,
            use_container_width=True
        )
    
    # Position breakdown
    st.subheader("📊 Value by Position")
    position_value = df.groupby('position').agg({
        'final_asset_value': 'sum',
        'player_name': 'count'
    }).reset_index()
    position_value.columns = ['Position', 'Total Value', 'Player Count']
    position_value['Total Value'] = position_value['Total Value'] / 1e6
    
    fig = px.bar(
        position_value,
        x='Position',
        y='Total Value',
        color='Total Value',
        color_continuous_scale='RdYlGn',
        text='Total Value'
    )
    fig.update_traces(texttemplate='£%{text:.1f}M', textposition='outside')
    fig.update_layout(
        xaxis_title="Position",
        yaxis_title="Total Asset Value (£M)",
        showlegend=False,
        height=400
    )
    st.plotly_chart(fig, use_container_width=True)

# SQUAD DETAILS PAGE
elif page == "👥 Squad Details":
    st.title("👥 Squad Details")
    
    # Player cards
    st.subheader(f"Showing {len(filtered_df)} players")
    
    # Sort options
    sort_by = st.selectbox(
        "Sort by",
        ["Asset Value", "Market Value", "Goals", "Assists", "Age", "Minutes"]
    )
    
    sort_mapping = {
        "Asset Value": "final_asset_value",
        "Market Value": "market_value_euros",
        "Goals": "goals",
        "Assists": "assists",
        "Age": "age",
        "Minutes": "minutes"
    }
    
    display_df = filtered_df.sort_values(sort_mapping[sort_by], ascending=False)
    
    # Display players
    for idx, player in display_df.iterrows():
        with st.expander(f"{player['player_name']} - {player['position']} ({player['age']})", expanded=False):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Asset Value", f"£{player['final_asset_value']/1e6:.2f}M")
                st.metric("Market Value", f"£{player['market_value_euros']/1e6:.2f}M")
            
            with col2:
                st.metric("Goals", f"{player['goals']:.0f}")
                st.metric("Assists", f"{player['assists']:.0f}")
                st.metric("Minutes", f"{player['minutes']:.0f}")
            
            with col3:
                st.metric("Percentile Rank", f"{player['percentile_rank']:.0f}th")
                st.metric("Contract Remaining", f"£{player['remaining_contract_value']/1e6:.2f}M")
                st.metric("Injuries", f"{player['total_injuries']:.0f}")

# FINANCIAL ANALYSIS PAGE
elif page == "💰 Financial Analysis":
    st.title("💰 Financial Analysis")
    
    # Contract vs value scatter
    st.subheader("Asset Value vs Contract Obligation")
    
    fig = px.scatter(
        filtered_df[filtered_df['minutes'] > 0],
        x='remaining_contract_value',
        y='final_asset_value',
        size='age',
        color='position',
        hover_data=['player_name', 'age', 'goals', 'assists'],
        labels={
            'remaining_contract_value': 'Contract Obligation (£)',
            'final_asset_value': 'Asset Value (£)'
        }
    )
    
    # Add zero line
    fig.add_hline(y=0, line_dash="dash", line_color="red", annotation_text="Break-even")
    
    fig.update_layout(height=500)
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("""
    **Key:**
    - **Above zero line**: Player producing positive value
    - **Below zero line**: Contract exceeds production value
    - **Bubble size**: Player age
    """)
    
    # Financial summary
    st.subheader("Financial Summary")
    
    col1, col2 = st.columns(2)
    
    with col1:
        total_market = df['market_value_euros'].sum()
        total_contracts = df['remaining_contract_value'].sum()
        total_asset = df['final_asset_value'].sum()
        
        st.metric("Total Market Value", f"£{total_market/1e6:.1f}M")
        st.metric("Total Contract Liability", f"£{total_contracts/1e6:.1f}M")
        st.metric("Net Asset Value", f"£{total_asset/1e6:.1f}M")
    
    with col2:
        avg_value = df['final_asset_value'].mean()
        median_value = df['final_asset_value'].median()
        
        st.metric("Average Player Value", f"£{avg_value/1e6:.2f}M")
        st.metric("Median Player Value", f"£{median_value/1e6:.2f}M")

# PERFORMANCE PAGE
elif page == "📈 Performance":
    st.title("📈 Performance Analysis")
    
    # Age vs performance
    st.subheader("Age vs Asset Value")
    
    fig = px.scatter(
        filtered_df[filtered_df['minutes'] > 100],
        x='age',
        y='final_asset_value',
        size='market_value_euros',
        color='position',
        hover_data=['player_name', 'goals', 'assists'],
        labels={
            'age': 'Age',
            'final_asset_value': 'Asset Value (£)'
        }
    )
    
    # Add peak age line
    fig.add_vline(x=27, line_dash="dash", line_color="gray", annotation_text="Peak Age")
    
    fig.update_layout(height=500)
    st.plotly_chart(fig, use_container_width=True)
    
    # Top performers
    st.subheader("⚽ Top Scorers")
    top_scorers = df.nlargest(5, 'goals')[
        ['player_name', 'position', 'age', 'goals', 'assists', 'minutes', 'goals_per90']
    ]
    top_scorers['Goals/90'] = top_scorers['goals_per90'].round(2)
    st.dataframe(
        top_scorers[['player_name', 'position', 'goals', 'assists', 'minutes', 'Goals/90']],
        hide_index=True,
        use_container_width=True
    )
    
    st.subheader("🎯 Top Assisters")
    top_assists = df.nlargest(5, 'assists')[
        ['player_name', 'position', 'age', 'goals', 'assists', 'minutes', 'assists_per90']
    ]
    top_assists['Assists/90'] = top_assists['assists_per90'].round(2)
    st.dataframe(
        top_assists[['player_name', 'position', 'goals', 'assists', 'minutes', 'Assists/90']],
        hide_index=True,
        use_container_width=True
    )

# ==============================================================================
# TEAM VALUATION SCENARIOS PAGE
# ==============================================================================
elif page == "🎯 Team Valuation Scenarios":
    st.title("🎯 Team Valuation Based on Season Outcome")
    
    st.markdown("""
    **Oxford United is currently 23rd place (relegation zone) with 18 games remaining.**
    
    Squad valuation changes dramatically based on season outcome. This page shows the math.
    """)
    
    # Load loan status data
    loan_players = [
        'Will Lankshear',  # Tottenham loan
        'Jamie Cumming',  # Chelsea loan
        'Jack Currie',  # Watford loan
        'Przemysław Płacheta',  # Norwich loan
        'Filip Krastev',  # Botev Plovdiv loan
        'Nik Prelec',  # FC Arouca loan
        'Luke Harris',  # Fulham loan
        'Jamie Donley'  # Tottenham loan
    ]
    
    # Separate owned vs loaned players
    df_owned = df[~df['player_name'].isin(loan_players)].copy()
    df_loaned_in = df[df['player_name'].isin(loan_players)].copy()
    
    # Calculate values
    total_owned_value = df_owned['final_asset_value'].sum()
    total_loaned_value = df_loaned_in['final_asset_value'].sum()
    total_current_value = total_owned_value  # Only owned players count!
    
    positive_value_players = (df_owned['final_asset_value'] > 0).sum()
    negative_value_players = (df_owned['final_asset_value'] <= 0).sum()
    loaned_in_count = len(df_loaned_in)
    
    # Show current squad value
    st.header("📊 Current Squad Value")
    
    # Important distinction
    st.info("""
    **⚠️ CRITICAL: Loan Players Excluded from Valuation**
    
    Oxford has **8 players on loan** from other clubs. These players are NOT owned by Oxford and 
    will return to their parent clubs at season end. They are EXCLUDED from squad valuation.
    """)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Oxford-Owned Players", len(df_owned), delta=f"{positive_value_players} positive")
    with col2:
        st.metric("Loaned In Players", loaned_in_count, delta="Not owned", delta_color="off")
    with col3:
        st.metric("Total Squad Value", f"£{total_current_value/1e6:.1f}M", help="Only owned players")
    with col4:
        st.metric("Loaned Players Value", f"£{total_loaned_value/1e6:.1f}M", delta="Excluded", delta_color="off")
    
    # Show breakdown
    with st.expander("📋 View Owned vs Loaned Player Breakdown"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**✅ Oxford-Owned Players (Included in Valuation)**")
            owned_display = df_owned[['player_name', 'final_asset_value']].copy()
            owned_display['Value'] = owned_display['final_asset_value'].apply(lambda x: f"£{x/1e6:.2f}M")
            st.dataframe(
                owned_display[['player_name', 'Value']].sort_values('player_name'),
                hide_index=True,
                use_container_width=True,
                height=400
            )
            st.caption(f"Total: £{total_owned_value/1e6:.1f}M ({len(df_owned)} players)")
        
        with col2:
            st.markdown("**❌ Loaned In Players (EXCLUDED from Valuation)**")
            loaned_display = df_loaned_in[['player_name', 'final_asset_value']].copy()
            loaned_display['Value'] = loaned_display['final_asset_value'].apply(lambda x: f"£{x/1e6:.2f}M")
            loaned_display['Parent Club'] = [
                'Tottenham', 'Chelsea', 'Watford', 'Norwich',
                'Botev Plovdiv', 'FC Arouca', 'Fulham', 'Tottenham'
            ][:len(loaned_display)]
            st.dataframe(
                loaned_display[['player_name', 'Parent Club', 'Value']].sort_values('player_name'),
                hide_index=True,
                use_container_width=True,
                height=400
            )
            st.caption(f"Total value if owned: £{total_loaned_value/1e6:.1f}M (but NOT OWNED!)")
    
    st.markdown("---")
    
    # Franchise values by league (club entity value, excluding players)
    franchise_values = {
        "Premier League": 200_000_000,  # £200M (TV rights, exposure, brand value)
        "Championship": 50_000_000,     # £50M (current league)
        "League One": 15_000_000        # £15M (lower league)
    }
    
    # Current franchise value (Championship)
    current_franchise_value = franchise_values["Championship"]
    
    # Scenario multipliers based on league/performance
    scenarios = {
        "🟢 Promoted to Premier League": {
            "probability": 0.01,  # 1% chance (would need to win playoffs from 23rd!)
            "player_multiplier": 2.5,
            "franchise_value": franchise_values["Premier League"],
            "description": "Miraculous playoff run from 23rd place",
            "color": "#00ff00"
        },
        "🟡 Stay in Championship (Survive)": {
            "probability": 0.34,  # 28% survive narrowly + 6% comfortably
            "player_multiplier": 1.0,
            "franchise_value": franchise_values["Championship"],
            "description": "Avoid relegation, finish 17th-22nd",
            "color": "#ffff00"
        },
        "🔴 Relegated to League One": {
            "probability": 0.65,  # 65% chance
            "player_multiplier": 0.45,
            "franchise_value": franchise_values["League One"],
            "description": "Most likely outcome - finish 23rd or 24th",
            "color": "#ff4444"
        }
    }
    
    st.header("🎲 Season Outcome Scenarios")
    
    # Show each scenario
    for scenario_name, scenario_data in scenarios.items():
        with st.expander(f"{scenario_name} - {scenario_data['probability']:.0%} Probability", expanded=True):
            
            player_multiplier = scenario_data['player_multiplier']
            new_player_value = total_current_value * player_multiplier
            player_value_change = new_player_value - total_current_value
            
            new_franchise_value = scenario_data['franchise_value']
            franchise_value_change = new_franchise_value - current_franchise_value
            
            # Calculate total enterprise value
            current_total = current_franchise_value + total_current_value
            new_total = new_franchise_value + new_player_value
            total_change = new_total - current_total
            
            # Show description
            st.markdown(f"**{scenario_data['description']}**")
            st.markdown("")
            
            # Show the math as a simple equation
            st.markdown("### 📐 Complete Valuation Math:")
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                # Show comprehensive equation
                st.markdown(f"""
                ```
                ═══════════════════════════════════════════════════
                OXFORD UNITED TOTAL ENTERPRISE VALUE
                ═══════════════════════════════════════════════════
                
                PART 1: CLUB/FRANCHISE VALUE
                ─────────────────────────────────
                Current (Championship):     £{current_franchise_value/1e6:.1f}M
                New League Value:           £{new_franchise_value/1e6:.1f}M
                Change:                     £{franchise_value_change/1e6:+.1f}M
                
                PART 2: PLAYER SQUAD VALUE (24 owned players)
                ─────────────────────────────────
                Current Squad Value:        £{total_current_value/1e6:.1f}M
                × Player Multiplier:        {player_multiplier:.2f}x
                New Squad Value:            £{new_player_value/1e6:.1f}M
                Change:                     £{player_value_change/1e6:+.1f}M
                
                TOTAL ENTERPRISE VALUE
                ─────────────────────────────────
                Club Value:                 £{new_franchise_value/1e6:.1f}M
                + Player Assets:          + £{new_player_value/1e6:.1f}M
                ═══════════════════════════════════════════════════
                TOTAL VALUE:                £{new_total/1e6:.1f}M
                
                Change from Current:        £{total_change/1e6:+.1f}M ({(total_change/current_total)*100:+.0f}%)
                ```
                """)
                
                # Explain the components
                st.markdown("### 💡 What This Means:")
                st.markdown(f"""
                **Club/Franchise Value (£{new_franchise_value/1e6:.1f}M):**
                - TV broadcasting rights
                - Stadium and facilities
                - Brand value and fanbase
                - Commercial partnerships
                - League status and exposure
                
                **Player Squad Value (£{new_player_value/1e6:.1f}M):**
                - 24 Oxford-owned players
                - Transferable assets
                - Can be sold to other clubs
                
                **Total (£{new_total/1e6:.1f}M):**
                - What Oxford United is worth as a whole
                - Franchise + Players = Complete valuation
                """)
                
                st.markdown("### 📊 Top 5 Owned Players (Impact on Squad Value):")
                
                # Get top 5 OWNED players by value
                top_5 = df_owned.nlargest(5, 'final_asset_value')[['player_name', 'final_asset_value']].copy()
                top_5['current_value_m'] = top_5['final_asset_value'] / 1e6
                top_5['new_value_m'] = top_5['current_value_m'] * player_multiplier
                top_5['change_m'] = top_5['new_value_m'] - top_5['current_value_m']
                
                # Display as table
                display_df = pd.DataFrame({
                    'Player': top_5['player_name'],
                    'Current': top_5['current_value_m'].apply(lambda x: f"£{x:.2f}M"),
                    f'{multiplier:.2f}x': '→',
                    'New Value': top_5['new_value_m'].apply(lambda x: f"£{x:.2f}M"),
                    'Change': top_5['change_m'].apply(lambda x: f"£{x:+.2f}M")
                })
                
                st.dataframe(display_df, hide_index=True, use_container_width=True)
                
                st.caption(f"*Top 5 owned players shown. Player multiplier of {player_multiplier:.2f}x applied. Franchise value of £{new_franchise_value/1e6:.0f}M added on top for total enterprise value.*")
            
            with col2:
                # Show visual gauge for TOTAL enterprise value
                fig = go.Figure(go.Indicator(
                    mode = "gauge+number+delta",
                    value = new_total / 1e6,
                    delta = {'reference': current_total / 1e6, 'relative': False},
                    title = {'text': "Total Enterprise Value (£M)"},
                    gauge = {
                        'axis': {'range': [0, 350]},
                        'bar': {'color': scenario_data['color']},
                        'steps': [
                            {'range': [0, 100], 'color': "lightgray"},
                            {'range': [100, 200], 'color': "gray"},
                            {'range': [200, 350], 'color': "darkgray"}
                        ],
                        'threshold': {
                            'line': {'color': "red", 'width': 4},
                            'thickness': 0.75,
                            'value': current_total / 1e6
                        }
                    }
                ))
                fig.update_layout(height=300)
                st.plotly_chart(fig, use_container_width=True)
                
                # Breakdown metrics
                st.metric("Franchise Value", f"£{new_franchise_value/1e6:.0f}M", 
                         delta=f"£{franchise_value_change/1e6:+.0f}M")
                st.metric("Player Assets", f"£{new_player_value/1e6:.0f}M",
                         delta=f"£{player_value_change/1e6:+.0f}M")
    
    st.markdown("---")
    
    # Expected Value Calculation
    st.header("💰 Expected Value (Probability-Weighted)")
    
    st.markdown("""
    **Expected value** accounts for all scenarios weighted by their probability.
    
    This includes BOTH franchise value AND player assets:
    """)
    
    # Calculate expected value
    expected_player_value = 0
    expected_franchise_value = 0
    equation_parts = []
    
    for scenario_name, scenario_data in scenarios.items():
        prob = scenario_data['probability']
        player_mult = scenario_data['player_multiplier']
        franchise_val = scenario_data['franchise_value']
        
        scenario_player_value = total_current_value * player_mult * prob
        scenario_franchise_value = franchise_val * prob
        
        expected_player_value += scenario_player_value
        expected_franchise_value += scenario_franchise_value
        
        total_scenario_value = franchise_val + (total_current_value * player_mult)
        
        equation_parts.append(f"£{total_scenario_value/1e6:.1f}M × {prob:.0%}")
    
    expected_total_value = expected_franchise_value + expected_player_value
    current_total_value_calc = current_franchise_value + total_current_value
    
    # Show equation
    equation_str = " + ".join(equation_parts)
    
    st.markdown(f"""
    ```
    ═══════════════════════════════════════════════════
    EXPECTED ENTERPRISE VALUE (Probability-Weighted)
    ═══════════════════════════════════════════════════
    
    Total Value by Scenario:
    {equation_str}
    
    BREAKDOWN:
    ───────────────────────────────────────────────────
    Expected Franchise Value:    £{expected_franchise_value/1e6:.1f}M
    Expected Player Assets:    + £{expected_player_value/1e6:.1f}M
    ═══════════════════════════════════════════════════
    Expected Total Value:         £{expected_total_value/1e6:.1f}M
    
    Current Total Value:          £{current_total_value_calc/1e6:.1f}M
    Expected Change:              £{(expected_total_value - current_total_value_calc)/1e6:+.1f}M
    ```
    """)
    
    col1, col2, col3 = st.columns(3)
    
    relegated_total = franchise_values["League One"] + (total_current_value * 0.45)
    promoted_total = franchise_values["Premier League"] + (total_current_value * 2.5)
    
    with col1:
        st.metric(
            "Most Likely Scenario",
            "🔴 Relegated",
            delta=f"£{(relegated_total - current_total_value_calc)/1e6:.1f}M"
        )
    
    with col2:
        st.metric(
            "Expected Total Value",
            f"£{expected_total_value/1e6:.1f}M",
            delta=f"£{(expected_total_value - current_total_value_calc)/1e6:.1f}M"
        )
    
    with col3:
        st.metric(
            "Best Case (Promoted)",
            f"£{promoted_total/1e6:.1f}M",
            delta=f"£{(promoted_total - current_total_value_calc)/1e6:+.1f}M"
        )
    
    # Visual comparison
    st.markdown("---")
    st.header("📊 Visual Comparison")
    
    # Create dataframe with total enterprise values
    scenario_data_list = []
    for name, data in scenarios.items():
        franchise_val = data['franchise_value']
        player_val = total_current_value * data['player_multiplier']
        total_val = franchise_val + player_val
        
        scenario_data_list.append({
            'Scenario': name,
            'Total Enterprise Value (£M)': total_val / 1e6,
            'Franchise Value (£M)': franchise_val / 1e6,
            'Player Assets (£M)': player_val / 1e6,
            'Probability': data['probability'] * 100
        })
    
    scenario_df = pd.DataFrame(scenario_data_list)
    
    # Stacked bar chart showing franchise + players
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='Franchise Value',
        x=scenario_df['Scenario'],
        y=scenario_df['Franchise Value (£M)'],
        marker_color='lightblue',
        text=scenario_df['Franchise Value (£M)'].apply(lambda x: f"£{x:.0f}M"),
        textposition='inside'
    ))
    
    fig.add_trace(go.Bar(
        name='Player Assets',
        x=scenario_df['Scenario'],
        y=scenario_df['Player Assets (£M)'],
        marker_color='darkblue',
        text=scenario_df['Player Assets (£M)'].apply(lambda x: f"£{x:.0f}M"),
        textposition='inside'
    ))
    
    fig.update_layout(
        barmode='stack',
        title="Total Enterprise Value by Scenario (Franchise + Players)",
        yaxis_title="Value (£M)",
        height=500
    )
    
    fig.add_hline(
        y=current_total_value_calc/1e6,
        line_dash="dash",
        line_color="red",
        annotation_text=f"Current Total: £{current_total_value_calc/1e6:.0f}M",
        annotation_position="top left"
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Reality check
    st.markdown("---")
    st.info("""
    **⚠️ Reality Check:**
    - Oxford is 23rd with 18 games remaining
    - Squad has {0} owned players + {1} loaned in players
    - **Only {0} owned players** included in valuation (loaned players return to parent clubs)
    - 65% probability of relegation (most likely outcome)
    
    **CURRENT TOTAL ENTERPRISE VALUE: £{2:.1f}M**
    - Franchise value (Championship): £{3:.0f}M
    - Player assets (24 owned): £{4:.0f}M
    
    **IF RELEGATED:**
    - Expected total value: £{5:.1f}M
    - Loss of £{6:.1f}M ({7:.0f}% decrease)
    - Franchise drops to £15M (League One)
    - Players drop 55% in value
    
    **Key loan players:** Will Lankshear (Spurs), Jamie Cumming (Chelsea), Jack Currie (Watford) - 
    these are NOT Oxford assets and excluded from valuation
    """.format(
        len(df_owned),
        loaned_in_count,
        current_total_value_calc/1e6,
        current_franchise_value/1e6,
        total_current_value/1e6,
        relegated_total/1e6,
        (current_total_value_calc - relegated_total)/1e6,
        ((current_total_value_calc - relegated_total) / current_total_value_calc) * 100
    ))

# ==============================================================================
# FRANCHISE VALUE REFERENCE PAGE
# ==============================================================================
elif page == "💼 Franchise Value":
    st.title("💼 Club/Franchise Value by League")
    
    st.markdown("""
    **Franchise value** is the value of Oxford United as a business entity, 
    **separate from player assets**. It represents the club's infrastructure, 
    brand, commercial value, and league status.
    """)
    
    st.info("""
    **💡 Complete Valuation Formula:**
    
    Total Enterprise Value = **Franchise Value** + **Player Assets**
    """)
    
    st.markdown("---")
    
    # Franchise values
    st.header("📊 Franchise Values by English League")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            "🟢 Premier League",
            "£200M",
            delta="+£150M from Championship",
            delta_color="normal"
        )
    
    with col2:
        st.metric(
            "🟡 Championship",
            "£50M",
            delta="Oxford's Current League",
            delta_color="off"
        )
    
    with col3:
        st.metric(
            "🔴 League One",
            "£15M",
            delta="-£35M from Championship",
            delta_color="inverse"
        )
    
    st.markdown("---")
    
    # Detailed breakdown
    st.header("💰 What Creates Franchise Value?")
    
    # Premier League section
    st.subheader("🟢 Premier League Clubs: £200M")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        **Revenue Streams:**
        - **TV Broadcasting Rights:** £100M+ per season
        - **Commercial Partnerships:** £30M+ (global brands)
        - **Matchday Revenue:** £20M+ (50,000+ capacity stadiums)
        - **Merchandise:** £10M+ (global fanbase)
        - **Player Sales Premium:** 20-30% higher values
        
        **Intangible Assets:**
        - Global brand recognition and exposure
        - Wealthy ownership and investment potential
        - European competition opportunities
        - Elite player attraction power
        - Media coverage and social following
        
        **Examples:**
        - Newly promoted clubs: £150-200M
        - Mid-table clubs: £200-300M
        - Top 6 clubs: £500M-£4B
        """)
    
    with col2:
        st.info("""
        **Why so high?**
        
        Premier League is the world's richest football league:
        
        - Global TV deals worth £10B+ (2022-2025)
        - 200+ countries broadcast games
        - Billions of fans worldwide
        - Attracts best players globally
        - Owner investment appeal
        """)
    
    st.markdown("---")
    
    # Championship section
    st.subheader("🟡 Championship Clubs: £50M")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        **Revenue Streams:**
        - **TV Broadcasting Rights:** £7M per season
        - **Commercial Partnerships:** £3-5M (regional brands)
        - **Matchday Revenue:** £5-8M (15,000-25,000 capacity)
        - **Merchandise:** £1-2M (regional fanbase)
        - **Player Sales:** Moderate transfer fees
        
        **Intangible Assets:**
        - Regional brand recognition
        - Promotion potential (playoffs every year)
        - Moderate ownership investment
        - Domestic player attraction
        - National media coverage
        
        **Oxford United Specifics:**
        - Kassam Stadium (12,500 capacity)
        - South Oxfordshire regional fanbase
        - Championship since 2023
        - Currently 23rd place (relegation zone)
        """)
    
    with col2:
        st.warning("""
        **Why moderate?**
        
        Championship is 2nd tier:
        
        - Lower TV revenue (90% less than PL)
        - Regional vs global fanbase
        - Smaller stadiums
        - Lower commercial appeal
        - But: Promotion dream keeps value up!
        """)
    
    st.markdown("---")
    
    # League One section
    st.subheader("🔴 League One Clubs: £15M")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        **Revenue Streams:**
        - **TV Broadcasting Rights:** £1M per season
        - **Commercial Partnerships:** £500K-1M (local brands)
        - **Matchday Revenue:** £1-2M (8,000-15,000 capacity)
        - **Merchandise:** £200-500K (local fanbase only)
        - **Player Sales:** Low transfer fees
        
        **Intangible Assets:**
        - Local brand recognition only
        - Lower ownership investment
        - Limited player attraction
        - Regional media coverage only
        - Smaller social following
        
        **Impact of Relegation:**
        - 70% drop in franchise value
        - Wage cap constraints
        - Loss of key sponsors
        - Smaller crowds
        - Fire sale of players required
        """)
    
    with col2:
        st.error("""
        **Why so low?**
        
        League One is 3rd tier:
        
        - Minimal TV revenue
        - Local fanbase only
        - Small stadiums
        - Very limited commercials
        - Lower wages across board
        - Relegation stigma
        """)
    
    st.markdown("---")
    
    # Comparison table
    st.header("📊 Side-by-Side Comparison")
    
    comparison_df = pd.DataFrame({
        'Component': [
            'TV Rights/Season',
            'Commercial Deals',
            'Matchday Revenue',
            'Typical Stadium',
            'Fanbase Reach',
            'Player Wages',
            'Transfer Fees',
            'Media Coverage',
            'Franchise Value'
        ],
        '🟢 Premier League': [
            '£100M+',
            '£30M+',
            '£20M+',
            '50,000+',
            'Global',
            '£50K-200K/week',
            '£20M-100M',
            'Global',
            '£200M'
        ],
        '🟡 Championship': [
            '£7M',
            '£3-5M',
            '£5-8M',
            '15,000-25,000',
            'Regional',
            '£10K-50K/week',
            '£2M-20M',
            'National',
            '£50M'
        ],
        '🔴 League One': [
            '£1M',
            '£500K-1M',
            '£1-2M',
            '8,000-15,000',
            'Local',
            '£2K-10K/week',
            '£100K-2M',
            'Regional',
            '£15M'
        ]
    })
    
    st.dataframe(comparison_df, hide_index=True, use_container_width=True)
    
    st.markdown("---")
    
    # Key insights
    st.header("🎯 Key Insights for Oxford United")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.success("""
        **Current Position (Championship):**
        
        - Franchise worth: £50M
        - Player assets: £48.5M
        - **Total:** £98.5M
        
        Benefits:
        - Decent TV revenue (£7M/year)
        - Regional commercial appeal
        - Promotion potential
        - National visibility
        """)
    
    with col2:
        st.error("""
        **If Relegated (League One):**
        
        - Franchise drops to: £15M (-£35M)
        - Player values drop 55%
        - **Total:** £36.8M
        
        Consequences:
        - 87% cut in TV revenue
        - Loss of sponsors
        - Smaller crowds
        - Best players leave
        - Financial crisis
        """)
    
    st.markdown("---")
    
    # Real world examples
    st.header("📈 Real World Examples")
    
    st.markdown("""
    **Recent Promotions/Relegations:**
    
    | Club | Before | After | Change | Notes |
    |------|--------|-------|--------|-------|
    | Luton Town | £50M (Championship) | £180M (Premier League 2023) | +£130M | Promoted, then relegated |
    | Sheffield United | £200M (Premier League) | £60M (Championship 2024) | -£140M | Relegated |
    | Leicester City | £250M (Premier League) | £55M (Championship 2023) | -£195M | Relegated, promoted back |
    | Burnley | £180M (Premier League) | £45M (Championship 2024) | -£135M | Recently relegated |
    
    **Key Takeaway:** League status determines 70-80% of franchise value!
    """)
    
    st.markdown("---")
    
    # Summary
    st.info("""
    **💡 Summary:**
    
    Franchise value represents the club's business worth separate from players:
    
    - **Premier League:** £200M (global brand, massive TV deals)
    - **Championship:** £50M (regional brand, promotion hope)
    - **League One:** £15M (local brand, minimal revenue)
    
    **For Oxford United:**
    - Current franchise: £50M (Championship)
    - Add player assets: £48.5M
    - **Total enterprise value: £98.5M**
    
    **Risk:**
    - 65% chance of relegation
    - Would drop franchise to £15M
    - Total loss: £61.7M (-63%)
    
    See the **"🎯 Team Valuation Scenarios"** tab for complete analysis!
    """)

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("### Model Parameters")
st.sidebar.markdown(f"Peak Age: {params['peak_age']:.0f}")
st.sidebar.markdown(f"Discount Rate: {params['discount_rate']:.1%}")
st.sidebar.markdown(f"Promotion Value: £{params['promotion_value']/1e6:.0f}M")
