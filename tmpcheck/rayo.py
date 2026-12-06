import json,re,collections,os
st={}
def add(x):
    c=x['stationCode']
    s=[s['streamUrl'] for s in (x.get('stationStreams') or [])]+[x.get(k) for k in ('stationAACStream','stationMP3Stream','stationLqHLSUrl','stationHqHLSUrl') if x.get(k)]
    if c in st and st[c]['streams']: return
    st[c]=dict(name=x['stationName'],streams=s,prem=x.get('premiumOnlyStation'),home=x.get('stationHomepage'),la=x.get('stationLat'),lo=x.get('stationLon'),tags=x.get('stationGenreTags') or [],cc=x.get('stationRegion'),split=x.get('isStationSplit'))
for c in ['GB','IE']:
    try:
        for x in json.load(open(f'd/st_{c}.json')): add(x)
    except Exception as e: print('st',c,e)
for f in os.listdir('d'):
    if f.startswith('iw_'):
        try:
            d=json.load(open('d/'+f)); add(d)
            for x in d.get('stationSplits') or []: add(x)
        except Exception as e: print(f,e)
BAUER=re.compile(r'(hellorayo\.co\.uk|planetradio\.co\.uk|bauer[a-z0-9-]*\.sharp-stream\.com|audioxi\.ie)$')
def key(u):
    m=re.match(r'https?://([^/?#]+)(/[^?#]*)',u or '')
    if not m: return None
    h,p=m.group(1).lower(),m.group(2).lower()
    segs=[x for x in p.split('/') if x and x!='playlist.m3u8']
    if not segs: return None
    if h=='stream.apollo.audio': return 'apollo/'+segs[0]
    b=re.sub(r'\.(aac|mp3|m3u8|ogg|opus)$','',segs[-1])
    b=re.sub(r'(_?prem)?(high|low)?$','',b)
    if len(b)>4: b=re.sub(r'aac$','',b)
    if not b: return None
    return b if BAUER.search(h) else h+'/'+b
dk=set();ok=set()
for c in ['GB','IE']:
    for x in json.load(open(f'd/rb_{c}.json')):
        for u in (x.get('url'),x.get('url_resolved')):
            k=key(u)
            if k:
                dk.add(k)
                if x.get('lastcheckok')==1: ok.add(k)
miss=[];broken=[]
for c,v in sorted(st.items(),key=lambda t:t[1]['name']):
    ks={key(u) for u in v['streams']}-{None}
    if not ks: continue
    row=dict(code=c,name=v['name'],prem=v['prem'],streams=[u for u in v['streams'] if '.m3u8' not in u][:2] or v['streams'][:1],home=v['home'],la=v['la'],lo=v['lo'],tags=v['tags'],cc=v['cc'],split=v['split'])
    if not ks&dk: miss.append(row)
    elif not ks&ok: broken.append(row)
json.dump(dict(total=len(st),missing=miss,broken_only=broken),open('tmpcheck/rayo_result.json','w'),indent=1)
print(len(st),len(miss),len(broken))
