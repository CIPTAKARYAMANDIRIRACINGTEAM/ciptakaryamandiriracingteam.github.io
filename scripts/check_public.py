"""Read-only public URL verification; no orders or messages are sent."""
import json
import urllib.request
from pathlib import Path
from urllib.error import HTTPError, URLError
urls = {"ckmrt": "https://ciptakaryamandiriracingteam.github.io/",
        "ghs41": "https://ghs41.github.io/",
        "news": "https://ciptakaryamandiriracingteam.github.io/news.html",
        "catalog": "https://ciptakaryamandiriracingteam.github.io/product.html"}
results = {}
for label,url in urls.items():
    try:
        req=urllib.request.Request(url, headers={"User-Agent":"CKMRT-release-verification/1.0"})
        with urllib.request.urlopen(req, timeout=20) as response:
            body=response.read(100000).decode("utf-8", errors="replace")
            results[label]={"status":response.status,"final_url":response.url,"contains_brand":("ghs" in body.lower() if label=="ghs41" else "ckmrt" in body.lower()),"asset_version":"3.3.0" in body}
    except (HTTPError,URLError,TimeoutError) as err:
        results[label]={"error":str(err)}
out=Path("qa-output");out.mkdir(exist_ok=True)
(out/"public-url-check.json").write_text(json.dumps(results,indent=2))
print(json.dumps(results,indent=2))
assert all(v.get("status")==200 and v.get("contains_brand") for v in results.values()), "Public URL check failed"
