import urllib.request,ssl,json,re,urllib.parse
ctx=ssl.create_default_context();UA={'User-Agent':'Mozilla/5.0 Chrome/120'}
def raw(u,n=2000000):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=12,context=ctx);return r.headers.get('Content-Type',''),r.read(n),r.geturl()
    except Exception as e: return 'ERR '+str(e)[:60],b'',u
out={}
ct,b,f=raw('http://opml.radiotime.com/Tune.ashx?id=s123338');out['tunein']=b.decode('utf-8','replace')
ct,b,f=raw('https://www.hhr.org.uk/');t=urllib.parse.unquote(b.decode('utf-8','replace'))
out['ids']=sorted(set(re.findall(r'(?:stationId|streamId|station_id|mount|player\.broadcast\.radio/[A-Za-z0-9_-]+|streaming\.broadcast\.radio/[^"\s\\,&]+|"slug":"[^"]+")[^,}]{0,60}',t)))[:60]
for u in re.findall(r'https?://[^\s"\']+',out['tunein']):
    ct,b2,f2=raw(u,5000);out['test '+u]=[ct,len(b2),f2]
json.dump(out,open('tmpcheck/hba/hbs.json','w'),indent=1)
