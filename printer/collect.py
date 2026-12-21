"""Build a UTC calendar from GitHub's public, non-merge commit statistics."""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path
import re
import subprocess
import time

ORG = "sunnyday-technologies"
DAY = dt.timedelta(days=1)


def read(endpoint):
    result = subprocess.run(["gh", "api", endpoint], capture_output=True, timeout=35)
    if result.returncode:
        raise RuntimeError("GitHub statistics request failed")
    return json.loads(result.stdout) if result.stdout else None


def repositories():
    result = set()
    for page in range(1, 6):
        data = read(f"orgs/{ORG}/repos?type=public&per_page=100&sort=full_name&page={page}")
        if not isinstance(data, list):
            raise ValueError("invalid public inventory")
        for row in data:
            if row["owner"]["login"].lower() != ORG or row["visibility"] != "public" or row["private"]:
                raise ValueError("unexpected visibility or owner")
            name = row["name"]
            if not re.fullmatch(r"[\w.-]{1,100}", name, flags=re.ASCII) or name in (".", ".."):
                raise ValueError("invalid repository")
            if not (row["fork"] or row["archived"] or row["disabled"] or row["size"] == 0 or name == ".github"):
                result.add(name)
        if len(data) < 100:
            if not result:
                raise ValueError("empty inventory")
            return sorted(result)
    raise ValueError("incomplete public inventory")


def days(weeks):
    result = {}
    for row in weeks:
        sunday = dt.datetime.fromtimestamp(row["week"], tz=dt.timezone.utc).date()
        if sunday.weekday() != 6 or len(row["days"]) != 7 or sum(row["days"]) != row["total"]:
            raise ValueError("invalid GitHub calendar week")
        for offset, count in enumerate(row["days"]):
            date = sunday + offset * DAY
            if date in result or type(count) is not int or count < 0:
                raise ValueError("invalid GitHub calendar day")
            result[date] = count
    if not result or (max(result) - min(result)).days + 1 != len(result):
        raise ValueError("empty or discontinuous calendar")
    return result


def collect():
    pending = repositories()
    data = {}
    for delay in (0, 12, 24, 45, 70):
        if not pending:
            break
        if delay:
            time.sleep(delay)
        for name in list(pending):
            rows = read(f"repos/{ORG}/{name}/stats/commit_activity")
            if isinstance(rows, list) and rows:
                data[name] = days(rows)
                pending.remove(name)
        print(f"GitHub calendars ready: {len(data)}, pending: {len(pending)}", flush=True)
    if pending:
        raise ValueError("statistics still computing; keep the previous artwork")
    today = dt.datetime.now(dt.timezone.utc).date()
    end = min([today] + [max(series) for series in data.values()])
    start = max(min(series) for series in data.values())
    if end < today - 8 * DAY or (end - start).days < 350:
        raise ValueError("calendar is stale or incomplete")
    counts = {date.isoformat(): sum(series[date] for series in data.values())
              for date in sorted(next(iter(data.values()))) if start <= date <= end}
    if not sum(counts.values()):
        raise ValueError("empty calendar; keep the previous artwork")
    return counts


if __name__ == "__main__":
    calendar = collect()
    print("Covered", min(calendar), "to", max(calendar), "active days", sum(v > 0 for v in calendar.values()))
    Path("calendar.json").write_text(json.dumps(calendar, sort_keys=True), encoding="utf-8")
