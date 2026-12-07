"""NORAD Tracks Santa on TuneIn (show p1134842, from DVIDS): is it on air, and what is its stream?
Writes norad/live.json for the app's Christmas Eve card. Prints the answer; exits 0 either way."""
import json, os, re, ssl, urllib.request, datetime
UA = {'User-Agent': 'Mozilla/5.0 (NightjarRadio santa check)'}
ctx = ssl.create_default_context()
def get(u, n=200000):
    r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20, context=ctx)
    return r.headers.get('Content-Type', ''), r.read(n), r.geturl()
url, live, note = '', False, ''
try:
    _, b, _ = get('https://opml.radiotime.com/Tune.ashx?id=p1134842&render=json')
    items = [x for x in json.loads(b).get('body', []) if x.get('url')]
    for it in items:
        u = it['url']
        if 'notcompatible' in u or 'unavailable' in u.lower():
            continue
        # playlists (.m3u/.pls) → first real address inside
        if re.search(r'\.(m3u|pls)(\?|$)', u, re.I) or it.get('media_type') in ('m3u', 'pls'):
            try:
                _, pb, _ = get(u, 20000)
                found = re.findall(r'https?://[^\s"\'<>]+', pb.decode('utf-8', 'replace'))
                if found: u = found[0]
            except Exception as e:
                note = 'playlist: ' + str(e)[:80]
        try:
            ct, ab, fin = get(u, 4000)
            if ('audio' in ct or 'mpegurl' in ct or 'octet' in ct or 'ogg' in ct) and len(ab) > 500:
                url, live = u, True
                break
            note = f'not audio: {ct}'
        except Exception as e:
            note = 'stream: ' + str(e)[:80]
except Exception as e:
    note = 'tunein: ' + str(e)[:80]
os.makedirs('norad', exist_ok=True)
old = {}
try: old = json.load(open('norad/live.json'))
except Exception: pass
new = {'live': live, 'url': url}
print(json.dumps(new), note)
if {k: old.get(k) for k in new} != new:
    new['since'] = datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%MZ')
    json.dump(new, open('norad/live.json', 'w'))

# Santa's route for the card's "Santa is over…" line (Google Santa Tracker's public route, shifted to this year's take-off).
# Written once (or when Google's take-off time changes) as a small file so the app never calls Google itself.
try:
    _, ib, _ = get('https://santa-api.appspot.com/info?client=web&language=en&fingerprint=&routeOffset=0&streamOffset=0')
    info = json.loads(ib)
    takeoff = round(int(info['takeoff']) / 60000) * 60000  # the API's take-off wobbles by seconds
    old_r = {}
    try: old_r = json.load(open('norad/route.json'))
    except Exception: pass
    if old_r.get('v') != 'norad' and (old_r.get('takeoff') != takeoff or not old_r.get('stops') or old_r.get('v') != 3):
        _, rb, _ = get('https://firebasestorage.googleapis.com/v0/b/santa-tracker-firebase.appspot.com/o/route%2Fsanta_en.json?alt=media', 5_000_000)
        ds = json.loads(rb)['destinations']
        # Retime so Santa reaches each stop around ITS OWN local midnight (Daniel 7 Dec). The route order doesn't always follow the
        # time zones, so take the closest always-forward fit (pool adjacent violators) and spread tied stops a little.
        yr = datetime.datetime.utcfromtimestamp(takeoff / 1000).year
        xmas = datetime.datetime(yr, 12, 25, tzinfo=datetime.timezone.utc).timestamp()
        mid = ds[1:-1]
        blocks = []
        for d in mid:
            blocks.append([xmas - d['details']['timezone'], 1])
            while len(blocks) > 1 and blocks[-2][0] / blocks[-2][1] > blocks[-1][0] / blocks[-1][1]:
                s_, c_ = blocks.pop(); blocks[-1][0] += s_; blocks[-1][1] += c_
        arr = []
        for s_, c_ in blocks:
            m_ = s_ / c_; span = min(3600, (c_ - 1) * 90)
            arr += [m_ - span / 2 + (span * k / (c_ - 1) if c_ > 1 else 0) for k in range(c_)]
        for i in range(1, len(arr)):
            arr[i] = max(arr[i], arr[i - 1] + 40)
        stops = [[round(arr[0] - 600), round(arr[0] - 600), ds[0]['city'], ds[0]['region'], 0]]
        for d, a_ in zip(mid, arr):
            stay = max(30, min(120, (d['departure'] - d['arrival']) / 1000))
            stops.append([round(a_), round(a_ + stay), d['city'], d['region'], d.get('presentsDelivered', 0)])
        stops.append([round(arr[-1] + 1200), round(arr[-1] + 1200), ds[-1]['city'], ds[-1]['region'], ds[-1].get('presentsDelivered', 0)])
        json.dump({'v': 3, 'takeoff': takeoff, 'source': 'Google Santa Tracker route', 'stops': stops}, open('norad/route.json', 'w'), separators=(',', ':'), ensure_ascii=False)
        print('route', len(stops), 'stops, take-off', takeoff)
