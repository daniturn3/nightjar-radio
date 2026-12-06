import urllib.request,ssl,json,re
ctx=ssl.create_default_context();UA={'User-Agent':'Mozilla/5.0 Chrome/120'}
def get(u,n=600000):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=12,context=ctx);ct=r.headers.get('Content-Type','');b=r.read(n)
        return ct,b.decode('utf-8','replace') if 'audio' not in ct and 'octet' not in ct else len(b),r.geturl()
    except Exception as e: return 'ERR '+str(e)[:60],'',u
out={}
for u in ['http://www.hhr.org.uk/','https://www.hhr.org.uk/','https://www.hhr.org.uk/listen','http://opml.radiotime.com/Tune.ashx?id=s123338']:
    ct,b,f=get(u);out[u]=[ct,f,b if isinstance(b,int) else sorted(set(re.findall(r'''https?://[^\s"'<>\\]*(?:stream|broadcast\.radio|radioca|shoutca|icecast|:8\d\d\d|\.mp3|\.m3u|\.pls|\.aac|listen)[^\s"'<>\\]*''',b)))[:30]]
for s in ['hhr','herefordhr','hereford','herefordhospitalradio','hereford-hospital-radio','HerefordHR','hrhereford']:
    u='https://streaming.broadcast.radio/'+s;ct,b,f=get(u,4000);out[u]=[ct,f,b if isinstance(b,int) else '']
json.dump(out,open('tmpcheck/hba/hbs.json','w'),indent=1)
