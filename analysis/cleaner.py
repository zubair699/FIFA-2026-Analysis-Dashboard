"""
FIFA World Cup 2026 Player Performance Analytics - Data Cleaning Engine
Performs complete cleaning pipeline:
- Duplicate removal
- Missing value handling
- Data type conversions
- Text normalization & standardization
- Export to cleaned_players.csv
"""

import os
import logging
import pandas as pd
import numpy as np

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def clean_player_data(raw_csv_path="data/raw_players.csv", output_csv_path="data/cleaned_players.csv"):
    """
    Cleans raw player dataset and exports to cleaned_players.csv.
    """
    if not os.path.exists(raw_csv_path):
        raise FileNotFoundError(f"Raw dataset file not found at: {raw_csv_path}")

    logger.info(f"Loading raw dataset from {raw_csv_path}...")
    df = pd.read_csv(raw_csv_path)
    initial_shape = df.shape
    logger.info(f"Raw shape: {initial_shape}")

    # 1. Remove Exact & Near Duplicates
    df = df.drop_duplicates().reset_index(drop=True)
    
    # Clean string columns for initial deduplication
    string_cols = ["Player", "Country", "Position", "Club"]
    for col in string_cols:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()

    # Drop duplicate players if present
    df = df.drop_duplicates(subset=["Player", "Country", "Club"]).reset_index(drop=True)

    # 2. Text Normalization & Standardization
    # Player names - Title Case
    df["Player"] = df["Player"].apply(lambda x: x.title() if isinstance(x, str) else x)

    # Standardize Positions
    pos_map = {
        "forward": "Forward", "fw": "Forward", "st": "Forward", "striker": "Forward", " winger": "Forward",
        "midfielder": "Midfielder", "mf": "Midfielder", "cm": "Midfielder", "cdm": "Midfielder", "cam": "Midfielder",
        "defender": "Defender", "df": "Defender", "cb": "Defender", "rb": "Defender", "lb": "Defender",
        "goalkeeper": "Goalkeeper", "gk": "Goalkeeper", "keeper": "Goalkeeper"
    }
    df["Position"] = df["Position"].apply(
        lambda x: pos_map.get(str(x).lower().strip(), str(x).title().strip())
    )

    # Standardize Country Names
    country_map = {
        "usa": "USA", "united states": "USA", "us": "USA",
        "uk": "England", "eng": "England",
        "south korea": "South Korea", "korea": "South Korea",
        "ivory coast": "Côte d'Ivoire"
    }
    df["Country"] = df["Country"].apply(
        lambda x: country_map.get(str(x).lower().strip(), str(x).title().strip() if str(x).lower() != "usa" else "USA")
    )

    # 3. Numeric Conversions & Missing Value Imputation
    int_columns = [
        "Age", "Matches Played", "Minutes Played", "Goals", "Assists",
        "Shots", "Shots on Target", "Key Passes", "Progressive Passes",
        "Tackles", "Interceptions", "Clearances", "Saves", "Clean Sheets",
        "Yellow Cards", "Red Cards"
    ]
    
    float_columns = [
        "Expected Goals (xG)", "Expected Assists (xA)",
        "Pass Completion %", "Match Rating"
    ]

    for col in int_columns:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
            # Fill missing integer values with median
            median_val = df[col].median()
            df[col] = df[col].fillna(median_val if not np.isnan(median_val) else 0).astype(int)

    for col in float_columns:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
            mean_val = df[col].mean()
            df[col] = df[col].fillna(mean_val if not np.isnan(mean_val) else 0.0).round(2)

    # 4. Computed Analytical Columns
    df["Goals Per 90"] = np.where(df["Minutes Played"] > 0, np.round((df["Goals"] / df["Minutes Played"]) * 90, 2), 0)
    df["Assists Per 90"] = np.where(df["Minutes Played"] > 0, np.round((df["Assists"] / df["Minutes Played"]) * 90, 2), 0)
    df["Goal Contributions"] = df["Goals"] + df["Assists"]
    df["xG Efficiency"] = np.round(df["Goals"] - df["Expected Goals (xG)"], 2)

    # Export cleaned dataset
    os.makedirs(os.path.dirname(output_csv_path), exist_ok=True)
    df.to_csv(output_csv_path, index=False, encoding="utf-8")
    
    logger.info(f"Cleaned dataset saved to {output_csv_path}. Final shape: {df.shape} (Removed {initial_shape[0] - df.shape[0]} rows)")
    return df


if __name__ == "__main__":
    clean_player_data()
