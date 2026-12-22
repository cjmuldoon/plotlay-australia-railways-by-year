# Turn the sectional tables into lines: find each section's ends, walk the rail network between them, record source and length.
import json,glob,math,pickle,os,re,sys,itertools,urllib.request,urllib.parse,time,collections
import numpy as np
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','')
NAME=dict(NSW='New South Wales',VIC='Victoria',QLD='Queensland',SA='South Australia',WA='Western Australia',TAS='Tasmania',NT='Northern Territory',ACT='Australian Capital Territory')
BOX=dict(NSW=(140.9,-37.6,153.7,-28.1),VIC=(140.9,-39.3,150.1,-33.9),QLD=(137.9,-29.3,153.7,-10),SA=(128.9,-38.2,141.05,-25.9),WA=(112.8,-35.3,129.05,-13.5),TAS=(143.5,-43.8,148.6,-39.4),NT=(128.9,-26.05,138.1,-10.8),ACT=(148.7,-35.95,149.45,-35.1))
P,X,M=pickle.load(open(B+'raw/net.pkl','rb'));T=cKDTree(X)
def XY(lon,lat): return (lon*111.32*math.cos(math.radians(30)),lat*110.95)
def km(a,b): return math.hypot((b[1]-a[1])*110.95,(b[0]-a[0])*111.32*math.cos(math.radians((a[1]+b[1])/2)))
norm=lambda s:re.sub(r'[^a-z0-9]','',re.sub(r'\b(railway|station|platform|siding|junction rail|heritage)\b','',s.lower().replace('mount ','mt ').replace('saint ','st ')))
G=collections.defaultdict(list)
def add(n,c,k): G[norm(n)].append((round(c[0],5),round(c[1],5),k))
for f in json.load(open(B+'raw/ga-stations.geojson'))['features']:
    if f['geometry'] and f['properties']['name']: add(f['properties']['name'],f['geometry']['coordinates'],'station')
for n,v in json.load(open(B+'raw/wiki/articles.json')).items():
    if v.get('coord'):
        c=v['coord'][0]; st=bool(re.search('station',n)); add(re.sub(r',.*|\(.*','',n),(c['lon'],c['lat']),'station' if st else 'place')
    # places named with coordinates inside line articles
    for m in re.finditer(r'\[\[([^\]|]*?)(?:,[^\]|]*)?(?:\|([^\]]*))?\]\][^\n{]{0,40}\{\{[Cc]oord\|(-?[\d.]+)\|(-?[\d.]+)\|',v['text']): add(m.group(2) or m.group(1),(float(m.group(4)),float(m.group(3))),'station')
    for m in re.finditer(r'name=([A-Z][^|}]*?) (?:railway )?station',v['text']):
        seg=v['text'][max(0,m.start()-160):m.start()];q=re.findall(r'\{\{[Cc]oord\|(-?[\d.]+)\|(-?[\d.]+)\|',seg)
        if q: add(m.group(1),(float(q[-1][1]),float(q[-1][0])),'station')
for fn in glob.glob(B+'raw/osmp-*.json'):
    for e in json.load(open(fn))['elements']:
        t=e['tags'];c=e.get('center') or e
        if 'lon' in c: add(t['name'],(c['lon'],c['lat']),'station' if any('railway' in k for k in t) or t.get('historic') else 'place')
CF=B+'data/geocode-cache.json';C=json.load(open(CF)) if os.path.exists(CF) else {}
def nomi(n,s):
    k=n+'|'+s
    if k not in C:
        x0,y0,x1,y1=BOX[s];u='https://nominatim.openstreetmap.org/search?'+urllib.parse.urlencode(dict(q=f'{n}, {NAME[s]}, Australia',format='json',limit=5,countrycodes='au'))
        try: C[k]=[(float(r['lon']),float(r['lat']),r['type']) for r in json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'rail-history-research/1.0'}),timeout=40))]
        except Exception as e: print('nominatim',n,e);return []
        json.dump(C,open(CF,'w'));time.sleep(1.1)
    return [(a,b,'place') for a,b,_ in C[k]]
