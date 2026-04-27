# Intelligent ETL Automation System for Data Warehouse Using Machine Learning
### MTech Computer Science — Project Implementation Document
**Last Updated:** April 2026

---

## 1. Project Abstract

This project implements an **Intelligent ETL (Extract, Transform, Load) Automation System** for populating a data warehouse using supervised and unsupervised machine learning techniques. The system automates the complete data pipeline — from raw ingestion to quality-validated warehouse loading — with zero manual intervention.

Key capabilities:
- ML-based missing value imputation (KNN, Iterative/MICE)
- Unsupervised anomaly detection (Isolation Forest, IQR, Z-Score)
- Data quality monitoring with multi-dimensional scoring
- Semantic-safe data cleaning with integrity preservation
- Production-grade multi-database warehouse (SQLite / MySQL / PostgreSQL)
- Interactive Streamlit dashboard with step-by-step pipeline transparency and built-in Warehouse Viewer

---

## 2. System Architecture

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
│  Step 2: Profile      ──► DataProfiler        (schema + stats)       │
│  Step 3: Clean        ──► DataCleaner         (dedup, title case)    │
│  Step 4: Impute       ──► MissingValueHandler (KNN / Iterative)      │
│  Step 5: Detect       ──► OutlierDetector     (Isolation Forest)     │
│  Step 6: Normalize    ──► DataNormalizer      (Standard/Robust)      │
│  Step 7: Quality      ──► QualityMonitor      (4-dim scoring)        │
│  Step 8: Load         ──► WarehouseLoader     (SQLite/MySQL/PgSQL)   │
└──────────────────────────────────────────────────────────────────────┘
```

---

## 3. File & Directory Structure

```
DWDM/
├── app.py                          ← Streamlit UI (single-page, no sidebar)
├── main.py                         ← CLI entry point
├── requirements.txt                ← Python dependencies
├── setup.py                        ← Package setup
├── .gitignore
├── PROJECT_IMPLEMENTATION.md       ← This document
│
├── config/
│   └── config.yaml                 ← All pipeline + DB settings (editable)
│
├── src/                            ← Core ETL modules
│   ├── __init__.py
│   ├── config.py                   ← Config loader (YAML + dot-notation)
│   ├── data_extractor.py           ← Multi-format ingestion
│   ├── data_profiler.py            ← Schema analysis & statistics
│   ├── data_cleaner.py             ← Cleaning: dedup, title-case, whitespace
│   ├── missing_value_handler.py    ← ML imputation + integer restoration
│   ├── outlier_detector.py         ← Anomaly detection (3 methods)
│   ├── data_normalizer.py          ← Scaling + inverse_transform
│   ├── discrete_data_handler.py    ← Count/integer column constraints
│   ├── quality_monitor.py          ← 4-dimensional quality scoring
│   ├── warehouse_loader.py         ← Multi-DB warehouse (SQLAlchemy)
│   ├── etl_pipeline.py             ← Master orchestrator
│   └── utils.py                    ← Shared helpers
│
├── data/
│   ├── raw/                        ← Input datasets (CSV/Excel/JSON)
│   └── processed/                  ← Intermediate pipeline outputs
│
├── docs/                           ← Academic documentation
│   ├── 01_PROBLEM_STATEMENT.md
│   ├── 02_LITERATURE_REVIEW.md
│   ├── 03_ALGORITHMS.md
│   ├── IMPLEMENTATION_GUIDE.md
│   └── RESULTS_AND_OUTCOMES.md
│
├── models/                         ← Saved ML model artifacts
├── warehouse/                      ← SQLite .db files (warehouse.db)
├── logs/                           ← etl.log (auto-generated)
└── tests/                          ← Unit & integration tests
```

---

## 4. Module Descriptions

### 4.1 `src/etl_pipeline.py` — Master Orchestrator
The `IntelligentETLPipeline` class coordinates all 8 steps sequentially. Each step records:
- **`duration_s`** — execution time in seconds
- **Key metrics** — rows processed, cells imputed, anomalies found, quality score

Runtime config patching (from UI):
```python
pipeline.config.set("missing_values.method", "knn")
pipeline.config.set("outlier_detection.method", "isolation_forest")
pipeline.config.set("normalization.method", "standard")
```

Warehouse is now loaded via factory method:
```python
warehouse_cfg = self.config.get('warehouse', {})
self.warehouse = WarehouseLoader.from_config(warehouse_cfg)
```

---

### 4.2 `src/data_cleaner.py` — Semantic-Safe Cleaning

| Operation | Method | What It Does |
|---|---|---|
| **Deduplication** | `remove_duplicates()` | Exact row removal |
| **Whitespace normalization** | `normalize_whitespace()` | Strip + collapse spaces (NaN-safe) |
| **Semantic case** | `standardize_case()` | Title Case — e.g., "electronic city" → "Electronic City" |
| **Missing pattern marking** | `mark_missing_patterns()` | Converts NULL/NA/nan/-- → NaN |
| **Consistency check** | `check_consistency()` | Flags domain violations |

**Key bug fixes:**
- `standardize_case()` now uses `.notna()` mask — NaN values are never converted to `"nan"` string
- Changed from all-lowercase to Title Case for semantic correctness

---

### 4.3 `src/missing_value_handler.py` — ML Imputation

**KNN Imputation** (`_impute_knn`):
- Uses K-Nearest Neighbours to find rows with similar patterns
- Weights neighbours by distance (closer = more influence)

**Iterative/MICE Imputation** (`_impute_iterative`):
- Treats each column as a regression target iteratively
- Converges to stable imputed values over multiple passes

**Integer Column Restoration (critical fix):**
```
Problem: pandas reads CSV with NaN in int column → promotes dtype to float64
         KNN/Iterative always output numpy floats → balcony=1 becomes 1.329295

