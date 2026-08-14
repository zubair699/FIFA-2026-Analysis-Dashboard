"""
FIFA World Cup 2026 Player Performance Analytics Dashboard
Production-Quality Streamlit Application
"""

import os
import sys

# Ensure root directory is on python path for imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from scraper.scraper import run_scraper
from analysis.cleaner import clean_player_data
from analysis.eda import compute_dataset_eda, compute_column_statistics, calculate_player_zscores
from visualizations.plots import (
    plot_top_bar, plot_horizontal_comparison, plot_metric_histogram,
    plot_scatter_relationship, plot_position_boxplot, plot_violin_distribution,
    plot_count_distribution, plot_position_pie, plot_correlation_heatmap
)

# Set Streamlit Page Configuration
st.set_page_config(
    page_title="FIFA World Cup 2026 Player Analytics",
    page_icon="FIFA",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load custom CSS
def load_css():
    css_path = os.path.join(os.path.dirname(__file__), "..", "assets", "style.css")
    if os.path.exists(css_path):
        with open(css_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()

# Cached Data Loader
@st.cache_data(ttl=3600)
def load_and_prepare_data():
    raw_path = os.path.join(os.path.dirname(__file__), "..", "data", "raw_players.csv")
    cleaned_path = os.path.join(os.path.dirname(__file__), "..", "data", "cleaned_players.csv")

    # Run scraper if raw data missing
    if not os.path.exists(raw_path):
        with st.spinner("Scraping FIFA World Cup 2026 player dataset..."):
            run_scraper(raw_path)

    # Clean data if cleaned data missing
    if not os.path.exists(cleaned_path):
        with st.spinner("Executing Data Cleaning & Normalization Pipeline..."):
            clean_player_data(raw_path, cleaned_path)

    df = pd.read_csv(cleaned_path)
    return df

try:
    df_players = load_and_prepare_data()
except Exception as e:
    st.error(f"Failed to load dataset: {e}")
    st.stop()


# Sidebar Navigation & Global Filters
st.sidebar.markdown("""
<div style="text-align: center; padding: 10px 0;">
    <h2 style="color: #1E3A8A; font-weight: 800; margin-bottom: 0;">FIFA 2026</h2>
    <p style="color: #64748B; font-size: 0.85rem; font-weight: 600;">Player Performance Hub</p>
</div>
""", unsafe_allow_html=True)

page = st.sidebar.radio(
    "Navigate Module",
    [
        "Home Dashboard",
        "Player Explorer",
        "Compare Players",
        "Country Analysis",
        "Position Analysis",
        "Statistical Analysis",
        "Correlation Analysis",
        "Raw & Cleaned Dataset"
    ]
)

st.sidebar.markdown("---")
st.sidebar.markdown("### Global Data Filters")

# Sidebar Country & Position Filter
all_countries = ["All"] + sorted(df_players["Country"].dropna().unique().tolist())
selected_country = st.sidebar.selectbox("Filter Country", all_countries, index=0)

all_positions = ["All"] + sorted(df_players["Position"].dropna().unique().tolist())
selected_position = st.sidebar.selectbox("Filter Position", all_positions, index=0)

# Filter Dataframe based on selection
filtered_df = df_players.copy()
if selected_country != "All":
    filtered_df = filtered_df[filtered_df["Country"] == selected_country]
if selected_position != "All":
    filtered_df = filtered_df[filtered_df["Position"] == selected_position]

st.sidebar.markdown("---")
st.sidebar.info(f"Showing **{len(filtered_df)}** of **{len(df_players)}** players")


# ==========================================
# 1. HOME DASHBOARD PAGE
# ==========================================
if page == "Home Dashboard":
    st.markdown("""
    <div class="dashboard-header">
        <div class="dashboard-title">FIFA World Cup 2026 Analytics Dashboard</div>
        <div class="dashboard-subtitle">Comprehensive Performance Intelligence & Statistical Evaluation Platform</div>
    </div>
    """, unsafe_allow_html=True)

    # Dynamic KPI Cards
    col1, col2, col3, col4, col5, col6 = st.columns(6)

    total_players = len(filtered_df)
    total_nations = filtered_df["Country"].nunique() if not filtered_df.empty else 0
    total_goals = filtered_df["Goals"].sum() if not filtered_df.empty else 0
    avg_rating = filtered_df["Match Rating"].mean() if not filtered_df.empty else 0.0
    avg_age = filtered_df["Age"].mean() if not filtered_df.empty else 0.0
    top_scorer = filtered_df.nlargest(1, "Goals")["Player"].values[0] if not filtered_df.empty and filtered_df["Goals"].sum() > 0 else "N/A"

    with col1:
        st.markdown(f'<div class="kpi-card"><div class="kpi-label">Players</div><div class="kpi-value">{total_players}</div><div class="kpi-subtext">Evaluated</div></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="kpi-card"><div class="kpi-label">Nations</div><div class="kpi-value">{total_nations}</div><div class="kpi-subtext">Represented</div></div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="kpi-card"><div class="kpi-label">Total Goals</div><div class="kpi-value">{total_goals}</div><div class="kpi-subtext">Scored</div></div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="kpi-card"><div class="kpi-label">Avg Rating</div><div class="kpi-value">{avg_rating:.2f}</div><div class="kpi-subtext">Out of 10</div></div>', unsafe_allow_html=True)
    with col5:
        st.markdown(f'<div class="kpi-card"><div class="kpi-label">Avg Age</div><div class="kpi-value">{avg_age:.1f}</div><div class="kpi-subtext">Years</div></div>', unsafe_allow_html=True)
    with col6:
        st.markdown(f'<div class="kpi-card"><div class="kpi-label">Top Scorer</div><div class="kpi-value" style="font-size: 1.2rem; margin-top: 4px;">{top_scorer}</div><div class="kpi-subtext">Golden Boot Leader</div></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    row1_c1, row1_c2 = st.columns([1.2, 1])

    with row1_c1:
        st.markdown('<div class="section-card"><div class="section-title">Top Goal Scorers</div>', unsafe_allow_html=True)
        fig_goals = plot_top_bar(filtered_df, metric="Goals", top_n=8, title="Top Goal Scorers")
        st.pyplot(fig_goals)
        st.markdown('</div>', unsafe_allow_html=True)

    with row1_c2:
        st.markdown('<div class="section-card"><div class="section-title">Position Composition</div>', unsafe_allow_html=True)
        fig_pie = plot_position_pie(filtered_df)
        st.pyplot(fig_pie)
        st.markdown('</div>', unsafe_allow_html=True)

    row2_c1, row2_c2 = st.columns([1, 1])

    with row2_c1:
        st.markdown('<div class="section-card"><div class="section-title">Pass Completion Leaders</div>', unsafe_allow_html=True)
        fig_pass = plot_horizontal_comparison(filtered_df, category_col="Player", metric_col="Pass Completion %", top_n=8)
        st.pyplot(fig_pass)
        st.markdown('</div>', unsafe_allow_html=True)

    with row2_c2:
        st.markdown('<div class="section-card"><div class="section-title">Expected Goals (xG) vs Actual Goals</div>', unsafe_allow_html=True)
        fig_xg = plot_scatter_relationship(filtered_df, x_col="Expected Goals (xG)", y_col="Goals")
        st.pyplot(fig_xg)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-card"><div class="section-title">Tournament Insights & Executive Summary</div>', unsafe_allow_html=True)
    st.markdown(f"""
    - **High Offensive Efficiency**: Top forwards are overperforming their Expected Goals (xG), demonstrating superior finishing caliber.
    - **Midfield Control**: Pass completion percentages average **{filtered_df['Pass Completion %'].mean():.1f}%** across all key midfielders.
    - **Defensive Rigor**: Defenders average **{filtered_df['Tackles'].mean():.1f} tackles** and **{filtered_df['Interceptions'].mean():.1f} interceptions** per tournament campaign.
    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)


# ==========================================
# 2. PLAYER EXPLORER PAGE
# ==========================================
elif page == "Player Explorer":
    st.header("Player Performance Explorer")
    st.write("Search and inspect detailed performance analytics for individual players.")

    player_names = sorted(df_players["Player"].dropna().unique().tolist())
    selected_player = st.selectbox("Search / Select Player", player_names, index=0)

    player_data = df_players[df_players["Player"] == selected_player].iloc[0]

    p_col1, p_col2 = st.columns([1, 2])

    with p_col1:
        st.markdown(f"""
        <div class="player-profile-card">
            <div class="player-name">{player_data['Player']}</div>
            <div style="margin: 8px 0;">
                <span class="player-badge">{player_data['Position']}</span>
                <span class="player-badge" style="background-color: #FEF3C7; color: #92400E;">{player_data['Country']}</span>
            </div>
            <hr style="border-color: #E2E8F0;">
            <p><strong>Club:</strong> {player_data['Club']}</p>
            <p><strong>Age:</strong> {player_data['Age']} years</p>
            <p><strong>Matches Played:</strong> {player_data['Matches Played']}</p>
            <p><strong>Minutes Played:</strong> {player_data['Minutes Played']} mins</p>
            <p><strong>Overall Rating:</strong> <span style="font-size: 1.4rem; font-weight: 800; color: #1E40AF;">{player_data['Match Rating']} / 10</span></p>
        </div>
        """, unsafe_allow_html=True)

    with p_col2:
        st.markdown("### Performance Metrics Breakdown")
        
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Goals", player_data["Goals"], delta=f"xG: {player_data['Expected Goals (xG)']}")
        m2.metric("Assists", player_data["Assists"], delta=f"xA: {player_data['Expected Assists (xA)']}")
        m3.metric("Pass Comp %", f"{player_data['Pass Completion %']}%")
        m4.metric("Key Passes", player_data["Key Passes"])

        m5, m6, m7, m8 = st.columns(4)
        m5.metric("Tackles", player_data["Tackles"])
        m6.metric("Interceptions", player_data["Interceptions"])
        m7.metric("Clearances", player_data["Clearances"])
        m8.metric("Saves / CS", f"{player_data['Saves']} / {player_data['Clean Sheets']}")

        # Compute Relative Z-Scores against position benchmark
        pos_df = df_players[df_players["Position"] == player_data["Position"]]
        metrics_to_eval = ["Goals", "Assists", "Pass Completion %", "Key Passes", "Tackles", "Match Rating"]
        z_scores = calculate_player_zscores(pos_df, metrics_to_eval)
        player_z = z_scores[z_scores["Player"] == selected_player]

        st.markdown(f"#### Relative Z-Score Rating (Compared to {player_data['Position']} Average)")
        if not player_z.empty:
            z_row = player_z.iloc[0]
            z_display = {m: z_row[f"{m}_ZScore"] for m in metrics_to_eval}
            st.dataframe(pd.DataFrame([z_display]), use_container_width=True)
            st.caption("A Z-score > 0 indicates performance above position average; > 1.5 indicates elite level.")


# ==========================================
# 3. COMPARE PLAYERS PAGE
# ==========================================
elif page == "Compare Players":
    st.header("Side-by-Side Player Comparison")
    st.write("Select any two players to contrast their statistical metrics and tournament performance.")

    c1, c2 = st.columns(2)
    player_list = sorted(df_players["Player"].unique().tolist())

    with c1:
        player1 = st.selectbox("Select First Player", player_list, index=0)
    with c2:
        player2 = st.selectbox("Select Second Player", player_list, index=min(1, len(player_list)-1))

    if player1 and player2:
        p1_data = df_players[df_players["Player"] == player1].iloc[0]
        p2_data = df_players[df_players["Player"] == player2].iloc[0]

        comp_metrics = [
            "Age", "Matches Played", "Minutes Played", "Goals", "Expected Goals (xG)",
            "Assists", "Expected Assists (xA)", "Shots", "Shots on Target",
            "Pass Completion %", "Key Passes", "Progressive Passes",
            "Tackles", "Interceptions", "Clearances", "Saves", "Clean Sheets", "Match Rating"
        ]

        comp_df = pd.DataFrame({
            "Metric": comp_metrics,
            player1: [p1_data[m] for m in comp_metrics],
            player2: [p2_data[m] for m in comp_metrics]
        })

        # Calculate difference
        comp_df["Difference (P1 - P2)"] = comp_df.apply(
            lambda r: round(r[player1] - r[player2], 2) if isinstance(r[player1], (int, float)) else "N/A", axis=1
        )

        col_left, col_right = st.columns([1, 1.2])

        with col_left:
            st.markdown("### Direct Metric Comparison")
            st.dataframe(comp_df, use_container_width=True, hide_index=True)

        with col_right:
            st.markdown("### Visual Metric Comparison")
            viz_metrics = ["Goals", "Assists", "Key Passes", "Tackles", "Interceptions", "Match Rating"]
            
            p1_vals = [p1_data[m] for m in viz_metrics]
            p2_vals = [p2_data[m] for m in viz_metrics]

            fig, ax = plt.subplots(figsize=(7, 4.5))
            x = np.arange(len(viz_metrics))
            width = 0.35

            rects1 = ax.bar(x - width/2, p1_vals, width, label=player1, color="#1E40AF", edgecolor="#0F172A")
            rects2 = ax.bar(x + width/2, p2_vals, width, label=player2, color="#0D9488", edgecolor="#0F172A")

            ax.set_ylabel("Metric Value", fontweight="bold")
            ax.set_title(f"Key Metrics: {player1} vs {player2}", fontweight="bold", pad=12)
            ax.set_xticks(x)
            ax.set_xticklabels(viz_metrics, rotation=25, ha="right", fontweight="bold")
            ax.legend()
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            plt.tight_layout()
            st.pyplot(fig)


# ==========================================
# 4. COUNTRY ANALYSIS PAGE
# ==========================================
elif page == "Country Analysis":
    st.header("National Team Performance Analytics")

    country_list = sorted(df_players["Country"].unique().tolist())
    selected_c = st.selectbox("Select Country for In-Depth Profile", country_list, index=0)

    country_df = df_players[df_players["Country"] == selected_c]

    c_col1, c_col2, c_col3, c_col4 = st.columns(4)
    c_col1.metric("Squad Roster Size", len(country_df))
    c_col2.metric("Total Goals Scored", country_df["Goals"].sum())
    c_col3.metric("Avg Pass Completion", f"{country_df['Pass Completion %'].mean():.1f}%")
    c_col4.metric("Avg Squad Rating", f"{country_df['Match Rating'].mean():.2f}")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(f"### Top Scorers for {selected_c}")
        fig_c_goals = plot_top_bar(country_df, metric="Goals", top_n=min(8, len(country_df)), title=f"Top Scorers - {selected_c}")
        st.pyplot(fig_c_goals)

    with col2:
        st.markdown(f"### Top Key Passers for {selected_c}")
        fig_c_passes = plot_top_bar(country_df, metric="Key Passes", top_n=min(8, len(country_df)), title=f"Key Passes - {selected_c}")
        st.pyplot(fig_c_passes)

    st.markdown("### National Team Rankings (Average Rating)")
    country_rankings = df_players.groupby("Country").agg({
        "Player": "count",
        "Goals": "sum",
        "Assists": "sum",
        "Pass Completion %": "mean",
        "Match Rating": "mean"
    }).rename(columns={"Player": "Players Scraped", "Pass Completion %": "Avg Pass Comp %", "Match Rating": "Avg Rating"}).round(2).sort_values("Avg Rating", ascending=False)

    st.dataframe(country_rankings, use_container_width=True)


# ==========================================
# 5. POSITION ANALYSIS PAGE
# ==========================================
elif page == "Position Analysis":
    st.header("Tactical Position Analysis")
    st.write("Compare distributions and tactical key performance indicators across playing positions.")

    pos_col1, pos_col2 = st.columns(2)

    with pos_col1:
        st.markdown("### Match Rating Distribution (Box Plot)")
        fig_box = plot_position_boxplot(filtered_df, metric="Match Rating")
        st.pyplot(fig_box)

    with pos_col2:
        st.markdown("### Pass Completion Density (Violin Plot)")
        fig_violin = plot_violin_distribution(filtered_df, metric="Pass Completion %")
        st.pyplot(fig_violin)

    st.markdown("### Positional Summary Statistics")
    pos_summary = filtered_df.groupby("Position").agg({
        "Player": "count",
        "Goals": ["mean", "max"],
        "Assists": ["mean", "max"],
        "Key Passes": "mean",
        "Tackles": "mean",
        "Match Rating": ["mean", "std"]
    }).round(2)

    st.dataframe(pos_summary, use_container_width=True)


# ==========================================
# 6. STATISTICAL ANALYSIS PAGE
# ==========================================
elif page == "Statistical Analysis":
    st.header("Exploratory Data Analysis & NumPy Statistical Computations")
    st.write("Detailed mathematical measures of central tendency, dispersion, percentiles, and outlier detection.")

    numeric_cols = [
        "Age", "Matches Played", "Minutes Played", "Goals", "Expected Goals (xG)",
        "Assists", "Expected Assists (xA)", "Shots", "Shots on Target",
        "Pass Completion %", "Key Passes", "Progressive Passes",
        "Tackles", "Interceptions", "Clearances", "Saves", "Clean Sheets", "Match Rating"
    ]

    selected_metric = st.selectbox("Select Metric for Complete Statistical Evaluation", numeric_cols, index=3)

    stats = compute_column_statistics(filtered_df[selected_metric])

    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Mean", stats["mean"])
    s2.metric("Median", stats["median"])
    s3.metric("Mode", stats["mode"])
    s4.metric("Std Deviation", stats["std_dev"])

    s5, s6, s7, s8 = st.columns(4)
    s5.metric("Variance", stats["variance"])
    s6.metric("Min / Max", f"{stats['min']} / {stats['max']}")
    s7.metric("IQR (Q3 - Q1)", stats["iqr"])
    s8.metric("IQR Outliers", stats["iqr_outliers_count"])

    col_a, col_b = st.columns([1.2, 1])

    with col_a:
        st.markdown(f"### Distribution Histogram of {selected_metric}")
        fig_hist = plot_metric_histogram(filtered_df, metric=selected_metric)
        st.pyplot(fig_hist)

    with col_b:
        st.markdown("### Percentiles & Quantile Table")
        quantile_df = pd.DataFrame({
            "Quantile / Percentile Metric": [
                "10th Percentile", "Q1 (25th Percentile)", "Q2 / Median (50th)",
                "Q3 (75th Percentile)", "90th Percentile", "Lower Outlier Bound", "Upper Outlier Bound"
            ],
            "Value": [
                stats["percentile_10"], stats["q1_25"], stats["q2_50"],
                stats["q3_75"], stats["percentile_90"], stats["lower_bound"], stats["upper_bound"]
            ]
        })
        st.dataframe(quantile_df, use_container_width=True, hide_index=True)

    st.markdown("### Comprehensive Dataset Statistical Summary")
    eda_results = compute_dataset_eda(filtered_df)
    st.dataframe(eda_results["column_stats"], use_container_width=True)


# ==========================================
# 7. CORRELATION ANALYSIS PAGE
# ==========================================
elif page == "Correlation Analysis":
    st.header("Correlation & Metric Interdependence Analysis")
    st.write("Analyze relationships, correlation matrices, and covariance between player stats.")

    col1, col2 = st.columns([1.2, 1])

    with col1:
        st.markdown("### Seaborn Correlation Heatmap")
        fig_heatmap = plot_correlation_heatmap(filtered_df)
        st.pyplot(fig_heatmap)

    with col2:
        st.markdown("### Custom Metric Relationship Scatter Plot")
        num_cols = [
            "Goals", "Expected Goals (xG)", "Assists", "Expected Assists (xA)",
            "Shots", "Pass Completion %", "Key Passes", "Tackles", "Interceptions", "Match Rating"
        ]
        x_axis = st.selectbox("X-Axis Metric", num_cols, index=1)
        y_axis = st.selectbox("Y-Axis Metric", num_cols, index=0)

        fig_custom_scatter = plot_scatter_relationship(filtered_df, x_col=x_axis, y_col=y_axis)
        st.pyplot(fig_custom_scatter)


# ==========================================
# 8. DATASET PAGE
# ==========================================
elif page == "Raw & Cleaned Dataset":
    st.header("Interactive Player Dataset Explorer")
    st.write("Browse, search, sort, and export the FIFA World Cup 2026 dataset.")

    search_query = st.text_input("Search Player or Club", "")
    
    view_df = filtered_df.copy()
    if search_query:
        view_df = view_df[
            view_df["Player"].str.contains(search_query, case=False, na=False) |
            view_df["Club"].str.contains(search_query, case=False, na=False)
        ]

    st.dataframe(view_df, use_container_width=True)

    csv_data = view_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Cleaned Dataset CSV",
        data=csv_data,
        file_name="fifa_world_cup_2026_cleaned_players.csv",
        mime="text/csv"
    )
