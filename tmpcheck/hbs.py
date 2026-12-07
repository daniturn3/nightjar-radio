import urllib.request,ssl,json,re
ctx=ssl.create_default_context();UA={'User-Agent':'Mozilla/5.0 Chrome/120'}
def get(u,n=6000000):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25,context=ctx);return r.read(n).decode('utf-8','replace')
    except Exception as e: return 'ERR '+str(e)
out={}
for page in ['https://www.noradsanta.org/','https://www.noradsanta.org/map','https://www.noradsanta.org/en/map']:
    h=get(page);srcs=re.findall(r'(?:src|href)="([^"]+\.(?:js|json)[^"]*)"',h)
    out[page]={'srcs':srcs}
    for s in srcs:
        u=s if s.startswith('http') else 'https://www.noradsanta.org/'+s.lstrip('/')
        if u in out:continue
        t=get(u)
        hits=sorted(set(re.findall(r'''["'`]((?:https?:)?//[^"'`\s]{4,200}|/[A-Za-z0-9_./-]*(?:json|api|route|santa|track|data)[A-Za-z0-9_./?=&-]*)["'`]''',t)))
        out[u]={'len':len(t),'hits':[x for x in hits if re.search(r'json|api|route|track|data|cesium|location|santa',x,re.I)][:120]}
json.dump(out,open('tmpcheck/hba/hbs.json','w'),indent=1)
