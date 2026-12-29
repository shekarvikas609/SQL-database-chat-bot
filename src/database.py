"""
8.2 Database Connection Module

Handles SQLite and MySQL connectivity using SQLAlchemy and sqlite3,
with input validation and read-only protection for local SQLite databases.
"""

from pathlib import Path
import sqlite3
from typing import Dict, List, Optional
from urllib.parse import quote_plus

import streamlit as st
from langchain_community.utilities import SQLDatabase
from sqlalchemy import create_engine, inspect

LOCAL_DB = "USE_LOCALDB"
MYSQL_DB = "USE_MYSQL"

DEFAULT_SQLITE_PATH = Path(__file__).resolve().parent.parent / "student.db"


def _create_sqlite_database(db_path: Path) -> SQLDatabase:
    """Connect to a local SQLite database in read-only mode."""
    if not db_path.exists():
        raise FileNotFoundError(
            f"SQLite database not found at '{db_path}'. "
            "Run `python sqlite_setup.py` first to create it."
        )

    resolved_path = db_path.resolve()
    creator = lambda: sqlite3.connect(f"file:{resolved_path}?mode=ro", uri=True)
    engine = create_engine("sqlite:///", creator=creator)
    return SQLDatabase(engine)


def _create_mysql_database(
    mysql_host: str,
    mysql_user: str,
    mysql_password: str,
    mysql_db: str,
    mysql_port: int = 3306,
) -> SQLDatabase:
    """Connect to an external MySQL database via SQLAlchemy + PyMySQL."""
    if not all([mysql_host, mysql_user, mysql_password, mysql_db]):
        raise ValueError(
            "Please provide all MySQL connection details: Host, Username, Password, and Database name."
        )

    encoded_user = quote_plus(mysql_user.strip())
    encoded_password = quote_plus(mysql_password)
    host = mysql_host.strip()
    database = mysql_db.strip()

    uri = f"mysql+pymysql://{encoded_user}:{encoded_password}@{host}:{int(mysql_port)}/{database}"
    engine = create_engine(uri, pool_pre_ping=True)
    return SQLDatabase(engine)


@st.cache_resource(ttl="2h", show_spinner=False)
def configure_database(
    db_uri: str,
    mysql_host: Optional[str] = None,
    mysql_user: Optional[str] = None,
    mysql_password: Optional[str] = None,
    mysql_db: Optional[str] = None,
    mysql_port: int = 3306,
    sqlite_path: Optional[str] = None,
) -> SQLDatabase:
    """
    Create and cache a LangChain SQLDatabase connection.

    Supports:
    - Local SQLite database (`LOCAL_DB`) in read-only mode
    - External MySQL database (`MYSQL_DB`) via SQLAlchemy
    """
    if db_uri == LOCAL_DB:
        target = Path(sqlite_path) if sqlite_path else DEFAULT_SQLITE_PATH
        return _create_sqlite_database(target)

    if db_uri == MYSQL_DB:
        return _create_mysql_database(
            mysql_host=mysql_host or "",
            mysql_user=mysql_user or "",
            mysql_password=mysql_password or "",
            mysql_db=mysql_db or "",
            mysql_port=mysql_port,
        )

    raise ValueError(f"Unsupported database mode: {db_uri}")


def get_schema_summary(db: SQLDatabase) -> Dict[str, List[str]]:
    """Return a mapping of table names to formatted 'COLUMN (TYPE)' strings."""
    inspector = inspect(db._engine)
    schema: Dict[str, List[str]] = {}
    for table_name in inspector.get_table_names():
        columns = inspector.get_columns(table_name)
        schema[table_name] = [f"{col['name']} ({col['type']})" for col in columns]
    return schema
