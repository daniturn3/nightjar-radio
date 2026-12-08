import urllib.request,json
UA={'User-Agent':'NightjarRadio/1.0'}
def j(u):return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=300).read())
o={}
for hb in ('false','true'):
  n=0;off=0;hs=0
  while True:
    d=j(f'https://de1.api.radio-browser.info/json/stations?limit=20000&offset={off}&hidebroken={hb}');n+=len(d)
    hs+=sum(1 for s in d if (s.get('url_resolved') or s['url']).startswith('https'))
    if len(d)<20000:break
    off+=20000
  o['all' if hb=='false' else 'working']=n;o['https_'+hb]=hs
open('tmpcheck/hba/hbs.json','w').write(json.dumps(o))
