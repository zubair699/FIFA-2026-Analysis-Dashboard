"""
FIFA World Cup 2026 Player Performance Analytics - Statistical Analysis Engine
Computes comprehensive statistical metrics using Pandas and NumPy:
- Central Tendency: Mean, Median, Mode
- Dispersion: Variance, Standard Deviation, Min, Max, Range, IQR
- Quantiles & Percentiles: Q1 (25%), Q2 (50%), Q3 (75%), 10th & 90th Percentiles
- Matrices: Correlation Matrix, Covariance Matrix
- Relative Measures: Z-scores, Outlier Identification (IQR & Z-score methods)
"""

import pandas as pd
import numpy as np


def compute_column_statistics(series: pd.Series) -> dict:
    """
    Computes complete statistical profile for a numeric Pandas series using NumPy & Pandas.
    """
    clean_series = series.dropna().astype(float)
    if clean_series.empty:
        return {}

    arr = clean_series.to_numpy()

    # Central Tendency
    mean_val = float(np.mean(arr))
    median_val = float(np.median(arr))
    mode_res = series.mode()
    mode_val = float(mode_res.iloc[0]) if not mode_res.empty else mean_val

    # Dispersion
    variance_val = float(np.var(arr, ddof=1)) if len(arr) > 1 else 0.0
    std_val = float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0
    min_val = float(np.min(arr))
    max_val = float(np.max(arr))
    range_val = max_val - min_val

    # Quantiles & Percentiles
    q1 = float(np.percentile(arr, 25))
    q2 = float(np.percentile(arr, 50))
    q3 = float(np.percentile(arr, 75))
    iqr = q3 - q1
    p10 = float(np.percentile(arr, 10))
    p90 = float(np.percentile(arr, 90))

    # Outliers (IQR Method)
    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr
    iqr_outliers = clean_series[(clean_series < lower_bound) | (clean_series > upper_bound)].tolist()

    # Z-Score Computation & Outliers (|Z| > 2.5)
    if std_val > 0:
        z_scores = (arr - mean_val) / std_val
        z_outliers_idx = np.where(np.abs(z_scores) > 2.5)[0]
        z_outliers = arr[z_outliers_idx].tolist()
    else:
        z_scores = np.zeros_like(arr)
        z_outliers = []

    return {
        "count": len(arr),
        "mean": round(mean_val, 3),
        "median": round(median_val, 3),
        "mode": round(mode_val, 3),
        "variance": round(variance_val, 3),
        "std_dev": round(std_val, 3),
        "min": round(min_val, 3),
        "max": round(max_val, 3),
        "range": round(range_val, 3),
        "q1_25": round(q1, 3),
        "q2_50": round(q2, 3),
        "q3_75": round(q3, 3),
        "iqr": round(iqr, 3),
        "percentile_10": round(p10, 3),
        "percentile_90": round(p90, 3),
        "iqr_outliers_count": len(iqr_outliers),
        "z_outliers_count": len(z_outliers),
        "lower_bound": round(lower_bound, 3),
        "upper_bound": round(upper_bound, 3)
    }


def compute_dataset_eda(df: pd.DataFrame) -> dict:
    """
    Computes dataset-wide statistics including numeric summary, correlation matrix, and covariance matrix.
    """
    numeric_df = df.select_dtypes(include=[np.number])
    
    stats_summary = {}
    for col in numeric_df.columns:
        stats_summary[col] = compute_column_statistics(numeric_df[col])

    corr_matrix = numeric_df.corr().round(3)
    cov_matrix = numeric_df.cov().round(3)

    return {
        "column_stats": pd.DataFrame(stats_summary).T,
        "correlation_matrix": corr_matrix,
        "covariance_matrix": cov_matrix,
        "total_players": len(df),
        "total_nations": df["Country"].nunique() if "Country" in df.columns else 0,
        "total_positions": df["Position"].nunique() if "Position" in df.columns else 0
    }


def calculate_player_zscores(df: pd.DataFrame, metrics: list) -> pd.DataFrame:
    """
    Calculates Z-scores for specified numeric metrics across all players in the dataset.
    """
    z_df = df[["Player", "Country", "Position"]].copy()
    for metric in metrics:
        if metric in df.columns and pd.api.types.is_numeric_dtype(df[metric]):
            mean = df[metric].mean()
            std = df[metric].std()
            z_df[f"{metric}_ZScore"] = (df[metric] - mean) / (std if std > 0 else 1)
            z_df[f"{metric}_ZScore"] = z_df[f"{metric}_ZScore"].round(2)
    return z_df
