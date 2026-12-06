"""Batch founder-email discovery for the whole dataset.
  python scripts/find_emails.py            # MX check + ranked patterns (safe anywhere)
  python scripts/find_emails.py --smtp     # also RCPT-probe (needs port 25; run from a VPS)
Output: data/founder_emails.csv. Does NOT send any email."""
import argparse, csv, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core.match import PEOPLE
from core import emailfind

ap = argparse.ArgumentParser(); ap.add_argument("--smtp", action="store_true"); ap.add_argument("--delay", type=float, default=2.0)
a = ap.parse_args()
out = Path(__file__).resolve().parent.parent / "data" / "founder_emails.csv"
with open(out, "w", newline="") as f:
    w = csv.writer(f); w.writerow(["founder", "company", "domain", "top_guess", "status", "catch_all", "alternatives"])
    for p in PEOPLE:
        r = emailfind.find(p["founder"], p["startup"]["domain"], smtp=a.smtp)
        c = [x["email"] for x in r["candidates"]]
        w.writerow([p["founder"], p["startup"]["name"], r["domain"], c[0] if c else "", r["status"], r.get("catch_all"), " ".join(c[1:4])])
        print(p["founder"], "->", c[0] if c else r["status"]); time.sleep(a.delay if a.smtp else 0)
print("wrote", out)
