# 🛒 Sales Performance & Customer Segmentation Dashboard

## Project Overview
An end-to-end data analytics project that analyzes sales data, performs RFM customer segmentation, and builds an interactive dashboard.

## 📁 Project Structure
```
sales_dashboard/
│
├── data/
│   └── generate_data.py         # Script to generate sample sales data
│
├── notebooks/
│   └── eda_analysis.ipynb       # Exploratory Data Analysis notebook
│
├── scripts/
│   ├── data_preprocessing.py    # Data cleaning & preprocessing
│   ├── rfm_segmentation.py      # RFM Analysis & Customer Segmentation
│   └── visualizations.py        # Charts & Plots generation
│
├── dashboard/
│   └── app.py                   # Streamlit Interactive Dashboard
│
├── outputs/                     # Generated charts & CSV files
│
├── requirements.txt             # Python dependencies
└── README.md
```

## 🚀 Setup & Run

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Generate Sample Data
```bash
python data/generate_data.py
```

### 3. Run Preprocessing & RFM Analysis
```bash
python scripts/data_preprocessing.py
python scripts/rfm_segmentation.py
python scripts/visualizations.py
```

### 4. Launch Dashboard
```bash
streamlit run dashboard/app.py
```

## 🔧 Tools & Tech
- **Python** — Pandas, NumPy, Matplotlib, Seaborn, Plotly
- **Streamlit** — Interactive Dashboard
- **Scikit-learn** — KMeans Clustering (optional RFM enhancement)

## 📊 Key Features
- Sales trend analysis (monthly/quarterly)
- Top products & regions breakdown
- RFM Customer Segmentation (Champions, Loyal, At-Risk, Lost)
- Interactive KPIs: Revenue, Profit Margin, Orders
- Customer segment distribution charts

## 📦 Dataset
Uses [Superstore Dataset](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final) or auto-generated sample data.
