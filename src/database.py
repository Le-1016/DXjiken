import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

DB_PATH = ROOT / "data" / "solar.db"
CSV_PATH = ROOT / "data" / "solar_data.csv"


def save_csv():
    DB_PATH.parent.mkdir(exist_ok=True)

    conn = sqlite3.connect(DB_PATH)

    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS measurements (
                entry_id INTEGER PRIMARY KEY,
                timestamp TEXT NOT NULL,
                power_mw REAL,
                voltage_v REAL,
                current_ma REAL
            )
        """)

        before = conn.total_changes

        with CSV_PATH.open(
            encoding="utf-8-sig"
        ) as file:
            for row in csv.DictReader(file):
                conn.execute("""
                    INSERT OR IGNORE INTO measurements
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    int(row["entry_id"]),
                    row["timestamp"],
                    float(row["power_mw"])
                    if row["power_mw"] else None,
                    float(row["voltage_v"])
                    if row["voltage_v"] else None,
                    float(row["current_ma"])
                    if row["current_ma"] else None
                ))

        conn.commit()

        count = conn.execute(
            "SELECT COUNT(*) FROM measurements"
        ).fetchone()[0]

        print(f"[SQLite] 新規保存: {conn.total_changes - before}件")
        print(f"[SQLite] 累計保存: {count}件")

    finally:
        conn.close()


if __name__ == "__main__":
    save_csv()