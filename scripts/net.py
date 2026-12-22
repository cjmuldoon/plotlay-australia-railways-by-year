# The rail geometry network: Geoscience Australia rail lines (CC BY 4.0) first, OpenStreetMap closed and open lines (ODbL) where GA has none.
# Vertices snap to about 11 m so double tracks collapse. route(a,b) walks it.
import json,glob,math,pickle,os,re,numpy as np
import warnings;warnings.filterwarnings('ignore')
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','')
ST=dict(NSW=1,VIC=2,QLD=3,SA=4,WA=5,TAS=6,NT=7,ACT=8)
def xy(lon,lat): return (lon*111.32*math.cos(math.radians(28)),lat*111.0)   # rough plane for neighbour searches only
def km(a,b):
    return math.hypot((b[1]-a[1])*110.95,(b[0]-a[0])*111.32*math.cos(math.radians((a[1]+b[1])/2)))
def build():
    idx={};P=[];E={}
    def node(c,src):
        k=(round(c[0],4),round(c[1],4),src)
        if k not in idx: idx[k]=len(P);P.append((k[0],k[1],src))
        return idx[k]
    def line(cs,src,w):
        prev=None
        for c in cs:
            n=node(c,src)
            if prev is not None and n!=prev:
                e=(min(n,prev),max(n,prev));d=km(P[n],P[prev])*w
                if e not in E or E[e]>d: E[e]=d
            prev=n
    for f in json.load(open(B+'raw/ga-lines.geojson'))['features']:
        g=f['geometry'];p=f['properties']
        if not g: continue
        w={90015:1,90016:1.4,90017:1.6}.get(p['featuresubtype'],1.2)
        for cs in ([g['coordinates']] if g['type']=='LineString' else g['coordinates']): line(cs,0,w)
    for fn in sorted(glob.glob(B+'raw/osm-AU*.json')):
        for el in json.load(open(fn))['elements']:
            t=el['tags'];r=t.get('railway','')
            if r in('proposed','construction','platform') and not any(k.endswith(':railway') and k.split(':')[0] in('abandoned','disused','razed','dismantled','demolished') for k in t): continue
            line([(c['lon'],c['lat']) for c in el['geometry']],1,1.08*(1.3 if t.get('service') else 1))
    P=np.array(P);n=len(P);deg=np.zeros(n,int)
    for a,b in E: deg[a]+=1;deg[b]+=1
    X=np.c_[P[:,0]*111.32*math.cos(math.radians(30)),P[:,1]*110.95]
    T=cKDTree(X);g=np.where(P[:,2]==0)[0];o=np.where(P[:,2]==1)[0];Tg=cKDTree(X[g])
    # OSM meets GA within 30 m
    d,i=Tg.query(X[o],distance_upper_bound=.03)
    for a,dd,j in zip(o,d,i):
        if np.isfinite(dd): e=(min(a,g[j]),max(a,g[j]));E.setdefault(e,dd*1.5+.01)
    # loose ends join other track near by: up to 400 m cheaply, up to 4 km at a high price (reported as a gap)
    le=np.where(deg==1)[0];Tl=cKDTree(X[le])
    for a in le:
        for dd,j in zip(*T.query(X[a],8)):
            j=int(j)
            if j!=a and dd<.4: E.setdefault((min(a,j),max(a,j)),dd*3+.15)
        for dd,q in zip(*Tl.query(X[a],6)):
            if not np.isfinite(dd): continue
            j=int(le[int(q)])
            if j!=a and dd<4: E.setdefault((min(a,j),max(a,j)),dd*4+.3)
        # one long reach to track beyond 400 m that is not its own
        for r in (1.2,3):
            c=[int(q) for q in T.query_ball_point(X[a],r)]
            c=[q for q in c if math.dist(X[a],X[q])>.4*r]
            if c:
                c.sort(key=lambda q:math.dist(X[a],X[q]));
                for q in c[::max(1,len(c)//6)][:7]: E.setdefault((min(int(a),q),max(int(a),q)),math.dist(X[a],X[q])*4+.3)
    k=np.array(list(E.keys()));v=np.array(list(E.values()))
    M=csr_matrix((np.r_[v,v],(np.r_[k[:,0],k[:,1]],np.r_[k[:,1],k[:,0]])),shape=(n,n))
    pickle.dump((P,X,M),open(B+'raw/net.pkl','wb'));print('nodes',n,'edges',len(v))
if __name__=='__main__': build()
