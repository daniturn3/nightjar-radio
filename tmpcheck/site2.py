import urllib.request,urllib.parse,ssl,json,gzip,re,sys,html,threading,os
from concurrent.futures import ThreadPoolExecutor
import pycountry
N,K=int(sys.argv[1]),int(sys.argv[2])
allst=json.load(open('tmpcheck/rest.json'));mine=allst[K::N]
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

PATHS=['/listen','/listen-live','/live','/player','/player.html','/radio','/stream','/escuchar','/en-vivo','/ecouter','/ao-vivo','/webradio','/live-radio','/listen.html','/live.html','/radio-player','/horen','/ascolta','/luisteren']
def dom(h):
  p=(h or '').lower().split('.');return '.'.join(p[-3:]) if len(p)>2 and len(p[-2])<=3 else '.'.join(p[-2:])
def check(s):
  ul=[s['u'],s['fin']]
  home=s['home']
  if not home or not home.startswith('http'):return None
  hd=dom(urllib.parse.urlsplit(home).hostname)
  for u in ul:
    if u and hd and len(hd)>4 and dom(urllib.parse.urlsplit(u).hostname)==hd:return 'own server'
  starts=[home]
  p=urllib.parse.urlsplit(home)
  alt=('https' if p.scheme=='http' else 'http')+'://'+p.netloc+p.path
  starts.append(alt)
  if not p.netloc.startswith('www.'):starts.append(p.scheme+'://www.'+p.netloc+p.path)
  fu=b=None
  for st in starts:
    try:fu,ct,b=get(st);break
    except Exception:continue
  if b is None:return None
  page=norm(b.decode('utf-8','replace'));why=match(page,ul)
  if why:return why
  base=urllib.parse.urlsplit(fu);bh=base.hostname or '';bd=dom(bh)
  root=base.scheme+'://'+base.netloc
  for u in ul:
    if u and dom(urllib.parse.urlsplit(u).hostname)==bd and len(bd)>4:return 'own server'
  cand=[]
  for m in re.finditer(r'<(?:a|iframe|link|script|embed|source|audio)\b[^>]*?(?:href|src|data-src)=["\']([^"\'#]+)["\']',page[:800000]):
    href=m.group(1);full=urllib.parse.urljoin(fu,href)
    if not full.startswith('http'):continue
    hh=urllib.parse.urlsplit(full).hostname or ''
    tag=m.group(0)[1:7]
    if re.search(r'\.(pls|m3u8?|asx|xspf)(\?|$)',full):cand.insert(0,full);continue
    if tag.startswith('iframe'):cand.insert(0,full);continue
    if tag.startswith('script') and dom(hh)==bd and re.search(r'(player|radio|stream|live|audio|main|app|config|custom)',full) and not re.search(r'(jquery|bootstrap|wp-includes|analytics|gtag|recaptcha|cookie)',full):cand.append(full);continue
    if dom(hh)==bd and LINK.search(href):cand.append(full)
  for P in PATHS:cand.append(root+P)
  try:
    _,_,sm=get(root+'/sitemap.xml',400000,10);sm=sm.decode('utf-8','replace')
    for loc in re.findall(r'<loc>([^<]+)</loc>',sm)[:3000]:
      if LINK.search(loc.split('/',3)[-1]):cand.append(loc.strip())
  except Exception:pass
  seen=set();n=0
  for c in cand:
    if c in seen or n>=18:continue
    seen.add(c);n+=1
    try:_,ct2,b2=get(c,700000,10)
    except Exception:continue
    p2=norm(b2.decode('utf-8','replace'));w=match(p2,ul)
    if w:return w+' (deeper)'
    for m in re.finditer(r'<iframe\b[^>]*?src=["\']([^"\'#]+)["\']',p2[:300000]):
      f2=urllib.parse.urljoin(c,m.group(1))
      if f2.startswith('http') and f2 not in seen and n<18:
        seen.add(f2);n+=1
        try:_,_,b3=get(f2,500000,10)
        except Exception:continue
        w=match(norm(b3.decode('utf-8','replace')),ul)
        if w:return w+' (deeper iframe)'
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
os.makedirs('tmpcheck/site2',exist_ok=True)
open(f'tmpcheck/site2/{K}.json','w').write(json.dumps(out))
print(K,len(mine),len(out))
