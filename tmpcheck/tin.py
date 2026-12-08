import urllib.request,urllib.parse,ssl,json,gzip,re,sys,time,threading,unicodedata
from concurrent.futures import ThreadPoolExecutor
CONT=sys.argv[1];RID={'africa':'r101215','asia':'r101216','australasia':'r100297','centralam':'r101320','europe':'r101217','northam':'r101218','southam':'r101219'}[CONT]
ctx=ssl.create_default_context();UA={'User-Agent':'Mozilla/5.0 (Linux; Android 14) NightjarRadio'}
def fetch(u,n=None,t=25):
  r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t,context=ctx);return r,(r.read(n) if n else r.read())
def j(u):
  u=u.replace('http://','https://');u+=('&' if '?' in u else '?')+'render=json'
  for a in range(3):
    try:return json.loads(fetch(u)[1])
    except Exception as e:
      time.sleep(2+a*3)
  return {'body':[]}
# ---- crawl
stations={};keysets={};seen=set();lock=threading.Lock();pages=[0]
def walk(u,path,depth):
  if u in seen or depth>7:return
  seen.add(u);pages[0]+=1
  d=j(u);todo=[]
  def items(lst,path):
    for x in lst:
      if x.get('children'):items(x['children'],path);continue
      if x.get('type')=='audio' and x.get('item')=='station':
        with lock:
          ks=tuple(sorted(x.keys()));keysets[ks]=keysets.get(ks,0)+1
          stations.setdefault(x['guide_id'],{**x,'path':path})
      elif x.get('type')=='link' and x.get('URL'):
        U=x['URL'];g=x.get('guide_id','')
        if 'filter=p' in U or 'c=podcast' in U or 'filter=t' in U:continue
        if g.startswith('r') or g.startswith('c') or 'offset=' in U or 'filter=s' in U or x.get('key') in ('nextStations','stations'):
          todo.append((U,path+[x.get('text','')] if g.startswith('r') else path))
  items(d.get('body',[]),path)
  for U,p in todo:walk(U,p,depth+1)
# parallel over countries
top=j('https://opml.radiotime.com/Browse.ashx?id='+RID)
countries=[(x['URL'],[x.get('text','')]) for x in top.get('body',[]) if x.get('URL')]
seen.add('https://opml.radiotime.com/Browse.ashx?id='+RID)
with ThreadPoolExecutor(6) as ex:list(ex.map(lambda c:walk(c[0],c[1],1),countries))
print('pages',pages[0],'stations',len(stations),flush=True)
# ---- compare to radio-browser
rb=json.loads(gzip.decompress(open('tmpcheck/rb_all.json.gz','rb').read()))
def norm(s):
  s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower()
  s=re.sub(r'\(.*?\)|\[.*?\]','',s);return re.sub(r'[^a-z0-9]','',s)
STOP=re.compile(r'\b(the|radio|fm|am|online|live|stream|web|hd|official|station|music)\b')
def loose(s):
  s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower()
  s=re.sub(r'\(.*?\)|\[.*?\]','',s);s=re.sub(r'\d+(\.\d+)?','',s);s=STOP.sub(' ',s);return re.sub(r'[^a-z]','',s)
def skey(u):
  try:p=urllib.parse.urlsplit(u.strip().lower());h=p.hostname or '';h=re.sub(r'^(www|stream\d*|listen\d*|ice\d*|live\d*)\.','',h);return h+re.sub(r'/+$','',re.sub(r'\.(m3u8?|pls|aac|mp3)$','',p.path))
  except Exception:return ''
NS=set();LS=set();US=set()
for s in rb:
  NS.add(norm(s['name']));l=loose(s['name'])
  if len(l)>=3:LS.add(l)
  for k in ('url','url_resolved'):
    if s.get(k):US.add(skey(s[k]))
for n in json.load(open('tmpcheck/extras.json')):NS.add(norm(n));LS.add(loose(n))
cand=[]
for g,x in stations.items():
  nm=re.sub(r'\s*\((?:[^()]*)\)\s*$','',x['text']).strip()
  if norm(nm) in NS or norm(x['text']) in NS:continue
  l=loose(nm)
  if len(l)>=3 and l in LS:continue
  cand.append(x)
print('missing by name',len(cand),flush=True)
# ---- tune + test
BAD=('notcompatible','unavailable','nostream')
def tune(x):
  d=j('https://opml.radiotime.com/Tune.ashx?id='+x['guide_id'])
  return [b for b in d.get('body',[]) if b.get('url')]
def test(u):
  try:
    r,b=fetch(u,20000,12);ct=(r.headers.get('content-type') or '').lower();fu=r.geturl()
    txt=b[:3000].decode('latin1')
    if 'mpegurl' in ct or txt.startswith('#EXTM3U'):
      if '#EXTINF' in txt or '#EXT-X-STREAM-INF' in txt:return 'hls',fu
      return None,fu
    if 'audio/x-scpls' in ct or txt.lower().startswith('[playlist]'):
      m=re.search(r'File\d+=(\S+)',txt)
      return test(m.group(1)) if m else (None,fu)
    if ct.startswith('audio') or 'ogg' in ct or 'aac' in ct or 'mpeg' in ct or r.headers.get('icy-name') or r.headers.get('icy-br'):
      return ('audio' if len(b)>8000 else None),fu
    if txt.strip().startswith('http'):
      return test(txt.strip().split()[0])
    return None,fu
  except Exception as e:return None,str(e)[:80]
TOK=re.compile(r'(accessKey|token|tkn|expires|exp=|hdnts|hdnea|sig=|signature|aw_0_req|listenerid|tunein|radiotime)',re.I)
out=[];stats={'unavailable':0,'dead':0,'known_url':0,'ok':0}
def work(x):
  try:t=tune(x)
  except Exception:t=[]
  urls=[b['url'] for b in t if not any(k in b['url'] for k in BAD)]
  if not urls:
    with lock:stats['unavailable']+=1
    return
  if any(skey(u) in US for u in urls):
    with lock:stats['known_url']+=1
    return
  for u in urls[:3]:
    k,fu=test(u)
    if k:
      try:dd=j('https://opml.radiotime.com/Describe.ashx?id='+x['guide_id'])['body'][0]
      except Exception:dd={}
      with lock:
        stats['ok']+=1
        out.append({'id':x['guide_id'],'name':x['text'],'path':x['path'],'subtext':x.get('subtext'),'logo':x.get('image'),'formats':x.get('formats'),'bitrate':x.get('bitrate'),
          'tune_url':u,'final':fu,'kind':k,'tokenised':bool(TOK.search(u) or TOK.search(fu)),'home':dd.get('url'),'genre':dd.get('genre_name'),'lang':dd.get('language'),'loc':dd.get('location'),'freq':(dd.get('frequency') or '')+' '+(dd.get('band') or '')})
      return
  with lock:stats['dead']+=1
with ThreadPoolExecutor(16) as ex:list(ex.map(work,cand))
res={'cont':CONT,'pages':pages[0],'stations':len(stations),'candidates':len(cand),'stats':stats,'keysets':[[list(k),v] for k,v in sorted(keysets.items(),key=lambda kv:-kv[1])[:8]],'ok':out}
import os;os.makedirs('tmpcheck/tin',exist_ok=True);open(f'tmpcheck/tin/{CONT}.json.gz','wb').write(gzip.compress(json.dumps(res).encode()))
print(json.dumps({k:v for k,v in res.items() if k!='ok'}),flush=True)
