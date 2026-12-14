"""Public motorsport headline aggregation. Never republish article bodies."""
import json,re,time,urllib.request,urllib.parse,urllib.error,xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from datetime import datetime,timezone,timedelta
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
DEST=Path(__file__).resolve().parents[1]/"data/racing-news.json"
QUERIES={
 "Drag Bike":'("drag bike" OR "balap drag motor" OR "drag race motor")',
 "Road Race":'("road race" OR oneprix OR motoprix) (motor OR balap)',
 "MotoGP":'(MotoGP OR Moto2 OR Moto3)',
 "WorldSBK":'(WorldSBK OR "World Superbike")',
 "Asia Road Racing":'("Asia Road Racing Championship" OR "ARRC balap")',
 "Motocross":'(motocross OR MXGP OR supercross OR grasstrack)',
 "Enduro & Rally":'("balap enduro" OR "motorcycle rally" OR "Dakar motorcycle")',
 "Balap lainnya":'("balap motor" OR "motorcycle racing" OR "balap bebek")'}
PATTERNS=[
 ("Drag Bike",r"\bdrag\s*(?:bike|motor|race motor|balap)\b|\bbalap drag\b"),
 ("Asia Road Racing",r"\barrc\b|asia road racing|asia production 250|asian super(?:bike|sport)"),
 ("Motocross",r"\b(?:motocross|mxgp|supercross|grasstrack|grass track)\b"),
 ("Enduro & Rally",r"\benduro\b|\brally raid motorcycle\b|(?:dakar|rally|reli).{0,30}(?:motor|motorcycle)|(?:motor|motorcycle).{0,30}(?:dakar|rally|reli)"),
 ("MotoGP",r"\bmoto\s*(?:gp|2|3|e)\b"),
 ("WorldSBK",r"\b(?:worldsbk|wsbk|world superbike|world supersport)\b"),
 ("Road Race",r"\b(?:road\s*race|oneprix|motoprix|underbone|honda cup race)\b"),
 ("Balap lainnya",r"\bbalap motor\b|\bmotorcycle racing\b|\bbalap bebek\b|\bkejuaraan balap\b|\bkejur(?:nas|prov).{0,35}balap\b|\b(?:sirkuit|circuit).{0,25}(?:balap|race)\b")]
def classify(title):
 t=title.casefold()
 if re.search(r"\b(?:promo|diskon|harga|dijual|kredit|cicilan|test ride|spesifikasi|peluncuran|reuni bikers)\b",t) and not re.search(r"\b(?:juara|hasil|kejuaraan|jadwal|pembalap|kualifikasi|podium|seri balap)\b",t): return None
 for cat,pattern in PATTERNS:
  if re.search(pattern,t): return cat
 return None
def get(url):
 req=urllib.request.Request(url,headers={"User-Agent":"CKMRT Racing News/3.2","Accept":"application/json, application/rss+xml, */*"})
 for attempt in range(2):
  try:
   with urllib.request.urlopen(req,timeout=15) as r: return r.read(2000000)
  except (urllib.error.URLError,TimeoutError) as e:
   if isinstance(e,urllib.error.HTTPError) and e.code not in (500,502,503,504): raise
   if attempt: raise
   time.sleep(3)
def valid(s):
 try:
  u=urllib.parse.urlsplit(s);return u.scheme=="https" and bool(u.hostname) and not u.username and not u.password
 except (ValueError,TypeError): return False
def rss(cat,q,edition="id"):
 url="https://news.google.com/rss/search?"+urllib.parse.urlencode({"q":q+" when:14d","hl":"id" if edition=="id" else "en-US","gl":"ID" if edition=="id" else "US","ceid":"ID:id" if edition=="id" else "US:en"})
 rows=[]
 for x in ET.fromstring(get(url)).findall("./channel/item"):
  title=x.findtext("title","").strip();link=x.findtext("link","").strip();source=x.findtext("source","").strip()
  try: date=parsedate_to_datetime(x.findtext("pubDate","")).astimezone(timezone.utc).isoformat()
  except (ValueError,TypeError,OverflowError): continue
  if source and title.endswith(" - "+source): title=title[:-len(source)-3]
  category=classify(title)
  if category and title and source and valid(link): rows.append(dict(title=title[:350],url=link,source=source[:120],category=category,date=date,date_kind="published"))
 return rows[:60]
