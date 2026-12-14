"""Verify the deployed release, assets, feed and browser layout without sending messages."""
import json,re,time,hashlib,urllib.request,urllib.error
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parents[1]
BASE="https://ciptakaryamandiriracingteam.github.io"
OUT=ROOT/"qa-output";OUT.mkdir(exist_ok=True)
VERSION=re.search(r"style\.css\?v=([^\"']+)",(ROOT/"index.html").read_text())[1]
def fetch(url):
 req=urllib.request.Request(url,headers={"User-Agent":"CKMRT-release-verification/3.3","Cache-Control":"no-cache"})
 with urllib.request.urlopen(req,timeout=15) as r:return r.status,r.read()
def check_page(path):
 status,raw=fetch(BASE+path+"?release="+VERSION)
 body=raw.decode("utf-8")
 return {"status":status,"version":VERSION,"version_matches":all(f"{asset}?v={VERSION}" in body for asset in ("/style.css","/motion.css","/script.js")),"ghs41":"https://ghs41.github.io/" in body}
def snapshot():
 results={}
 with ThreadPoolExecutor(max_workers=6) as pool:
  tasks={pool.submit(check_page,p):p for p in ("/","/news.html","/product.html","/racing.html","/gallery.html","/contact.html")}
  for task,p in tasks.items():
   try:results[p]=task.result()
   except Exception as e:results[p]={"error":str(e)}
 return results
def good(results):return all(v.get("status")==200 and v.get("version_matches") and v.get("ghs41") for v in results.values())
for attempt in range(7):
 results=snapshot()
 if good(results):break
 if attempt<6:time.sleep(12)
for asset in ("style.css","motion.css","script.js","assets/ckmrt-logo-transparent.png"):
 try:
  status,raw=fetch(BASE+"/"+asset+"?v="+VERSION)
  results[asset]={"status":status,"matches_repository":hashlib.sha256(raw).digest()==hashlib.sha256((ROOT/asset).read_bytes()).digest()}
 except Exception as e:results[asset]={"error":str(e)}
try:
 status,raw=fetch(BASE+"/data/racing-news.json");data=json.loads(raw)
 results["feed"]={"status":status,"count":len(data["items"]),"updated_at":data["updated_at"],"source_errors":data.get("source_errors",[])}
except Exception as e:results["feed"]={"error":str(e)}
try:
 status,raw=fetch("https://ghs41.github.io/");results["ghs41"]={"status":status}
except Exception as e:results["ghs41"]={"error":str(e)}
(OUT/"public-url-check.json").write_text(json.dumps(results,indent=2))
print(json.dumps(results,indent=2))
assert good({k:v for k,v in results.items() if k.startswith("/")}),"Public release differs from repository"
assert all(results[a].get("matches_repository") for a in ("style.css","motion.css","script.js","assets/ckmrt-logo-transparent.png")),"Public assets differ"
assert results["feed"].get("count",0)>0,"Public news is empty"
assert results["ghs41"].get("status")==200,"GHS41 unavailable"
