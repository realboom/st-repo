import json
import argparse
from datetime import date, timedelta, datetime
from databricks.sdk.runtime import dbutils


def generate_date_strings(start_date: str, end_date: str) -> list[str]:
    start = datetime.strptime(start_date, "%Y-%m-%d").date()
    end = datetime.strptime(end_date, "%Y-%m-%d").date()

    dates = []
    d = start
    while d <= end:
        dates.append(d.strftime("%Y-%m-%d"))
        d += timedelta(days=1)

    return dates


parser = argparse.ArgumentParser()
parser.add_argument("--start_date", help="Start date in YYYY-MM-DD format")
parser.add_argument("--end_date", help="End date in YYYY-MM-DD format")
args = parser.parse_args()

if not args.start_date or not args.end_date:
    end = date.today()
    start = end - timedelta(day=6)
    start_date = start.isoformat()
    end_date = end.isoformat()
else:
    start_date = args.start_date
    end_date = args.end_date

dates = generate_date_strings(start_date, end_date)

dbutils.jobs.taskValues.set("dates", json.dumps(dates))
print(f"Generated {len(dates)} dates")
