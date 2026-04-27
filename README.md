<h1 align="center">🏭 Intelligent ETL Automation System</h1>
<h3 align="center">for Data Warehouse Using Machine Learning</h3>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/Streamlit-1.20%2B-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white"/>
  <img src="https://img.shields.io/badge/Scikit--learn-1.0%2B-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white"/>
  <img src="https://img.shields.io/badge/SQLAlchemy-2.0%2B-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white"/>
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge"/>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/MTech-Computer%20Science-purple?style=flat-square"/>
  <img src="https://img.shields.io/badge/Domain-Data%20Warehousing%20%26%20Mining-orange?style=flat-square"/>
  <img src="https://img.shields.io/badge/Pipeline-8%20Steps-blue?style=flat-square"/>
  <img src="https://img.shields.io/badge/DB%20Support-SQLite%20%7C%20MySQL%20%7C%20PostgreSQL-lightgrey?style=flat-square"/>
</p>

---

## 📌 Overview

An end-to-end **Intelligent ETL Automation System** that replaces manual scripting with a fully automated, ML-driven pipeline. It extracts data from multiple sources, applies **machine learning** for missing value imputation and anomaly detection, enforces semantic integrity during cleaning, and loads production-ready data into a multi-database warehouse — all through a modern **Streamlit web interface**.

> **Zero manual intervention. One-click pipeline. Production-grade output.**

---

## 📋 Table of Contents

1. [Problem Statement](#-problem-statement)
2. [System Architecture](#-system-architecture)
3. [8-Step Pipeline](#-8-step-pipeline)
4. [Machine Learning Algorithms](#-machine-learning-algorithms)
5. [Technologies Used](#-technologies-used)
6. [Project Structure](#-project-structure)
7. [Installation & Setup](#-installation--setup)
8. [How to Run](#-how-to-run)
9. [Database Configuration](#-database-configuration)
10. [Streamlit UI Features](#-streamlit-ui-features)
11. [Data Quality Monitoring](#-data-quality-monitoring)
12. [Results & Compliance](#-results--abstract-compliance)
13. [Future Improvements](#-future-improvements)

---

## ❗ Problem Statement

Traditional ETL systems require significant manual effort and suffer from critical limitations:

| Limitation | Impact |
|---|---|
| Manual script writing per data source | High setup time, brittle pipelines |
| Static transformation rules | Cannot adapt to data variations |
| No intelligent missing value handling | Biased downstream analytics |
| No anomaly detection | Dirty data enters the warehouse |
| No data quality monitoring | Unreliable business intelligence |
| Single-database dependency | Limited deployment flexibility |

**This project solves all of the above** using ML-driven automation.

---

## 🏗️ System Architecture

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

## 🔄 8-Step Pipeline

| Step | Module | What It Does |
|------|--------|-------------|
| **1. Extract** | `data_extractor.py` | Ingests CSV, Excel, JSON, SQLite |
| **2. Profile** | `data_profiler.py` | Schema analysis, statistics, missing % per column |
| **3. Clean** | `data_cleaner.py` | Deduplication, Title Case, whitespace normalization |
| **4. Impute** | `missing_value_handler.py` | KNN / Iterative (MICE) — restores integer dtypes |
| **5. Detect** | `outlier_detector.py` | Isolation Forest / IQR / Z-Score anomaly flagging |
| **6. Normalize** | `data_normalizer.py` | Standard / Robust / MinMax scaling (internal only) |
| **7. Quality** | `quality_monitor.py` | 4-dimensional quality score with weighted formula |
| **8. Load** | `warehouse_loader.py` | Bulk insert into SQLite / MySQL / PostgreSQL |

---

## 🤖 Machine Learning Algorithms

### 1. KNN Imputation — `sklearn.impute.KNNImputer`
- Finds **K nearest neighbour rows** by feature similarity
- Fills missing cell with **distance-weighted average** of neighbours
- Parameters: `n_neighbors=5`, `weights='distance'`

### 2. Iterative / MICE Imputation — `sklearn.impute.IterativeImputer`
- Treats each column as a **regression target**
- Iterates multiple passes until convergence
- Best for **multi-variate correlated** missing patterns

### 3. Isolation Forest — `sklearn.ensemble.IsolationForest`
- Unsupervised anomaly detection via **random partitioning**
- Anomalies isolated in fewer splits → shorter path length
- Parameters: `n_estimators=100`, `contamination=0.05`, `random_state=42`

### 4. Statistical Methods — IQR & Z-Score
- **IQR:** Flag values outside `[Q1 − 1.5×IQR, Q3 + 1.5×IQR]`
- **Z-Score:** Flag values where `|z| > 3.0`

### 5. Feature Scaling
| Scaler | Formula | Best For |
|--------|---------|---------|
| `StandardScaler` | `(X − mean) / std` | Normally distributed data |
| `RobustScaler` | `(X − median) / IQR` | Skewed data with outliers |
| `MinMaxScaler` | `(X − min) / (max − min)` | Fixed `[0, 1]` range |

> ⚠️ Scaling is **internal only** — data is inverse-transformed before warehouse load and download.

---

## 🛠️ Technologies Used

| Category | Library / Tool | Version | Purpose |
|----------|---------------|---------|---------|
| Core | Python | 3.8+ | Programming language |
| Data | Pandas | ≥ 1.3 | DataFrame operations, I/O |
| Numerical | NumPy | ≥ 1.21 | Array math, NaN handling |
| ML | Scikit-learn | ≥ 1.0 | KNNImputer, IterativeImputer, IsolationForest, Scalers |
| ML | SciPy | ≥ 1.7 | Statistical functions |
| Database | SQLAlchemy | ≥ 2.0 | Unified DB abstraction |
| Database | pymysql | ≥ 1.0 | MySQL driver |
| Database | psycopg2-binary | ≥ 2.9 | PostgreSQL driver |
| Config | PyYAML | ≥ 5.4 | YAML configuration loading |
| UI | Streamlit | ≥ 1.20 | Interactive web dashboard |
| Excel | openpyxl | ≥ 3.6 | Excel read/write |
| Testing | pytest | ≥ 6.2 | Unit testing |

---

