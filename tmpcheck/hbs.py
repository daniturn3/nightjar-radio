import urllib.request,ssl,json,time
ctx=ssl.create_default_context();out=[]
u='https://streaming05.liveboxstream.uk/proxy/dbannerm?mp=/stream'
try:
    r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0','Icy-MetaData':'1'}),timeout=15,context=ctx)
    mi=int(r.headers.get('icy-metaint'))
    for _ in range(4):
        r.read(mi);n=r.read(1)[0]*16;out.append(r.read(n).decode('utf-8','replace'))
except Exception as e: out.append('ERR '+str(e))
json.dump(out,open('tmpcheck/hba/hbs.json','w'),indent=1)
