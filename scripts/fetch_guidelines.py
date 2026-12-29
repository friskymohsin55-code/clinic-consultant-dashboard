import json,re,urllib.request,datetime
SOURCES=[("ESC","https://www.escardio.org/Guidelines/Clinical-Practice-Guidelines/All-ESC-Practice-Guidelines"),("ACC/AHA (JACC)","https://professional.heart.org/en/guidelines-and-statements/guideline-publication-schedule")]
def fetch(url):
 req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 ClinicGuidelines/1.0"})
 return urllib.request.urlopen(req,timeout=30).read().decode("utf-8","ignore")
def clean(s): return re.sub(r"\s+"," ",re.sub(r"<[^>]+>"," ",s)).strip()
items=[]
for src,url in SOURCES:
 try: html=fetch(url)
 except Exception as e: print(src,"fetch failed",e); continue
 for m in re.finditer(r'<(?:a|h[1-6])[^>]*(?:href="([^"]+)")?[^>]*>(.*?)</(?:a|h[1-6])>',html,re.S|re.I):
  title=clean(m.group(2)); href=m.group(1) or url
  if "guideline" in title.lower() and 25<len(title)<220 and re.search(r'20(2[3-9]|3\d)',title):
   if href.startswith("/"): href=re.match(r'https://[^/]+',url).group(0)+href
   items.append({"title":title,"source":src,"url":href,"year":re.search(r'20\d\d',title).group(0)})
seen=set();out=[]
for i in items:
 k=i["title"].lower()
 if k not in seen: seen.add(k);out.append(i)
out=sorted(out,key=lambda x:x["year"],reverse=True)[:40]
data={"updated_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"auto_publish":True,"approval_required":False,"guidelines":out}
open("guidelines.json","w").write(json.dumps(data,indent=2))
print(len(out),"guidelines")
for i in out[:10]: print(i["year"],i["source"],i["title"])
