# Wikipedia articles on Australian railway lines (only dates and lengths, which are facts, are used). Waits as long as the API asks.
import urllib.request,urllib.parse,urllib.error,json,time,os
A='https://en.wikipedia.org/w/api.php?'
def api(**k):
    k.update(format='json',maxlag=5)
    for t in range(60):
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request(A+urllib.parse.urlencode(k),headers={'User-Agent':'rail-history-research/1.0'}),timeout=90))
            if 'error' in r: print(r['error'].get('info','')[:200],flush=True);time.sleep(10);continue
            time.sleep(3);return r
        except urllib.error.HTTPError as e: w=int(e.headers.get('retry-after') or 60)+2;print(e.code,'wait',w,flush=True);time.sleep(w)
        except Exception as e: print(e,flush=True);time.sleep(20)
out=json.load(open('wiki/articles.json')) if os.path.exists('wiki/articles.json') else {}
Q=[f'deepcat:"Railway lines in {s}"' for s in('Queensland','South Australia','Western Australia','Tasmania','the Northern Territory','Victoria (state)','New South Wales','Australia')]+[f'deepcat:"Closed railway lines in {s}"' for s in('Queensland','South Australia','Western Australia','Tasmania','Victoria (state)','New South Wales','Australia')]+['incategory:"Mining railways in Australia"','deepcat:"Rail transport in Tasmania" railway intitle:/[Rr]ailway|[Ll]ine|[Tt]ramway/','incategory:"Rail transport in Queensland"','incategory:"Rail transport in South Australia"','incategory:"Rail transport in Western Australia"','incategory:"History of rail transport in Australia"','incategory:"Railway lines opened in 1914" Australia']
for q in Q:
    c={};n=0
    while True:
        r=api(action='query',generator='search',gsrsearch=q,gsrlimit=50,gsrnamespace=0,prop='revisions|coordinates',rvprop='content|ids',rvslots='main',colimit=500,**c)
        for p in r.get('query',{}).get('pages',{}).values():
            if 'revisions' in p: n+=1;out[p['title']]=dict(rev=p['revisions'][0]['revid'],text=p['revisions'][0]['slots']['main']['*'],coord=p.get('coordinates'))
        if 'continue' in r: c=r['continue']
        else: break
    json.dump(out,open('wiki/articles.json','w'));print(q,n,len(out),flush=True)
print('DONE')
