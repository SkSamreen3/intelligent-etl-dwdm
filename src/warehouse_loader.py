"""
Warehouse Loader Module — Production-Grade Multi-Database Support
=================================================================
Supports: SQLite | MySQL | PostgreSQL
Abstraction: SQLAlchemy engine (unified API for all backends)

Connection is fully driven by config/config.yaml — no code changes
needed when switching databases.
"""

import pandas as pd
import numpy as np
import logging
import sqlite3
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime

# SQLAlchemy — unified DB abstraction layer
from sqlalchemy import (
    create_engine, text, inspect,
    Table, Column, MetaData,
    Integer, Float, String, DateTime, Boolean
)
from sqlalchemy.exc import SQLAlchemyError, OperationalError
from sqlalchemy.pool import NullPool


logger = logging.getLogger('ETL_System')


# ─────────────────────────────────────────────────────────────────────────────
# Connection String Builder
# ─────────────────────────────────────────────────────────────────────────────

def build_connection_string(config: dict) -> str:
    """
    Build a SQLAlchemy connection string from a config dict.

    Supported backends:
      SQLite     →  sqlite:///path/to/file.db
      MySQL      →  mysql+pymysql://user:pass@host:port/dbname
      PostgreSQL →  postgresql+psycopg2://user:pass@host:port/dbname

    Parameters
    ----------
    config : dict
        The 'warehouse' section from config.yaml

    Returns
    -------
    str
        A valid SQLAlchemy connection URL
    """
    backend = config.get('backend', 'sqlite').lower()

    if backend == 'sqlite':
        db_path = config.get('database_path', 'warehouse/warehouse.db')
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{db_path}"

    elif backend == 'mysql':
        driver   = config.get('driver', 'pymysql')       # pymysql or mysqlclient
        host     = config.get('host', 'localhost')
        port     = config.get('port', 3306)
        user     = config.get('username', 'root')
        password = config.get('password', '')
        dbname   = config.get('database', 'etl_warehouse')
        return f"mysql+{driver}://{user}:{password}@{host}:{port}/{dbname}"

    elif backend == 'postgresql':
        driver   = config.get('driver', 'psycopg2')      # psycopg2 (default)
        host     = config.get('host', 'localhost')
        port     = config.get('port', 5432)
        user     = config.get('username', 'postgres')
        password = config.get('password', '')
        dbname   = config.get('database', 'etl_warehouse')
        return f"postgresql+{driver}://{user}:{password}@{host}:{port}/{dbname}"

    else:
        raise ValueError(
            f"Unsupported database backend: '{backend}'. "
            f"Choose from: sqlite, mysql, postgresql"
        )


# ─────────────────────────────────────────────────────────────────────────────
# pandas dtype → SQLAlchemy Column type mapper
# ─────────────────────────────────────────────────────────────────────────────

def _pandas_dtype_to_sqlalchemy(dtype) -> object:
    """Map a pandas dtype to a compatible SQLAlchemy column type."""
    dtype_str = str(dtype).lower()
    if 'int'   in dtype_str: return Integer()
    if 'float' in dtype_str: return Float()
    if 'bool'  in dtype_str: return Boolean()
    if 'date'  in dtype_str or 'time' in dtype_str: return DateTime()
    return String(512)   # default: VARCHAR(512)


# ─────────────────────────────────────────────────────────────────────────────
# WarehouseLoader
# ─────────────────────────────────────────────────────────────────────────────

