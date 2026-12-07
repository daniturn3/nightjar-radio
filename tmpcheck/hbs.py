import urllib.request,ssl,json
ctx=ssl.create_default_context();UA={'User-Agent':'Mozilla/5.0 Chrome/120','Origin':'https://radio.churr.co.uk'}
out={}
for u in ['https://firebasestorage.googleapis.com/v0/b/santa-tracker-firebase.appspot.com/o/route%2Fsanta_en.json?alt=media',
          'https://santa-api.appspot.com/info?client=web&language=en&fingerprint=&routeOffset=0&streamOffset=0']:
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25,context=ctx);b=r.read()
        out[u]={'h':dict(r.headers),'n':len(b),'head':b[:1500].decode('utf-8','replace')}
        try:
            d=json.loads(b);ds=d.get('destinations') or []
            out[u]['count']=len(ds);out[u]['first3']=ds[:3];out[u]['last2']=ds[-2:];out[u]['keys']=list(d.keys())
        except Exception as e: out[u]['jerr']=str(e)
    except Exception as e: out[u]={'err':str(e)}
json.dump(out,open('tmpcheck/hba/hbs.json','w'),indent=1)
