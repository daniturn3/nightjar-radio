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
