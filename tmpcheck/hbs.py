import urllib.request,ssl,json
ctx=ssl.create_default_context();UA={'User-Agent':'Mozilla/5.0 Chrome/120'}
out={}
for u in ['https://opml.radiotime.com/Describe.ashx?id=p1134842&render=json','https://opml.radiotime.com/Describe.ashx?c=schedule&id=p1134842&render=json',
 'https://opml.radiotime.com/Browse.ashx?c=schedule&id=p1134842&render=json','https://api.tunein.com/profiles/p1134842','https://api.tunein.com/profiles/p1134842/contents?partnerId=RadioTime',
 'https://opml.radiotime.com/Browse.ashx?id=p1134842&render=json']:
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=20,context=ctx);out[u]=r.read(20000).decode('utf-8','replace')
    except Exception as e: out[u]='ERR '+str(e)
json.dump(out,open('tmpcheck/hba/hbs.json','w'),indent=1)