Fix:
  BEFORE imputation: detect "effectively integer" columns
    → (non_null == non_null.round(0)).all()
  AFTER imputation: round(0).clip(lower=0).astype('Int64')
```

**Index Preservation fix:**
```python
pd.DataFrame(imputed_data, columns=cols, index=original_index)
```

---

### 4.4 `src/outlier_detector.py` — Anomaly Detection

| Method | Algorithm | Best For |
|--------|-----------|----------|
| `isolation_forest` | Random partitioning — anomalies isolated faster | High-dimensional, mixed data |
| `iqr` | Flag values outside Q1−1.5×IQR, Q3+1.5×IQR | Simple numeric columns |
| `zscore` | Flag values where \|z\| > 3.0 | Normally distributed data |

Default strategy: **flag** (do not remove, mark `is_outlier = -1`).

---

### 4.5 `src/data_normalizer.py` — Scaling with Integrity

Scaling is **strictly internal** to the ML pipeline:
```python
# skip label-encoded categoricals and discrete count columns
skip_scaling = set(label_encoded_cols) | set(discrete_cols)

# inverse-transform before warehouse load and download
df_processed = self.normalizer.inverse_transform_dataframe(df_processed)
```

---

### 4.6 `src/warehouse_loader.py` — Production Multi-DB Warehouse ✅ UPGRADED

**Architecture:** SQLAlchemy engine (unified API for all backends)

```python
# build_connection_string() auto-generates URL from config:
# SQLite    → sqlite:///warehouse/warehouse.db
# MySQL     → mysql+pymysql://user:pass@host:3306/db
# PostgreSQL→ postgresql+psycopg2://user:pass@host:5432/db

loader = WarehouseLoader.from_config(config.get('warehouse'))
rows_loaded, failed = loader.load_data(df, 'etl_results')
```

**Production features:**
- `from_config()` classmethod — single entry point, auto-selects backend
- `build_connection_string()` — generates correct SQLAlchemy URL per backend
- Connection pool: `pool_size=5`, `pool_pre_ping=True` (stale connection detection)
- Bulk insert via `method='multi'` — fast on all backends
- Auto PK column (`_row_id`) for MySQL/PostgreSQL after `to_sql()`
- Credential masking in all log output
- `Int64` nullable pandas type serialized correctly for SQL drivers
- Fact table and dimension table creation (star schema)

---

### 4.7 `src/quality_monitor.py` — 4-Dimensional Quality Scoring

| Dimension | Formula |
|-----------|---------|
| **Completeness** | `non_null_cells / total_cells × 100` |
| **Validity** | Custom per-column type checks |
| **Consistency** | Cross-column domain rule checks |
| **Uniqueness** | `unique_rows / total_rows × 100` |
| **Overall** | `Completeness×0.4 + Validity×0.3 + Consistency×0.2 + Uniqueness×0.1` |

---

## 5. Configuration (`config/config.yaml`)

### Database Configuration — Switch with ONE line

```yaml
warehouse:
  backend: sqlite          # ← Change to: mysql  OR  postgresql

  # SQLite (default)
  database_path: warehouse/warehouse.db

  # MySQL (uncomment to use)
  # driver: pymysql
  # host: localhost
  # port: 3306
  # username: root
  # password: your_password
  # database: etl_warehouse

  # PostgreSQL (uncomment to use)
  # driver: psycopg2
  # host: localhost
  # port: 5432
  # username: postgres
  # password: your_password
  # database: etl_warehouse

  pool_size: 5
  batch_size: 1000
