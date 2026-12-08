import urllib.request,urllib.parse,json,re,unicodedata,time,collections,ssl,sys,os
from concurrent.futures import ThreadPoolExecutor
UA={'User-Agent':'NightjarRadio/1.0 (contact@churr.co.uk) logo-matcher'}
ctx=ssl._create_unverified_context()
def get(u,t=120,n=None):
  r=urllib.request.urlopen(urllib.request.Request(u,headers={**UA,'Accept':'application/sparql-results+json,application/json'}),timeout=t,context=ctx);return r,(r.read(n) if n else r.read())
def J(u):return json.loads(get(u)[1])
o={}
def norm(s):
  s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower();s=re.sub(r'\(.*?\)|\[.*?\]','',s);return re.sub(r'[^a-z0-9]','',s)
have=json.load(open('tmpcheck/wd_have.json'))
# 1. directory
rb=[];off=0
while True:
  d=J(f'https://de1.api.radio-browser.info/json/stations?limit=20000&offset={off}&hidebroken=true')
  rb+=[(s['stationuuid'],s['name'],s.get('url_resolved') or s.get('url'),s.get('homepage') or '',(s.get('favicon') or '').strip(),(s.get('countrycode') or '').upper()) for s in d]
  if len(d)<20000:break
  off+=20000
wx=[('njr-w-'+r[0],r[1],r[2],r[3],'',r[4]) for r in json.load(open('tmpcheck/wx.json'))['s']]
o['rb']=len(rb)
# 2. test favicons (dedupe by url)
favs=sorted({x[4] for x in rb if x[4].startswith('http')})
o['fav_urls']=len(favs)
def tf(u):
  try:
    r,b=get(u,10,4096);ct=(r.headers.get('content-type') or '').lower()
    ok=len(b)>200 and ('image' in ct or b[:4] in (b'\x89PNG',b'GIF8') or b[:2]==b'\xff\xd8' or b[:4]==b'RIFF' or b'<svg' in b[:400].lower() or b[:4]==b'\x00\x00\x01\x00')
    return u,ok
  except Exception:return u,False
with ThreadPoolExecutor(96) as ex:res=dict(ex.map(tf,favs))
dead={u for u,ok in res.items() if not ok}
o['fav_dead']=len(dead)
need=[x for x in rb if (not x[4] or x[4] in dead) and x[0] not in have]+[x for x in wx if x[0] not in have]
o['need']=len(need);o['need_dead_fav']=sum(1 for x in rb if x[4] in dead)
# 3. wikidata again (all licences)
Q='''SELECT ?item ?itemLabel ?logo ?web ?stream ?cc WHERE { ?item wdt:P31/wdt:P279* wd:Q14350 . ?item wdt:P154 ?logo .
 OPTIONAL{?item wdt:P856 ?web} OPTIONAL{?item wdt:P963 ?stream} OPTIONAL{?item wdt:P17 ?c . ?c wdt:P297 ?cc}
 SERVICE wikibase:label { bd:serviceParam wikibase:language "en,de,fr,es,it,nl,pt,pl,ru,sv,cs,[AUTO_LANGUAGE]" } }'''
rows=J('https://query.wikidata.org/sparql?format=json&query='+urllib.parse.quote(Q))['results']['bindings']
items={}
for r in rows:
  q=r['item']['value'].rsplit('/',1)[-1];it=items.setdefault(q,{'name':r.get('itemLabel',{}).get('value',''),'logo':set(),'web':set(),'stream':set(),'cc':set()})
  it['logo'].add(urllib.parse.unquote(r['logo']['value'].rsplit('/',1)[-1]))
  for k in ('web','stream','cc'):
    if k in r:it[k].add(r[k]['value'])
def skey(u):
  try:p=urllib.parse.urlsplit((u or '').strip().lower());h=p.hostname or '';h=re.sub(r'^(www|stream\d*|listen\d*|ice\d*|live\d*)\.','',h);return h+re.sub(r'/+$','',re.sub(r'\.(m3u8?|pls|aac|mp3)$','',p.path))
  except Exception:return ''
def wkey(u):
  try:p=urllib.parse.urlsplit((u or '').strip().lower());return re.sub(r'^www\.','',p.hostname or '')+re.sub(r'/+$','',p.path)
  except Exception:return ''
BS={};BW=collections.defaultdict(set);BN={}
for q,it in items.items():
  if len(it['logo'])!=1:continue
  f=next(iter(it['logo']))
  for s in it['stream']:BS[skey(s)]=f
  for w in it['web']:BW[wkey(w)].add(q)
  for c in it['cc'] or ['']:BN[(norm(it['name']),c.upper())]=f
# 4. commons categories by country -> files
CN={}
def cat_members(cat,typ):
  out=[];cont=''
  while True:
    d=J('https://commons.wikimedia.org/w/api.php?action=query&format=json&list=categorymembers&cmlimit=500&cmtype='+typ+'&cmtitle='+urllib.parse.quote(cat)+cont)
    out+=[m['title'] for m in d['query']['categorymembers']]
    time.sleep(.3)
    if 'continue' in d:cont='&cmcontinue='+urllib.parse.quote(d['continue']['cmcontinue'])
    else:break
  return out
