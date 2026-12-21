"""Capture actual UI with a fresh local fixture; optional 18-second review film."""
import argparse
import os
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

parser=argparse.ArgumentParser()
parser.add_argument("--video",action="store_true")
parser.add_argument("--out",type=Path,default=Path("captures"))
args=parser.parse_args()
args.out.mkdir(exist_ok=True,parents=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"),args=["--no-sandbox"])
    print("Chromium",browser.version)
    for name,width,height in [("mobile-fa",390,844),("social",1280,640),("desktop-en",1440,900)]:
        viewport=dict(width=width,height=height)
        record=args.video and name!="social"
        context=browser.new_context(viewport=viewport,reduced_motion="reduce",**({"record_video_dir":args.out,"record_video_size":viewport} if record else {}))
        page=context.new_page()
        page.goto("http://127.0.0.1:3000/")
        expect(page.locator(".day-copy h2")).to_have_text("Sketch the salt marsh")
        if name=="mobile-fa":
            page.get_by_label("Planning goal").select_option(label="راهنمای گیاهان ساحلی")
            page.locator(".mobile-header select").select_option("0")
            expect(page.locator(".day-copy h2")).to_have_text("طراحی گیاهان ساحل")
            page.evaluate("scrollTo(0,0)")
        page.screenshot(path=args.out/(name+".png"))
        if record:
            page.wait_for_timeout(4500)
            if name=="desktop-en":
                page.locator(".day-copy button").click()
                expect(page.locator(".day-copy h2")).to_have_text("Index the specimens")
            page.wait_for_timeout(5000)
        video=page.video
        context.close()
        if video:
            video.save_as(args.out/(name+".webm"))
    browser.close()
if args.video:
    # Use the last nine seconds of each real screen recording.
    subprocess.run(["ffmpeg","-y","-sseof","-9","-i",str(args.out/"mobile-fa.webm"),"-sseof","-9","-i",str(args.out/"desktop-en.webm"),
                    "-filter_complex","[0:v]scale=-2:720,pad=1280:720:(ow-iw)/2:0,setsar=1[a];[1:v]scale=1152:720,pad=1280:720:64:0,setsar=1[b];[a][b]concat=n=2:v=1:a=0[v]",
                    "-map","[v]","-pix_fmt","yuv420p",str(args.out/"agenda-review.mp4")],check=True)
