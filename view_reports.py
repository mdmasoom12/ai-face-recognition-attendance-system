"""View and export attendance reports."""
import argparse
import csv
import sqlite3
from datetime import date, datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "attendance.db"


def get_records(target_date=None, all_records=False):
    if target_date:
        try:
            datetime.strptime(target_date, "%Y-%m-%d")
        except ValueError as exc:
            raise ValueError("Date must use YYYY-MM-DD format.") from exc
    with sqlite3.connect(DB_PATH) as conn:
        if all_records:
            return conn.execute(
                "SELECT name, date, time, status FROM attendance ORDER BY date DESC, time"
            ).fetchall()
        selected_date = target_date or date.today().isoformat()
        return conn.execute(
            "SELECT name, date, time, status FROM attendance WHERE date=? ORDER BY time",
            (selected_date,),
        ).fetchall()


def print_report(rows, title):
    print(f"\n--- {title} ---")
    print(f"{'NAME':<24} {'DATE':<12} {'TIME':<10} STATUS")
    print("-" * 60)
    for name, day, marked_time, status in rows:
        print(f"{name:<24} {day:<12} {marked_time:<10} {status}")
    if not rows:
        print("No attendance records found.")
    print(f"Total records: {len(rows)}\n")


def export_csv(rows, output_path):
    path = Path(output_path).expanduser()
    with path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(["Name", "Date", "Time", "Status"])
        writer.writerows(rows)
    print(f"[EXPORTED] {len(rows)} records -> {path.resolve()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="View attendance reports.")
    parser.add_argument("--date", help="Date in YYYY-MM-DD format")
    parser.add_argument("--all", action="store_true", help="Show all records")
    parser.add_argument("--export", help="Export displayed records to a CSV file")
    args = parser.parse_args()
    try:
        records = get_records(args.date, args.all)
    except ValueError as error:
        parser.error(str(error))
    title = "All Attendance Records" if args.all else f"Attendance - {args.date or date.today().isoformat()}"
    print_report(records, title)
    if args.export:
        export_csv(records, args.export)
