"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from pathlib import Path

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}
DEFAULT_DATA = Path(__file__).resolve().parent.parent / "data" / "jobs.json"

def load(path=None):
    # Default is resolved from this file, so it works from any working directory.
    with open(path or DEFAULT_DATA) as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join(city.split())
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return int(nums[0]) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = tuple(" ".join(str(v).split()).lower() for v in (j["company"], j["title"], normalize_city(j["city"])))
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Clean the jobs, then filter by city and/or title text. Newest first.

    city: matches after normalising, so "bangalore", "Bangalore" and "BENGALURU" all work.
    role_contains: case-insensitive substring of the job title.
    fresher_only: True (default) keeps only fresher posts; False keeps every cleaned post.
    """
    if fresher_only:
        out = fresher_feed(jobs)
    else:
        out = [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    if city and city.strip():
        want = normalize_city(city)
        out = [j for j in out if j["city"] == want]
    if role_contains and role_contains.strip():
        q = " ".join(role_contains.split()).lower()
        out = [j for j in out if q in " ".join(j["title"].split()).lower()]
    return sorted(out, key=lambda j: j["posted_on"], reverse=True)