```

---

## 6. Streamlit UI (`app.py`) — Production Design

**Design:** Single-page, no sidebar, 5-section top-to-bottom workflow.

| Section | Key Features |
|---------|-------------|
| **Step 1: Upload** | Format cards (CSV/Excel/JSON), data preview, column types, missing % |
| **Step 2: Configure & Run** | 3 dropdowns (imputation/outlier/normalization), progress bar |
| **Step 3: Results** | KPI strip, 4 tabs: Pipeline Summary \| Quality Report \| Anomaly Detection \| Data Preview |
| **Step 4: Download** | CSV / Excel / JSON with before/after comparison |
| **🗄️ Warehouse Viewer** | Browse all warehouse tables, row slider, column filter, per-table CSV download |

**Warehouse Viewer (NEW):**
- Auto-selects `etl_results` (latest pipeline run) by default
- Shows table metrics: row count, column count, DB size
- Adjustable row slider (5–1000 rows)
- Optional column filter via multiselect
- Per-table download button with unique key (no Streamlit conflicts)

---

## 7. Bug Fixes Applied

| # | File | Bug | Fix |
|---|------|-----|-----|
| 1 | `data_cleaner.py` | `astype(str).str.lower()` → `NaN` becomes string `"nan"` | Use `.notna()` mask |
| 2 | `data_cleaner.py` | All-lowercase destroys semantic meaning | Changed to Title Case |
| 3 | `missing_value_handler.py` | `pd.DataFrame(array)` resets index → misalignment | Pass `index=original_index` |
| 4 | `missing_value_handler.py` | `select_dtypes(int)` misses NaN-promoted float64 cols | Detect via `(non_null == non_null.round(0)).all()` |
| 5 | `missing_value_handler.py` | Imputer outputs floats → `balcony=1.329` | `round(0).clip(lower=0).astype('Int64')` after impute |
| 6 | `etl_pipeline.py` | `pd.concat` on mismatched indices → NaN-fill | In-place column assignment |
| 7 | `etl_pipeline.py` | Scaler applied to encoded categoricals | Build `skip_scaling` set |
| 8 | `etl_pipeline.py` | `warehouse_path` variable removed but still referenced | Fixed to `warehouse_cfg.get('database_path', ...)` |
| 9 | `warehouse_loader.py` | Only SQLite supported (partial) | Full SQLAlchemy multi-DB upgrade |
| 10 | `app.py` | Duplicate download button key → Streamlit error | Added `key=f"wh_dl_{table}"` |
| 11 | `app.py` | Warehouse viewer defaulted to wrong table | Auto-selects `etl_results` if present |

---

## 8. How to Run

```bash
# Install dependencies
pip install -r requirements.txt

# Start Streamlit app
python -m streamlit run app.py

# CLI pipeline
python main.py --input data/raw/Bengaluru_House_Data.csv
```

App opens at: **http://localhost:8501**

---

## 9. Abstract Compliance Score

| Abstract Requirement | Implementation | Status |
|---|---|---|
| Multi-source extraction | CSV, Excel, JSON, SQLite via `DataExtractor` | ✅ |
| Missing value detection | `DataProfiler` + `analyze_missing_values()` | ✅ |
| Data cleaning & transformation | `DataCleaner` + `DataNormalizer` | ✅ |
| Warehouse loading | `WarehouseLoader` — SQLite/MySQL/PostgreSQL | ✅ |
| ML anomaly detection | Isolation Forest, IQR, Z-Score | ✅ |
| ML missing data | KNN + Iterative/MICE (sklearn) | ✅ |
| Data quality improvement | `QualityMonitor` — 4-dimensional scoring | ✅ |
| Python + Pandas + NumPy + Scikit-learn | Used in all 13 modules | ✅ |
| SQL database | SQLite + MySQL + PostgreSQL (SQLAlchemy) | ✅ **FULL** |
| Automated ETL pipeline | 8-step orchestrated `IntelligentETLPipeline.run()` | ✅ |
| Reduces manual effort | One-click pipeline, zero manual steps | ✅ |

### **Final Score: 11/11 — Fully Aligned with Abstract**
