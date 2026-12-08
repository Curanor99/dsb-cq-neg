from pathlib import Path

import duckdb

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_FILE = PROJECT_ROOT / "tpcds.duckdb"


def ensure_duckdb_version():
    if duckdb.__version__ != "2.0.0":
        raise RuntimeError(
            f"DuckDB 2.0.0 is required, found {duckdb.__version__}"
        )


def get_connection(create_database = False, timeout = None):
    ensure_duckdb_version()

    if not create_database and not DATABASE_FILE.exists():
        raise FileNotFoundError(
            f"DuckDB database not found at {DATABASE_FILE}. "
            "Run scripts/py/duckdb/init_database.py first."
        )

    connection = duckdb.connect(str(DATABASE_FILE))

    connection.execute("SET memory_limit = '16GB'")
    connection.execute("SET threads = 4")
    connection.execute("SET preserve_insertion_order = false")
    connection.execute("SET max_temp_directory_size = '100GB'")

    if timeout is not None:
        connection.execute(f"SET max_execution_time = {timeout}")

    connection.execute("SET enable_profiling = 'no_output'")

    connection.execute("""
        SET tracked_metrics = [
            'query.*',
            'parser.*',
            'planner.*',
            'optimizer.total_time',
            'physical_planner.*',
            'operator.*'
        ]
    """)

    return connection