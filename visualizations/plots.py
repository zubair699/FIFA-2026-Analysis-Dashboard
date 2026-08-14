"""
FIFA World Cup 2026 Player Performance Analytics - Visualization Engine
Pure Matplotlib and Seaborn visualization functions.
Generates publication-quality charts styled with clean professional layouts.
"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np

# Apply global aesthetic styling
plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Helvetica"]
plt.rcParams["axes.edgecolor"] = "#CBD5E1"
plt.rcParams["axes.linewidth"] = 0.8
plt.rcParams["grid.color"] = "#E2E8F0"
plt.rcParams["grid.linestyle"] = "--"
plt.rcParams["grid.alpha"] = 0.6

COLOR_PRIMARY = "#1E40AF"    # Deep Royal Blue
COLOR_SECONDARY = "#0D9488"  # Teal
COLOR_ACCENT = "#F59E0B"     # Amber
COLOR_DANGER = "#E11D48"     # Rose
PALETTE_PRIMARY = ["#1E40AF", "#2563EB", "#3B82F6", "#60A5FA", "#93C5FD"]
PALETTE_POSITIONS = {"Forward": "#EF4444", "Midfielder": "#3B82F6", "Defender": "#10B981", "Goalkeeper": "#F59E0B"}


def plot_top_bar(df: pd.DataFrame, metric: str = "Goals", top_n: int = 10, title: str = None) -> plt.Figure:
    """1. Bar Chart: Top N Leaders for a specific metric."""
    fig, ax = plt.subplots(figsize=(9, 5))
    top_data = df.nlargest(top_n, metric).sort_values(metric, ascending=True)

    colors = sns.color_palette("mako", n_colors=top_n)
    bars = ax.barh(top_data["Player"], top_data[metric], color=colors, edgecolor="#1E293B", linewidth=0.5)

    ax.set_title(title or f"Top {top_n} Players by {metric}", fontsize=14, fontweight="bold", pad=12, color="#0F172A")
    ax.set_xlabel(metric, fontsize=11, fontweight="bold", color="#334155")
    ax.set_ylabel("Player", fontsize=11, fontweight="bold", color="#334155")

    # Value Labels on bars
    for bar in bars:
        width = bar.get_width()
        val_str = f"{width:.1f}" if isinstance(width, float) and not width.is_integer() else f"{int(width)}"
        ax.text(width + (top_data[metric].max() * 0.015), bar.get_y() + bar.get_height()/2,
                val_str, ha="left", va="center", fontsize=9, fontweight="bold", color="#1E293B")

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    return fig


def plot_horizontal_comparison(df: pd.DataFrame, category_col: str = "Country", metric_col: str = "Pass Completion %", top_n: int = 10) -> plt.Figure:
    """2. Horizontal Bar Chart: Category averages."""
    fig, ax = plt.subplots(figsize=(9, 5))
    avg_df = df.groupby(category_col)[metric_col].mean().reset_index()
    avg_df = avg_df.nlargest(top_n, metric_col).sort_values(metric_col, ascending=True)

    colors = sns.color_palette("crest", n_colors=len(avg_df))
    bars = ax.barh(avg_df[category_col], avg_df[metric_col], color=colors, edgecolor="#1E293B", linewidth=0.5)

    ax.set_title(f"Average {metric_col} by {category_col} (Top {top_n})", fontsize=14, fontweight="bold", pad=12, color="#0F172A")
    ax.set_xlabel(f"Avg {metric_col}", fontsize=11, fontweight="bold", color="#334155")

    for bar in bars:
        width = bar.get_width()
        ax.text(width + 0.5, bar.get_y() + bar.get_height()/2, f"{width:.1f}%", ha="left", va="center", fontsize=9, fontweight="bold", color="#1E293B")

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    return fig


def plot_metric_histogram(df: pd.DataFrame, metric: str = "Match Rating", bins: int = 15) -> plt.Figure:
    """3. Histogram with KDE overlay: Distribution analysis."""
    fig, ax = plt.subplots(figsize=(8, 4.5))
    sns.histplot(df[metric], bins=bins, kde=True, color=COLOR_PRIMARY, ax=ax, edgecolor="#1E293B", linewidth=0.7)

    mean_val = df[metric].mean()
    median_val = df[metric].median()

    ax.axvline(mean_val, color=COLOR_DANGER, linestyle="--", linewidth=1.8, label=f"Mean: {mean_val:.2f}")
    ax.axvline(median_val, color=COLOR_ACCENT, linestyle="-.", linewidth=1.8, label=f"Median: {median_val:.2f}")

    ax.set_title(f"Distribution of {metric}", fontsize=14, fontweight="bold", pad=12, color="#0F172A")
    ax.set_xlabel(metric, fontsize=11, fontweight="bold", color="#334155")
    ax.set_ylabel("Frequency", fontsize=11, fontweight="bold", color="#334155")
    ax.legend(frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1")

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    return fig


def plot_scatter_relationship(df: pd.DataFrame, x_col: str = "Expected Goals (xG)", y_col: str = "Goals") -> plt.Figure:
    """4. Scatter Plot: Metric correlation and regression trend."""
    fig, ax = plt.subplots(figsize=(8, 5))
    
    sns.scatterplot(
        data=df, x=x_col, y=y_col, hue="Position", palette=PALETTE_POSITIONS,
        s=85, alpha=0.85, edgecolor="#0F172A", ax=ax
    )
    sns.regplot(
        data=df, x=x_col, y=y_col, scatter=False, ax=ax,
        color="#475569", line_kws={"linestyle": "--", "linewidth": 1.5}
    )

    ax.set_title(f"Relationship: {x_col} vs {y_col}", fontsize=14, fontweight="bold", pad=12, color="#0F172A")
    ax.set_xlabel(x_col, fontsize=11, fontweight="bold", color="#334155")
    ax.set_ylabel(y_col, fontsize=11, fontweight="bold", color="#334155")
    ax.legend(title="Position", frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1")

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    return fig


def plot_position_boxplot(df: pd.DataFrame, metric: str = "Match Rating") -> plt.Figure:
    """5. Box Plot: Distribution & Outliers across Positions."""
    fig, ax = plt.subplots(figsize=(8, 4.8))
    
    sns.boxplot(
        data=df, x="Position", y=metric, palette=PALETTE_POSITIONS,
        ax=ax, width=0.45, fliersize=5, boxprops={"edgecolor": "#1E293B", "linewidth": 1.2}
    )

    ax.set_title(f"{metric} Distribution by Position (Box Plot)", fontsize=14, fontweight="bold", pad=12, color="#0F172A")
    ax.set_xlabel("Position", fontsize=11, fontweight="bold", color="#334155")
    ax.set_ylabel(metric, fontsize=11, fontweight="bold", color="#334155")

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    return fig


def plot_violin_distribution(df: pd.DataFrame, metric: str = "Pass Completion %") -> plt.Figure:
    """6. Violin Plot: Density distribution by position."""
    fig, ax = plt.subplots(figsize=(8, 4.8))

    sns.violinplot(
        data=df, x="Position", y=metric, palette=PALETTE_POSITIONS,
        inner="quartile", ax=ax, linewidth=1.2
    )

    ax.set_title(f"{metric} Density by Position (Violin Plot)", fontsize=14, fontweight="bold", pad=12, color="#0F172A")
    ax.set_xlabel("Position", fontsize=11, fontweight="bold", color="#334155")
    ax.set_ylabel(metric, fontsize=11, fontweight="bold", color="#334155")

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    return fig


def plot_count_distribution(df: pd.DataFrame, col: str = "Position") -> plt.Figure:
    """7. Count Plot: Player distribution per category."""
    fig, ax = plt.subplots(figsize=(8, 4.5))

    order = df[col].value_counts().index
    colors = sns.color_palette("deep", n_colors=len(order))

    bars = ax.bar(order, df[col].value_counts(), color=colors, edgecolor="#1E293B", linewidth=0.8, width=0.55)

    ax.set_title(f"Player Count by {col}", fontsize=14, fontweight="bold", pad=12, color="#0F172A")
    ax.set_xlabel(col, fontsize=11, fontweight="bold", color="#334155")
    ax.set_ylabel("Number of Players", fontsize=11, fontweight="bold", color="#334155")

    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, height + 0.5, f"{int(height)}", ha="center", va="bottom", fontsize=10, fontweight="bold")

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    return fig


def plot_position_pie(df: pd.DataFrame) -> plt.Figure:
    """8. Pie / Donut Chart: Tournament position composition."""
    fig, ax = plt.subplots(figsize=(6, 6))

    counts = df["Position"].value_counts()
    colors = [PALETTE_POSITIONS.get(pos, "#64748B") for pos in counts.index]

    wedges, texts, autotexts = ax.pie(
        counts, labels=counts.index, autopct="%1.1f%%", startangle=140,
        colors=colors, wedgeprops={"width": 0.45, "edgecolor": "#FFFFFF", "linewidth": 2}
    )

    for text in texts:
        text.set_fontsize(11)
        text.set_fontweight("bold")
        text.set_color("#0F172A")

    for autotext in autotexts:
        autotext.set_fontsize(10)
        autotext.set_fontweight("bold")
        autotext.set_color("#FFFFFF")

    ax.set_title("Position Composition", fontsize=14, fontweight="bold", pad=16, color="#0F172A")
    plt.tight_layout()
    return fig


def plot_correlation_heatmap(df: pd.DataFrame, cols: list = None) -> plt.Figure:
    """9. Correlation Heatmap: Inter-metric dependencies."""
    fig, ax = plt.subplots(figsize=(9.5, 7.5))

    if cols is None:
        cols = [
            "Goals", "Expected Goals (xG)", "Assists", "Expected Assists (xA)",
            "Shots", "Pass Completion %", "Key Passes", "Tackles", "Interceptions", "Match Rating"
        ]
    
    selected_cols = [c for c in cols if c in df.columns]
    corr_df = df[selected_cols].corr()

    sns.heatmap(
        corr_df, annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1,
        linewidths=0.7, linecolor="#F1F5F9", ax=ax, cbar_kws={"shrink": 0.8}
    )

    ax.set_title("Metrics Correlation Matrix", fontsize=15, fontweight="bold", pad=14, color="#0F172A")
    plt.xticks(rotation=45, ha="right", fontsize=9.5, fontweight="bold")
    plt.yticks(fontsize=9.5, fontweight="bold")
    plt.tight_layout()
    return fig
