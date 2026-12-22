"""Exercise uncertain creates and stale schedule edits from two browser tabs."""
import os
from playwright.sync_api import expect, sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"), args=["--no-sandbox"])
    context = browser.new_context()
    a, b = context.new_page(), context.new_page()
    for tab in (a, b):
        tab.goto("http://127.0.0.1:3000/")
        expect(tab.locator(".day-copy h2")).to_have_text("Sketch the salt marsh")

    writes = []
    a.on("request", lambda r: writes.append((r.method, r.url)) if r.method in ["POST", "PATCH", "PUT"] and "/translation/" not in r.url else None)
    for change in (False, True):
        title = "Survey " + ("changed" if change else "unchanged")
        a.get_by_role("button", name="Add daily plan").click()
        a.locator("dialog input").fill(title)
        a.route("**/api/dailyplan", lambda route: route.abort(), times=1)
        a.get_by_role("button", name="Save", exact=True).click()
        expect(a.locator("dialog [role=alert]")).to_contain_text("unknown")
        b.get_by_role("button", name="Add daily plan").click()
        b.locator("dialog input").fill(title)
        b.get_by_role("button", name="Save", exact=True).click()
        expect(b.locator(".week-list li strong").get_by_text(title, exact=True)).to_have_count(1)
        before = writes.copy()
        if change:
            a.locator("dialog input").fill(title+" A")
        a.locator("dialog input").press("Enter")
        expect(a.get_by_role("button", name="Save", exact=True)).to_be_disabled()
        a.get_by_role("button", name="Review plans").click()
        expect(a.locator(".week-list li strong").get_by_text(title, exact=True)).to_have_count(1)
        a.get_by_role("button", name="Add daily plan").click()
        expect(a.locator("dialog input")).to_have_value(title+" A" if change else title)
        a.get_by_role("button", name="Discard draft").click()
        assert writes == before
        assert a.locator(".week-list li strong").get_by_text(title+" A", exact=True).count() == 0

    old = b.locator(".day-copy h2").inner_text()
    a.get_by_role("button", name="Edit "+old, exact=True).click()
    b.locator(".day-copy button").click()
    expect(b.locator(".week-list li").filter(has_text=old)).to_contain_text("Completed")
    a.locator("dialog input").fill("Salt marsh fieldwork")
    with a.expect_request(lambda r:r.method=="PATCH") as edit:
        a.get_by_role("button", name="Save", exact=True).click()
    assert set(edit.value.post_data_json)=={"title","dueDate"}
    b.reload()
    expect(b.locator(".week-list li").filter(has_text="Salt marsh fieldwork")).to_contain_text("Completed")
    print("PASS unchanged and changed uncertain creates issue zero recovery writes; stale edit preserves completion")
