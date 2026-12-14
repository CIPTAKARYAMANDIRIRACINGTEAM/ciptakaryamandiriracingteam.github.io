"""Deterministic news UI checks; no external requests or messaging."""
from test_browser import server
from playwright.sync_api import sync_playwright,expect
from datetime import datetime,timezone
now=datetime.now(timezone.utc).isoformat()
fixture={"updated_at":now,"items":[{"title":f"Jadwal {'Drag Bike' if i%2==0 else 'MotoGP'} {i}","url":f"https://example.com/{i}","source":"QA Media","category":"Drag Bike" if i%2==0 else "MotoGP","date":now,"date_kind":"published"} for i in range(42)]+[{"title":"Unsafe","url":"javascript:alert(1)","source":"QA","category":"MotoGP","date":now,"date_kind":"published"},{"title":"Bad kind","url":"https://example.com/bad-kind","source":"QA","category":"MotoGP","date":now,"date_kind":"unknown"}]}
with server() as base,sync_playwright() as pw:
 browser=pw.chromium.launch()
 for width in (320,390,768,1440):
  ctx=browser.new_context(viewport={"width":width,"height":900})
  ctx.route("**/data/racing-news.json",lambda route:route.fulfill(json=fixture))
  page=ctx.new_page()
  errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
  page.goto(base+"/news.html?kategori=Drag%20Bike")
  expect(page.locator("[data-race-category]")).to_have_value("Drag Bike")
  expect(page.locator(".race-feed-card")).to_have_count(18)
  page.locator("[data-race-category]").select_option("")
  assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
  page.locator("[data-race-more]").click()
  expect(page.locator(".race-feed-card")).to_have_count(36)
  page.locator("[data-race-category]").select_option("Drag Bike")
  expect(page.locator(".race-feed-card")).to_have_count(18)
  page.locator("[data-race-query]").fill("no matching headline")
  expect(page.locator("[data-race-empty]")).to_be_visible()
  page.locator("[data-race-query]").fill("")
  page.locator("[data-race-category]").select_option("")
  expect(page.locator(".race-feed-card")).to_have_count(18)
  expect(page.locator(".race-feed-card a").first).to_have_attribute("rel","noopener noreferrer")
  page.goto(base+"/")
  expect(page.locator(".race-feed-card")).to_have_count(3)
  if width<=600:
   assert page.locator(".home-performance .card").first.bounding_box()["width"] >= width-34
   assert page.locator(".home-performance .card").first.bounding_box()["height"] < 220
   assert page.locator("[data-racing-feed=home]").bounding_box()["height"] < 750
  assert not errors,errors
  ctx.close()
 ctx=browser.new_context()
 ctx.route("**/data/racing-news.json",lambda route:route.abort())
 page=ctx.new_page();page.goto(base+"/news.html")
 expect(page.locator("[data-race-status]")).to_contain_text("tidak tersedia")
 ctx.close();browser.close()
print("PASS: news feed rendering, search, filters, pagination, safe links, home preview, network fallback, responsive widths")
