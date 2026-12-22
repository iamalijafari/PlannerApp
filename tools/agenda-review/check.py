"""Run against a fresh loopback fixture and the production UI."""
import os
import re
from playwright.sync_api import sync_playwright,expect

url="http://127.0.0.1:3000"
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"),args=["--no-sandbox"])
    page=browser.new_page(viewport={"width":390,"height":844},reduced_motion="reduce")
    requests=[]
    page.on("request",lambda req:requests.append((req.method,req.url)))
    page.add_init_script("""if (!sessionStorage.probed) {
      sessionStorage.probed='yes';const original=window.fetch;
      window.fetch=async(...args)=>{if(String(args[0]).includes('/report/goals-progress')) await new Promise(r=>window.releaseReport=r);return original(...args)};
    }""")
    page.goto(url)
    expect(page.get_by_text("Opening your planner…")).to_be_visible()
    assert page.locator(".day-copy").count()==0
    page.wait_for_function("typeof releaseReport==='function'")
    page.evaluate("releaseReport()")
    expect(page.locator(".day-copy h2")).to_have_text("Sketch the salt marsh")
    expect(page.get_by_text("Overdue",exact=True)).to_be_visible()
    assert page.locator(".day-copy button").bounding_box()["y"]<800
    page.route("**/dailyplan/*/complete",lambda r:r.fulfill(status=503),times=1)
    page.locator(".day-copy button").click()
    expect(page.locator(".agenda [role=alert]")).to_be_visible()
    expect(page.locator(".day-copy h2")).to_have_text("Sketch the salt marsh")
    page.get_by_label("Planning goal").select_option(label="Herbarium")
    expect(page.locator(".day-copy h2")).to_have_text("Press the first specimen")
    puts=sum(m=="PUT" for m,_ in requests)
    page.locator(".day-copy button").evaluate("b=>{b.click();b.click()}")
    expect(page.locator(".week-list li").first).to_contain_text("Completed")
    assert sum(m=="PUT" for m,_ in requests)==puts+1
    page.get_by_role("link",name="Progress report").click()
    page.wait_for_url("**/dashboard")
    page.reload()
    expect(page.locator(".goal-progress-card").filter(has_text="Herbarium")).to_contain_text("50%")
    print("PASS loading, first action, rejected completion, double activation and 50% report")
    for language in ["1","0"]:
        page.locator(".mobile-header select").select_option(language)
        search=page.locator("input[type=search]")
        search.fill("missing")
        page.locator(".report-empty button").click()
        expect(search).to_have_value("")
        search.fill("Herbarium")
        page.locator(".report-controls select").select_option("active")
        for dest in ["tree","edit"]:
            page.locator('.goal-progress-card a[href$="/'+dest+'"]').click()
            expect(page).to_have_url(re.compile("/"+dest+"$"))
            page.go_back()
            expect(search).to_have_value("Herbarium")
            expect(page.locator(".report-controls select")).to_have_value("active")
    print("PASS report filters, empty search, edit/tree and Back in both languages")
    page.goto(url)
    add_week=page.get_by_role("button",name="Add week")
    add_week.press("Enter")
    page.locator("dialog input").fill("Survey week")
    save=page.get_by_role("button",name="Save",exact=True)
    save.press("Enter")
    week=page.get_by_label("Week",exact=True).locator("option:checked")
    expect(week).to_have_text("Survey week")
    expect(add_week).to_be_focused()
    add_day=page.get_by_role("button",name="Add daily plan")
    add_day.press("Enter")
    page.locator("dialog input").fill("Tide table")
    page.route("**/api/dailyplan",lambda r:r.fulfill(json={"success":False,"messageKey":38}),times=1)
    save.press("Enter")
    expect(page.locator("dialog input")).to_have_value("Tide table")
    expect(page.locator(".agenda [role=alert]")).to_be_visible()
    def lost_response(route):
        assert route.fetch().ok
        route.abort()
    page.route("**/api/dailyplan",lost_response,times=1)
    save.press("Enter")
    expect(page.locator(".agenda [role=alert]")).to_be_visible()
    posts=requests.count(("POST","http://127.0.0.1:5010/api/dailyplan"))
    expect(save).to_be_disabled()
    page.get_by_role("button", name="Review plans").click()
    expect(add_day).to_be_focused()
    assert requests.count(("POST","http://127.0.0.1:5010/api/dailyplan"))==posts
    edit=page.locator(".week-list li button")
    edit.press("Enter")
    title=("Coastal measurements and survey notes — بررسی اندازه‌گیری‌های ساحل شمالی " * 2).strip()
    page.locator("dialog input").fill(title)
    page.locator("dialog fieldset select").last.select_option("15")
    save.press("Enter")
    expect(edit).to_be_focused()
    page.reload()
    expect(week).to_have_text("Survey week")
    expect(page.locator(".week-list li")).to_have_count(1)
    expect(page.locator(".week-list li strong")).to_have_text(title)
    due=page.locator(".week-list time").get_attribute("datetime")
    assert due[8:10]=="15"
    for width in [320,390,768,1440]:
        page.set_viewport_size({"width":width,"height":844})
        for lang in ["0","1"]:
            page.locator(".mobile-header select").select_option(lang)
            edit.press("Enter")
            for control in page.locator("dialog input, dialog select, dialog button").all():
                box=control.bounding_box()
                assert 0<=box["x"] and box["x"]+box["width"]<=width+1 and min(box["width"],box["height"])>=44,(width,box)
            page.keyboard.press("Escape")
            expect(edit).to_be_focused()
            assert edit.evaluate("e=>e.matches(':focus-visible')")
            assert page.locator(".week-list time").get_attribute("datetime")==due
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    requests.clear()
    page.goto(url+"/dashboard")
    expect(page.locator(".goal-progress-card").first).to_be_visible()
    assert not any(u.endswith("/tree") for m,u in requests)
    print("PASS creation, parent, keyboard focus, lost-response retry, persisted edit, calendars, four widths, zero dashboard tree requests")
