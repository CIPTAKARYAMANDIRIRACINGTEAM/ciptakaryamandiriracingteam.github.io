# CKMRT — Factory Racing & Performance

Official site: https://ciptakaryamandiriracingteam.github.io/. GHS41 is the workshop support. Original logo unchanged. No retired product catalog or old workshop media in the active tree.

## Content
18 HTML pages: home, team, racing, calendar, results, shop, gallery, news, partners, contact, four product detail pages, three legacy landing pages and 404. Product references are in data/products.json and the offline fallback in script.js; regression requires equality. Official team entries go in data/team.json (title, description, optional number/result/date ISO). Empty arrays deliberately show honest empty states. Product artwork is typographic until real photos are approved. Prices and contact channel need owner reconfirmation. Cart creates a WhatsApp inquiry, never a confirmed order or payment.

## Motion
90 named motion definitions in motion.css and data/motion.json; 3 require actual rider/event/result data. CSS reduced-motion, continuous decorative loops with explicit pause control and offscreen suspension, visibility pause. No artificial blocking loader. Browser checks cover critical interactions, not every motion or real-device performance. Indonesian primary language with English racing labels.

## Verification
Run python scripts/check_site.py, node --check script.js, and python scripts/test_browser.py after installing Playwright Chromium. GitHub Actions runs these on push. GitHub Pages serves static files; no server-side stock, payments or dashboard. No secrets in frontend.

## Release 2.1
One asset version across all 18 pages, seven browser widths, direct detail-to-cart, editable cart drawer and an accessible persisted animation toggle. Content still requires approved media and verified race/product data. No real checkout message is sent by tests.

## Release 2.2
Adds 28 named effects, including 20 continuous decorative tracks across hero, intros, race tiles, products, workshop support and footer, plus reveal/interaction motion. Decorative layers pause outside viewport; user pause and reduced motion override animation. Browser tests verify representative animation names, running/paused states and unchanged commerce behavior. Not a real telemetry display.

## Workshop and news
GHS41 website is https://ghs41.github.io/ (canonical URL from its own repository). News has three factual dated site updates, static readable cards, anchors, search and category filters. Keep data/team.json and public news cards synchronized; no automatic external news ingestion. Workshop links are direct, not a CKMRT booking intermediary.
