import urllib.request,ssl,json
ctx=ssl.create_default_context()
u='https://streaming05.liveboxstream.uk/proxy/dbannerm?mp=/stream'
try:
    r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0','Icy-MetaData':'1'}),timeout=15,context=ctx)
    res={'ct':r.headers.get('Content-Type'),'n':len(r.read(8000)),'h':dict(r.headers)}
except Exception as e: res={'err':str(e)}
json.dump(res,open('tmpcheck/hba/hbs.json','w'),indent=1)
