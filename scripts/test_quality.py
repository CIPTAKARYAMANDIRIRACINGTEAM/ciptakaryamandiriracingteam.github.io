"""Independent browser compatibility smoke tests and screenshot evidence."""
import json
from pathlib import Path
from contextlib import contextmanager
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "qa-output"
OUT.mkdir(exist_ok=True)
@contextmanager
def server():
    http = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
    Thread(target=http.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{http.server_port}"
    finally:
        http.shutdown()
        http.server_close()

report = []
motion_coverage = []
accessibility = []
manifest = json.loads((ROOT / "data/motion.json").read_text())
axe = ROOT / "node_modules" / "axe-core" / "axe.min.js"
with server() as base, sync_playwright() as pw:
    for name in ("chromium", "firefox", "webkit"):
        browser = getattr(pw, name).launch()
        try:
            for width in (320, 390, 412, 1440):
                ctx = browser.new_context(viewport={"width": width, "height": 900}, reduced_motion="reduce")
                if axe.is_file():
                    ctx.add_init_script(path=str(axe))
                page = ctx.new_page()
                errors = []
                page.on("pageerror", lambda err: errors.append(str(err)))
                for label, url in (("home", "/"), ("products", "/product.html"), ("news", "/news.html"), ("partners", "/partners.html")):
                    response = page.goto(base + url, wait_until="load")
                    assert response.status == 200, (name, width, url)
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"), (name, width, url)
                    expect(page.locator("h1")).to_be_visible()
                    expect(page.locator(".workshop-nav")).to_have_attribute("href", "https://ghs41.github.io/")
                    if width <= 900:
                        assert page.locator("header").bounding_box()["height"] <= 82, (name,width,url)
                        page.locator("[data-menu]").click()
                        expect(page.locator("#site-nav")).to_be_visible()
                        expect(page.locator("#site-nav .motion-control")).to_be_visible()
                        assert page.locator("header").bounding_box()["height"] <= 82
                        page.keyboard.press("Escape")
                    page.screenshot(path=str(OUT / f"{name}-{width}-{label}.png"), full_page=True, animations="disabled")
                    if axe.is_file():
                        result = page.evaluate("async () => {const r=await axe.run();return r.violations.map(v=>({id:v.id,impact:v.impact,description:v.description,nodes:v.nodes.map(n=>n.target)}));}")
                        accessibility.append({"browser":name,"width":width,"page":label,"violations":result})
                    hits = page.evaluate("""items => items.map(m => {try{return {id:m.id,name:m.name,matches:document.querySelectorAll(m.selector.replace(/::?(before|after|marker|backdrop)$/,"" )).length}}catch{return {id:m.id,name:m.name,matches:null}}})""", manifest)
                    motion_coverage.append({"browser":name,"width":width,"page":label,"selectors":hits})
                    timing = page.evaluate("() => {const n=performance.getEntriesByType('navigation')[0];return {domContentLoadedMs:Math.round(n.domContentLoadedEventEnd),loadMs:Math.round(n.loadEventEnd),transferBytes:performance.getEntriesByType('resource').reduce((s,r)=>s+r.transferSize,0)}}")
                    report.append({"browser":name,"width":width,"page":label,**timing})
                page.goto(base + "/product.html")
                page.locator('[data-add="power-x"]').click()
                page.locator("[data-header-cart]").click()
                expect(page.locator("#quick-cart")).to_be_visible()
                expect(page.locator("[data-quick-total]")).to_contain_text("Rp750.000")
                page.keyboard.press("Escape")
                expect(page.locator("#quick-cart")).to_be_hidden()
                assert not errors, (name,width,errors)
                ctx.close()
        finally:
            browser.close()
(OUT / "local-navigation-timing.json").write_text(json.dumps(report, indent=2))
(OUT / "motion-selector-coverage.json").write_text(json.dumps(motion_coverage, indent=2))
(OUT / "accessibility-findings.json").write_text(json.dumps(accessibility, indent=2))
summary={}
for row in accessibility:
    for finding in row["violations"]:
        k=finding["id"]
        summary[k]=summary.get(k,0)+len(finding["nodes"])
print("Accessibility finding node counts (review separately):",json.dumps(summary,sort_keys=True))
print("PASS: Chromium, Firefox and WebKit smoke checks; screenshots and local navigation timings")