FIX=json.load(open(B+'data/place-fixes.json')) if os.path.exists(B+'data/place-fixes.json') else {}
def cands(n,s):
    if '@' in n: la,lo=n.split('@')[1].split(',');return [(float(lo),float(la),'fix')]
    if n+'|'+s in FIX: return [(*FIX[n+'|'+s],'fix')]
    x0,y0,x1,y1=BOX[s];r=[c for c in G.get(norm(n),[]) if x0<=c[0]<=x1 and y0<=c[1]<=y1]
    if not any(c[2]=='station' for c in r): r+=[c for c in nomi(n,s) if x0<=c[0]<=x1 and y0<=c[1]<=y1]
    out=[]
    for c in r:
        if all(km(c,o)>.5 for o in out): out.append(c)
    return out[:8]
def snap(c):
    d,i=T.query(XY(c[0],c[1]));return d,int(i)
def choose(ns,s):
    cs=[cands(n,s) for n in ns]
    if any(not c for c in cs): return None,[n for n,c in zip(ns,cs) if not c]
    best=None
    for combo in itertools.islice(itertools.product(*cs),4000):
        sc=sum(km(a,b) for a,b in zip(combo,combo[1:]))+sum(4*snap(c)[0]+(1 if c[2]=='place' else 0) for c in combo)
        if best is None or sc<best[0]: best=(sc,combo)
    return best[1],None
def reach(i,L):
    d,p=dijkstra(M,indices=i,limit=L,return_predecessors=True);return d,p
def back(p,i,j):
    q=[j]
    while q[-1]!=i: q.append(p[q[-1]])
    return q[::-1]