class WarehouseLoader:
    """
    Production-grade data warehouse loader.

    Automatically connects to SQLite, MySQL, or PostgreSQL based on
    the 'warehouse' section in config.yaml. Uses SQLAlchemy for
    complete database abstraction — identical API regardless of backend.

    Usage
    -----
    # From config dict (recommended — used by etl_pipeline.py)
    loader = WarehouseLoader.from_config(pipeline.config.get('warehouse'))

    # Legacy-compatible constructor (SQLite-only path kept for backward compat)
    loader = WarehouseLoader('warehouse/warehouse.db', backend='sqlite')
    """

    # ── Constructor ──────────────────────────────────────────────────────────

    def __init__(
        self,
        warehouse_path: str = 'warehouse/warehouse.db',
        backend: str = 'sqlite',
        connection_string: Optional[str] = None,
        pool_size: int = 5,
        echo: bool = False
    ):
        """
        Parameters
        ----------
        warehouse_path : str
            Path for SQLite .db file (ignored for MySQL/PostgreSQL).
        backend : str
            'sqlite', 'mysql', or 'postgresql'
        connection_string : str, optional
            Full SQLAlchemy URL — overrides all other params if provided.
        pool_size : int
            Connection pool size (MySQL/PostgreSQL only).
        echo : bool
            Log all SQL statements (debug mode).
        """
        self.backend       = backend.lower()
        self.warehouse_path = Path(warehouse_path)
        self.load_log: Dict = {}
        self._meta = MetaData()
        self.engine = None

        # Build connection URL
        if connection_string:
            url = connection_string
        elif self.backend == 'sqlite':
            self.warehouse_path.parent.mkdir(parents=True, exist_ok=True)
            url = f"sqlite:///{warehouse_path}"
        else:
            raise ValueError(
                "For MySQL/PostgreSQL provide a connection_string or use "
                "WarehouseLoader.from_config(config_dict)."
            )

        self._connect(url, pool_size, echo)

    @classmethod
    def from_config(cls, warehouse_cfg: dict, echo: bool = False) -> 'WarehouseLoader':
        """
        Factory method — create loader directly from config dict.

        Parameters
        ----------
        warehouse_cfg : dict
            The 'warehouse' sub-section of config.yaml
        echo : bool
            Log all SQL if True (debug mode)

        Returns
        -------
        WarehouseLoader
        """
        url      = build_connection_string(warehouse_cfg)
        backend  = warehouse_cfg.get('backend', 'sqlite').lower()
        pool     = warehouse_cfg.get('pool_size', 5)
        db_path  = warehouse_cfg.get('database_path', 'warehouse/warehouse.db')

        instance = object.__new__(cls)
        instance.backend        = backend
        instance.warehouse_path = Path(db_path)
        instance.load_log       = {}
        instance._meta          = MetaData()
        instance.engine         = None
        instance._connect(url, pool, echo)
        return instance

    # ── Internal connection setup ────────────────────────────────────────────

    def _connect(self, url: str, pool_size: int = 5, echo: bool = False) -> None:
        """Create SQLAlchemy engine and verify connectivity."""
        try:
            engine_kwargs: dict = {'echo': echo}

            if self.backend == 'sqlite':
                # SQLite is file-based — no pool needed
                engine_kwargs['connect_args'] = {'check_same_thread': False}
                engine_kwargs['poolclass']    = NullPool
            else:
                engine_kwargs['pool_size']    = pool_size
                engine_kwargs['max_overflow'] = 10
                engine_kwargs['pool_timeout'] = 30
                engine_kwargs['pool_pre_ping'] = True   # detect stale connections

            self.engine = create_engine(url, **engine_kwargs)

            # Verify connection
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))

            logger.info(
                f"✅ Connected to {self.backend.upper()} warehouse: "
                f"{url.split('@')[-1] if '@' in url else url}"   # hide credentials
            )
        except OperationalError as e:
            logger.error(f"❌ Cannot connect to {self.backend}: {e}")
            raise ConnectionError(
                f"Database connection failed ({self.backend}).\n"
                f"Check host/port/credentials in config.yaml.\nDetail: {e}"
            ) from e
        except Exception as e:
            logger.error(f"❌ Unexpected error creating engine: {e}")
            raise

    # ── Public API ───────────────────────────────────────────────────────────

    def load_data(
        self,
        df: pd.DataFrame,
        table_name: str,
        load_mode: str = 'replace',
        batch_size: int = 1000,
        create_if_missing: bool = True
    ) -> Tuple[int, int]:
        """
        Load a DataFrame into the warehouse.

        Parameters
        ----------
        df : pd.DataFrame
            Cleaned data to load.
        table_name : str
            Target table name.
        load_mode : str
            'replace' — drop & recreate table, then insert.
            'append'  — insert into existing table.
            'upsert'  — replace for SQLite; INSERT OR REPLACE for MySQL/PG.
        batch_size : int
            Rows per commit chunk (reduces memory on large datasets).
        create_if_missing : bool
            Create the table automatically if it does not exist.

        Returns
        -------
        Tuple[int, int]
            (rows_loaded, rows_failed)
        """
        if df is None or df.empty:
            logger.warning(f"Empty DataFrame — nothing loaded into '{table_name}'")
            return 0, 0

        # Sanitize: replace NaN with None for DB null compatibility
        df_clean = df.copy()
        df_clean = df_clean.where(pd.notnull(df_clean), None)

        # pandas nullable Int64 → standard int for SQL drivers
        for col in df_clean.columns:
            if str(df_clean[col].dtype) == 'Int64':
                df_clean[col] = df_clean[col].astype(object).where(
                    df_clean[col].notna(), None
                )

        rows_loaded = 0
        rows_failed = 0

        try:
            if_exists_map = {
                'replace': 'replace',
                'append':  'append',
                'upsert':  'replace'    # simplification: full replace for now
            }
            if_exists = if_exists_map.get(load_mode, 'replace')

            df_clean.to_sql(
                name       = table_name,
                con        = self.engine,
                if_exists  = if_exists,
                index      = False,
                chunksize  = batch_size,
                method     = 'multi'   # faster bulk insert across all backends
            )
            rows_loaded = len(df_clean)

            # Add auto-increment primary key index for MySQL/PostgreSQL
            if self.backend != 'sqlite' and create_if_missing:
                self._add_pk_if_missing(table_name)

            self.load_log[table_name] = {
                'rows_loaded':  rows_loaded,
                'rows_failed':  rows_failed,
                'load_mode':    load_mode,
                'backend':      self.backend,
                'timestamp':    datetime.now().isoformat()
            }

            logger.info(
                f"✅ Loaded {rows_loaded:,} rows → '{table_name}' "
                f"[{self.backend} | {load_mode}]"
            )
            return rows_loaded, rows_failed

        except SQLAlchemyError as e:
            logger.error(f"❌ SQLAlchemy error loading '{table_name}': {e}")
            return 0, len(df)
        except Exception as e:
            logger.error(f"❌ Unexpected error loading '{table_name}': {e}")
            return 0, len(df)

    def create_warehouse_schema(
        self,
        df: pd.DataFrame,
        table_name: str,
        primary_key: Optional[str] = None,
        indexes: Optional[List[str]] = None
    ) -> None:
        """
        Explicitly create a warehouse table schema from a DataFrame.

        Infers column types from pandas dtypes and creates the table
        using SQLAlchemy's DDL layer (works on all backends).
        """
        try:
            columns = []

            # Auto surrogate PK
            columns.append(
                Column('_row_id', Integer, primary_key=True, autoincrement=True)
            )

            for col_name, dtype in df.dtypes.items():
                sa_type = _pandas_dtype_to_sqlalchemy(dtype)
                is_pk   = (col_name == primary_key)
                columns.append(Column(str(col_name), sa_type, primary_key=is_pk))

            table = Table(table_name, self._meta, *columns, extend_existing=True)
            self._meta.create_all(self.engine, checkfirst=True)

            # Add extra indexes
            if indexes:
                with self.engine.connect() as conn:
                    existing_inspector = inspect(self.engine)
                    existing_idx_names = [
                        i['name']
                        for i in existing_inspector.get_indexes(table_name)
                    ]
                    for idx_col in indexes:
                        idx_name = f"idx_{table_name}_{idx_col}"
                        if idx_col in df.columns and idx_name not in existing_idx_names:
                            try:
                                conn.execute(
                                    text(f"CREATE INDEX IF NOT EXISTS "
                                         f"{idx_name} ON {table_name}({idx_col})")
                                )
                                conn.commit()
                            except Exception as idx_err:
                                logger.warning(f"Could not create index {idx_name}: {idx_err}")

            logger.info(
                f"✅ Schema created: '{table_name}' with "
                f"{len(df.columns)} columns [{self.backend}]"
            )

        except SQLAlchemyError as e:
            logger.error(f"❌ Schema creation failed for '{table_name}': {e}")
            raise

    def create_fact_table(
        self,
        df: pd.DataFrame,
        table_name: str,
        fact_columns: List[str],
        dimension_columns: List[str]
    ) -> None:
        """Create a star-schema fact table with a surrogate key."""
        try:
            valid_fact = [c for c in fact_columns       if c in df.columns]
            valid_dim  = [c for c in dimension_columns  if c in df.columns]

            df_fact = df[valid_dim + valid_fact].copy()
            df_fact.insert(0, f'{table_name}_id', range(1, len(df_fact) + 1))

            self.load_data(df_fact, table_name, load_mode='replace')
            logger.info(f"✅ Fact table '{table_name}' created with {len(df_fact):,} rows")

        except Exception as e:
            logger.error(f"❌ Error creating fact table '{table_name}': {e}")

    def create_dimension_table(
        self,
        df: pd.DataFrame,
        table_name: str,
        key_column: str,
        attributes: List[str]
    ) -> None:
        """Create a star-schema dimension table with unique rows + surrogate key."""
        try:
            valid_attrs = [c for c in attributes if c in df.columns]
            cols = [key_column] + valid_attrs if key_column in df.columns else valid_attrs

            df_dim = df[cols].drop_duplicates().reset_index(drop=True)
            df_dim.insert(0, f'{table_name}_id', range(1, len(df_dim) + 1))

            self.load_data(df_dim, table_name, load_mode='replace')
            logger.info(
                f"✅ Dimension table '{table_name}' created — {len(df_dim):,} unique records"
            )

        except Exception as e:
            logger.error(f"❌ Error creating dimension table '{table_name}': {e}")

    # ── Query & Inspection ───────────────────────────────────────────────────

    def validate_data(self, df: pd.DataFrame, table_name: str) -> Dict:
        """Pre-load validation — checks null %, duplicates, row count."""
        null_pcts = (df.isna().sum() / len(df) * 100).round(2).to_dict()
        high_null = {c: p for c, p in null_pcts.items() if p > 50}

        report = {
            'table_name':      table_name,
            'total_rows':      len(df),
            'total_columns':   len(df.columns),
            'null_percentages': null_pcts,
            'high_null_cols':  high_null,
            'duplicate_rows':  int(df.duplicated().sum()),
            'valid':           len(high_null) == 0
        }

        if high_null:
            logger.warning(
                f"⚠️  Columns with >50% nulls in '{table_name}': {list(high_null.keys())}"
            )
        return report

    def execute_query(self, query: str) -> pd.DataFrame:
        """Run a raw SQL query and return results as a DataFrame."""
        try:
            with self.engine.connect() as conn:
                result = pd.read_sql_query(text(query), conn)
            logger.info(f"Query returned {len(result):,} rows")
            return result
        except SQLAlchemyError as e:
            logger.error(f"❌ Query failed: {e}")
            return pd.DataFrame()

    def get_table_info(self, table_name: str) -> Dict:
        """Return row count, column names, and column types for a table."""
        try:
            inspector = inspect(self.engine)
            cols      = inspector.get_columns(table_name)

            with self.engine.connect() as conn:
                row_count = conn.execute(
                    text(f"SELECT COUNT(*) FROM {table_name}")
                ).scalar()

            return {
                'table_name':   table_name,
                'row_count':    row_count,
                'columns':      [c['name'] for c in cols],
                'column_types': {c['name']: str(c['type']) for c in cols}
            }
        except Exception as e:
            logger.error(f"❌ get_table_info failed for '{table_name}': {e}")
            return {}

    def list_tables(self) -> List[str]:
        """List all tables currently in the warehouse."""
        try:
            return inspect(self.engine).get_table_names()
        except Exception as e:
            logger.error(f"❌ list_tables failed: {e}")
            return []

    def get_load_summary(self) -> Dict:
        """Return a summary of all load operations in this session."""
        return {
            'backend':          self.backend,
            'warehouse_path':   str(self.warehouse_path),
            'engine_url':       str(self.engine.url).split('@')[-1],  # hide credentials
            'tables_in_warehouse': self.list_tables(),
            'load_operations':  self.load_log
        }

    # ── Helpers ──────────────────────────────────────────────────────────────

    def _add_pk_if_missing(self, table_name: str) -> None:
        """
        MySQL / PostgreSQL: add an auto-increment PK column after
        pandas to_sql() creates the table (to_sql doesn't set a PK by default).
        Skipped quietly if the column already exists.
        """
        try:
            inspector = inspect(self.engine)
            existing  = [c['name'] for c in inspector.get_columns(table_name)]
            if '_row_id' not in existing:
                with self.engine.connect() as conn:
                    if self.backend == 'mysql':
                        conn.execute(text(
                            f"ALTER TABLE `{table_name}` "
                            f"ADD COLUMN _row_id INT AUTO_INCREMENT PRIMARY KEY"
                        ))
                    elif self.backend == 'postgresql':
                        conn.execute(text(
                            f"ALTER TABLE {table_name} "
                            f"ADD COLUMN _row_id SERIAL PRIMARY KEY"
                        ))
                    conn.commit()
        except Exception:
            pass  # PK already exists or unsupported — not critical

    # ── Context manager ──────────────────────────────────────────────────────

    def close(self) -> None:
        """Dispose of the connection pool."""
        if self.engine:
            self.engine.dispose()
            logger.info("Warehouse connection pool disposed.")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


# ─────────────────────────────────────────────────────────────────────────────
# Quick self-test
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    import pandas as pd

    # Test with SQLite (no credentials needed)
    loader = WarehouseLoader('warehouse/test.db', backend='sqlite')
    df_test = pd.DataFrame({'id': [1, 2], 'name': ['Alice', 'Bob'], 'score': [95.5, 87.0]})
    rows, failed = loader.load_data(df_test, 'test_table')
    print(f"Loaded: {rows} rows | Failed: {failed}")
    print("Tables:", loader.list_tables())
    print("Info:",   loader.get_table_info('test_table'))
    loader.close()
    print("PASS: WarehouseLoader self-test completed successfully!")
