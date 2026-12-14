"""Read-only feed schema and consistency checks; no external calls."""
import json
from datetime import datetime,timezone,timedelta
from pathlib import Path
from fetch_racing_news import QUERIES,valid,classify
data=json.loads((Path(__file__).resolve().parents[1]/"data/racing-news.json").read_text())
updated=datetime.fromisoformat(data["updated_at"])
assert updated.tzinfo is not None
assert isinstance(data["items"],list) and data["items"]
seen=set();counts={};previous=None
for row in data["items"]:
 assert row["category"] in QUERIES
 assert valid(row["url"]) and row["title"].strip() and row["source"].strip()
 assert row["date_kind"] in ("published","indexed")
 date=datetime.fromisoformat(row["date"])
 assert date.tzinfo is not None and date<=updated+timedelta(minutes=10)
 assert previous is None or date<=previous
 previous=date
 assert row["url"] not in seen
 seen.add(row["url"])
 counts[row["category"]]=counts.get(row["category"],0)+1
assert max(counts.values())<=45
print("PASS: validated",len(seen),"headlines",counts)
