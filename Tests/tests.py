#from Data_ingestion import data_ingestion

#pip install pytest

import os
import pandas as pd
import pytest
from sqlalchemy import create_engine, text

from Data_ingestion import (
    create_db_engine,
    query_data,
    read_from_web_CSV
)

# ---------------------------
# Test create_db_engine
# ---------------------------

def test_create_db_engine_valid(tmp_path):
    # Create a temporary SQLite file
    db_file = tmp_path / "test.db"
    engine = create_db_engine(str(db_file))

    # Should return a SQLAlchemy Engine object
    assert hasattr(engine, "connect")


def test_create_db_engine_invalid_path():
    # Passing nonsense should raise an exception
    with pytest.raises(Exception):
        create_db_engine("invalid://path/to/nothing")


# ---------------------------
# Test query_data
# ---------------------------

def test_query_data_valid(tmp_path):
    # Set up a temporary SQLite database
    db_file = tmp_path / "test.db"
    engine = create_engine(f"sqlite:///{db_file}")

    # Create a simple table
    with engine.connect() as conn:
        conn.execute(text("CREATE TABLE sample (id INTEGER PRIMARY KEY, val TEXT)"))
        conn.execute(text("INSERT INTO sample (val) VALUES ('A'), ('B')"))

    # Test query
    df = query_data(engine, "SELECT * FROM sample")
    assert len(df) == 2
    assert "val" in df.columns


def test_query_data_empty_result(tmp_path):
    db_file = tmp_path / "test.db"
    engine = create_engine(f"sqlite:///{db_file}")

    with engine.connect() as conn:
        conn.execute(text("CREATE TABLE sample (id INTEGER PRIMARY KEY, val TEXT)"))

    # Should raise ValueError for empty result
    with pytest.raises(ValueError):
        query_data(engine, "SELECT * FROM sample")


# ---------------------------
# Test read_from_web_CSV
# ---------------------------

def test_read_from_web_CSV(monkeypatch):
    # Create a fake CSV string
    fake_csv = "col1,col2\n1,2\n3,4"

    # Monkeypatch pandas.read_csv to return a DataFrame
    def fake_read_csv(url):
        from io import StringIO
        return pd.read_csv(StringIO(fake_csv))

    monkeypatch.setattr(pd, "read_csv", fake_read_csv)

    df = read_from_web_CSV("http://example.com/fake.csv")
    
    assert len(df) == 2
    assert list(df.columns) == ["col1", "col2"]


def test_read_from_web_CSV_invalid(monkeypatch):
    # Make read_csv throw EmptyDataError
    def fake_read_csv(url):
        raise pd.errors.EmptyDataError("No data")
    
    monkeypatch.setattr(pd, "read_csv", fake_read_csv)

    with pytest.raises(pd.errors.EmptyDataError):
        read_from_web_CSV("http://fake-url.com/empty.csv")
