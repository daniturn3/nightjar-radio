import urllib.request,urllib.parse,json,re,unicodedata,gzip,ssl
from concurrent.futures import ThreadPoolExecutor
UA={'User-Agent':'NightjarRadio/1.0'};ctx2=ssl._create_unverified_context()
def get(u,n=None,t=60):
  r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t);return r,(r.read(n) if n else r.read())
o={}
import subprocess,glob,os
subprocess.run(['git','clone','-q','--depth','1','https://github.com/iprd-org/iprd.git','/tmp/iprd'])
files=[f for f in glob.glob('/tmp/iprd/**/*.m3u',recursive=True) if '/site_data/' not in f and 'all_stations' not in f]
o['files']=len(files);o['tree']=sorted(set(os.path.relpath(f,'/tmp/iprd').split('/')[0] for f in files))
st=[];seenu=set()
for f in files:
  lines=open(f,encoding='utf-8',errors='replace').read().splitlines();info=None
  for L in lines:
    L=L.strip()
    if L.startswith('#EXTINF'):info=L
    elif L and not L.startswith('#') and info:
      if L in seenu:info=None;continue
      seenu.add(L)
      at=dict(re.findall(r'([\w-]+)="([^"]*)"',info));nm=info.rsplit(',',1)[-1].strip()
      st.append({'name':nm,'streams':[{'url':L}],'country':os.path.basename(f)[:-4],'genres':at.get('group-title'),'logo':at.get('tvg-logo'),'website':at.get('tvg-url') or '','file':os.path.relpath(f,'/tmp/iprd'),'attrs':at})
      info=None
o['n']=len(st);o['sample']=st[:3]
rb=[]
for srv in ['de1','de2','fi1']:
  try:
    off=0
    while True:
      _,b=get(f'https://{srv}.api.radio-browser.info/json/stations?limit=20000&offset={off}&hidebroken=false',t=300);d=json.loads(b)
      rb+=[(s['name'],s.get('url'),s.get('url_resolved')) for s in d]
      if len(d)<20000:break
      off+=20000
    break
  except Exception as e:rb=[];o['rberr_'+srv]=str(e)
o['rb']=len(rb)
def norm(s):
  s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower();s=re.sub(r'\(.*?\)|\[.*?\]','',s);return re.sub(r'[^a-z0-9]','',s)
def skey(u):
  try:p=urllib.parse.urlsplit((u or '').strip().lower());h=p.hostname or '';h=re.sub(r'^(www|stream\d*|listen\d*|ice\d*|live\d*)\.','',h);return h+re.sub(r'/+$','',re.sub(r'\.(m3u8?|pls|aac|mp3)$','',p.path))
  except Exception:return ''
US=set();NS=set()
for n,u,ur in rb:NS.add(norm(n));US.add(skey(u));US.add(skey(ur))
wx=json.load(open('tmpcheck/wx.json'))['s']
for r in wx:NS.add(norm(r[1]));US.add(skey(r[2]))
miss=[]
for s in st:
  urls=[x.get('url') for x in s.get('streams',[]) if x.get('url')] or ([s['url']] if s.get('url') else [])
  if any(skey(u) in US for u in urls):continue
  miss.append({'name':s.get('name'),'country':s.get('country'),'website':s.get('website'),'urls':urls,'genres':s.get('genres') or s.get('tags'),'language':s.get('language'),'logo':s.get('logo')})
o['missing_by_url']=len(miss)
def test(u):
  try:
    r,b=get(u,20000,12);ct=(r.headers.get('content-type') or '').lower();txt=b[:2000].decode('latin1')
    if 'mpegurl' in ct or txt.startswith('#EXTM3U'):return '#EXTINF' in txt or '#EXT-X-STREAM-INF' in txt
    return len(b)>8000 and (ct.startswith('audio') or 'ogg' in ct or 'aac' in ct or 'mpeg' in ct or 'octet' in ct)
  except Exception:return False
def w(m):
  m['ok']=any(test(u) for u in m['urls'][:2]);return m
with ThreadPoolExecutor(24) as ex:miss=list(ex.map(w,miss))
o['missing_playing']=sum(m['ok'] for m in miss)
o['by_name_too']=sum(1 for m in miss if m['ok'] and norm(m['name']) in NS)
open('tmpcheck/hba/iprd_missing.json','w').write(json.dumps([m for m in miss if m['ok']]))
open('tmpcheck/hba/hbs.json','w').write(json.dumps(o,indent=1)[:20000])
