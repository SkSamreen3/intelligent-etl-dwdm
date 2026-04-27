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

## 📁 Project Structure

```
intelligent-etl-dwdm/
├── app.py                          ← Streamlit UI (single-page, 5-section workflow)
├── main.py                         ← CLI entry point
├── requirements.txt                ← All Python dependencies
├── setup.py                        ← Package setup
├── .gitignore
├── PROJECT_IMPLEMENTATION.md       ← Full technical implementation document
│
├── config/
│   └── config.yaml                 ← Pipeline + database configuration (editable)
│
├── src/                            ← Core ETL modules (13 files)
│   ├── config.py                   ← YAML config loader (dot-notation access)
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
├── config/
│   └── config.yaml                 ← All pipeline & DB settings
│
├── data/
│   ├── raw/                        ← Drop your input CSV/Excel/JSON here
│   └── processed/                  ← Intermediate pipeline outputs
│
├── docs/                           ← Academic documentation (5 files)
├── models/                         ← Saved ML model artifacts
├── warehouse/                      ← warehouse.db (SQLite, auto-created on first run)
├── logs/                           ← etl.log (auto-generated per run)
└── tests/                          ← Unit & integration tests
```

---

## ⚙️ Installation & Setup

### Prerequisites
- Python **3.8** or higher
- pip package manager

### Clone & Install

```bash
# 1. Clone the repository
git clone https://github.com/SkSamreen3/intelligent-etl-dwdm.git
cd intelligent-etl-dwdm

# 2. (Recommended) Create a virtual environment
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux / macOS
source .venv/bin/activate

# 3. Install all dependencies
pip install -r requirements.txt
```

---

## ▶️ How to Run

### 🌐 Streamlit Web Interface (Recommended)

```bash
python -m streamlit run app.py
```

Open your browser at: **http://localhost:8501**

### 💻 CLI Pipeline

```bash
python main.py --input data/raw/your_dataset.csv
```

---

## 🗄️ Database Configuration

Switch the warehouse backend by changing **ONE line** in `config/config.yaml`:

### SQLite (Default — no setup required)
```yaml
warehouse:
  backend: sqlite
  database_path: warehouse/warehouse.db
```

### MySQL
```bash
pip install pymysql
# Run once in MySQL: CREATE DATABASE etl_warehouse;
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
# Run once in PostgreSQL: CREATE DATABASE etl_warehouse;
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

> No code changes needed — `WarehouseLoader.from_config()` auto-selects the correct backend.

---

## 🖥️ Streamlit UI Features

| Section | What You Can Do |
|---------|----------------|
| **Step 1 — Upload** | Upload CSV / Excel / JSON, preview data, view column types & missing % |
| **Step 2 — Configure & Run** | Choose imputation method, outlier strategy, normalization; one-click run |
| **Step 3 — Results** | Pipeline Summary · Quality Report · Anomaly Detection · Data Preview |
| **Step 4 — Download** | Export cleaned dataset as CSV / Excel / JSON |
| **🗄️ Warehouse Viewer** | Browse all warehouse tables, filter columns, download per-table CSV |

### 🗄️ Warehouse Viewer Features
- Auto-selects `etl_results` (latest pipeline run) by default
- Shows table **row count**, **column count**, **total DB size**
- Row slider (5–1000 rows), column multiselect filter
- Per-table CSV download

---

## 📊 Data Quality Monitoring

Quality is scored across **4 dimensions** after every pipeline run:

| Dimension | Weight | Formula |
|-----------|--------|---------|
| **Completeness** | 40% | `non_null_cells / total_cells × 100` |
| **Validity** | 30% | % values matching expected column types |
| **Consistency** | 20% | % values obeying cross-column domain rules |
| **Uniqueness** | 10% | `unique_rows / total_rows × 100` |
| **Overall Score** | — | `C×0.4 + V×0.3 + Co×0.2 + U×0.1` |

**Color coding:** 🟢 ≥ 85% · 🟡 70–84% · 🔴 < 70%

---

## ✅ Results & Abstract Compliance

| Abstract Requirement | Implementation | Status |
|---|---|---|
| Multi-source extraction | CSV, Excel, JSON, SQLite — `DataExtractor` | ✅ |
| Missing value detection | `DataProfiler` + per-column missing analysis | ✅ |
| Data cleaning & transformation | `DataCleaner` + `DataNormalizer` | ✅ |
| Warehouse loading | SQLite / MySQL / PostgreSQL — `WarehouseLoader` | ✅ |
| ML anomaly detection | Isolation Forest + IQR + Z-Score | ✅ |
| ML missing data imputation | KNN + Iterative/MICE (Scikit-learn) | ✅ |
| Data quality improvement | 4-dimensional `QualityMonitor` | ✅ |
| Python + Pandas + NumPy + Scikit-learn | Used across all 13 modules | ✅ |
| SQL database storage | SQLite + MySQL + PostgreSQL (SQLAlchemy ≥ 2.0) | ✅ |
| Automated ETL pipeline | 8-step `IntelligentETLPipeline.run()` | ✅ |
| Reduces manual effort | One-click pipeline, zero manual steps | ✅ |

### 🏆 Score: 11 / 11 — Fully Aligned with Abstract

---

## 🚀 Future Improvements

- [ ] **MySQL/PostgreSQL live testing** — connect to a live DB and run the full pipeline end-to-end
- [ ] **Real-time streaming** — Kafka / Spark integration for live data ingestion
- [ ] **Deep learning imputation** — VAE or GAIN for complex missing patterns
- [ ] **Automated feature engineering** — polynomial features, interaction terms
- [ ] **Cloud deployment** — AWS RDS / Azure SQL as warehouse backends
- [ ] **Model versioning** — MLflow to track ML model performance across runs
- [ ] **Data lineage tracking** — full column-level provenance
- [ ] **Longitudinal quality dashboard** — track quality score trends over multiple runs

---

## 👨‍💻 Author

Developed as an **MTech Computer Science** project.

**Topic:** Intelligent ETL Automation System for Data Warehouse Using Machine Learning

**GitHub:** [@SkSamreen3](https://github.com/SkSamreen3)

---

<p align="center">
  <i>Last Updated: April 2026 · Built with ❤️ using Python, Scikit-learn & Streamlit</i>
</p>