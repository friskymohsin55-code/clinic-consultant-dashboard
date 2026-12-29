import json,re,urllib.request,urllib.parse,datetime
SOURCES=[("ESC","https://www.escardio.org/Guidelines/Clinical-Practice-Guidelines/All-ESC-Practice-Guidelines"),("ACC/AHA (JACC)","https://professional.heart.org/en/guidelines-and-statements/guideline-publication-schedule")]
def fetch(url):
 req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 ClinicGuidelines/1.0"})
 return urllib.request.urlopen(req,timeout=30).read().decode("utf-8","ignore")
def clean(s): return re.sub(r"\s+"," ",re.sub(r"<[^>]+>"," ",s)).strip()
items=[]
for src,url in SOURCES:
 try: html=fetch(url)
 except Exception as e: print(src,"fetch failed",e); continue
 for m in re.finditer(r'<h5[^>]*>(.*?)</h5>.*?<a[^>]+href="([^"]+)"',html,re.S|re.I):
  title=clean(m.group(1)); href=m.group(2)
  if "guideline" in title.lower() and 25<len(title)<220 and re.search(r'20(2[3-9]|3\d)',title):
   if href.startswith("/"): href=re.match(r'https://[^/]+',url).group(0)+href
   items.append({"title":title,"source":src,"url":href,"year":re.search(r'20\d\d',title).group(0)})

# AHA/ACC fallback via Europe PMC (AHA site returns 403 to bots)
try:
 q=urllib.parse.quote('TITLE:"Guideline" AND (ACC OR AHA) AND FIRST_PDATE:[2023-01-01 TO 2026-12-31]')
 d=json.loads(fetch(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={q}&format=json&pageSize=25"))
 for r in d["resultList"]["result"]:
  t=r.get("title","").strip()
  if not t.startswith("Expression of Concern") and ("Joint Committee on Clinical Practice Guidelines" in t or "Clinical Practice Guideline" in t and "Infectious Diseases Society of America" in t) and r.get("doi"):
   items.append({"title":t,"source":"ACC/AHA","url":"https://doi.org/"+r["doi"],"year":str(r.get("pubYear",""))})
except Exception as e: print("AHA fallback failed",e)

ORGS=[("WHO","World Health Organization"),("NICE","National Institute for Health and Care Excellence"),("ADA","American Diabetes Association"),("KDIGO","KDIGO"),("IDSA","Infectious Diseases Society of America"),("SCCM","Society of Critical Care Medicine"),("CDC","Centers for Disease Control and Prevention"),("AAP","American Academy of Pediatrics"),("ACOG","American College of Obstetricians and Gynecologists"),("AACN","American Association of Critical-Care Nurses"),("ANA","American Nurses Association"),("Saudi MOH","Saudi Ministry of Health")]
BAD=("technology-supported","unchanged since","reflections","what is new","comparison","audit","impact of","overview of","highlights","life cycle","adoption","evaluation","before and after","why the","new clinical practice guideline from","reply","correction","appraisal","commentary","implementation","concordance","companion","author response","trends","retrieval","adherence")
for src,org in ORGS:
 q=urllib.parse.quote(f'TITLE:"guideline" AND "{org}"')
 try:
  d=json.loads(fetch("https://www.ebi.ac.uk/europepmc/webservices/rest/search?query="+q+"&format=json&pageSize=25"))
  for r in d["resultList"]["result"]:
   t=r.get("title","").strip()
   if str(r.get("pubYear",""))>="2025" and "guideline" in t.lower() and org.lower() in t.lower() and not any(b in t.lower() for b in BAD) and r.get("doi"):
    items.append({"title":t,"source":src,"url":"https://doi.org/"+r["doi"],"year":str(r.get("pubYear",""))})
 except Exception as e: print(src,"failed",e)

seen=set();out=[]
for i in items:
 k=i["title"].lower()
 if k not in seen: seen.add(k);out.append(i)
out=sorted(out,key=lambda x:x["year"],reverse=True)[:80]
data={"updated_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"auto_publish":True,"approval_required":False,"guidelines":out}
open("guidelines.json","w").write(json.dumps(data,indent=2))
print(len(out),"guidelines")
for i in out[:10]: print(i["year"],i["source"],i["title"])
