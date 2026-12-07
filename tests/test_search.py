from jobfeed.feed import load, search, fresher_feed
from app import app

JOBS = load()

def test_default_is_fresher_only_newest_first():
    r = search(JOBS)
    assert r and all(j["id"] for j in r)
    dates = [j["posted_on"] for j in r]
    assert dates == sorted(dates, reverse=True)
    assert len(r) == len(fresher_feed(JOBS))

def test_city_filter_is_alias_and_case_insensitive():
    a, b = search(JOBS, city="bangalore"), search(JOBS, city="BENGALURU")
    assert a == b and a and all(j["city"] == "Bengaluru" for j in a)

def test_role_filter_case_insensitive():
    r = search(JOBS, role_contains="ANALYST")
    assert r and all("analyst" in j["title"].lower() for j in r)

def test_fresher_only_false_returns_more():
    assert len(search(JOBS, fresher_only=False)) > len(search(JOBS))

def test_http_endpoint():
    c = app.test_client()
    r = c.get("/jobs?city=Pune&q=analyst")
    assert r.status_code == 200
    data = r.get_json()
    assert data == search(JOBS, city="Pune", role_contains="analyst")
