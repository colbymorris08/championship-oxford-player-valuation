# Oxford United Data Extraction using worldfootballR
# Extracts 2025-2026 season data from FBref

# Install worldfootballR if not already installed
if (!require("worldfootballR")) {
  install.packages("worldfootballR")
}

library(worldfootballR)
library(dplyr)
library(tidyr)

# Oxford United FBref URL
# https://fbref.com/en/squads/8602292e/2025-2026/Oxford-United-Stats
oxford_url <- "https://fbref.com/en/squads/8602292e/2025-2026/Oxford-United-Stats"

cat("🔵 Extracting Oxford United 2025-2026 Data from FBref\n")
cat(paste(rep("=", 60), collapse = ""), "\n\n")

# ============================================================
# 1. Get Standard Stats (appearances, goals, assists)
# ============================================================
cat("1️⃣ Getting standard stats...\n")

squad_standard <- fb_team_player_stats(
  team_urls = oxford_url,
  stat_type = "standard"
)

cat("   ✅ Got standard stats for", nrow(squad_standard), "players\n\n")

# ============================================================
# 2. Get Shooting Stats (for xG)
# ============================================================
cat("2️⃣ Getting shooting stats (xG)...\n")

squad_shooting <- fb_team_player_stats(
  team_urls = oxford_url,
  stat_type = "shooting"
)

cat("   ✅ Got shooting stats\n\n")

# ============================================================
# 3. Get Passing Stats (for xA)
# ============================================================
cat("3️⃣ Getting passing stats (xA)...\n")

squad_passing <- fb_team_player_stats(
  team_urls = oxford_url,
  stat_type = "passing"
)

cat("   ✅ Got passing stats\n\n")

# ============================================================
# 4. Combine and Format Data
# ============================================================
cat("4️⃣ Combining datasets...\n")

# Start with standard stats
oxford_data <- squad_standard %>%
  select(
    Player,
    Nation,
    Pos,
    Age,
    MP = Matches_Played,
    Min = Mins_Played,
    Gls = Goals,
    Ast = Assists
  ) %>%
  # Remove any duplicate rows
  distinct(Player, .keep_all = TRUE)

# Add shooting stats (xG)
shooting_subset <- squad_shooting %>%
  select(
    Player,
    xG = xG_Expected,
    npxG = npxG_Expected
  ) %>%
  distinct(Player, .keep_all = TRUE)

oxford_data <- oxford_data %>%
  left_join(shooting_subset, by = "Player")

# Add passing stats (xA)
passing_subset <- squad_passing %>%
  select(
    Player,
    xA = xAG_Expected
  ) %>%
  distinct(Player, .keep_all = TRUE)

oxford_data <- oxford_data %>%
  left_join(passing_subset, by = "Player")

# Calculate per 90 stats
oxford_data <- oxford_data %>%
  mutate(
    Min = as.numeric(Min),
    Gls = as.numeric(Gls),
    Ast = as.numeric(Ast),
    xG = as.numeric(xG),
    xA = as.numeric(xA),
    
    # Calculate per 90
    goals_per90 = round(ifelse(Min > 0, (Gls / Min) * 90, 0), 3),
    assists_per90 = round(ifelse(Min > 0, (Ast / Min) * 90, 0), 3),
    xg_per90 = round(ifelse(Min > 0, (xG / Min) * 90, 0), 3),
    xa_per90 = round(ifelse(Min > 0, (xA / Min) * 90, 0), 3)
  )

# Clean nationality (extract 3-letter code)
oxford_data <- oxford_data %>%
  mutate(
    nationality = toupper(substr(gsub(".*\\s", "", Nation), 1, 3))
  )

# Simplify positions
oxford_data <- oxford_data %>%
  mutate(
    position = case_when(
      grepl("GK", Pos) ~ "GK",
      grepl("DF", Pos) ~ "DF",
      grepl("MF", Pos) ~ "MF",
      grepl("FW", Pos) ~ "FW",
      TRUE ~ "MF"
    )
  )

# ============================================================
# 5. Create Final CSV Format
# ============================================================
cat("5️⃣ Formatting for CSV export...\n")

oxford_final <- oxford_data %>%
  select(
    player_name = Player,
    position,
    age = Age,
    nationality,
    appearances = MP,
    minutes = Min,
    goals = Gls,
    assists = Ast,
    goals_per90,
    assists_per90,
    xg_per90,
    xa_per90
  ) %>%
  # Add placeholder columns for data we don't have yet
  mutate(
    market_value_euros = 0,  # Will merge from TransferMarkt
    contract_expiry = "2026-06-30",  # Default
    estimated_weekly_wages = 0,  # To be added
    transfer_fee_paid = 0,  # To be added
    percentile_rank = 50  # Default, can be updated manually
  ) %>%
  # Remove any rows with NA player names
  filter(!is.na(player_name))

# ============================================================
# 6. Save to CSV
# ============================================================
output_file <- "oxford_squad_fbref_scraped.csv"
write.csv(oxford_final, output_file, row.names = FALSE)

cat("\n")
cat(paste(rep("=", 60), collapse = ""), "\n")
cat("✅ SUCCESS!\n")
cat(paste(rep("=", 60), collapse = ""), "\n\n")
cat("Saved", nrow(oxford_final), "players to:", output_file, "\n\n")

# Show summary
cat("📊 Data Summary:\n")
cat("   Total players:", nrow(oxford_final), "\n")
cat("   Players with >500 mins:", sum(oxford_final$minutes > 500, na.rm = TRUE), "\n")
cat("   Average age:", round(mean(oxford_final$age, na.rm = TRUE), 1), "\n")
cat("   Total goals:", sum(oxford_final$goals, na.rm = TRUE), "\n")
cat("   Total assists:", sum(oxford_final$assists, na.rm = TRUE), "\n\n")

# Show top scorers
cat("⚽ Top 5 Scorers:\n")
top_scorers <- oxford_final %>%
  arrange(desc(goals)) %>%
  head(5) %>%
  select(player_name, position, goals, xg_per90)
print(top_scorers)

cat("\n")
cat(paste(rep("=", 60), collapse = ""), "\n")
cat("NEXT STEPS:\n")
cat(paste(rep("=", 60), collapse = ""), "\n")
cat("\n1. Run merge script to combine with TransferMarkt data:\n")
cat("   python3 merge_oxford_data.py\n\n")
cat("2. Add injury data:\n")
cat("   Fill in oxford_injuries_BLANK_FULL.csv\n\n")
cat("3. Then load into database:\n")
cat("   python3 load_oxford_data.py\n\n")
