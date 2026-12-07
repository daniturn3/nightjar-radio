import urllib.request,ssl,json,re
ctx=ssl.create_default_context();UA={'User-Agent':'Mozilla/5.0 Chrome/120'}
def get(u,n=20000000):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=90,context=ctx);return str(r.status)+' '+r.headers.get('Content-Type','')+' len?\n'+r.read(n).decode('utf-8','replace')
    except Exception as e: return 'ERR '+str(e)
out={}
out['live']=get('https://route.noradsanta.org/Santa.js')
out['cdx']=get('http://web.archive.org/cdx/search/cdx?url=route.noradsanta.org/*&limit=200&fl=timestamp,original,mimetype,statuscode,length')
json.dump({'live':out['live'][:3000],'livelen':len(out['live']),'cdx':out['cdx'][:8000]},open('tmpcheck/hba/hbs.json','w'),indent=1)
open('tmpcheck/hba/santa_live.js','w').write(out['live'][:20000000])