def api():
 url="https://api.gdeltproject.org/api/v2/doc/doc?"+urllib.parse.urlencode({"query":'("motorcycle racing" OR "MotoGP" OR "drag bike" OR "WorldSBK" OR "motocross")',"mode":"artlist","format":"json","maxrecords":"100","timespan":"1week","sort":"datedesc"})
 rows=[]
 for x in json.loads(get(url)).get("articles",[]):
  title=str(x.get("title","")).strip();link=str(x.get("url",""));source=str(x.get("domain",""));cat=classify(title)
  if not cat or not source or not valid(link): continue
  try: date=datetime.strptime(x["seendate"],"%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc).isoformat()
  except (ValueError,KeyError): continue
  rows.append(dict(title=title[:350],url=link,source=source[:120],category=cat,date=date,date_kind="indexed"))
 return rows
def merge(rows,now=None):
 now=now or datetime.now(timezone.utc);cutoff=now-timedelta(days=21);latest=now+timedelta(minutes=10)
 good=[]
 for row in rows:
  try:
   if not isinstance(row,dict) or not isinstance(row.get("title"),str) or not isinstance(row.get("source"),str) or row.get("date_kind") not in ("published","indexed"):continue
   cat=classify(row["title"]);d=datetime.fromisoformat(row["date"])
   if d.tzinfo is None:continue
   d=d.astimezone(timezone.utc)
   if not cat or not cutoff<=d<=latest or not valid(row["url"]) or not row["source"].strip():continue
   good.append(dict(row,category=cat,date=d.isoformat()))
  except (KeyError,TypeError,ValueError,AttributeError):continue
 out=[];titles=set();urls=set();counts={}
 for a in sorted(good,key=lambda x:(x["date_kind"]=="published",x["date"]),reverse=True):
  key=re.sub(r"[^\w]+","",a["title"].casefold())
  if key in titles or a["url"] in urls or counts.get(a["category"],0)>=45:continue
  titles.add(key);urls.add(a["url"]);counts[a["category"]]=counts.get(a["category"],0)+1;out.append(a)
 return sorted(out,key=lambda x:x["date"],reverse=True)
def main():
 try: old=json.loads(DEST.read_text())
 except (OSError,ValueError):old={"items":[]}
 fresh=[];errors=[];now=datetime.now(timezone.utc)
 if not isinstance(old,dict):old={"items":[]}
 provider=old.get("provider_status",{});provider=provider if isinstance(provider,dict) else {}
 try: retry_after=datetime.fromisoformat(provider.get("gdelt_retry_after",""))
 except (ValueError,TypeError):retry_after=now
 if retry_after.tzinfo is None:retry_after=now
 international={"MotoGP":'"MotoGP" OR "Moto2" OR "Moto3"',"WorldSBK":'"WorldSBK" OR "World Superbike"',"Enduro & Rally":'"enduro racing" OR "motorcycle rally" OR "Dakar motorcycle"',"Asia Road Racing":'"Asia Road Racing Championship"',"Motocross":'"MXGP" OR "supercross"',"Drag Bike":'"motorcycle drag racing" OR "drag bike"'}
 with ThreadPoolExecutor(max_workers=4) as pool:
  tasks={pool.submit(rss,c,q):c for c,q in QUERIES.items()}
  for c,q in international.items():tasks[pool.submit(rss,c,q,"en")]=c+" (global)"
  if now>=retry_after:tasks[pool.submit(api)]="GDELT"
  else:errors.append("GDELT (cooldown)")
  for f,c in tasks.items():
   try:
    fresh.extend(f.result())
    if c=="GDELT":provider.pop("gdelt_retry_after",None)
   except Exception as e:
    errors.append(c);print(c,type(e).__name__,getattr(e,"code",""))
    if c=="GDELT" and getattr(e,"code",None)==429:
     # Respect the provider limit; no proxy or bypass.
     delay=7200
     try:delay=max(delay,int(e.headers.get("Retry-After","0")))
     except (TypeError,ValueError,AttributeError):pass
     provider["gdelt_retry_after"]=(now+timedelta(seconds=min(delay,86400))).isoformat()
 if not fresh:raise SystemExit("No fresh racing headlines; previous snapshot preserved")
 now=datetime.now(timezone.utc);rows=merge(fresh+(old.get("items",[]) if isinstance(old.get("items"),list) else []),now)
 if not rows:raise SystemExit("No valid recent racing headlines")
 payload={"updated_at":now.isoformat(),"source_errors":errors,"provider_status":provider,"items":rows}
 tmp=DEST.with_suffix(".tmp");tmp.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n");tmp.replace(DEST)
 print("Published",len(rows),"headlines; partial sources:",errors)
if __name__=="__main__":main()
