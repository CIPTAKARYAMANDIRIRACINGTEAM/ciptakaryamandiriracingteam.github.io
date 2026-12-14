"""Run locally against the static site, without sending real WhatsApp messages."""
from contextlib import contextmanager
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from pathlib import Path
from functools import partial
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright, expect
ROOT = Path(__file__).resolve().parents[1]
@contextmanager
def server():
    http = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
    thread = Thread(target=http.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{http.server_port}"
    finally:
        http.shutdown()
        http.server_close()

def run(base, browser):
    errors = []
    for width in (320, 360, 390, 412, 768, 900, 1024, 1440):
        ctx = browser.new_context(viewport={"width": width, "height": 900})
        page = ctx.new_page()
        page.on("pageerror", lambda err: errors.append(str(err)))
        for path in ("/", "/about.html", "/product.html", "/contact.html", "/New%20product2.html", "/New%20product3.html", "/productDetail.html", "/404.html", "/racing.html", "/calendar.html", "/results.html", "/gallery.html", "/partners.html", "/news.html", "/performance/power-x.html", "/performance/smart-x.html", "/performance/wire-x.html", "/performance/coil-x.html", "/news/website-ckmrt.html", "/news/workshop-ghs41.html", "/news/performance-series.html"):
            response = page.goto(base + path)
            assert response.status == 200, path
            expect(page.locator("h1")).to_have_count(1)
            expect(page.locator("header img[src='/assets/ckmrt-logo-transparent.png']")).to_have_count(1)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), (width, path)
            assert page.get_by_text("GHS41", exact=True).count() >= 1, path
            expect(page.locator("nav .workshop-nav")).to_have_attribute("href", "https://ghs41.github.io/")
            if width <= 900:
                page.locator("header").evaluate("(el) => el.getBoundingClientRect()")
                boxes = page.evaluate("""() => {
                    const box = s => {const r=document.querySelector(s).getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height,right:r.right,bottom:r.bottom}};
                    return {header:box('header'),logo:box('header .brand-crop'),image:box('header .brand-crop img'),menu:box('[data-menu]'),cart:box('[data-header-cart]'),motion:box('.motion-control')};
                }""")
                assert boxes["header"]["h"] <= 82, (width, path, boxes)
                for control in ("menu","cart"):
                    assert boxes[control]["w"] >= 43 and boxes[control]["h"] >= 43, (width,path,control,boxes)
                    assert boxes[control]["right"] <= width+1, (width,path,control,boxes)
                    assert abs(boxes[control]["y"]+boxes[control]["h"]/2 - boxes["logo"]["y"]-boxes["logo"]["h"]/2) <= 4, (width,path,control,boxes)
                # Verify the actual logo artwork (not just img element) is within crop.
                logo, img = boxes["logo"], boxes["image"]
                assert abs((img["x"]+img["w"]/2)-(logo["x"]+logo["w"]/2)) <= 2, (width,path,boxes)
                assert abs((img["y"]+img["h"]/2)-(logo["y"]+logo["h"]/2)) <= 2, (width,path,boxes)
                assert img["w"] <= logo["w"]+1 and img["h"] <= logo["h"]+1, (width,path,boxes)
            if width <= 900:
                page.locator("[data-menu]").click()
                expect(page.locator("#site-nav")).to_be_visible()
                expect(page.locator("#site-nav .motion-control")).to_be_visible()
                assert page.locator("header").bounding_box()["height"] <= 82
                assert page.locator("[data-menu]").bounding_box()["width"] >= 76
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), (width, path, "open menu")
                page.keyboard.press("Escape")
                expect(page.locator("#site-nav")).to_be_hidden()
                expect(page.locator(".motion-control")).to_be_hidden()
                expect(page.locator("[data-menu]")).to_be_focused()
            else:
                expect(page.locator("#site-nav")).to_be_visible()
                expect(page.locator(".header-tools .motion-control")).to_be_visible()
            assert not page.locator('img[src*="wawang"],img[src*="banner"],video,img[src*="/img/produk/"]').count()
            if path in ("/New%20product2.html", "/New%20product3.html", "/productDetail.html"):
                expect(page.get_by_role("link", name="Buka katalog resmi")).to_have_attribute("href", "/product.html")
                assert not page.locator("main a[href*=\"wa.me\"], main [data-add], main article").count()
            page.locator("img").evaluate_all("(imgs) => imgs.forEach(i => i.loading = 'eager')")
            page.wait_for_function("Array.from(document.images).every(i => i.complete && i.naturalWidth > 0)")
        ctx.close()
    ctx = browser.new_context()
    page = ctx.new_page()
    page.on("pageerror", lambda err: errors.append(str(err)))
    requests = []
    def intercept(route):
        requests.append(route.request.url)
        route.fulfill(status=200, content_type="text/plain", body="WhatsApp preview intercepted")
    ctx.route("https://wa.me/**", intercept)
    page.goto(base + "/news.html")
    page.locator("[data-header-cart]").click()
    expect(page.locator("#quick-cart")).to_be_visible()
    expect(page.locator("[data-go-order]")).to_have_attribute("aria-disabled","true")
    page.locator("[data-close-cart]").click()
    expect(page.locator("[data-news-card]:visible")).to_have_count(3)
    page.locator("#news-category").select_option("Workshop")
    expect(page.locator("[data-news-card]:visible")).to_have_count(1)
    expect(page.locator("#workshop-ghs41 a[href='https://ghs41.github.io/']")).to_have_count(1)
    page.locator("#news-query").fill("tidak ditemukan xyz")
    expect(page.locator("[data-news-empty]")).to_be_visible()
    page.locator("#news-query").fill("")
    page.locator("#news-category").select_option("")
    expect(page.locator("[data-news-card]:visible")).to_have_count(3)
    page.goto(base + "/#main")
    expect(page.locator("main .workshop-link")).to_have_attribute("href", "https://ghs41.github.io/")
    page.locator('a[href="/news.html#workshop-ghs41"]').click()
    expect(page.locator("#workshop-ghs41")).to_be_visible()
    page.locator("#workshop-ghs41 h2 a").click()
    expect(page.locator("h1")).to_have_text("GHS41 mendukung CKMRT")
    page.goto(base + "/partners.html")
    expect(page.locator("main .workshop-link")).to_have_attribute("href", "https://ghs41.github.io/")
    page.goto(base + "/product.html")
    expect(page.locator("[data-checkout]")).to_be_disabled()
    page.locator("#filter").fill("wire")
    expect(page.locator("[data-products] .card:visible")).to_have_count(2)
    page.locator("#filter").fill("nothing")
    expect(page.locator("[data-products] .card:visible")).to_have_count(0)
    expect(page.locator("[data-filter-empty]")).to_be_visible()
    page.locator("#filter").fill("")
    expect(page.locator("[data-products] .card:visible")).to_have_count(4)
    expect(page.locator("[data-filter-empty]")).to_be_hidden()
    page.locator('[data-add="power-x"]').click()
    page.locator('[data-add="smart-x"]').click()
    page.locator("[data-open-cart]").click()
    expect(page.locator("#quick-cart")).to_be_visible()
    expect(page.locator("[data-quick-items]")).to_contain_text("POWER X")
    expect(page.locator("[data-go-order]")).to_have_attribute("aria-disabled","false")
    quick_qty = page.get_by_role("spinbutton", name="Jumlah cepat POWER X")
    quick_qty.fill("2")
    quick_qty.press("Tab")
    expect(page.locator("[data-quick-total]")).to_contain_text("Rp1.500.000")
    quick_qty.fill("1")
    quick_qty.press("Tab")
    expect(page.locator("[data-quick-total]")).to_contain_text("Rp750.000")
    page.locator("[data-close-cart]").click()
    expect(page.locator("#quick-cart")).to_be_hidden()
    expect(page.locator("[data-total]")).to_contain_text("Rp750.000")
    expect(page.locator("[data-total]")).to_contain_text("by request")
    qty = page.get_by_role("spinbutton", name="Jumlah POWER X")
    qty.fill("3")
    qty.press("Tab")
    expect(page.locator("[data-total]")).to_contain_text("Rp2.250.000")
    qty.fill("100")
    qty.press("Tab")
    expect(qty).to_have_value("3")
    page.reload()
    expect(page.get_by_role("spinbutton", name="Jumlah POWER X")).to_have_value("3")
    expect(page.locator("[data-cart-count]")).to_have_text("(4)")
    page.get_by_role("button", name="Hapus SMART X").click()
    expect(page.locator("[data-cart-count]")).to_have_text("(3)")
    page.locator("#customer").fill("   ")
    page.locator("#motor").fill("CBR250RR 2017")
    page.locator("[data-checkout]").click()
    assert not requests
    expect(page.locator("#customer")).to_have_js_property("validationMessage", "Isian tidak boleh kosong.")
    page.locator("#customer").fill("Uji & QA")
    page.locator("#note").fill("Tes + encoding")
    page.locator("[data-checkout]").click()
    page.wait_for_url("https://wa.me/**")
    message = parse_qs(urlparse(requests[-1]).query)["text"][0]
    assert "Uji & QA" in message and "POWER X x 3" in message and "Tes + encoding" in message
    page.goto(base + "/product.html")
    page.once("dialog", lambda d: d.accept())
    page.locator("[data-clear]").click()
    expect(page.locator("[data-checkout]")).to_be_disabled()
    page.evaluate("localStorage.setItem('ckmrt-cart-v1','{\"power-x\":999,\"evil\":2,\"wire-x\":2}')")
    page.reload()
    expect(page.locator("[data-cart-count]")).to_have_text("(2)")
    expect(page.get_by_role("spinbutton")).to_have_count(1)
    page.goto(base + "/performance/power-x.html")
    page.locator("[data-detail-add]").click()
    expect(page.locator("[data-detail-feedback]")).to_contain_text("ditambahkan")
    page.goto(base + "/product.html")
    expect(page.get_by_role("spinbutton", name="Jumlah POWER X")).to_have_value("1")
    page.goto(base + "/contact.html")
    page.locator("#nama").fill("QA")
    page.locator("#pesan").fill("Tes kontak")
    page.locator("[data-contact] button").click()
    page.wait_for_url("https://wa.me/**")
    assert "Tes kontak" in parse_qs(urlparse(requests[-1]).query)["text"][0]
    page.goto(base + "/gallery.html")
    page.locator("[data-lightbox]").click()
    expect(page.locator("#lightbox")).to_be_visible()
    page.keyboard.press("Escape")
    expect(page.locator("#lightbox")).to_be_hidden()
    page.goto(base + "/")
    expect(page.locator(".speed-lines")).to_have_css("animation-iteration-count", "infinite")
    ticker = page.locator(".ticker-track")
    page.locator(".racing-marquee").scroll_into_view_if_needed()
    expect(ticker).to_have_css("animation-name", "m-racing-marquee")
    expect(ticker).to_have_css("animation-iteration-count", "infinite")
    expect(ticker).to_have_css("animation-play-state", "running")
    initial = ticker.evaluate("(el) => getComputedStyle(el).transform")
    expect(ticker).not_to_have_css("transform", initial, timeout=3000)
    assert page.locator(".ticker-group").count() == 2
    page.locator("[data-ticker-toggle]").click()
    expect(ticker).to_have_css("animation-play-state", "paused")
    page.locator("[data-ticker-toggle]").click()
    expect(ticker).to_have_css("animation-play-state", "running")
    page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
    streak = page.locator(".fx-hero .fx-red")
    expect(streak).to_have_css("animation-name", "m-red-streak")
    expect(streak).to_have_css("animation-play-state", "running")
    assert streak.evaluate("(el) => el.getAnimations().length") > 0
    assert page.locator(".fx-hero i").count() == 8
    page.locator(".fx-product").first.scroll_into_view_if_needed()
    expect(page.locator(".fx-product .fx-cyan").first).to_have_css("animation-play-state", "running")
    expect(streak).to_have_css("animation-play-state", "paused")
    page.locator(".motion-control").click()
    expect(page.locator(".speed-lines")).to_have_css("animation-name", "none")
    expect(page.locator(".fx-hero .fx-red")).to_have_css("animation-name", "none")
    page.reload()
    expect(page.locator(".motion-control")).to_have_attribute("aria-pressed", "true")
    page.locator(".motion-control").click()
    expect(page.locator(".motion-control")).to_have_attribute("aria-pressed", "false")
    ctx.close()
    ctx = browser.new_context(reduced_motion="reduce")
    page = ctx.new_page()
    page.goto(base + "/")
    expect(page.locator(".hero-logo")).to_be_visible()
    assert page.locator(".hero-logo").evaluate("(el) => getComputedStyle(el).animationName") == "none"
    expect(page.locator(".fx-hero .fx-red")).to_have_css("animation-name", "none")
    expect(page.locator(".ticker-track")).to_have_css("animation-name", "none")
    ctx.close()
    ctx = browser.new_context(java_script_enabled=False)
    page = ctx.new_page()
    page.goto(base + "/product.html")
    expect(page.locator('[href^="https://wa.me/"]').first).to_be_visible()
    assert page.locator("[data-add]:visible").count() == 0
    page.goto(base + "/gallery.html")
    expect(page.locator("[data-lightbox]")).to_be_visible()
    expect(page.locator("[data-lightbox]")).to_have_attribute("href","/assets/ckmrt-logo-transparent.png")
    ctx.close()
    # Missing or malformed racing data must preserve the honest empty state.
    ctx = browser.new_context()
    ctx.route("**/data/team.json", lambda route: route.fulfill(json={}))
    page = ctx.new_page()
    page.goto(base + "/calendar.html")
    expect(page.locator("[data-feed=events] [role=status]")).to_contain_text("Data terkini tidak dapat dimuat")
    ctx.close()
    # Synthetic entries exist only inside test interception, never production.
    ctx = browser.new_context()
    page = ctx.new_page()
    page.on("pageerror", lambda err: errors.append(str(err)))
    fixture = {"riders": [{"title": "QA rider", "role": "QA"}],
               "events": [{"title": "QA event", "date": "2099-01-01", "location": "QA"}],
               "results": [{"title": "QA result A", "season": "2098", "class": "A"}, {"title": "QA result B", "season": "2099", "class": "B"}],
               "media": [{"title": "QA image", "image": "/assets/ckmrt-logo.jpg"}]}
    ctx.route("**/data/team.json", lambda route: route.fulfill(json=fixture))
    page.goto(base + "/calendar.html")
    expect(page.locator(".countdown")).to_be_visible()
    page.goto(base + "/results.html")
    page.get_by_role("combobox", name="Musim").select_option("2098")
    expect(page.locator("[data-feed=results] article:visible")).to_have_count(1)
    page.goto(base + "/gallery.html")
    page.get_by_role("button", name="Perbesar QA image").click()
    expect(page.locator("#lightbox img")).to_have_attribute("alt", "QA image")
    page.locator("[data-next-media]").click()
    expect(page.locator("#lightbox img")).to_have_attribute("alt", "Logo asli CKMRT")
    expect(page.locator("#lightbox img")).to_have_attribute("src", "/assets/ckmrt-logo-transparent.png")
    page.keyboard.press("Escape")
    expect(page.locator("#lightbox")).to_be_hidden()
    page.goto(base + "/product.html")
    other = ctx.new_page()
    other.goto(base + "/news.html")
    page.locator('[data-add="wire-x"]').click()
    expect(other.locator("[data-cart-count]")).to_have_text("(1)")
    other.close()
    ctx.close()
    assert not errors, errors

if __name__ == '__main__':
    with server() as base, sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            run(base, browser)
        finally:
            browser.close()
    print("PASS: browser navigation, eight viewport widths, assets, cart, search, quantity, persistence, validation, intercepted WhatsApp and no-JS fallback")
