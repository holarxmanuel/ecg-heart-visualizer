import sys
from playwright.sync_api import sync_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else "https://ecgv.stream/"
FW = sys.argv[2] if len(sys.argv) > 2 else "new"
def snap(pg, tag):
    pg.wait_for_timeout(3000)
    print(f"[{tag}] glitches={pg.evaluate('window.__glitches||0')} sent={pg.evaluate('window.__sent')} sensor-state={pg.inner_text('#sensor-state')!r} | status={pg.inner_text('#status-label') if pg.query_selector('#status-label') else '?'} {pg.inner_text('#status-detail') if pg.query_selector('#status-detail') else ''} | leadsOffVisible={pg.is_visible('#leads-off')} | opens={pg.evaluate('window.__opens')}")
    print("      hint:", pg.inner_text('#serial-hint')[:150])
with sync_playwright() as p:
    b = p.chromium.launch(args=["--enable-unsafe-swiftshader", "--enable-experimental-web-platform-features"])
    ctx = b.new_context(viewport={"width": 1366, "height": 900})
    ctx.add_init_script("window.__fw='%s'; window.__glitch=%s;" % (FW, 'true' if len(sys.argv) > 3 else 'false'))
    ctx.add_init_script(path="" + __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "fakeserial.js") + "")
    pg = ctx.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append("console: " + m.text) if m.type == "error" else None)
    pg.goto(URL, wait_until="load", timeout=60000); pg.wait_for_timeout(6000)
    pg.evaluate("localStorage.setItem('ecg.driverSetupSeen','1')")
    pg.click("#btn-usb"); snap(pg, "after USB Sensor")
    pg.click("#btn-serial"); snap(pg, "after Arduino")
    pg.evaluate("window.__touch=true"); snap(pg, "touching pads")
    pg.evaluate("window.__touch=false"); pg.click("#btn-refresh-ports"); snap(pg, "after refresh (pads off)")
    pg.evaluate("window.__touch=true"); snap(pg, "after refresh, touching pads")
    print("errors:", errs[:5])
    b.close()
