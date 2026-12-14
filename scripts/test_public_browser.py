"""Capture actual public pages at representative phone and desktop widths."""
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
BASE="https://ciptakaryamandiriracingteam.github.io"
OUT=Path("qa-output");OUT.mkdir(exist_ok=True)
with sync_playwright() as pw:
 browser=pw.chromium.launch()
 for w,h in ((360,800),(390,844),(768,1024),(1440,900)):
  context=browser.new_context(viewport={"width":w,"height":h},reduced_motion="reduce")
  page=context.new_page();errors=[];page.on("pageerror",lambda error:errors.append(str(error)))
  for path,name in (("/","home"),("/news.html","news"),("/product.html","products")):
   response=page.goto(BASE+path,wait_until="domcontentloaded",timeout=30000)
   assert response.status==200
   expect(page.locator("h1")).to_be_visible()
   expect(page.locator("header img")).to_have_attribute("src","/assets/ckmrt-logo-transparent.png")
   if w<=900:
    page.locator("[data-menu]").click()
    expect(page.locator("#site-nav")).to_be_visible()
    page.keyboard.press("Escape")
    expect(page.locator("#site-nav")).to_be_hidden()
   if name in ("home","news"):expect(page.locator(".race-feed-card").first).to_be_visible(timeout=20000)
   assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"),(w,path)
   assert not errors,errors
   page.screenshot(path=str(OUT/f"public-{w}-{name}.png"),full_page=True,animations="disabled")
  context.close()
 browser.close()
print("PASS: public website at 4 viewport sizes, news rendering and visual evidence")