except Exception as e:
    print('route failed:', str(e)[:120])


# NORAD's own route (Daniel 7 Dec): route.noradsanta.org/Santa.js lists ~100 CZML chunk files (one per 15 min) that NORAD's map loads.
# Each chunk's "route" entity has previous/next stop names with time intervals and a straight-line presents count. If it's there,
# it replaces the Google-based route above, so the card says what NORAD's own tracker says.
def czml(u):
    import gzip
    _, b, _ = get(u, 30_000_000)
    try: b = gzip.decompress(b)
    except Exception: pass
    t = b.decode('utf-8', 'replace')
    return json.loads(t[t.index('['):t.rindex(']') + 1])
def iso(x):
    x = x.replace('24:00:00', '23:59:59')
    return datetime.datetime.fromisoformat(x.replace('Z', '+00:00')[:25] if '.' not in x else x[:19] + '+00:00').timestamp()
try:
    idx = czml('https://route.noradsanta.org/Santa.js')
    files = [d['string'] for e in idx if e.get('id') == 'document' and 'document' in e for d in e['document']]
    legs, pres = {}, None
    for f in files:
        try: doc = czml('https://route.noradsanta.org/' + f)
        except Exception: continue
        r = next((e for e in doc if e.get('id') == 'route'), None)
        if not r: continue
        nx = {tuple(x['interval'].split('/')): x['string'] for x in r.get('next', [])}
        for x in r.get('previous', []):
            a, b = x['interval'].split('/')
            legs[a] = (iso(a), iso(b), x['string'], nx.get((a, b), ''))
        for x in r.get('presents', []):
            n = x.get('number')
            if isinstance(n, list) and len(n) == 4 and 'epoch' in x:
                pres = (iso(x['epoch']), n[2], n[3])
    if len(legs) > 50:
        L = sorted(legs.values())
        def gifts(t):
            if not pres: return 0
            e, dur, tot = pres
            return round(max(0, min(1, (t - e) / dur)) * tot)
        def split(nm):
            c, _, r = nm.partition(', ')
            return c, r
        first = L[0]
        stops = [[round(first[0]), round(first[0]), *split(first[2]), 0]]
        for a, b, prev, nxt in L:
            if re.search(r'tracking|satellite', nxt, re.I): continue  # NORAD's 'spotted by a satellite' moments, not places
            stops.append([round(b), round(b), *split(nxt), gifts(b)])
        json.dump({'v': 'norad', 'takeoff': round(first[0] * 1000), 'source': 'NORAD Tracks Santa route', 'stops': stops},
                  open('norad/route.json', 'w'), separators=(',', ':'), ensure_ascii=False)
        print('NORAD route', len(stops), 'stops')
    else:
        print('NORAD route not available yet (', len(legs), 'legs) — keeping the midnight route')
except Exception as e:
    print('NORAD route failed:', str(e)[:160])
