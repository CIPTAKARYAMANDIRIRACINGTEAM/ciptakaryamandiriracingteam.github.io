# CKMRT — Cipta Karya Mandiri Racing Team

Official racing team & aftermarket shop: https://ciptakaryamandiriracingteam.github.io/

Workshop support: **GHS41**. Previous partner material is not shown in the active site. Unused legacy media and retired workshop imagery have been removed from the active branch; original versions remain in Git history. The retired catalog and all its product images have also been removed from the active branch.

## Pages
- Beranda, Racing Team, Shop, Kontak
- Cart persists locally; checkout creates a WhatsApp inquiry, not an order/payment record.
- Retired catalog URLs display a neutral link to the current shop; no historical products or inquiry links remain.
- Current product cards use typographic artwork until approved product photos are provided.
- Starting prices come from the earlier site and require reconfirmation. SMART X is by request. No fabricated specifications, stock, rider names, race results or address.

## Run and verify
```sh
python -m http.server 8000
python scripts/check_site.py
node --check script.js
```

Open http://localhost:8000, verify mobile/desktop layout, product filtering, cart quantities, removal, reload persistence, WhatsApp message preview and navigation. Confirm the published WhatsApp number belongs to CKMRT before using the shop. No automated payment or backend is configured.

## Regression suite
Run `python -m pip install playwright`, `python -m playwright install chromium`, and `python scripts/test_browser.py`. The browser suite intercepts WhatsApp navigation; no real messages are sent. Automated tests are not a substitute for checking the actual contact number and final deployment.

## Brand identity
The original CKMRT logo was restored unchanged from historical commit 3522c3a (original img/banner/IMG_0230.JPEG.jpg) to assets/ckmrt-logo.jpg. The website theme uses red, cyan, silver and black. Motion is progressively enhanced and respects reduced-motion preferences. No retired workshop media have been restored.
