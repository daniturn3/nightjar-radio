import urllib.request,ssl,json,gzip,re
ctx=ssl.create_default_context();UA={'User-Agent':'Mozilla/5.0 Chrome/120'}
def raw(u):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60,context=ctx);b=r.read()
        try: b=gzip.decompress(b)
        except Exception: pass
        return b.decode('utf-8','replace')
    except Exception as e: return 'ERR '+str(e)
idx=raw('https://route.noradsanta.org/Santa.js')
open('tmpcheck/hba/norad_index.js','w').write(idx)
names=re.findall(r'"string":"([a-z0-9]+\.js)"',idx)
out={'count':len(names),'first':names[:3],'last':names[-3:]}
for n in [names[0],names[len(names)//2],names[-1]]:
    t=raw('https://route.noradsanta.org/'+n);out[n]={'len':len(t),'head':t[:4000]}
json.dump(out,open('tmpcheck/hba/hbs.json','w'),indent=1)
