"""Turns an 'Add a tribute' issue form into an entry in tributes/tributes.json."""
import json, os, re, sys, datetime, zoneinfo
ev = json.load(open(os.environ['GITHUB_EVENT_PATH']))
body = (ev['issue'].get('body') or '').replace('\r', '')
def field(label):
    m = re.search(r'^### ' + re.escape(label) + r'\s*\n+(.*?)(?=\n### |\Z)', body, re.S | re.M)
    v = (m.group(1).strip() if m else '')
    v = re.split(r'\n\s*\n|\n---', v)[0].strip()  # first paragraph only (ignores any footer)
    return '' if v == '_No response_' else v
def fail(msg):
    open('/tmp/err.txt', 'w').write(msg); print(msg); sys.exit(1)
line = ' '.join(field('Tribute line').split())
if not line: fail('the tribute line is empty.')
if len(line) > 160: fail(f'the line is {len(line)} characters — keep it to 160.')
where = {'Home': 'home', 'Sport page': 'sport', 'Home + Sport page': 'both'}.get(field('Where'))
if not where: fail('pick Home, Sport page or Home + Sport page.')
cc = [c.strip().upper() for c in re.split(r'[,\s]+', field('Countries')) if c.strip()]
cc = ['GB' if c == 'UK' else c for c in cc]
if not cc or any(not re.fullmatch(r'[A-Z]{2}', c) for c in cc): fail('countries must be two-letter codes like GB, IE, US.')
try: days = int(field('How many days') or 3)
except ValueError: fail('days must be a number.')
today = datetime.datetime.now(zoneinfo.ZoneInfo('Europe/London')).date()
st = field('Start date')
try: start = datetime.date.fromisoformat(st) if st else today
except ValueError: fail('start date must look like 2026-12-10.')
end = start + datetime.timedelta(days=max(1, min(days, 14)) - 1)
p = 'tributes/tributes.json'
data = json.load(open(p))
cut = (today - datetime.timedelta(days=60)).isoformat()
data['list'] = [x for x in data.get('list', []) if x.get('to', '') >= cut]
data['list'].append({'where': where, 'cc': cc, 'from': start.isoformat(), 'to': end.isoformat(), 't': line, 'issue': ev['issue']['number']})
json.dump(data, open(p, 'w'), ensure_ascii=False, indent=1)
names = {'home': 'Home', 'sport': 'the Sport page', 'both': 'Home and the Sport page'}
open('/tmp/reply.md', 'w').write(f"✅ Added. It shows on {names[where]} for {', '.join(cc)} from {start:%-d %b} to {end:%-d %b %Y} (UK dates). The app picks it up within a few minutes.\n\n> {line}\n\nTo remove it early, delete its entry in `tributes/tributes.json`.")
with open(os.environ['GITHUB_OUTPUT'], 'a') as f: f.write('short=' + line[:60].replace('\n', ' ') + '\n')
print('added', line)