countries=cat_members('Category:Radio station logos by country','subcat')
o['commons_countries']=len(countries)
import pycountry
ALIAS={'united kingdom':'GB','great britain':'GB','england':'GB','scotland':'GB','wales':'GB','northern ireland':'GB','united states':'US','usa':'US','russia':'RU','south korea':'KR','north korea':'KP','czech republic':'CZ','czechia':'CZ','turkey':'TR','taiwan':'TW','iran':'IR','vietnam':'VN','venezuela':'VE','bolivia':'BO','moldova':'MD','the netherlands':'NL','netherlands':'NL','kosovo':'XK','ivory coast':'CI','syria':'SY','tanzania':'TZ','laos':'LA','vatican':'VA','brunei':'BN','cape verde':'CV','palestine':'PS','macedonia':'MK','north macedonia':'MK','bosnia':'BA','congo':'CD'}
NAMES=sorted([(c.name.lower(),c.alpha_2) for c in pycountry.countries]+[(getattr(c,'common_name','').lower(),c.alpha_2) for c in pycountry.countries if getattr(c,'common_name','')]+list(ALIAS.items()),key=lambda x:-len(x[0]))
def ccof(title):
  t=title.lower()
  for n,c in NAMES:
    if n and re.search(r'\b'+re.escape(n)+r'\b',t):return c
  return ''
cfiles=collections.defaultdict(set);seen=set()
def walk(cat,cc,depth):
  if cat in seen or depth>3:return
  seen.add(cat)
  try:
    for f in cat_members(cat,'file'):cfiles[cc].add(f[5:])
    for c in cat_members(cat,'subcat'):walk(c,cc,depth+1)
  except Exception:pass
for c in countries:walk(c,ccof(c),0)
o['unknown_cats']=[c for c in countries if not ccof(c)][:30]
o['commons_files']=sum(len(v) for v in cfiles.values());o['commons_cc_unknown']=len(cfiles.get('',[]))
STOPW=re.compile(r'\b(logo|logos|logotype|logotipo|logotip|svg|png|jpg|jpeg|gif|webp|\d{4}|new|old|current|horizontal|vertical|icon|version|v\d)\b',re.I)
def fkey(f):
  b=re.sub(r'\.[a-z]+$','',f,flags=re.I).replace('_',' ');b=STOPW.sub(' ',b);return norm(b)
FK={}
for cc,fs in cfiles.items():
  for f in fs:
    k=(fkey(f),cc)
    if len(k[0])>=4:FK.setdefault(k,set()).add(f)
# 5. match
match={};how=collections.Counter()
for u,n,url,h,fav,cc in need:
  f=BS.get(skey(url));w='wd stream'
  if not f and h:
    s=BW.get(wkey(h))
    if s and len(s)==1:
      q=next(iter(s));nn,ln=norm(n),norm(items[q]['name'])
      if len(items[q]['logo'])==1 and ln and (ln in nn or nn in ln):f=next(iter(items[q]['logo']));w='wd website+name'
  if not f:f=BN.get((norm(n),cc));w='wd name+country'
  if not f:
    s=FK.get((norm(n),cc))
    if s and len(s)==1:f=next(iter(s));w='commons file name'
  if f:match[u]=f;how[w]+=1
o['matched']=len(match);o['how']=how
# 6. licences
files=sorted(set(match.values()));lic={}
for i in range(0,len(files),50):
  t='|'.join('File:'+f for f in files[i:i+50])
  for att in range(6):
    try:
      d=J('https://commons.wikimedia.org/w/api.php?action=query&format=json&maxlag=5&prop=imageinfo&iiprop=extmetadata&iiextmetadatafilter=LicenseShortName|License|Artist|AttributionRequired&titles='+urllib.parse.quote(t))
      norms={x['to']:x['from'] for x in d['query'].get('normalized',[])}
      for p in d['query']['pages'].values():
        m=(p.get('imageinfo') or [{}])[0].get('extmetadata',{})
        lic[norms.get(p['title'],p['title'])[5:]]={'s':m.get('LicenseShortName',{}).get('value',''),'l':m.get('License',{}).get('value',''),'a':re.sub(r'<[^>]+>','',m.get('Artist',{}).get('value','')).strip()}
      break
    except Exception as e:o['licerr']=str(e);time.sleep(10*(att+1))
  time.sleep(1.5)
FREE=re.compile(r'^(pd|cc0)|public domain',re.I);BY=re.compile(r'^cc-by(-sa)?-[\d.]+',re.I)
out={};credit={}
for u,f in match.items():
  L=lic.get(f) or lic.get(f.replace('_',' '))
  if not L:continue
  if FREE.search(L['l']) or FREE.search(L['s']):out[u]=f
  elif BY.search(L['l']):out[u]=f;credit[f]={'lic':L['s'],'by':L['a'][:120]}
o['added']=len(out);o['credit_files']=len(credit)
o['lic_kinds']=collections.Counter((lic.get(f) or {}).get('s','?') for f in files).most_common(15)
os.makedirs('tmpcheck/logo2',exist_ok=True)
json.dump(out,open('tmpcheck/logo2/new.json','w'),separators=(',',':'));json.dump(credit,open('tmpcheck/logo2/credit.json','w'))
json.dump(sorted(dead),open('tmpcheck/logo2/deadfav.json','w'))
open('tmpcheck/logo2/report.json','w').write(json.dumps(o,indent=1,default=list))
