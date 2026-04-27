# Intelligent ETL Automation System for Data Warehouse Using Machine Learning

> **MTech Computer Science Project** | Python · Pandas · Scikit-learn · SQLAlchemy · Streamlit
> **Last Updated:** April 2026

---

## Overview

An end-to-end **Intelligent ETL Automation System** that automatically extracts data from multiple sources, applies machine learning for missing value imputation and anomaly detection, cleans and transforms data with semantic integrity, and loads it into a production-grade data warehouse (SQLite / MySQL / PostgreSQL).

The system replaces manual ETL scripting with a fully automated, ML-driven pipeline exposed through a modern Streamlit web interface.

---

## Table of Contents

1. [Problem Statement](#problem-statement)
2. [System Architecture](#system-architecture)
3. [Machine Learning Algorithms](#machine-learning-algorithms)
4. [Technologies Used](#technologies-used)
5. [Project Structure](#project-structure)
6. [Installation & Setup](#installation--setup)
7. [How to Run](#how-to-run)
8. [Database Configuration](#database-configuration)
9. [Streamlit UI Features](#streamlit-ui-features)
10. [Data Quality Monitoring](#data-quality-monitoring)
11. [Results & Abstract Compliance](#results--abstract-compliance)
12. [Future Improvements](#future-improvements)

---

## Problem Statement

Traditional ETL systems require significant manual effort:

| Limitation | Impact |
|---|---|
| Manual script writing for each data source | High setup time, brittle pipelines |
| Static transformation rules | Cannot handle data variations |
| No intelligent missing value handling | Biased downstream analytics |
| No anomaly detection | Dirty data enters the warehouse |
| No data quality monitoring | Unreliable business intelligence |
| Single-database dependency | Limited deployment flexibility |

---

## System Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│                    Streamlit Web Interface (app.py)                  │
│   Upload → Configure & Run → Results Dashboard → Download → Warehouse│
└──────────────────────────────┬───────────────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────────────┐
│              IntelligentETLPipeline  (src/etl_pipeline.py)           │
│                                                                      │
│  Step 1: Extract      ──► DataExtractor       (CSV/Excel/JSON/SQLite)│
│  Step 2: Profile      ──► DataProfiler        (schema + statistics)  │
│  Step 3: Clean        ──► DataCleaner         (dedup, title case)    │
│  Step 4: Impute       ──► MissingValueHandler (KNN / Iterative/MICE) │
│  Step 5: Detect       ──► OutlierDetector     (Isolation Forest)     │
│  Step 6: Normalize    ──► DataNormalizer      (Standard/Robust)      │
│  Step 7: Quality      ──► QualityMonitor      (4-dim scoring)        │
│  Step 8: Load         ──► WarehouseLoader     (SQLite/MySQL/PgSQL)   │
└──────────────────────────────────────────────────────────────────────┘
                               │
              ┌────────────────┼────────────────┐
              ▼                ▼                ▼
         [SQLite DB]      [MySQL DB]     [PostgreSQL DB]
         warehouse.db    etl_warehouse  etl_warehouse
```

---

## Machine Learning Algorithms

### 1. KNN Imputation (`sklearn.impute.KNNImputer`)
- Finds K nearest neighbour rows (by feature similarity)
- Fills missing cell with distance-weighted average of neighbours
- Parameters: `n_neighbors=5`, `weights='distance'`

### 2. Iterative / MICE Imputation (`sklearn.impute.IterativeImputer`)
- Treats each column as a regression target
- Iterates multiple passes until convergence
- Best for multi-variate correlated missing patterns

### 3. Isolation Forest (`sklearn.ensemble.IsolationForest`)
- Unsupervised anomaly detection via random partitioning
- Anomalies are isolated in fewer splits → shorter path length
- Parameters: `n_estimators=100`, `contamination=0.05`, `random_state=42`

### 4. Statistical Methods (IQR, Z-Score)
- IQR: flag values outside `[Q1 − 1.5×IQR, Q3 + 1.5×IQR]`
- Z-Score: flag values where `|z| > 3.0`

### 5. Feature Scaling
- **StandardScaler**: `(X − mean) / std` — normally distributed data
- **RobustScaler**: `(X − median) / IQR` — skewed data with outliers
- **MinMaxScaler**: `(X − min) / (max − min)` — fixed `[0, 1]` range
- Scaling is **internal only** — inverse-transformed before output/warehouse

---

## Technologies Used

| Category | Library / Tool | Purpose |
|---|---|---|
| Core | Python 3.8+ | Programming language |
| Data | Pandas ≥ 1.3 | DataFrame operations, I/O |
| Numerical | NumPy ≥ 1.21 | Array math, NaN handling |
| ML | Scikit-learn ≥ 1.0 | KNNImputer, IterativeImputer, IsolationForest, Scalers |
| ML | SciPy ≥ 1.7 | Statistical functions |
| Database | SQLAlchemy ≥ 2.0 | Unified DB abstraction (SQLite/MySQL/PostgreSQL) |
| Database | pymysql ≥ 1.0 | MySQL driver |
| Database | psycopg2-binary ≥ 2.9 | PostgreSQL driver |
| Config | PyYAML ≥ 5.4 | YAML configuration loading |
| UI | Streamlit ≥ 1.20 | Interactive web dashboard |
| Excel | openpyxl ≥ 3.6 | Excel read/write |
| Testing | pytest ≥ 6.2 | Unit testing |

---

## Project Structure

```
DWDM/
├── app.py                          ← Streamlit UI (single-page, no sidebar)
├── main.py                         ← CLI entry point
├── requirements.txt                ← Python dependencies
├── setup.py                        ← Package setup
├── .gitignore
├── PROJECT_IMPLEMENTATION.md       ← Full technical implementation document
├── README.md                       ← This file
│
├── config/
│   └── config.yaml                 ← Pipeline + database configuration
│
├── src/
│   ├── __init__.py
│   ├── config.py                   ← YAML config loader
│   ├── data_extractor.py           ← CSV / Excel / JSON / SQLite extraction
│   ├── data_profiler.py            ← Schema analysis & statistics
│   ├── data_cleaner.py             ← Dedup, Title Case, whitespace (NaN-safe)
│   ├── missing_value_handler.py    ← KNN + Iterative imputation + int restoration
│   ├── outlier_detector.py         ← Isolation Forest, IQR, Z-Score
│   ├── data_normalizer.py          ← Scaling + inverse_transform
│   ├── discrete_data_handler.py    ← Count/integer column constraints
│   ├── quality_monitor.py          ← 4-dimensional quality scoring
│   ├── warehouse_loader.py         ← SQLAlchemy multi-DB warehouse loader
│   ├── etl_pipeline.py             ← 8-step master orchestrator
│   └── utils.py                    ← Shared helpers & logging
│
├── data/
│   ├── raw/                        ← Input datasets (upload your CSV here)
│   └── processed/                  ← Intermediate outputs
│
├── docs/                           ← Academic documentation (5 files)
├── models/                         ← Saved ML model artifacts
├── warehouse/                      ← warehouse.db (SQLite, auto-created)
├── logs/                           ← etl.log (auto-generated per run)
└── tests/                          ← Unit & integration tests
```

---

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Install

```bash
# 1. Navigate to project
cd c:\Users\DELL\Downloads\DWDM

# 2. (Optional) Create virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/Mac

# 3. Install all dependencies
pip install -r requirements.txt
```

---

## How to Run

### Streamlit Web Interface (Recommended)

```bash
python -m streamlit run app.py
```

Open browser: **http://localhost:8501**

### CLI Pipeline

```bash
python main.py --input data/raw/Bengaluru_House_Data.csv
```

---

## Database Configuration

Switch warehouse backend by changing **ONE line** in `config/config.yaml`:

### SQLite (default — no setup required)
```yaml
warehouse:
  backend: sqlite
  database_path: warehouse/warehouse.db
```

### MySQL
```bash
pip install pymysql
# CREATE DATABASE etl_warehouse;  ← run once in MySQL
```
```yaml
warehouse:
  backend: mysql
  driver: pymysql
  host: localhost
  port: 3306
  username: root
  password: your_password
  database: etl_warehouse
```

### PostgreSQL
```bash
pip install psycopg2-binary
# CREATE DATABASE etl_warehouse;  ← run once in PostgreSQL
```
```yaml
warehouse:
  backend: postgresql
  driver: psycopg2
  host: localhost
  port: 5432
  username: postgres
  password: your_password
  database: etl_warehouse
```

No code changes are needed — the `WarehouseLoader.from_config()` factory handles everything.

---

## Streamlit UI Features

| Section | What You Can Do |
|---|---|
| **Step 1 — Upload** | Upload CSV / Excel / JSON, preview data, see column types & missing % |
| **Step 2 — Configure & Run** | Choose imputation method, outlier strategy, normalization; run pipeline |
| **Step 3 — Results** | Pipeline Summary (step times) · Quality Report · Anomaly Detection · Data Preview |
| **Step 4 — Download** | Download cleaned dataset as CSV / Excel / JSON |
| **🗄️ Warehouse Viewer** | Browse all saved warehouse tables, filter columns, download per-table CSV |

### Warehouse Viewer
- Auto-selects `etl_results` (your latest pipeline run) by default
- Shows table row count, column count, total DB size
- Row slider (5–1000 rows), column multiselect filter
- Per-table CSV download button

---

## Data Quality Monitoring

Quality is scored across **4 dimensions** after every pipeline run:

| Dimension | Weight | Description |
|---|---|---|
| **Completeness** | 40% | % of non-null values across all cells |
| **Validity** | 30% | % of values matching expected types |
| **Consistency** | 20% | % of values obeying domain rules |
| **Uniqueness** | 10% | % of non-duplicate rows |
| **Overall** | — | Weighted average of all four |

Color coding: 🟢 ≥85% · 🟡 70–84% · 🔴 <70%

---

## Results & Abstract Compliance

| Abstract Requirement | Implementation | Status |
|---|---|---|
| Multi-source extraction | CSV, Excel, JSON, SQLite — `DataExtractor` | ✅ |
| Missing value detection | `DataProfiler` + per-column analysis | ✅ |
| Data cleaning & transformation | `DataCleaner` + `DataNormalizer` | ✅ |
| Warehouse loading | SQLite / MySQL / PostgreSQL — `WarehouseLoader` | ✅ |
| ML anomaly detection | Isolation Forest + IQR + Z-Score | ✅ |
| ML missing data imputation | KNN + Iterative/MICE (scipy) | ✅ |
| Data quality improvement | 4-dimensional `QualityMonitor` | ✅ |
| Python + Pandas + NumPy + Scikit-learn | All used across 13 modules | ✅ |
| SQL database storage | SQLite + MySQL + PostgreSQL (SQLAlchemy ≥ 2.0) | ✅ |
| Automated ETL pipeline | 8-step `IntelligentETLPipeline.run()` | ✅ |
| Reduces manual effort | One-click pipeline, zero manual steps | ✅ |

### **Score: 11 / 11 — Fully Aligned with Abstract**

---

## Future Improvements

1. **MySQL/PostgreSQL live testing** — connect to a live server and run full pipeline
2. **Real-time streaming** — Kafka/Spark integration for live data ingestion
3. **Deep learning imputation** — VAE or GAIN for complex missing patterns
4. **Automated feature engineering** — polynomial features, interaction terms
5. **Cloud deployment** — AWS RDS / Azure SQL as warehouse backends
6. **Model versioning** — MLflow to track ML model performance over time
7. **Data lineage tracking** — full column-level provenance
8. **Longitudinal quality dashboard** — track quality score trends across runs via SQLite history table

---

## Authors

Developed as an MTech Computer Science project.
**Topic:** Intelligent ETL Automation System for Data Warehouse Using Machine Learning

---

*Last Updated: April 2026*
#   i n t e l l i g e n t - e t l - d w d m  
 