import urllib.request,urllib.parse,json
UA={'User-Agent':'NightjarRadio/1.0'}
o={}
for q in ['Planet Rock','Premier Christian','Premier Praise']:
  for srv in ['de1','de2','fi1']:
    try:
      d=json.loads(urllib.request.urlopen(urllib.request.Request(f'https://{srv}.api.radio-browser.info/json/stations/byname/'+urllib.parse.quote(q),headers=UA),timeout=60).read())
      o[q]=[[s['name'],s['countrycode'],s['url_resolved'],s['lastcheckok']] for s in d][:12];break
    except Exception as e:o[q]=str(e)
open('tmpcheck/hba/hbs.json','w').write(json.dumps(o,indent=1))
