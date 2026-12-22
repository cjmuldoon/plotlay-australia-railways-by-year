# Named stations (open, closed, sites) and settlements in Australia from OpenStreetMap, ODbL; used only to find section ends.
import urllib.request,time,json,os
S=['AU-NSW','AU-VIC','AU-QLD','AU-SA','AU-WA','AU-TAS','AU-NT','AU-ACT']
EP=['https://overpass-api.de/api/interpreter','https://overpass.private.coffee/api/interpreter']
for s in S:
    out=f'osmp-{s}.json'
    if os.path.exists(out): continue
    q=f'[out:json][timeout:300];area["ISO3166-2"="{s}"]->.a;(nwr[~"^((abandoned|disused|razed|demolished|historic|was|removed):)?railway$"~"^(station|halt|site|stop|facility|junction|yard)$"]["name"](area.a);node["place"~"^(city|town|village|hamlet|locality|suburb|isolated_dwelling|farm|neighbourhood)$"]["name"](area.a);nwr["historic"~"railway"]["name"](area.a););out tags center qt;'
    for t in range(30):
        ep=EP[0] if t%3 else EP[1]
        try:
            b=urllib.request.urlopen(urllib.request.Request(ep,data=q.encode(),headers={'User-Agent':'rail-history-research/1.0'}),timeout=400).read();d=json.loads(b)
            if d.get('remark') or not d['elements']: raise Exception(d.get('remark') or 'empty')
            open(out,'wb').write(b);print(s,len(d['elements']),flush=True);break
        except Exception as e: print(s,str(e)[:60],flush=True);time.sleep(15)
print('DONE')
