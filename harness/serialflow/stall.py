import os, sys
from playwright.sync_api import sync_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else "https://ecgv.stream/"
with sync_playwright() as p:
    b = p.chromium.launch(args=["--enable-unsafe-swiftshader"])
    ctx = b.new_context(viewport={"width": 1366, "height": 900})
    ctx.add_init_script("window.__fw='new'; window.__muteOpens=1;")
    ctx.add_init_script(path=os.path.join(os.path.dirname(os.path.abspath(__file__)), "fakeserial.js"))
    pg = ctx.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL, wait_until="load", timeout=60000); pg.wait_for_timeout(6000)
    pg.evaluate("localStorage.setItem('ecg.driverSetupSeen','1')")
    pg.click("#btn-serial")
    for t in (2, 6, 10):
        pg.wait_for_timeout(4000 if t > 2 else 2000)
        print(f"t~{t}s opens={pg.evaluate('window.__opens')} sent={pg.evaluate('window.__sent')} state={pg.inner_text('#sensor-state')!r} status={pg.inner_text('#status-detail')!r}")
        print("      hint:", pg.inner_text('#serial-hint')[:110])
    print("errors:", errs[:3]); b.close()
