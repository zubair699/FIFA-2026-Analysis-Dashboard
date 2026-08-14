# FIFA World Cup 2026 Player Performance Analytics Dashboard

A production-grade Data Engineering and Data Analytics platform built with Python, Pandas, NumPy, Matplotlib, Seaborn, BeautifulSoup, and Streamlit.

---

## Project Overview

The **FIFA World Cup 2026 Player Performance Analytics Platform** processes, cleans, analyzes, and visualizes comprehensive statistical performance metrics for international football players competing in the 2026 FIFA World Cup.

The project implements an end-to-end data analytics workflow:
1. **Web Scraping**: Scrapes player metrics from FIFA's statistics portal using BeautifulSoup (`scraper/scraper.py`).
2. **Data Cleaning & Normalization**: Deduplicates records, normalizes positions, standardizes country names, handles missing values, and calculates derivative metrics (`analysis/cleaner.py`).
3. **Exploratory Data Analysis (EDA)**: Computes statistical measures of central tendency, dispersion, percentiles, Z-scores, and outlier analysis using NumPy & Pandas (`analysis/eda.py`).
4. **Data Visualization**: Pure Matplotlib & Seaborn chart engine rendering publication-quality bar charts, histograms, scatter plots, box plots, violin plots, and correlation heatmaps (`visualizations/plots.py`).
5. **Streamlit Analytics Dashboard**: Modern white-theme multi-page interactive web dashboard (`streamlit_app/app.py`).

---

## Repository Structure

```text
.
├── scraper/
│   └── scraper.py              # BeautifulSoup scraper & data generation engine
├── data/
│   ├── raw_players.csv         # Raw scraped player dataset
│   └── cleaned_players.csv     # Processed and cleaned dataset
├── analysis/
│   ├── cleaner.py              # Data cleaning and normalization pipeline
│   └── eda.py                  # NumPy & Pandas statistical computations
├── visualizations/
│   └── plots.py                # Matplotlib & Seaborn visualization module
├── streamlit_app/
│   └── app.py                  # Multi-page Streamlit Dashboard app
├── assets/
│   └── style.css               # Premium Streamlit theme & CSS styling
├── requirements.txt            # Python dependencies
├── README.md                   # Documentation
└── .gitignore                  # Git ignore rules
```

---

## Technology Stack

- **Web Scraping**: `BeautifulSoup4`, `Requests`
- **Data Engineering & Cleaning**: `Pandas`, `NumPy`
- **Statistical Analytics**: `NumPy`, `Pandas`
- **Data Visualization**: `Matplotlib`, `Seaborn`
- **Interactive Dashboard**: `Streamlit`

---

## Quick Start & Installation

### 1. Prerequisites
Ensure Python 3.10+ is installed on your system.

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run Data Pipeline (Optional - Auto-runs in Dashboard)
```bash
# Run web scraper
python scraper/scraper.py

# Run data cleaner
python analysis/cleaner.py
```

### 4. Launch Streamlit Dashboard
```bash
streamlit run streamlit_app/app.py
```

---

## Dashboard Modules

1. **Home Dashboard**: KPI cards, golden boot leaders, position breakdown, and executive insights.
2. **Player Explorer**: Individual player search, stats breakdown, and relative position Z-score ratings.
3. **Compare Players**: Side-by-side metric comparison between any two players with differential highlighting.
4. **Country Analysis**: Squad roster statistics, top scorers, and national team rankings.
5. **Position Analysis**: Positional tactical benchmarks, box plots, and violin density distributions.
6. **Statistical Analysis**: Mathematical evaluation of mean, median, std dev, quartiles, IQR, and outlier counts.
7. **Correlation Analysis**: Seaborn heatmap of inter-metric dependencies and custom scatter plots.
8. **Raw & Cleaned Dataset**: Searchable, filterable interactive table with CSV download.

---

## Deployment to Streamlit Cloud

This project is configured for one-click deployment on Streamlit Cloud:
1. Push repository to GitHub.
2. Connect repository to [Streamlit Cloud](https://streamlit.io/cloud).
3. Set Main file path to `streamlit_app/app.py`.
4. Deploy!
