import urllib.request,urllib.parse,ssl,json,gzip,re,sys,html,threading,os
from concurrent.futures import ThreadPoolExecutor
import pycountry
N,K=int(sys.argv[1]),int(sys.argv[2])
allst=json.load(open('tmpcheck/steady.json'));mine=allst[K::N]
ctx=ssl.create_default_context();ctx2=ssl._create_unverified_context()
UA={'User-Agent':'Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/124 Mobile Safari/537.36','Accept-Language':'en'}
def get(u,n=900000,t=15):
  for c in (ctx,ctx2):
    try:
      r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t,context=c);b=r.read(n)
      if r.headers.get('content-encoding')=='gzip':
        try:b=gzip.decompress(b)
        except Exception:pass
      return r.geturl(),(r.headers.get('content-type') or '').lower(),b
    except ssl.SSLError:continue
    except Exception as e:
      if 'CERTIFICATE' in str(e):continue
      raise
  raise Exception('ssl')
GEN={'stream','live','listen','radio','mp3','aac','high','low','hi','lo','autodj','main','proxy','stream1','stream2','live.mp3','stream.mp3','listen.pls','radio.mp3','128','64','96','320','192','index.html','playlist.m3u8','icecast','shoutcast','aacp','ogg','opus','hls','audio','play','direct','web','mobile','stereo','mono'}
def ids(u):
  p=urllib.parse.urlsplit(u);h=(p.hostname or '').lower();path=re.sub(r'/+$|;.*$','',p.path)
  toks=[t for t in re.split(r'[/._;?=&-]+',path.lower()) if len(t)>=5 and t not in GEN and not t.isdigit()]
  return h,(h+path).lower(),toks,(f'{h}:{p.port}' if p.port else '')
def norm(t):return html.unescape(t.replace('\\/','/').replace('\\u002f','/')).lower()
def match(page,ulist):
  for u in ulist:
    if not u:continue
    h,hp,toks,hport=ids(u)
    if len(hp)>len(h)+1 and hp in page:return 'full link'
    if hport and hport in page and any(t in page for t in toks):return 'host+port+id'
    if hport and hport in page and not toks:return 'host+port'
    strong=[t for t in toks if len(t)>=7 and re.search(r'\d',t) or len(t)>=9]
    if h in page and any(t in page for t in toks):return 'host+id'
    if strong and any(t in page for t in strong):return 'unique id'
  return None
LINK=re.compile(r'(listen|live|player|stream|radio|escuch|ecout|écout|hören|horen|ao-?vivo|en-?vivo|ascolta|luister|slusaj|play)',re.I)
def check(s):
  ul=[s['u'],s['fin']]
  if not s['home'] or not s['home'].startswith('http'):return None
  try:fu,ct,b=get(s['home'])
  except Exception as e:return None
  page=norm(b.decode('utf-8','replace'));why=match(page,ul)
  if why:return why
  base=urllib.parse.urlsplit(fu).hostname or ''
  cand=[]
  for m in re.finditer(r'<(?:a|iframe|link)\b[^>]*?(?:href|src)=["\']([^"\'#]+)["\']([^>]*)>',page[:600000]):
    href=m.group(1);full=urllib.parse.urljoin(fu,href)
    if not full.startswith('http'):continue
    hh=urllib.parse.urlsplit(full).hostname or ''
    if re.search(r'\.(pls|m3u8?|asx|xspf)(\?|$)',full):cand.insert(0,full);continue
    if 'iframe' in m.group(0)[:8] or (hh.endswith(base.split('.',1)[-1]) and LINK.search(href)):cand.append(full)
  seen=set()
  for c in cand[:6]:
    if c in seen:continue
    seen.add(c)
    try:_,ct2,b2=get(c,600000,12)
    except Exception:continue
    p2=norm(b2.decode('utf-8','replace'));w=match(p2,ul)
    if w:return w+' (linked page)'
  return None
def play(u):
  try:
    fu,ct,b=get(u,20000,12);txt=b[:3000].decode('latin1')
    if 'mpegurl' in ct or txt.startswith('#EXTM3U'):return '#EXTINF' in txt or '#EXT-X-STREAM-INF' in txt
    if 'scpls' in ct or txt.lower().startswith('[playlist]'):
      m=re.search(r'File\d+=(\S+)',txt);return bool(m) and play(m.group(1))
    return len(b)>8000 and (ct.startswith('audio') or 'ogg' in ct or 'aac' in ct or 'mpeg' in ct or 'octet' in ct)
  except Exception:return False
CN={'United States':'US','Russia':'RU','South Korea':'KR','North Korea':'KP','Iran':'IR','Vietnam':'VN','Bolivia':'BO','Venezuela':'VE','Tanzania':'TZ','Syria':'SY','Laos':'LA','Moldova':'MD','Czech Republic':'CZ','Ivory Coast':'CI',"Cote d'Ivoire":'CI','Macedonia':'MK','North Macedonia':'MK','Kosovo':'XK','Taiwan':'TW','Palestine':'PS','Congo':'CG','Democratic Republic of the Congo':'CD','Cape Verde':'CV','Brunei':'BN','Swaziland':'SZ','Turkey':'TR','Micronesia':'FM','Netherlands Antilles':'CW','Burma':'MM','Myanmar':'MM','East Timor':'TL','Vatican City':'VA','Saint Lucia':'LC','Bonaire':'BQ','US Virgin Islands':'VI','British Virgin Islands':'VG'}
def cc(path):
  for p in path[:2]:
    if p in CN:return CN[p]
    try:return pycountry.countries.lookup(p).alpha_2
    except Exception:
      try:return pycountry.countries.search_fuzzy(p)[0].alpha_2
      except Exception:pass
  return ''
out=[];lock=threading.Lock()
def work(s):
  why=check(s)
  if not why:return
  if not (play(s['u']) or (s['fin'] and play(s['fin']))):return
  with lock:out.append({**s,'why':why,'cc':cc(s['path'])})
with ThreadPoolExecutor(24) as ex:list(ex.map(work,mine))
os.makedirs('tmpcheck/site',exist_ok=True)
open(f'tmpcheck/site/{K}.json','w').write(json.dumps(out))
print(K,len(mine),len(out))
