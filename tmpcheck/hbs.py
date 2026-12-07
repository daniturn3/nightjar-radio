import urllib.request,ssl,json,re
ctx=ssl.create_default_context();UA={'User-Agent':'Mozilla/5.0 Chrome/120','Origin':'https://www.noradsanta.org','Referer':'https://www.noradsanta.org/'}
def get(u,n=6000000):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25,context=ctx);return str(r.status)+' '+r.headers.get('Content-Type','')+'\n'+r.read(n).decode('utf-8','replace')
    except Exception as e: return 'ERR '+str(e)
t=get('https://www.noradsanta.org/assets/index-LQNwyIZS.js')
out={'ctx':[t[max(0,m.start()-250):m.end()+250] for m in re.finditer(r'functions\.noradsanta|/api/|santaLocation|currentLocation|giftCount|gifts|lat(?:itude)?\b.{0,20}lon',t)][:40]}
for u in ['https://functions.noradsanta.org/api/timer','https://functions.noradsanta.org/api/santa','https://functions.noradsanta.org/api/location','https://functions.noradsanta.org/api/route','https://functions.noradsanta.org/api/tracker','https://media.noradsanta.org/']:
    out[u]=get(u,3000)
json.dump(out,open('tmpcheck/hba/hbs.json','w'),indent=1)
