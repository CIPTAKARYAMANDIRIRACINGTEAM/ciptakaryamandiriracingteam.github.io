from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json, re
root = Path(__file__).resolve().parents[1]
class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path, self.ids, self.links, self.adds = path, set(), [], []
        self.headings = 0
        self.feed(path.read_text(encoding="utf-8"))
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            assert a["id"] not in self.ids, (self.path, a["id"])
            self.ids.add(a["id"])
        if tag == "h1":
            self.headings += 1
        if tag == "img":
            assert a.get("alt"), (self.path, "missing alt")
        if "data-add" in a:
            self.adds.append(a["data-add"])
        for attr in ("href", "src"):
            if attr in a:
                self.links.append(a[attr])
pages = {p.resolve(): Page(p) for p in root.rglob("*.html")}
assert len(pages) == 18 + len(json.loads((root / 'data/team.json').read_text())['news'])
refs, checks = set(), 0
for path, page in pages.items():
    content = path.read_text(encoding="utf-8").lower()
    assert "ghs41" in content
    assert "bmc" not in content and "rahmatech" not in content
    assert not re.search(r"\bhelm(?:et|ets)?\b|/img/produk/|harga historis|arsip katalog", content), path
    assert 'name="viewport"' in content and '<html lang="id">' in content
    assert page.headings == 1, path
    assert "/assets/ckmrt-logo-transparent.png" in content, path
    assert 'rel="icon" type="image/png" href="/assets/ckmrt-logo-transparent.png"' in content, path
    assert set(re.findall(r"(?:style\.css|motion\.css|script\.js|catalog\.js)\?v=([^\"]+)", content)) == {"3.4.4"}, path
    assert "https://ghs41.github.io/" in content, path
    for link in page.links:
        u = urlsplit(link)
        if u.scheme or u.netloc:
            assert u.scheme == "https", (path, link)
            continue
        dest = ((root if u.path.startswith("/") else path.parent) / unquote(u.path.lstrip("/"))).resolve() if u.path else path
        assert dest.is_file(), (path, link)
        if u.fragment and dest in pages:
            assert unquote(u.fragment) in pages[dest].ids, (path, link)
        if root / "img" in dest.parents:
            refs.add(dest)
        checks += 1
assert {p.resolve() for p in (root / "img").rglob("*") if p.is_file()} == refs, "unused historical media"
assert not refs, "retired catalog assets must not be referenced"
assert not (root / "img" / "produk").exists(), "retired product images must be removed"
assert not (root / "relasi.css").exists()
assert (root / "assets" / "ckmrt-logo.jpg").is_file()
assert "#b7ff38" not in (root / "style.css").read_text(encoding="utf-8").lower()
script = (root / "data/catalog.js").read_text(encoding="utf-8")
products = json.loads(re.search(r"const products=(\[.*?\]);", script).group(1))
shop = pages[root / "product.html"]
assert set(shop.adds) == {p["id"] for p in products}
assert len(shop.adds) == 4
assert products == json.loads((root / "data/products.json").read_text())
motion = json.loads((root / "data/motion.json").read_text())
css = (root / "motion.css").read_text()
assert len(motion) == len({m["id"] for m in motion}) == 93
assert all(("@keyframes m-" + m["name"] in css or "@keyframes " + m["name"] in css) and m["selector"] in css for m in motion)
assert "prefers-reduced-motion:reduce" in css
for p in products:
    assert (root / "performance" / (p["id"] + ".html")).is_file()
print(f"PASS: {len(pages)} pages, {checks} local links, no retired catalog images, 4 catalog items, unique IDs and current partner branding")

team = json.loads((root / "data/team.json").read_text())
assert team["partners"][0]["website"] == "https://ghs41.github.io/"
assert len(team["news"]) >= 3
assert all(re.fullmatch(r"[a-z0-9-]+", n["id"]) and n["category"] and n["title"] for n in team["news"])
assert len({n["id"] for n in team["news"]}) == len(team["news"])
for n in team["news"]:
    assert n["id"] in pages[root / "news.html"].ids
    assert n["title"] in (root / "news.html").read_text()
for path in ["index.html", "partners.html", "about.html", "contact.html", "news.html"]:
    assert "https://ghs41.github.io/" in (root / path).read_text(), path
print("PASS: workshop direct links and news archive consistency")

# Validate optional content without creating fabricated public data.
for kind in ("riders", "events", "results", "media"):
    assert isinstance(team[kind], list), kind
    for row in team[kind]:
        assert isinstance(row, dict) and isinstance(row.get("title"), str) and row["title"].strip(), (kind, row)
        for field in ("image", "video"):
            if row.get(field):
                asset = row[field]
                assert isinstance(asset, str) and asset.startswith("/assets/") and ".." not in asset and (root / asset.lstrip("/")).is_file(), (kind, field, asset)
print("PASS: race and media source schema")

assert (root / "assets" / "ckmrt-logo-transparent.png").is_file()
