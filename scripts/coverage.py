import json,math,os,re,collections,sys
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','')
off=json.load(open(B+'data/official.json'));S=['NSW','VIC','QLD','SA','WA','TAS','NT','ACT']
km=lambda a,b:math.hypot((b[1]-a[1])*110.95,(b[0]-a[0])*111.32*math.cos(math.radians((a[1]+b[1])/2)))
yr=lambda s:int(re.sub(r'[~?]','',(s or '').split('..')[-1])[:4]) if re.search(r'\d{4}',s or '') else None
def load():
    R=[]
    for s in S:
        p=B+f'data/built-{s}.json'
        if os.path.exists(p): R+=json.load(open(p))
    return R
if __name__=='__main__':
    R=load();E=collections.defaultdict(list)
    for r in R:
        o,c=yr(r['open']),yr(r['close'])
        if '?' in r['open'] and not re.search(r'\d',r['open']): continue
        for a,b in zip(r['g'],r['g'][1:]):
            k=(r['state'],tuple(sorted((tuple(a[:2]),tuple(b[:2])))));E[k].append((o,c or 9999))
    out={}
    for y in (1855,1861,1871,1881,1891,1901,1911,1919,1942,1960,1977,1980,2026):
        K=collections.Counter()
        for (s,(a,b)),v in E.items():
            if any(o<=y and (c>y if y<2026 else c==9999) for o,c in v): K[s]+=km(a,b)
        o=off['miles'].get(str(y));o={k:v*1.609344 for k,v in o.items()} if o else off['km'][str(y)]
        out[y]={s:(round(K[s]),round(o.get(s,0))) for s in S}
        print(y,' '.join(f"{s} {K[s]:.0f}/{o.get(s,0):.0f}" for s in S),'| AU %.0f/%.0f = %.0f%%'%(sum(K.values()),sum(o.values()),100*sum(K.values())/sum(o.values())))
    json.dump(out,open(B+'data/coverage.json','w'))
