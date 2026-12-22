import json,sys,urllib.parse
src=open('../scripts/get_wiki.py').read().split('Q=[')[0];exec(src)
T=[t.strip() for t in open(sys.argv[1]) if t.strip()]
T=[t for t in T if t not in out]
for i in range(0,len(T),40):
    r=api(action='query',redirects=1,prop='revisions|coordinates',rvprop='content|ids',rvslots='main',titles='|'.join(T[i:i+40]),colimit=500)
    for p in r['query']['pages'].values():
        if 'revisions' in p: out[p['title']]=dict(rev=p['revisions'][0]['revid'],text=p['revisions'][0]['slots']['main']['*'],coord=p.get('coordinates'))
        else: print('missing',p.get('title'))
    print([ (x['from'],x['to']) for x in r['query'].get('redirects',[])],flush=True)
json.dump(out,open('wiki/articles.json','w'));print('DONE2',len(out))
