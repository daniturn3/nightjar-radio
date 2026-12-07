import urllib.request,ssl,json,gzip,time
ctx=ssl.create_default_context();UA={'User-Agent':'Mozilla/5.0 Chrome/120'}
def raw(u):
    r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=90,context=ctx);b=r.read()
    try: b=gzip.decompress(b)
    except Exception: pass
    return b.decode('utf-8','replace')
out={}
try: out['live']=raw('https://route.noradsanta.org/Santa.js')
except Exception as e: out['live']='ERR '+str(e)
for k in range(4):
    try: out['cdx']=raw('http://web.archive.org/cdx/search/cdx?url=route.noradsanta.org/*&limit=300&fl=timestamp,original,mimetype,statuscode,length');break
    except Exception as e: out['cdx']='ERR '+str(e);time.sleep(20)
json.dump(out,open('tmpcheck/hba/hbs.json','w'),indent=1)
