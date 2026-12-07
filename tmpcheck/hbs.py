import urllib.request,ssl,json,gzip,re
ctx=ssl.create_default_context();UA={'User-Agent':'Mozilla/5.0 Chrome/120'}
def raw(u):
    r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60,context=ctx);b=r.read()
    try: b=gzip.decompress(b)
    except Exception: pass
    return b.decode('utf-8','replace')
t=raw('https://route.noradsanta.org/523jmq.js')
j=json.loads(t[t.index('['):t.rindex(']')+1])
route=[e for e in j if e.get('id')=='route'][0]
out={'keys':list(route.keys()),'ids':[e.get('id') for e in j][:60],'nents':len(j)}
for k,v in route.items():
    if isinstance(v,list): out[k]={'n':len(v),'first':v[:3],'last':v[-2:]}
    else: out[k]=v
json.dump(out,open('tmpcheck/hba/hbs.json','w'),indent=1)
