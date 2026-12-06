import re,json,urllib.request,ssl,concurrent.futures as cf
ctx=ssl.create_default_context()
UA={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36'}
def get(u,n=800000,t=15):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t,context=ctx)
        return r.read(n).decode('utf-8','replace'),r.headers.get('Content-Type',''),r.geturl()
    except Exception as e: return '','ERR '+str(e)[:50],u
d=json.load(open('tmpcheck/hba/result.json'))
pages=[]
for s in d:
    if s['site'] and not s['ok']:
        b=s['site'].rstrip('/')
        pages+= [b,b+'/listen',b+'/listen-live',b+'/listen-live/',b+'/listen/']
for sl in ['valleyparkradio','radio-clatterbridge','radio-bgm','northumberland','hrperth']:
    pages.append('https://player.broadcast.radio/'+sl)
PAT=re.compile(r'''https?://[^\s"'<>\\]*(?:stream|radioca\.st|shoutca\.st|icecast|:80\d\d|:8\d\d\d|internet-radio|streamerr|zeno|radio\.co/|listen\.mp3|\.m3u|\.pls|\.aac)[^\s"'<>\\]*''',re.I)
def scan(u):
    t,ct,f=get(u)
    return u,[m for m in dict.fromkeys(PAT.findall(t.replace('\\/','/'))) if not re.search(r'\.(png|jpe?g|webp|svg|css|js)(\?|$)|wp-content|wp-json|facebook|youtube|google',m,re.I)][:8]
with cf.ThreadPoolExecutor(20) as ex: res=[r for r in ex.map(scan,pages) if r[1]]
cand=sorted({m for _,ms in res for m in ms})
cand+=[f'https://{h}streaming.broadcast.radio/{s}' for s in ['valleyparkradio','radio-clatterbridge','radioclatterbridge','radio-bgm','radiobgm','northumberland','nhr','hrperth','caresound','harrogate','baytrust','grampian','ayr'] for h in ['','uksoutha.','uknortha.']]
def test(u):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=8,context=ctx)
        ct=r.headers.get('Content-Type','');b=r.read(3000);return u,ct,len(b),r.geturl()
    except Exception as e: return u,'ERR '+str(e)[:50],0,u
with cf.ThreadPoolExecutor(20) as ex: tr=list(ex.map(test,cand))
json.dump({'pages':res,'tests':tr},open('tmpcheck/hba/result2.json','w'),indent=1)
