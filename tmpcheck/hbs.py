import re,urllib.request,ssl,json
ctx=ssl.create_default_context();UA={'User-Agent':'Mozilla/5.0 Chrome/120'}
def get(u,n=3000000):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=20,context=ctx);return r.read(n).decode('utf-8','replace'),r.headers.get('Content-Type','')
    except Exception as e: return 'ERR '+str(e),''
out={}
t,_=get('https://listen.hbs.org.uk/assets/index-CJgj71M8.js')
out['ctx']=[t[max(0,m.start()-300):m.end()+300] for m in re.finditer(r'playerUrl|rssBaseUrl|dashboardUrl|/api/|live=|"live"|stream=|\.get\("stream"\)|icecast|hls|m3u8',t)][:60]
tries={}
for u in ['https://player.autopod.xyz/api/live/hbs','https://dashboard.autopod.xyz/api/live/hbs','https://rss.autopod.xyz/hbs','https://dashboard.autopod.xyz/api/stations/hbs','https://player.autopod.xyz/hbs','https://dashboard.autopod.xyz/api/public/streams/hbs','https://embedded.autopod.xyz/inline/stream']:
    b,ct=get(u,20000);tries[u]=[ct,b[:1500]]
out['tries']=tries
json.dump(out,open('tmpcheck/hba/hbs.json','w'),indent=1)
