import urllib.request,ssl,json
ctx=ssl.create_default_context();UA={'User-Agent':'Mozilla/5.0'}
def j(u):
  u=u.replace('http://','https://');u+=('&' if '?' in u else '?')+'render=json'
  return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30,context=ctx).read())
o={}
def links(d):
  r=[]
  def w(l,par):
    for x in l:
      if x.get('children'):w(x['children'],par+[x.get('text') or x.get('key')]);continue
      if x.get('type')!='audio':r.append([par,x.get('type'),x.get('text'),x.get('key'),x.get('URL'),x.get('guide_id')])
  w(d.get('body',[]),[]);return r
for k,u in [('london','https://opml.radiotime.com/Browse.ashx?id=r100780'),('uk','https://opml.radiotime.com/Browse.ashx?id=r101309'),('aus','https://opml.radiotime.com/Browse.ashx?id=r101101')]:
  try:
    d=j(u);o[k]={'links':links(d),'nst':sum(1 for x in json.dumps(d).split('"item": "station"'))-1}
  except Exception as e:o[k]=repr(e)
for u in ['https://de1.api.radio-browser.info/json/stations?limit=5','https://all.api.radio-browser.info/json/stations?limit=5','https://de2.api.radio-browser.info/json/stations/search?limit=5&hidebroken=false']:
  try:
    r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'NightjarRadio/1.0'}),timeout=30,context=ctx);o[u]=r.read()[:200].decode()
  except Exception as e:o[u]=repr(e)
open('tmpcheck/hba/hbs.json','w').write(json.dumps(o,indent=1))
