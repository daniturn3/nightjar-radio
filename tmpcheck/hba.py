import re,json,sys,urllib.request,ssl,html,gzip,concurrent.futures as cf
ctx=ssl.create_default_context()
UA={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36'}
def get(u,n=600000,t=15):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t,context=ctx)
        return r.read(n).decode('utf-8','replace'),r.geturl()
    except Exception as e: return '',u
page,_=get('https://www.hbauk.com/current-members/',3000000,30)
open('tmpcheck/hba/members.html','w').write(page)
# station entries: try to find external links with nearby names
links=re.findall(r'<a[^>]+href="(https?://[^"]+)"[^>]*>(.*?)</a>',page,re.S)
ext=[]
for u,t in links:
    if 'hbauk' in u or any(x in u for x in ['facebook','twitter','x.com','instagram','linkedin','youtube','captivate','typekit','browsehappy','google','wordpress.org','docandtee','tiktok','apple.com']): continue
    ext.append((html.unescape(re.sub('<[^>]+>','',t)).strip(),u))
seen=set();sites=[]
for t,u in ext:
    h=re.sub(r'^www\.','',urllib.parse.urlparse(u).netloc.lower())
    if h in seen: continue
    seen.add(h);sites.append({'name':t,'site':u,'host':h})
print('sites',len(sites))
SP=re.compile(r'''(https?://[^\s"'<>\\]+?(?:\.mp3|\.aac|\.m3u8?|\.pls|/stream|/listen|/live|/;|radio\.co/[a-z0-9]+/listen|broadcast\.radio/[^\s"'<>\\]+|streaming\.broadcastradio\.com[^\s"'<>\\]+|radioca\.st[^\s"'<>\\]*|streamupsolutions\.com/proxy/[^\s"'<>\\]+|autopo\.st/proxy/[^\s"'<>\\]+|stream\.aiir\.com/[a-z0-9]+|zeno\.fm/[a-z0-9]+|shoutca\.st[^\s"'<>\\]*|liveboxstream\.uk/proxy/[^\s"'<>\\]+|superstreaming\.co\.uk/proxy/[^\s"'<>\\]+|fastcast4u\.com/proxy/[^\s"'<>\\]+|myradiostream\.com[^\s"'<>\\]*)(?:\?[^\s"'<>\\]*)?)''',re.I)
def streams_of(s):
    out=[]
    body,final=get(s['site'])
    pages=[body]
    for sub in re.findall(r'href="([^"]*(?:listen|player|live|radio|stream)[^"]*)"',body,re.I)[:6]:
        if sub.startswith('/'): sub=urllib.parse.urljoin(final,sub)
        if sub.startswith('http') and urllib.parse.urlparse(sub).netloc.endswith(urllib.parse.urlparse(final).netloc.replace('www.','')):
            pages.append(get(sub)[0])
    for b in pages:
        for m in SP.findall(b.replace('\\/','/')):
            if any(x in m.lower() for x in ['youtube','soundcloud','mixcloud','.js','.css','podcast','captivate','facebook']): continue
            out.append(m)
    return list(dict.fromkeys(out))[:6]
def test(u):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=8,context=ctx)
        ct=r.headers.get('Content-Type','');b=r.read(3000)
        return ct, len(b), r.geturl()
    except Exception as e: return 'ERR '+str(e)[:60],0,u
def work(s):
    st=streams_of(s);ok=[]
    for u in st:
        ct,n,fin=test(u)
        if ('audio' in ct or 'mpegurl' in ct or 'octet' in ct or 'pls' in ct or 'flv' in ct) and n>500: ok.append([u,ct,fin])
    s['found']=st;s['ok']=ok;return s
with cf.ThreadPoolExecutor(16) as ex: res=list(ex.map(work,sites))
# directory GB
rb=json.load(gzip.open('tmpcheck/hba/rb_GB.json.gz'))
def k(u):
    m=re.match(r'https?://([^/?#]+)([^?#]*)',u or '')
    if not m: return None
    return m.group(1).lower().split(':')[0]+':'+(m.group(1).split(':')[1] if ':' in m.group(1) else '')+m.group(2).lower().rstrip('/;')
keys={k(u) for x in rb for u in (x['url'],x['url_resolved'])}
homes={re.sub(r'^www\.','',urllib.parse.urlparse(x['homepage'] or '').netloc.lower()) for x in rb}
for s in res:
    s['in_dir_host']=s['host'] in homes
    s['in_dir_stream']=any(k(u) in keys or k(f) in keys for u,_,f in s['ok'])
json.dump(res,open('tmpcheck/hba/result.json','w'),indent=1)
print(sum(1 for s in res if s['ok']),'with streams;',sum(1 for s in res if s['ok'] and not s['in_dir_host'] and not s['in_dir_stream']),'missing')
