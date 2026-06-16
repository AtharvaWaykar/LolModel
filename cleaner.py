import pandas as pd

# Load the raw dataset
df = pd.read_csv("matchData.csv")

# List of columns to keep
champ_cols = [
    "participant0ChampionName", "participant1ChampionName", "participant2ChampionName", "participant3ChampionName", "participant4ChampionName",
    "participant5ChampionName", "participant6ChampionName", "participant7ChampionName", "participant8ChampionName", "participant9ChampionName"
]

# Add the outcome column (adjust name if needed)
outcome_col = "team0Win"  # or "team1_win", depending on your dataset

# Keep only champion picks + outcome
columns_to_keep = champ_cols + [outcome_col]
df_clean = df[columns_to_keep]

# Optional: Drop rows with missing values
df_clean = df_clean.dropna()

# Save cleaned dataset
df_clean.to_csv("matches_clean.csv", index=False)

print("Dataset cleaned! Saved as matches_clean.csv")
