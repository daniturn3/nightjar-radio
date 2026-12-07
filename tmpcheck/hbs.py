import urllib.request,ssl,json
ctx=ssl.create_default_context();UA={'User-Agent':'Mozilla/5.0 Chrome/120'}
def get(u,n=2000000):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60,context=ctx);return r.read(n).decode('utf-8','replace')
    except Exception as e: return 'ERR '+str(e)
out={}
for q in ['noradsanta.org/*','*.noradsanta.org/*']:
    for yr in ['2025','2024']:
        u=f'http://web.archive.org/cdx/search/cdx?url={q}&from={yr}1223&to={yr}1226&collapse=urlkey&limit=400&fl=timestamp,original,mimetype,statuscode'
        out[q+yr]=get(u)
json.dump(out,open('tmpcheck/hba/hbs.json','w'),indent=1)
