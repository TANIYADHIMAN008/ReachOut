"""Transparent scoring: every point comes with a human-readable reason."""
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

def load_people():
    people = []
    with open(DATA / "startups.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            row["tags"] = [t for t in row["tags"].split("|") if t]
            founders = [x for x in row["founders"].split("|") if x]
            for i, fn in enumerate(founders):
                people.append({"pid": f"{row['id']}-{i}", "founder": fn, "role": "Co-founder" if len(founders) > 1 else "Founder",
                               "startup": {k: row[k] for k in ("id","name","domain","sector","city","what","founder_note","why_work")} | {"tags": row["tags"]}})
    return people

PEOPLE = load_people()
BY_ID = {p["pid"]: p for p in PEOPLE}

def score(profile: dict, p: dict):
    s = p["startup"]; pts = 0; reasons = []
    skills = {x.lower() for x in profile.get("skills", [])}
    interests = {x.lower() for x in profile.get("interests", [])}
    note = (s["founder_note"] or "").lower()
    # 1. shared background (strongest signal: it makes an email personal AND true)
    for item in profile.get("education", []) + profile.get("companies", []):
        if item and item.lower() in note:
            pts += 35; reasons.append(f"Shared background: {item} appears in this founder's public background")
    edu_fam = {w for e in profile.get("education", []) for w in [e.split()[0].lower()] if w in ("iit","nit","iiit","bits")}
    if edu_fam and not any("Shared background" in r for r in reasons):
        for fam in edu_fam:
            if fam in note.split() or f"{fam} " in note:
                pts += 12; reasons.append(f"Founder is also from the {fam.upper()} network")
    # 2. sector interest
    if s["sector"] in interests or interests & set(s["tags"]):
        hit = s["sector"] if s["sector"] in interests else sorted(interests & set(s["tags"]))[0]
        pts += 30; reasons.append(f"Matches your interest in {hit}")
    # 3. skills overlap
    hits = sorted(skills & set(s["tags"]))
    if hits:
        pts += min(len(hits), 4) * 8; reasons.append("Your skills line up: " + ", ".join(hits[:4]))
    # 4. city
    if s["city"] in profile.get("cities", []):
        pts += 10; reasons.append(f"Based in {s['city']}")
    # small bonus for lead founder (first listed) so ties are stable
    if p["pid"].endswith("-0"):
        pts += 2
    return min(pts, 100), reasons

def rank(profile: dict, limit: int = 20):
    out = []
    for p in PEOPLE:
        sc, why = score(profile, p)
        if sc > 2:
            out.append({**p, "score": sc, "reasons": why})
    out.sort(key=lambda x: (-x["score"], x["startup"]["name"], x["pid"]))
    return out[:limit]
