import urllib.request,ssl,json
ctx=ssl.create_default_context()
b=urllib.request.urlopen(urllib.request.Request('https://firebasestorage.googleapis.com/v0/b/santa-tracker-firebase.appspot.com/o/route%2Fsanta_en.json?alt=media',headers={'User-Agent':'x'}),timeout=30,context=ctx).read()
ds=json.loads(b)['destinations']
json.dump([[d['city'],d['region'],d['details']['timezone'],d['location']['lat'],d['location']['lng']] for d in ds],open('tmpcheck/hba/stops.json','w'))
