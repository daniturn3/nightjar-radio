import urllib.request,json
UA={'User-Agent':'NightjarRadio/1.0'}
def j(u):return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=120).read())
o={'stats':j('https://de1.api.radio-browser.info/json/stats')}
d=j('https://de1.api.radio-browser.info/json/stations?limit=200000&hidebroken=true')
o['working']=len(d);o['https']=sum(1 for s in d if (s.get('url_resolved') or s['url']).startswith('https'))
open('tmpcheck/hba/hbs.json','w').write(json.dumps(o))
