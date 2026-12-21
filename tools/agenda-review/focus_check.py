"""Run with a fresh fixture. Check the review's two mobile viewports."""
import os
from playwright.sync_api import expect, sync_playwright


def luminance(rgb):
    values = [int(n) / 255 for n in rgb[4:-1].split(",")]
    return sum(w * (v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4)
               for w, v in zip((.2126, .7152, .0722), values))


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
    page = browser.new_page(viewport={"width": 320, "height": 568})
    page.goto("http://127.0.0.1:3000/")
    expect(page.locator(".day-copy h2")).to_have_text("Sketch the salt marsh")
    for lang in ["1", "0"]:
        page.locator(".mobile-header select").select_option(lang)
        page.keyboard.press("Tab")
        for selector in [".mobile-brand", ".mobile-header select"]:
            control = page.locator(selector)
            control.focus()
            assert control.evaluate("e=>e.matches(':focus-visible')")
            ring, bg = control.evaluate("""e=>[getComputedStyle(e).outlineColor,
                getComputedStyle(e.closest('header')).backgroundColor]""")
            ratio = (luminance(ring) + .05) / (luminance(bg) + .05)
            assert ratio >= 3
            print(lang, selector, round(ratio, 2))
        assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
        # The word immediately before the arrow must occupy the same line.
        assert page.locator(".folio a").evaluate("""e=>{
            const text=e.firstChild, end=e.lastChild;
            const word=document.createRange(), arrow=document.createRange();
            word.setStart(text,text.length-1); word.setEnd(text,text.length);
            arrow.setStart(end,end.length-1); arrow.setEnd(end,end.length);
            return Math.abs(word.getBoundingClientRect().y-arrow.getBoundingClientRect().y)<2;
        }""")
    page.locator(".mobile-header select").select_option("1")
    page.set_viewport_size({"width":390,"height":844})
    action = page.locator(".day-copy button")
    for _ in range(20):
        if action.evaluate("e=>e===document.activeElement"):
            break
        page.keyboard.press("Tab")
    expect(action).to_be_focused()
    for title in ["Sketch the salt marsh","Index the specimens"]:
        page.keyboard.press("Enter")
        expect(page.locator(".day-copy [role=status]")).to_have_text("Completed: "+title)
        if title.startswith("Sketch"):
            expect(action).to_be_focused()
            expect(action).to_have_accessible_name("Mark complete: Index the specimens")
    expect(page.locator(".day-copy h2")).to_be_focused()
    expect(page.locator(".day-copy h2")).to_contain_text("No open tasks")
    print("PASS two consecutive Enter presses, two announcements and empty-state focus")
