import urllib.request,ssl,json,re
ctx=ssl.create_default_context();UA={'User-Agent':'Mozilla/5.0 Chrome/120'}
def get(u,n=400000):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=15,context=ctx);return r.headers.get('Content-Type',''),r.read(n).decode('utf-8','replace'),r.geturl()
    except Exception as e: return 'ERR '+str(e)[:80],'',u
out={}
for u in ['https://opml.radiotime.com/Tune.ashx?id=p1134842&render=json','https://opml.radiotime.com/Describe.ashx?id=p1134842&render=json',
 'https://api.tunein.com/profiles/p1134842','https://api.tunein.com/profiles/p1134842/contents','https://opml.radiotime.com/Browse.ashx?id=p1134842&render=json',
 'https://api.tunein.com/profiles/p1134842/playItem','https://opml.radiotime.com/Describe.ashx?c=affiliates&id=p1134842&render=json']:
    out[u]=get(u)[:2]
json.dump(out,open('tmpcheck/hba/hbs.json','w'),indent=1)
