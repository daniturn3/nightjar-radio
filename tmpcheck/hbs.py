import urllib.request,json,re,unicodedata
UA={'User-Agent':'NightjarRadio/1.0'}
def norm(s):
  s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower();s=re.sub(r'\(.*?\)|\[.*?\]','',s);return re.sub(r'[^a-z0-9]','',s)
NS=set()
for srv in ['de1','de2','fi1']:
  try:
    off=0
    while True:
      d=json.loads(urllib.request.urlopen(urllib.request.Request(f'https://{srv}.api.radio-browser.info/json/stations?limit=20000&offset={off}&hidebroken=false',headers=UA),timeout=300).read())
      for s in d:NS.add((norm(s['name']),(s.get('countrycode') or '').lower()))
      if len(d)<20000:break
      off+=20000
    break
  except Exception:NS=set()
m=json.load(open('tmpcheck/hba/iprd_missing.json'))
for x in m:x['dupname']=(norm(x['name']),x['country'][:2]) in NS
json.dump(m,open('tmpcheck/hba/iprd_missing.json','w'))
open('tmpcheck/hba/hbs.json','w').write(json.dumps({'rbn':len(NS),'dup':sum(x['dupname'] for x in m),'n':len(m)}))
