from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
root = Path(__file__).resolve().parents[1]
class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path, self.ids, self.links = path, set(), []
        self.feed(path.read_text(encoding="utf-8"))
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            assert a["id"] not in self.ids, (self.path, a["id"])
            self.ids.add(a["id"])
        for attr in ("href", "src"):
            if attr in a:
                self.links.append(a[attr])
pages = {p.resolve(): Page(p) for p in root.glob("*.html")}
for path, page in pages.items():
    content = path.read_text(encoding="utf-8").lower()
    assert "ghs41" in content
    assert "bmc" not in content and "rahmatech" not in content
    assert 'name="viewport"' in content
    for link in page.links:
        u = urlsplit(link)
        if u.scheme or u.netloc:
            continue
        dest = ((root if u.path.startswith("/") else path.parent) / unquote(u.path.lstrip("/"))).resolve() if u.path else path
        assert dest.is_file(), (path, link)
        if u.fragment and dest in pages:
            assert unquote(u.fragment) in pages[dest].ids, (path, link)
print(f"PASS: {len(pages)} pages, unique IDs, local assets/links/anchors, partner branding")
