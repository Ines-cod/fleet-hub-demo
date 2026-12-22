"""Standalone allocation timeline using only fictitious vehicles and dates."""
from datetime import date
import sqlite3

SCHEMA = """
CREATE TABLE vehicle(id TEXT PRIMARY KEY NOT NULL);
CREATE TABLE assignment(
    vehicle TEXT NOT NULL REFERENCES vehicle(id),
    plate TEXT NOT NULL, service TEXT NOT NULL,
    start TEXT NOT NULL, stop TEXT,
    CHECK(stop IS NULL OR start < stop),
    PRIMARY KEY(vehicle, start)
);
CREATE TRIGGER prevent_overlap BEFORE INSERT ON assignment
WHEN EXISTS (
    SELECT 1 FROM assignment a
    WHERE (a.vehicle = NEW.vehicle OR a.plate = NEW.plate)
      AND (a.stop IS NULL OR NEW.start < a.stop)
      AND (NEW.stop IS NULL OR a.start < NEW.stop)
)
BEGIN SELECT RAISE(ABORT, 'vehicle or plate already assigned'); END;
CREATE TRIGGER immutable_assignment BEFORE UPDATE ON assignment
BEGIN SELECT RAISE(ABORT, 'append-only timeline'); END;
CREATE TRIGGER keep_history BEFORE DELETE ON assignment
BEGIN SELECT RAISE(ABORT, 'append-only timeline'); END;
"""


def day(value):
    return date.fromisoformat(value).isoformat()


def assign(db, vehicle, plate, service, start, stop=None):
    db.execute("INSERT INTO assignment VALUES (?, ?, ?, ?, ?)",
               (vehicle, plate, service, day(start), None if stop is None else day(stop)))


def snapshot(db, when):
    return db.execute("""
        SELECT vehicle, plate, service FROM assignment
        WHERE start <= :day AND (stop IS NULL OR :day < stop)
        ORDER BY vehicle
    """, {"day": day(when)}).fetchall()


def demo():
    db = sqlite3.connect(":memory:")
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(SCHEMA)
    with db:
        db.executemany("INSERT INTO vehicle VALUES (?)", [("DEMO-A",), ("DEMO-B",)])
        assign(db, "DEMO-A", "TEST-01", "Shuttle", "2025-01-01", "2025-04-01")
        assign(db, "DEMO-A", "TEST-02", "Workshop", "2025-04-01", "2025-04-08")
        assign(db, "DEMO-B", "TEST-01", "Delivery", "2025-04-01")
        assign(db, "DEMO-A", "TEST-02", "Shuttle", "2025-04-08")
    return db


if __name__ == "__main__":
    db = demo()
    for when in ("2025-03-31", "2025-04-01", "2025-04-08"):
        print(when)
        for row in snapshot(db, when):
            print("  ", *row)
    db.close()
