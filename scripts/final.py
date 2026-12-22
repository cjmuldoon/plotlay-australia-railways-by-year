# Final lines: every piece of track once, with its dates; pieces with the same section joined end to end. Writes the published
# GeoJSON and CSV, the lines for the Plotlay project, and the coverage tables.
import json,math,os,re,csv,collections,sys
sys.path.insert(0,os.path.dirname(__file__))
from coverage import S,off,km
from shapely.geometry import LineString,MultiLineString
from shapely.ops import linemerge
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','')
def span(v):
    # '1914' '1914-05-02' '~1995' 'A..B' (between) 'A..' (gone, last known A) -> (from, year, about)
    v=(v or '').strip()
    if not v: return None,None,False
    if '..' in v:
        a,b=v.split('..');y=lambda s:int(s[:4]) if s else None
        return y(a),y(b),False
    return None,int(v.replace('~','')[:4]),v.startswith('~')
R=[]
for s in S:
    for r in json.load(open(B+f'data/built-{s}.json')):
        f,o,ab=span(r['open']);sn,l,ac=span(r['close'])
        if '..' in r['close'] and l is None: l=2025
        r.update(before=f,opened=o,seen=sn,last=l,about=ab or ac);R.append(r)
import pickle,numpy as np
from scipy.spatial import cKDTree
P,X,M=pickle.load(open(B+'raw/net.pkl','rb'));T=cKDTree(P[:,:2])
def NET(a,b):
    # is this long edge a mapped straight, or a gap bridged between two loose ends?
    for i in T.query_ball_point(a[:2],2e-5):
        for j in T.query_ball_point(b[:2],2e-5):
            c=M[i,j]
            if 0<c<km(a,b)*1.7: return True
    return False
E={}
for i,r in enumerate(R):
    g=r['g']
    for a,b in zip(g,g[1:]):
        if a[:2]==b[:2]: continue
        k=tuple(sorted((tuple(a[:2]),tuple(b[:2]))));src='straight' if r['mode']=='direct' or (km(a,b)>1 and not NET(a,b)) else ('OSM' if a[2]==1 or b[2]==1 else 'GA')
        E.setdefault(k,[]).append((i,src))
use=collections.defaultdict(list);dup=0
for k,v in E.items():
    # keep separate lives (closed, then another line later); merge overlapping ones into the earliest
    v=sorted({i:(i,s) for i,s in v}.values(),key=lambda x:(R[x[0]]['opened'],-(R[x[0]]['last'] or 9999)));cur=None
    for i,s in v:
        o,l=R[i]['opened'],R[i]['last'] or 9999
        if cur is None: cur=[i,s,o,l]
        elif o<=cur[3]:
            dup+=km(*k)
            if l>cur[3]: cur[3]=l
        else: use[cur[0],cur[1],cur[2],cur[3]].append(k);cur=[i,s,o,l]
    use[tuple(cur)].append(k)
F=[];rows=[]
for (i,s,o,l),ks in use.items():
    r=R[i];m=linemerge([LineString(k) for k in ks]) if len(ks)>1 else LineString(ks[0])
    ge=[x for x in (m.geoms if isinstance(m,MultiLineString) else [m])]
    L=sum(km(a,b) for a,b in ks);ch=(l!=(r['last'] or 9999))
    p=dict(line=r['line'],section=r['name'],state=r['state'],opened=o,closed=None if l==9999 else l,opened_between=r['before'],last_recorded=None if ch else r['seen'],opened_date=r['open'],closed_date=('' if l==9999 else str(l)) if ch else r['close'],source=r['src'],note=r['note'].split('only=')[0].replace('winding','').replace('direct','').strip(),geometry_from={'GA':'Geoscience Australia','OSM':'OpenStreetMap','straight':'Straight between stations'}[s],km=round(L,2))
    for x in ge:
        q=x.simplify(.0005)
        c=[[round(a,4),round(b,4)] for a,b in q.coords];F.append((p,c,sum(km(a,b) for a,b in zip(c,c[1:]))))   # length as drawn
F=[f for f in F if f[2]>.05]
print('sections',len(R),'pieces',len(F),'km',round(sum(f[2] for f in F)),'overlap dropped',round(dup))
os.makedirs(B+'out',exist_ok=True)
json.dump({'type':'FeatureCollection','features':[{'type':'Feature','properties':{**p,'km':round(k,2)},'geometry':{'type':'LineString','coordinates':c}} for p,c,k in F]},open(B+'out/australia-railways.geojson','w'),separators=(',',':'))
json.dump([dict(o=p['opened'],b=p['opened_between'],l=p['closed'],s=p['last_recorded'],state=p['state'],name=p['line'],sec=p['section'],line=[[b,a] for a,b in c]) for p,c,k in F],open(B+'out/lines.json','w'))
KM=collections.Counter()
for p,c,k in F: KM[p['state'],p['geometry_from']]+=k
with open(B+'out/sections.csv','w',newline='') as fh:
    w=csv.writer(fh);w.writerow(['state','line','section','opened','closed','km_as_drawn','source_of_dates','note'])
    for r in R: w.writerow([r['state'],r['line'],r['name'],r['open'],r['close'],r['km'],('Wikipedia: ' if not re.search(r'\.net|\.com|BITRE|Technology',r['src']) else '')+r['src'],r['note'].split('only=')[0].replace('winding','').replace('direct','').strip()])
def at(y,s=None): return sum(k for p,c,k in F if p['opened']<=y and (p['closed'] is None or p['closed']>y or (p['last_recorded'] or 0)>=y) and (s is None or p['state']==s))
def gone(y): return sum(k for p,c,k in F if p['closed'] and p['closed']<=y)
print('year open closed');
for y in list(range(1855,2026,10))+[2026]: print(y,round(at(y)),round(gone(y)),end=' | ')
pk=max(range(1855,2027),key=at);print('\npeak',pk,round(at(pk)),'now',round(at(2026)))
with open(B+'out/coverage.csv','w',newline='') as fh:
    w=csv.writer(fh);w.writerow(['year','state','km_on_this_map','official_km','percent','official_scope'])
    for y in (1861,1871,1881,1891,1901,1911,1919,1942,1960,1977,1980,2026):
        o=off['miles'].get(str(y));o={k:v*1.609344 for k,v in o.items()} if o else off['km'][str(y)]
        sc='government lines only' if y in(1919,1960,1977,1980) else ('all operating heavy rail' if y==2026 else 'government and private lines open for general traffic');T=[0,0];ln=[]
        for s in S:
            a=at(y,s);T[0]+=a;T[1]+=o.get(s,0);w.writerow([y,s,round(a),round(o.get(s,0)),round(100*a/o[s]) if o.get(s) else '',sc]);ln.append(f'{s} {a:.0f}/{o.get(s,0):.0f}')
        w.writerow([y,'Australia',round(T[0]),round(T[1]),round(100*T[0]/T[1]),sc]);print(y,' '.join(ln),'| %.0f/%.0f %.0f%%'%(*T,100*T[0]/T[1]))
print({k:round(v) for k,v in KM.items()});g=collections.Counter()
for (s,m),v in KM.items(): g[m]+=v
print({k:round(v) for k,v in g.items()})
print('dated only between two years km',round(sum(k for p,c,k in F if p['opened_between'] or p['last_recorded'])),'year only', round(sum(k for p,c,k in F if len(p['opened_date'].replace('~',''))==4)))
