import urllib.request,urllib.parse,json,re,unicodedata,time,collections
UA={'User-Agent':'NightjarRadio/1.0 (contact@churr.co.uk) logo-matcher'}
def get(u,data=None,t=300):
  r=urllib.request.Request(u,data=data,headers={**UA,'Accept':'application/sparql-results+json,application/json'});return urllib.request.urlopen(r,timeout=t).read()
o={}
Q='''SELECT ?item ?itemLabel ?logo ?web ?stream ?cc WHERE {
 ?item wdt:P31/wdt:P279* wd:Q14350 . ?item wdt:P154 ?logo .
 OPTIONAL{?item wdt:P856 ?web} OPTIONAL{?item wdt:P963 ?stream}
 OPTIONAL{?item wdt:P17 ?c . ?c wdt:P297 ?cc}
 SERVICE wikibase:label { bd:serviceParam wikibase:language "en,de,fr,es,it,nl,pt,pl,ru,sv,cs,[AUTO_LANGUAGE]" } }'''
rows=[]
for a in range(3):
  try:
    d=json.loads(get('https://query.wikidata.org/sparql?format=json&query='+urllib.parse.quote(Q)));rows=d['results']['bindings'];break
  except Exception as e:o['sparqlerr']=str(e);time.sleep(20)
o['wd_rows']=len(rows)
items={}
for r in rows:
  q=r['item']['value'].rsplit('/',1)[-1];it=items.setdefault(q,{'name':r.get('itemLabel',{}).get('value',''),'logo':set(),'web':set(),'stream':set(),'cc':set()})
  it['logo'].add(urllib.parse.unquote(r['logo']['value'].rsplit('/',1)[-1]))
  for k,f in (('web','web'),('stream','stream'),('cc','cc')):
    if f in r:it[k].add(r[f]['value'])
o['wd_items']=len(items)
def norm(s):
  s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower();s=re.sub(r'\(.*?\)|\[.*?\]','',s);return re.sub(r'[^a-z0-9]','',s)
def skey(u):
  try:p=urllib.parse.urlsplit((u or '').strip().lower());h=p.hostname or '';h=re.sub(r'^(www|stream\d*|listen\d*|ice\d*|live\d*)\.','',h);return h+re.sub(r'/+$','',re.sub(r'\.(m3u8?|pls|aac|mp3)$','',p.path))
  except Exception:return ''
def wkey(u):
  try:p=urllib.parse.urlsplit((u or '').strip().lower());return re.sub(r'^www\.','',p.hostname or '')+re.sub(r'/+$','',p.path)
  except Exception:return ''
BS={};BW=collections.defaultdict(set);BN={}
for q,it in items.items():
  if len(it['logo'])!=1:continue
  for s in it['stream']:BS[skey(s)]=q
  for w in it['web']:BW[wkey(w)].add(q)
  for c in it['cc'] or ['']:BN[(norm(it['name']),c.upper())]=q
rb=[]
off=0
while True:
  d=json.loads(get(f'https://de1.api.radio-browser.info/json/stations?limit=20000&offset={off}&hidebroken=true'))
  rb+=[(s['stationuuid'],s['name'],s.get('url'),s.get('url_resolved'),s.get('homepage'),s.get('favicon') or '',(s.get('countrycode') or '').upper()) for s in d]
  if len(d)<20000:break
  off+=20000
wx=[('njr-w-'+r[0],r[1],r[2],r[2],r[3],'',r[4]) for r in json.load(open('tmpcheck/wx.json'))['s']]
o['rb']=len(rb);cand=[x for x in rb if not x[5].strip()]+wx;o['nologo']=len(cand)
match={};how=collections.Counter()
for u,n,a,b,h,f,cc in cand:
  q=BS.get(skey(a)) or BS.get(skey(b));w='stream'
  if not q:
    s=BW.get(wkey(h)) if h else None
    if s and len(s)==1:
      q0=next(iter(s));nn,ln=norm(n),norm(items[q0]['name'])
      if ln and (ln in nn or nn in ln):q=q0;w='website+name'
  if not q:q=BN.get((norm(n),cc));w='name+country'
  if q:match[u]=q;how[w]+=1
o['matched']=len(match);o['how']=how
files=sorted({next(iter(items[q]['logo'])) for q in match.values()})
lic={}
for i in range(0,len(files),50):
  t='|'.join('File:'+f for f in files[i:i+50])
  try:
    d=json.loads(get('https://commons.wikimedia.org/w/api.php?action=query&format=json&prop=imageinfo&iiprop=extmetadata&iiextmetadatafilter=LicenseShortName|License&titles='+urllib.parse.quote(t)))
    for p in d['query']['pages'].values():
      m=(p.get('imageinfo') or [{}])[0].get('extmetadata',{});lic[p['title'][5:]]=(m.get('LicenseShortName',{}).get('value','')+' | '+m.get('License',{}).get('value',''))
  except Exception as e:o['licerr']=str(e)
  time.sleep(.3)
o['lic_kinds']=collections.Counter(v for v in lic.values()).most_common(25)
FREE=re.compile(r'(public domain|\bpd\b|pd-|cc0|cc-zero)',re.I)
ok={u:next(iter(items[q]['logo'])) for u,q in match.items() if FREE.search(lic.get(next(iter(items[q]['logo'])),'').replace('_',' '))}
o['free']=len(ok)
json.dump(ok,open('tmpcheck/hba/wdlogos.json','w'),separators=(',',':'))
open('tmpcheck/hba/hbs.json','w').write(json.dumps(o,indent=1,default=list))
