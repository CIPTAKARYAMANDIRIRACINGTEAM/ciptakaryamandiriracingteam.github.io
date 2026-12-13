"""Refresh motorsport headlines from GDELT API and Indonesian RSS."""
import json,re,urllib.request,urllib.parse,xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from datetime import datetime,timezone,timedelta
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
DEST=Path(__file__).resolve().parents[1]/"data/racing-news.json"
QUERIES={
 "Drag Bike":'"drag bike" OR "balap drag motor"',
 "Road Race":'"road race motor" OR "balap road race" OR oneprix OR motoprix',
 "MotoGP":'MotoGP OR Moto2 OR Moto3',
 "WorldSBK":'WorldSBK OR "World Superbike"',
 "Asia Road Racing":'"Asia Road Racing Championship" OR "ARRC balap"',
 "Motocross":'motocross OR MXGP OR supercross',
 "Enduro & Rally":'"balap enduro" OR "motorcycle rally" OR "Dakar motorcycle"',
 "Balap lainnya":'"balap motor" OR "motorcycle racing" OR "balap bebek"'}
def get(url):
 req=urllib.request.Request(url,headers={"User-Agent":"CKMRT Racing News/1.0"})
 with urllib.request.urlopen(req,timeout=20) as r: return r.read(2000000)
def valid(s):
 u=urllib.parse.urlsplit(s);return u.scheme=="https" and bool(u.hostname)
def rss(cat,q):
 url="https://news.google.com/rss/search?"+urllib.parse.urlencode({"q":q+" when:14d","hl":"id","gl":"ID","ceid":"ID:id"})
 rows=[]
 for x in ET.fromstring(get(url)).findall("./channel/item"):
  title=x.findtext("title","").strip(); link=x.findtext("link","").strip(); source=x.findtext("source","").strip()
  try: date=parsedate_to_datetime(x.findtext("pubDate","")).astimezone(timezone.utc).isoformat()
  except (ValueError,TypeError): continue
  if source and title.endswith(" - "+source): title=title[:-len(source)-3]
  if title and source and valid(link): rows.append(dict(title=title[:350],url=link,source=source[:120],category=cat,date=date,date_kind="published"))
 return rows[:30]
def api():
 url="https://api.gdeltproject.org/api/v2/doc/doc?"+urllib.parse.urlencode({"query":'("motorcycle racing" OR MotoGP OR "drag bike" OR WorldSBK OR "balap motor" OR motocross)',"mode":"artlist","format":"json","maxrecords":100,"timespan":"7d","sort":"datedesc"})
 rows=[]
 for x in json.loads(get(url)).get("articles",[]):
  title=str(x.get("title","")).strip(); link=str(x.get("url","")); source=str(x.get("domain","")); lower=title.lower()
  if not title or not source or not valid(link): continue
  if re.search(r"motogp|moto2|moto3",lower): cat="MotoGP"
  elif re.search(r"drag bike|drag motor|balap drag",lower): cat="Drag Bike"
  elif re.search(r"worldsbk|world superbike",lower): cat="WorldSBK"
  elif re.search(r"motocross|mxgp|supercross",lower): cat="Motocross"
  elif re.search(r"road race|motoprix|oneprix",lower): cat="Road Race"
  elif re.search(r"motorcycle racing|balap motor",lower): cat="Balap lainnya"
  else: continue
  try: date=datetime.strptime(x["seendate"],"%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc).isoformat()
  except (ValueError,KeyError): continue
  rows.append(dict(title=title[:350],url=link,source=source[:120],category=cat,date=date,date_kind="indexed"))
 return rows
def main():
 try: old=json.loads(DEST.read_text())
 except (OSError,ValueError): old={"items":[]}
 fresh=[]; errors=[]
 with ThreadPoolExecutor(max_workers=4) as pool:
  tasks={pool.submit(rss,c,q):c for c,q in QUERIES.items()}
  tasks[pool.submit(api)]="GDELT"
  for f,c in tasks.items():
   try: fresh.extend(f.result())
   except Exception as e: errors.append(c);print(c,type(e).__name__)
 if not fresh: raise SystemExit("No fresh sources; previous feed preserved")
 cutoff=(datetime.now(timezone.utc)-timedelta(days=21)).isoformat()
 rows=[]; seen=set(); urls=set(); counts={}
 for a in sorted(fresh+old.get("items",[]),key=lambda x:x["date"],reverse=True):
  key=re.sub(r"[^\w]+","",a["title"].casefold())
  if a["date"]<cutoff or key in seen or a["url"] in urls or counts.get(a["category"],0)>=45: continue
  seen.add(key);urls.add(a["url"]);counts[a["category"]]=counts.get(a["category"],0)+1;rows.append(a)
 if not rows: raise SystemExit("No valid recent articles")
 DEST.write_text(json.dumps({"updated_at":datetime.now(timezone.utc).isoformat(),"source_errors":errors,"items":rows},ensure_ascii=False,indent=2)+"\n")
 print("Published",len(rows),"headlines",counts)
if __name__=="__main__":main()
