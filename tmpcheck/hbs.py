import urllib.request,ssl,json,re
ctx=ssl.create_default_context();UA={'User-Agent':'Mozilla/5.0 Chrome/120'}
def get(u,n=8000000):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=90,context=ctx);return r.read(n).decode('utf-8','replace')
    except Exception as e: return 'ERR '+str(e)
t=get('http://web.archive.org/web/20251225031116id_/https://www.noradsanta.org/de/assets/map/TrackSantaStartup.js')
out={'len':len(t),'urls':sorted(set(re.findall(r'''["']([^"'\s]{3,200}(?:\.json|\.czml|/api/[^"'\s]*|\.txt|\.csv|https?://[^"'\s]+))["']''',t)))[:200],
 'ctx':[t[max(0,m.start()-300):m.end()+300] for m in re.finditer(r'czml|json|route|destinations|stops|presents|giftCount',t)][:30]}
json.dump(out,open('tmpcheck/hba/hbs.json','w'),indent=1)
