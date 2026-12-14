# CKMRT 3.4.4 — Racing & Performance

Official team site. GHS41 direct: https://ghs41.github.io/. No legacy workshop media or retired catalog. Original logo preserved.

## Content workflow
Edit `data/products.json` or `data/team.json`, then run `node scripts/build_site.mjs` (Node 22). Commit generated HTML, catalog.js and sitemap alongside source data. CI rejects stale output. Product specs, availability and photos remain unconfirmed until supplied. News titles, dates, descriptions, category and links are rendered into homepage/archive/individual articles. Do not invent race results or team members.

## Architecture
One static template, one consolidated stylesheet, independent motion stylesheet, generated catalog data, shared client UI. Checkout is a WhatsApp inquiry, not payment or confirmed order. No server-side inventory or admin dashboard. Cart works across pages with localStorage; global drawer and direct workshop links. 91 registered motion effects; some need real racing data. Motion pause and reduced-motion available.

## Test
Run node scripts/build_site.mjs --check, python scripts/check_site.py, node --check script.js, and python scripts/test_browser.py with Playwright Chromium. Tests check local site, seven viewport widths and intercepted WhatsApp. Live visual acceptance, real-device performance, external links and real media remain separate gates.

### 3.0.1
Gallery supports approved local photos and videos, multi-image lightbox, calendar countdown and result filtering by season/class. Synthetic fixtures exercise these code paths without publishing fake racing data. Clear cart requires confirmation; test checks cross-tab synchronization.

### 3.0.2 — mobile screenshot repair
Header is a single row at mobile widths, original logo artwork centered inside crop, header controls compact and labelled, floating back-to-top hidden at the top. Regression explicitly checks header dimensions, alignment, logo artwork coverage and mobile control size at 320–900 px.

### Quality extension
93 registered animation definitions including cart-flight and route entry. Pointer parallax is optional. Quality artifacts include per-selector reachability (not proof of every effect), accessibility findings, screenshots and local timing. Public smoke verifies CKMRT and GHS41 HTTP availability when Pages deploys; no messages sent.

### 3.4.3 — reliability
Transparent logo in gallery lightbox, keyboard menu dismissal, disabled empty-cart continuation, validated and deduplicated public feed, category deep links, partial-source status, GDELT rate-limit cooldown, international RSS coverage, snapshot checks, and deployed PNG integrity verification. Race data and product photographs remain supplied by the team; API quota and external service uptime remain external dependencies.

### 3.4.4 — remaining edge cases
Transparent favicon; gallery link works without JS and native dialog; malformed or stalled team data retains the empty state and shows a status; feed date provenance validation and keyboard focus restoration; targeted empty-cart/no-JS/schema regression checks; accessibility findings summarized in CI logs.
