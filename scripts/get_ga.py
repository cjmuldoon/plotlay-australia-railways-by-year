import json,urllib.request,urllib.parse,time
U='https://services.ga.gov.au/gis/rest/services/Foundation_Rail_Infrastructure/MapServer/%d/query?'
for lay,out in((1,'ga-lines.geojson'),(0,'ga-stations.geojson')):
    F=[];last=0
    while True:
        q=urllib.parse.urlencode(dict(where=f'objectid>{last}',outFields='*',orderByFields='objectid',resultRecordCount=1000,outSR=4326,geometryPrecision=5,f='geojson'))
        for t in range(5):
            try: d=json.load(urllib.request.urlopen(U%lay+q,timeout=120));fs=d['features'];break
            except Exception as e: print(e,flush=True);time.sleep(5)
        if not fs: break
        F+=fs;last=max(f['properties'].get('objectid') or f['id'] for f in fs)
    json.dump({'type':'FeatureCollection','features':F},open(out,'w'));print(out,len(F),flush=True)
