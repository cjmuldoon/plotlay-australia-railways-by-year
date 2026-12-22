# OpenStreetMap railways in Australia, by state, from Overpass. ODbL.
import urllib.request,time,json,os
S=['AU-NSW','AU-VIC','AU-QLD','AU-SA','AU-WA','AU-TAS','AU-NT','AU-ACT']
EP=['https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter','https://overpass.private.coffee/api/interpreter']
pre=''.join(f'way["{p}:railway"](area.a);' for p in('abandoned','disused','razed','dismantled','demolished','historic','was','removed'))
for s in S:
    out=f'osm-{s}.json'
    if os.path.exists(out): continue
    q=f'[out:json][timeout:300];area["ISO3166-2"="{s}"]->.a;(way["railway"~"^(rail|narrow_gauge|abandoned|disused|razed|dismantled|construction|preserved|historic|proposed|monorail|light_rail)$"](area.a);{pre});out tags geom qt;'
    for t in range(12):
        ep=EP[t%3]
        try:
            r=urllib.request.Request(ep,data=q.encode(),headers={'User-Agent':'rail-history-research/1.0'})
            b=urllib.request.urlopen(r,timeout=400).read();d=json.loads(b)
            if d.get('remark') or not d['elements']: raise Exception(d.get('remark') or 'empty')
            open(out,'wb').write(b);print(s,len(d['elements']),ep,flush=True);break
        except Exception as e: print(s,ep,str(e)[:100],flush=True);time.sleep(20)
