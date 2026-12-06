import re,urllib.request,ssl,json
ctx=ssl.create_default_context();UA={'User-Agent':'Mozilla/5.0 Chrome/120'}
def get(u,n=3000000):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=20,context=ctx);return r.read(n).decode('utf-8','replace'),r.headers.get('Content-Type','')
    except Exception as e: return 'ERR '+str(e),''
out={}
h,_=get('https://listen.hbs.org.uk/?live=true&stream=hbs');out['html']=h[:6000]
for s in re.findall(r'(?:src|href)="([^"]+\.js[^"]*)"',h):
    u=s if s.startswith('http') else 'https://listen.hbs.org.uk/'+s.lstrip('/')
    t,_=get(u);out[u]=sorted(set(re.findall(r'''https?://[^\s"'`<>\\]+''',t)))[:200]
    out[u+'#ctx']=[t[max(0,m.start()-200):m.end()+200] for m in re.finditer(r'stream|icecast|\.mp3|m3u8|listen',t)][:40]
json.dump(out,open('tmpcheck/hba/hbs.json','w'),indent=1)
