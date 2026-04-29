# Product Metrics Dashboard

> Instantly visualize and analyze your product's health metrics — no API, fully offline.

## Problem Statement

Product Managers spend **3-4 hours every week** manually calculating product metrics in Excel. This dashboard automates the entire process — upload a CSV and get an interactive dashboard in seconds.

## Features

- 📤 **Upload CSV** and get an instant dashboard
- 📊 **7+ interactive Plotly charts** (line, bar, pie, area)
- 🔢 **4 KPI cards** with deltas (Total Users, Revenue, Growth, Churn)
- 🔎 **Auto-generated insights** based on your data
- 🎯 **PM recommendations** with priority & expected impact
- 📄 **PDF export** of the full report
- 🧪 **Sample data button** for instant demo

## How to Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Launch the dashboard
streamlit run app.py
```

The app will open at `http://localhost:8501`.

## How to Deploy

1. Push this folder to a GitHub repository
2. Go to [streamlit.io/cloud](https://streamlit.io/cloud)
3. Connect your repo and select `app.py`
4. Deploy — done!

## CSV Format

Your CSV must include these columns:

| Column              | Description                  |
|---------------------|------------------------------|
| `month`             | e.g. `Jan-2024`             |
| `total_users`       | Total active users           |
| `new_users`         | New users acquired           |
| `churned_users`     | Users lost                   |
| `revenue`           | Monthly revenue              |
| `daily_active_users`| Average DAU for the month    |

A `sample_data.csv` is included for reference.

## Tech Stack

| Layer            | Technology      |
|------------------|-----------------|
| Frontend         | Streamlit       |
| Data Processing  | Pandas, NumPy   |
| Visualisation    | Plotly Express   |
| PDF Export       | ReportLab       |
| API Required?    | **None**        |

## File Structure

```
product_dashboard/
├── app.py                  # Main Streamlit application
├── metrics_calculator.py   # KPI computation & insights engine
├── chart_builder.py        # Plotly chart factory
├── pdf_exporter.py         # ReportLab PDF generator
├── sample_data.csv         # Demo dataset (12 months)
├── requirements.txt        # Python dependencies
└── README.md               # This file
```

## License

MIT — free for personal and commercial use.
