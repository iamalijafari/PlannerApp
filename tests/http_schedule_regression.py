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
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")

def post(path, parent_key, parent_id, title):
    code, value = request("POST", path, {parent_key: parent_id, "title": title,
        "description": "CI synthetic", "dueDate": "2035-01-02T00:00:00Z"})
    assert code == 200 and value.get("success"), (code, value)
    return value["result"]["id"]

for _ in range(30):
    try:
        if request("GET", "/health")[0] == 200: break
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
for payload, expected_status in [({"title":"CI day"}, 200),
    ({"title":"CI day","dueDate":None}, 200),
    ({"title":"CI day","dueDate":"0001-01-01T00:00:00Z"}, 200),
    ({"title":"CI day","dueDate":"not-a-date"}, 400)]:
    code, _ = request("PATCH", f"/api/dailyplan/{daily}/schedule", payload)
    assert code == expected_status, (payload, code)
    code, current = request("GET", f"/api/dailyplan/{daily}")
    assert code == 200 and current["result"]["title"] == before["title"]
    assert current["result"]["dueDate"] == before["dueDate"]
    assert current["result"]["isCompleted"] == before["isCompleted"]
code, updated = request("PATCH", f"/api/dailyplan/{daily}/schedule",
    {"title":"CI renamed day","dueDate":"2035-02-03T00:00:00Z"})
assert code == 200 and updated.get("success"), (code, updated)
code, completed = request("PUT", f"/api/dailyplan/{daily}/complete")
assert code == 200 and completed.get("success"), (code, completed)
code, final = request("GET", f"/api/dailyplan/{daily}")
assert code == 200 and final["result"]["title"] == "CI renamed day"
assert final["result"]["isCompleted"] is True
print("PASS HTTP schedule validation, no-write rejection, valid persistence, and bodyless completion")
