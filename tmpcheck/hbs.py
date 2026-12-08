import urllib.request,urllib.parse,ssl,json,subprocess
ctx=ssl.create_default_context();UA={'User-Agent':'NightjarRadio/1.0'}
def get(u,n=None):
    r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30,context=ctx);return r.geturl(),r.status,r.headers.get('content-type'),r.read(n) if n else r.read()
out=[]
seen=set()
for q in ['Apple Music Holiday','Holiday Hits','Apple Music']:
    try:_,_,_,b=get('https://de1.api.radio-browser.info/json/stations/byname/'+urllib.parse.quote(q)+'?limit=50')
    except Exception as e:out.append({'q':q,'err':str(e)});continue
    for s in json.loads(b):
        if s['stationuuid'] in seen or 'apple' not in (s['name']+s['url']+s['homepage']).lower():continue
        seen.add(s['stationuuid'])
        d={k:s.get(k) for k in ['name','stationuuid','countrycode','url','url_resolved','homepage','codec','hls','lastcheckok','lastchecktime','lastcheckoktime','votes','clickcount','favicon']}
        u=s['url_resolved'] or s['url']
        try:
            fu,st,ct,body=get(u,4000);d['test']={'final':fu,'status':st,'ctype':ct,'head':body[:600].decode('utf-8','replace')}
        except Exception as e:d['test']={'err':str(e)}
        try:
            p=subprocess.run(['ffprobe','-v','error','-rw_timeout','15000000','-show_entries','stream=codec_name,sample_rate,channels','-of','json','-i',u],capture_output=True,text=True,timeout=60)
            d['ffprobe']=(p.stdout[-800:],p.stderr[-800:])
        except Exception as e:d['ffprobe']=str(e)
        try:
            p=subprocess.run(['ffmpeg','-v','error','-rw_timeout','15000000','-i',u,'-t','8','-f','null','-'],capture_output=True,text=True,timeout=90)
            d['play8s']=(p.returncode,p.stderr[-600:])
        except Exception as e:d['play8s']=str(e)
        out.append(d)
json.dump(out,open('tmpcheck/hba/hbs.json','w'),indent=1)
