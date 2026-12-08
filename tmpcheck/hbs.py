import urllib.request,ssl,json
ctx=ssl.create_default_context();UA={'User-Agent':'Mozilla/5.0'}
def j(u):
  u=u.replace('http://','https://');u+=('&' if '?' in u else '?')+'render=json'
  return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30,context=ctx).read())
o={}
try:
  o['eu']=j('https://opml.radiotime.com/Browse.ashx?id=r101217')
  uk=[x for x in o['eu']['body'] if 'United Kingdom' in x.get('text','')][0];o['uk']=j(uk['URL'])
  b=o['uk']['body'];o['ukkeys']=[(x.get('text'),x.get('key'),x.get('URL'),len(x.get('children',[]))) for x in b]
  for x in b:
    if x.get('URL'):o['uksub']=j(x['URL']);break
  b2=o['uksub']['body']
  for x in b2:
    if x.get('children'):o['ex_children']=x['children'][:5]
  o['ex']=b2[:6]
  o['premium']=j('https://opml.radiotime.com/Browse.ashx?c=music')
except Exception as e:o['err']=repr(e)
open('tmpcheck/hba/hbs.json','w').write(json.dumps(o,indent=1)[:300000])
