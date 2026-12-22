"""Check uncertain drafts and keyboard recovery against a fresh local fixture."""
import os
from playwright.sync_api import expect, sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"), args=["--no-sandbox"])
    for width, height in [(390, 844), (1440, 900)]:
        for fa in (False, True):
            page = browser.new_page(viewport={"width": width, "height": height})
            page.goto("http://127.0.0.1:3000/")
            page.locator(".mobile-header select").select_option("0" if fa else "1")
            add = page.get_by_role("button", name="افزودن برنامهٔ روزانه" if fa else "Add daily plan")
            save = page.get_by_role("button", name="ذخیره" if fa else "Save", exact=True)
            review = page.get_by_role("button", name="بررسی برنامه‌ها" if fa else "Review plans")
            writes = []
            page.on("request", lambda r: writes.append(r.url) if r.method == "POST" and r.url.endswith("/dailyplan") else None)
            for committed in (False, True):
                title = f"Draft {width} {fa} {committed}"
                add.press("Enter")
                dialog = page.locator("dialog")
                dialog.locator("input").fill(title)
                fields = dialog.locator("fieldset select")
                fields.last.select_option("13")
                date = [s.input_value() for s in fields.all()]
                parent = dialog.locator("p").first.inner_text()

                def interrupt(route):
                    if committed:
                        assert route.fetch().ok
                    route.abort()

                page.route("**/api/dailyplan", interrupt, times=1)
                start = len(writes)
                save.press("Enter")
                expect(review).to_be_focused()
                page.keyboard.press("Enter")
                expect(add).to_be_focused()
                rows = page.locator(".week-list li strong").get_by_text(title, exact=True)
                expect(rows).to_have_count(int(committed))
                page.keyboard.press("Enter")
                expect(dialog.locator("input")).to_have_value(title)
                assert [s.input_value() for s in fields.all()] == date
                assert dialog.locator("p").first.inner_text() == parent
                expect(save).to_be_disabled()
                assert len(writes) == start + 1
                if committed:
                    page.get_by_role("button", name="کنار گذاشتن پیش‌نویس" if fa else "Discard draft").press("Enter")
                else:
                    page.get_by_role("button", name="آماده‌سازی برنامهٔ جداگانه" if fa else "Prepare separate entry").press("Enter")
                    expect(save).to_be_enabled()
                    assert len(writes) == start + 1
                    save.press("Enter")
                expect(add).to_be_focused()
                expect(rows).to_have_count(1)
                assert len(writes) == start + (1 if committed else 2)
            print("PASS", width, height, "FA" if fa else "EN", "both outcomes; draft, focus and POST counts")
            page.close()