def walk(i,j):
    D=km(P[i],P[j]);d,p=reach(i,D*2.3+12)
    if np.isfinite(d[j]) and d[j]<=D*2.3+12: return [int(q) for q in back(p,i,j)]
    # the mapped track is broken: go as far as each side reaches and bridge the smallest gap
    d2,p2=reach(j,D*1.8+10);A=np.where(np.isfinite(d))[0];C=np.where(np.isfinite(d2))[0]
    A=A[::max(1,len(A)//60000)];C=C[::max(1,len(C)//60000)];TC=cKDTree(X[C]);g,k=TC.query(X[A]);c=d[A]+3*g+d2[C[k]];b=int(np.argmin(c))
    if g[b]>max(12,D*.75): return None
    return [int(q) for q in back(p,i,int(A[b]))]+[int(q) for q in back(p2,j,int(C[k[b]]))[::-1]]
_F=None
def named(rx,pts):
    # walk only the features that carry a name (two private railways can run side by side)
    global _F
    if _F is None:
        _F=[(f['properties']['name'] or '',c,0) for f in json.load(open(B+'raw/ga-lines.geojson'))['features'] if f['geometry'] for c in ([f['geometry']['coordinates']] if f['geometry']['type']=='LineString' else f['geometry']['coordinates'])]
        for fn in glob.glob(B+'raw/osm-AU*.json'):
            for e in json.load(open(fn))['elements']: _F.append((' '.join(str(e['tags'].get(k,'')) for k in('name','operator','old_name')),[(c['lon'],c['lat']) for c in e['geometry']],1))
    ids={};N=[];ed={}
    def nd(c,s):
        k=(round(c[0],4),round(c[1],4))
        if k not in ids: ids[k]=len(N);N.append((*k,s))
        return ids[k]
    bx=(min(c[0] for c in pts)-.6,min(c[1] for c in pts)-.6,max(c[0] for c in pts)+.6,max(c[1] for c in pts)+.6)
    for n,cs,s in _F:
        if not any(bx[0]<c[0]<bx[2] and bx[1]<c[1]<bx[3] for c in cs[::max(1,len(cs)//20)]+[cs[-1]]): continue
        if not re.search(rx.replace('/','|'),n,re.I) or (s==1 and rx.isupper()): continue
        q=[nd(c,s) for c in cs]
        for a,b in zip(q,q[1:]):
            if a!=b: ed[min(a,b),max(a,b)]=km(N[a],N[b])
    if not N: return None
    Y=np.array([XY(a,b) for a,b,_ in N]);dg=np.zeros(len(N),int)
    for a,b in ed: dg[a]+=1;dg[b]+=1
    T2=cKDTree(Y);le=np.where(dg<=1)[0];TL=cKDTree(Y[le])
    for a in le:
        for r in (1,5,30,80):
            for j in [int(le[q]) for q in TL.query_ball_point(Y[a],r)][:12]+[int(q) for q in T2.query(Y[a],6)[1] if q<len(N)]:
                if j!=a: ed.setdefault((min(int(a),j),max(int(a),j)),math.dist(Y[a],Y[j])*3+.2)
    from scipy.sparse import csr_matrix
    k=np.array(list(ed));v=np.array(list(ed.values()));M2=csr_matrix((np.r_[v,v],(np.r_[k[:,0],k[:,1]],np.r_[k[:,1],k[:,0]])),shape=(len(N),)*2)
    out=[]
    for a,b in zip(pts,pts[1:]):
        i=int(T2.query(XY(*a[:2]))[1]);j=int(T2.query(XY(*b[:2]))[1]);d,p=dijkstra(M2,indices=i,return_predecessors=True)
        if not np.isfinite(d[j]): return None
        w=back(p,i,j);out+=w if not out else w[1:]
    return [[N[q][0],N[q][1],N[q][2]] for q in out]
def parse(s):
    for ln in open(B+f'data/sections-source/{s}.txt'):
        ln=ln.strip()
        if not ln or ln[0]=='#': continue
        f=[x.strip() for x in ln.split('|')]+['']*7
        yield dict(state=s,line=f[0],via=[x.strip() for x in f[1].split('>')],open=f[2],close=f[3],src=f[4],note=f[5])
def clean(n): return n.split('@')[0]
def run(s):
    out=[];bad=[]
    RF=B+f'data/routes-{s}.json';R=json.load(open(RF)) if os.path.exists(RF) else {}
    for r in parse(s):
        pts,miss=choose(r['via'],s);r['via']=[clean(x) for x in r['via']];r['name']=' to '.join([r['via'][0],r['via'][-1]])
        if miss: bad.append((r['line'],r['name'],'no place',miss));continue
        sn=[snap(c) for c in pts];D=sum(km(a,b) for a,b in zip(pts,pts[1:]));mode='';g=None
        mm=re.search(r'only=(.+)',r['note'])
        if mm: g=named(mm.group(1).strip(),pts);sn=[(0,0)]*len(pts)
        elif 'direct' not in r['note']:
            key=json.dumps([i for _,i in sn])
            if key not in R:
                q=[]
                for (_,a),(_,b) in zip(sn,sn[1:]):
                    w=walk(a,b)
                    if w is None: q=None;break
                    q+=w if not q else w[1:]
                R[key]=[[round(float(P[k][0]),4),round(float(P[k][1]),4),int(P[k][2])] for k in q] if q else None
            g=R[key]
        L=sum(km(a,b) for a,b in zip(g,g[1:])) if g else 0
        if not g or ((L>max(D*2.4,D+12)) and 'winding' not in r['note']) or max(x for x,_ in sn)>6:
            if 'direct' not in r['note']: bad.append((r['line'],r['name'],f"DIRECT: km {L:.0f} straight {D:.0f} snap {[round(x,1) for x,_ in sn]}"))
            g=[[c[0],c[1],3] for c in pts];L=D;mode='direct'
        osm=sum(km(a,b) for a,b in zip(g,g[1:]) if a[2]==1 or b[2]==1)
        r.update(km=round(L,1),osm=round(osm/max(L,.01),2),snap=[round(x,1) for x,_ in sn],ratio=round(L/max(D,.1),2),g=g,pts=[c[:2] for c in pts],mode=mode);out.append(r)
        if mode=='' and (max(r['snap'])>2.5 or r['ratio']>1.8): bad.append((r['line'],r['name'],f"km {L:.0f} straight {D:.0f} snap {r['snap']}"))
    json.dump(R,open(RF,'w'));json.dump(out,open(B+f'data/built-{s}.json','w'));print(s,len(out),'sections',round(sum(r['km'] for r in out)),'km, drawn straight',round(sum(r['km'] for r in out if r['mode'])),'; check:')
    for b in bad: print('  ',*b)
if __name__=='__main__':
    for s in sys.argv[1:]: run(s)
