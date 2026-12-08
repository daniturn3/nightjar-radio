import urllib.request,ssl,json
ctx=ssl.create_default_context();UA={'User-Agent':'Mozilla/5.0'}
def j(u):return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30,context=ctx).read())
o={}
o['root']=j('https://opml.radiotime.com/Browse.ashx?render=json')
o['r0']=j('https://opml.radiotime.com/Browse.ashx?id=r0&render=json')
try:
  eu=[x for x in o['r0']['body'] if 'Europe' in x.get('text','')][0];o['eu']=j(eu['URL'])
  uk=[x for x in o['eu']['body'] if 'United Kingdom' in x.get('text','')][0];o['uk']=j(uk['URL'])
  sub=o['uk']['body'][0];o['uksub']=j(sub['URL']) if 'URL' in sub else sub
except Exception as e:o['err']=str(e)
o['tune']=j('https://opml.radiotime.com/Tune.ashx?id=s24939&render=json')
o['desc']=j('https://opml.radiotime.com/Describe.ashx?id=s24939&render=json')
s=json.dumps(o,indent=1);open('tmpcheck/hba/hbs.json','w').write(s[:200000])
