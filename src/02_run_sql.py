"""Run every named query in sql/analysis_queries.sql and save the results."""
import re
import sqlite3
import pandas as pd
from config import DB, SQL_FILE, TABLES

blocks = re.split(r"^-- name:\s*", SQL_FILE.read_text(), flags=re.M)[1:]
with sqlite3.connect(DB) as con:
    for block in blocks:
        name, query = block.split("\n", 1)
        result = pd.read_sql(query, con)
        result.to_csv(TABLES / f"{name.strip()}.csv", index=False)
        if len(result) <= 20:
            print(f"\n== {name} ==\n{result.to_string(index=False)}")
