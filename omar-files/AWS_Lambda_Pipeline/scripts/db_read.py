"""Read-only access to the project PostgreSQL database (RDS tfashion-agents-db).

Safety: the connection is opened with psycopg's read_only=True, so every transaction is READ ONLY and PostgreSQL
itself rejects INSERT / UPDATE / DELETE / DDL. Queries must also start with SELECT, WITH, SHOW, EXPLAIN or TABLE,
and every session is rolled back, never committed.

Credentials are never read from or written to this project: the password comes from libpq's own sources
(PGPASSWORD in the environment, or %APPDATA%\\postgresql\\pgpass.conf).

Usage (.venv-aws/Scripts/python.exe scripts/db_read.py ...):
  --databases                      list databases
  --tables                         list tables / views with row estimates
  --describe <schema.table>        columns and types
  --sql "SELECT ..." [--limit N]   run a read-only query (default limit 50 rows printed)
  --out <name>                     also save the full query result to runs/db/<name>.csv
"""
from __future__ import annotations

import argparse
import re

import pandas as pd
import psycopg

from _common import CONFIG, PIPELINE_DIR, ensure_inside_pipeline

READ_ONLY_START = re.compile(r"^\s*(select|with|show|explain|table)\b", re.IGNORECASE)
LIST_TABLES = """
SELECT n.nspname AS schema, c.relname AS name,
       CASE c.relkind WHEN 'r' THEN 'table' WHEN 'v' THEN 'view' WHEN 'm' THEN 'matview'
                      WHEN 'p' THEN 'partitioned' END AS kind,
       c.reltuples::bigint AS approx_rows
FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE c.relkind IN ('r', 'v', 'm', 'p') AND n.nspname NOT IN ('pg_catalog', 'information_schema')
      AND n.nspname NOT LIKE 'pg_toast%'
ORDER BY 1, 2
"""
DESCRIBE = """
SELECT column_name, data_type, is_nullable
FROM information_schema.columns WHERE table_schema = %s AND table_name = %s ORDER BY ordinal_position
"""


def connect(database: str | None) -> psycopg.Connection:
    db = CONFIG["database"]
    conn = psycopg.connect(host=db["host"], port=db["port"], user=db["user"], dbname=database or db["dbname"],
                           sslmode="require", connect_timeout=15, application_name="capstone-read-only")
    conn.read_only = True
    return conn


def query(conn: psycopg.Connection, sql: str, params: tuple = ()) -> pd.DataFrame:
    if not READ_ONLY_START.match(sql):
        raise SystemExit("only SELECT / WITH / SHOW / EXPLAIN / TABLE queries are allowed")
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            columns = [d.name for d in cur.description] if cur.description else []
            return pd.DataFrame(cur.fetchall(), columns=columns)
    finally:
        conn.rollback()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--database", help="database name (default from config.json)")
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--databases", action="store_true")
    group.add_argument("--tables", action="store_true")
    group.add_argument("--describe", metavar="SCHEMA.TABLE")
    group.add_argument("--sql")
    ap.add_argument("--limit", type=int, default=50, help="rows to print")
    ap.add_argument("--out", help="save the full result to runs/db/<name>.csv")
    args = ap.parse_args()

    with connect(args.database) as conn:
        if args.databases:
            frame = query(conn, "SELECT datname AS database FROM pg_database WHERE NOT datistemplate ORDER BY 1")
        elif args.tables:
            frame = query(conn, LIST_TABLES)
        elif args.describe:
            schema, _, table = args.describe.rpartition(".")
            frame = query(conn, DESCRIBE, (schema or "public", table))
        else:
            frame = query(conn, args.sql)

    with pd.option_context("display.max_columns", None, "display.width", 200, "display.max_colwidth", 60):
        print(frame.head(args.limit).to_string(index=False) if not frame.empty else "(no rows)")
    print(f"[{len(frame)} rows]")
    if args.out:
        out_dir = ensure_inside_pipeline(PIPELINE_DIR / "runs" / "db")
        out_dir.mkdir(parents=True, exist_ok=True)
        path = ensure_inside_pipeline(out_dir / f"{args.out}.csv")
        frame.to_csv(path, index=False, encoding="utf-8")
        print(f"saved {path}")


if __name__ == "__main__":
    main()
