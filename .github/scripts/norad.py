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
    if old_r.get('takeoff') != takeoff or not old_r.get('stops') or old_r.get('v') != 2:
        _, rb, _ = get('https://firebasestorage.googleapis.com/v0/b/santa-tracker-firebase.appspot.com/o/route%2Fsanta_en.json?alt=media', 5_000_000)
        ds = json.loads(rb)['destinations']
        # Retime so Santa reaches every stop around ITS OWN local midnight (Daniel 7 Dec): stops in the same time zone are
        # spread over the hour around midnight in route order; times always move forward.
        yr = datetime.datetime.utcfromtimestamp(takeoff / 1000).year
        xmas = datetime.datetime(yr, 12, 25, tzinfo=datetime.timezone.utc).timestamp()
        mid = ds[1:-1]
        groups = {}
        for i, d in enumerate(mid):
            groups.setdefault(d['details']['timezone'], []).append(i)
        arr = [0] * len(mid)
        for tz, idx in groups.items():
            n = len(idx)
            for k, i in enumerate(idx):
                arr[i] = xmas - tz - 1800 + (3600 * (k + .5) / n)
        for i in range(1, len(arr)):
            arr[i] = max(arr[i], arr[i - 1] + 40)
        stops = [[round(arr[0] - 600), round(arr[0] - 600), ds[0]['city'], ds[0]['region'], 0]]
        for d, a_ in zip(mid, arr):
            stay = max(30, min(120, (d['departure'] - d['arrival']) / 1000))
            stops.append([round(a_), round(a_ + stay), d['city'], d['region'], d.get('presentsDelivered', 0)])
        stops.append([round(arr[-1] + 1200), round(arr[-1] + 1200), ds[-1]['city'], ds[-1]['region'], ds[-1].get('presentsDelivered', 0)])
        json.dump({'v': 2, 'takeoff': takeoff, 'source': 'Google Santa Tracker route', 'stops': stops}, open('norad/route.json', 'w'), separators=(',', ':'), ensure_ascii=False)
        print('route', len(stops), 'stops, take-off', takeoff)
except Exception as e:
    print('route failed:', str(e)[:120])
