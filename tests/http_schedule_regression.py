#!/usr/bin/env python3
"""Disposable HTTP regression for the schedule API against Compose PostgreSQL."""
import json, sys, time, urllib.error, urllib.request

BASE = "http://127.0.0.1:5010"
def request(method, path, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(BASE + path, data=data, method=method,
        headers={"Content-Type":"application/json"} if data else {})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            raw = r.read()
            return r.status, json.loads(raw or b"{}")
    except urllib.error.HTTPError as e:
        raw = e.read()
        try: value = json.loads(raw or b"{}")
        except ValueError: value = {}
        return e.code, value

def post(path, parent_key, parent_id, title):
    code, value = request("POST", path, {parent_key: parent_id, "title": title,
        "description": "CI synthetic", "dueDate": "2035-01-02T00:00:00Z"})
    assert code == 200 and value.get("success"), (code, value)
    return value["result"]["id"]

for _ in range(30):
    try:
        req = urllib.request.urlopen(BASE + "/health", timeout=5)
        if req.status == 200: break
    except Exception: pass
    time.sleep(2)
else:
    print("API health did not become ready", file=sys.stderr); sys.exit(1)

code, value = request("POST", "/api/goal", {"title":"CI schedule regression",
    "description":"CI synthetic", "dueDate":"2035-01-02T00:00:00Z"})
assert code == 200 and value.get("success"), (code, value)
goal = value["result"]["id"]
year = post("/api/yearlyplan", "goalId", goal, "CI year")
month = post("/api/monthlyplan", "yearlyPlanId", year, "CI month")
week = post("/api/weeklyplan", "monthlyPlanId", month, "CI week")
daily = post("/api/dailyplan", "weeklyPlanId", week, "CI day")

code, original = request("GET", f"/api/dailyplan/{daily}")
assert code == 200 and original.get("success"), (code, original)
before = original["result"]
for payload, expected_status in [
    ({"title":"must not change"}, 200),
    ({"title":"must not change","dueDate":None}, 200),
    ({"title":"must not change","dueDate":"0001-01-01T00:00:00Z"}, 200),
    ({"title":"must not change","dueDate":"not-a-date"}, 400)]:
    code, result = request("PATCH", f"/api/dailyplan/{daily}/schedule", payload)
    assert code == expected_status, (payload, code)
    if code == 200:
        assert result.get("success") is False and result.get("messageKey") == 38, result
    code, current = request("GET", f"/api/dailyplan/{daily}")
    assert code == 200
    assert all(current["result"][key] == before[key]
               for key in ("title", "description", "dueDate", "isCompleted"))
code, updated = request("PATCH", f"/api/dailyplan/{daily}/schedule",
    {"title":"CI renamed day","dueDate":"2035-02-03T00:00:00Z"})
assert code == 200 and updated.get("success"), (code, updated)
code, final = request("GET", f"/api/dailyplan/{daily}")
assert code == 200 and final["result"]["title"] == "CI renamed day"
assert final["result"]["dueDate"].startswith("2035-02-03"), final
code, completed = request("PUT", f"/api/dailyplan/{daily}/complete")
assert code == 200 and completed.get("success"), (code, completed)
code, final = request("GET", f"/api/dailyplan/{daily}")
assert code == 200 and final["result"]["isCompleted"] is True
print("PASS HTTP schedule validation, no-write rejection, valid persistence, and bodyless completion")
