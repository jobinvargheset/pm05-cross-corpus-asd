"""Documented literature search for PM-05 Section 2 (13 Dec 2026). OpenAlex title+abstract search and arXiv abstract search; saves all hits."""
import urllib.request,urllib.parse,json,re,time,csv,os
import xml.etree.ElementTree as ET
H=os.path.dirname(os.path.abspath(__file__));hits={};log=[]
def get(u):
    for k in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'literature-search/1.0'}),timeout=60).read()
        except Exception as e: err=e;time.sleep(5*(k+1))
    print('FAILED',u[:120],err);return None
def add(t,y,d,ab,src):
    k=re.sub(r'\W+','',t.lower());h=hits.setdefault(k,dict(title=t,year=y,id=d,abstract=ab or '',src=set()));h['src'].add(src)
    if len(ab or '')>len(h['abstract']): h['abstract']=ab
OA=['"anomalous sound detection" AND ("cross-dataset" OR "cross-corpus" OR "cross-domain" OR "another dataset" OR "unseen machine" OR "zero-shot")',
    '("anomalous sound" OR "machine sound" OR "acoustic anomaly") AND MIMII AND (transfer OR generalization OR generalisation OR "unseen machine")',
    '"MIMII DG" AND (MIMII OR ToyADMOS) AND (transfer OR "domain shift")']
for i,q in enumerate(OA,1):
    n=0;cur='*';tot=None
    while cur:
        b=get('https://api.openalex.org/works?'+urllib.parse.urlencode({'filter':'title_and_abstract.search:'+q,'per-page':200,'cursor':cur,'select':'title,publication_year,doi,id,abstract_inverted_index'}))
        if b is None: break
        j=json.loads(b);tot=j['meta']['count'];cur=j['meta'].get('next_cursor') if j['results'] else None
        for w in j['results']:
            a=w.get('abstract_inverted_index') or {};p=sorted((x,k) for k,v in a.items() for x in v)
            if w['title']: add(w['title'],w['publication_year'],w['doi'] or w['id'],' '.join(k for _,k in p),f'OA{i}');n+=1
    log.append(('OpenAlex',q,tot,n))
AX=['abs:"anomalous sound detection"','abs:MIMII','abs:"machine sound" AND abs:anomaly']
for i,q in enumerate(AX,1):
    b=get('https://export.arxiv.org/api/query?'+urllib.parse.urlencode({'search_query':q,'max_results':400,'sortBy':'submittedDate'}));n=0;tot=None
    if b:
        r=ET.fromstring(b);N={'a':'http://www.w3.org/2005/Atom','o':'http://a9.com/-/spec/opensearch/1.1/'};tot=int(r.find('o:totalResults',N).text)
        for e in r.findall('a:entry',N): add(' '.join(e.find('a:title',N).text.split()),e.find('a:published',N).text[:4],e.find('a:id',N).text,' '.join(e.find('a:summary',N).text.split()),f'AX{i}');n+=1
    log.append(('arXiv',q,tot,n));time.sleep(4)
for l in log: print(l)
pat=re.compile(r'cross[- ](data|corp|domain|machine)|unseen (machine|data|domain)|another (data|corp)|other data ?set|different data ?set|zero[- ]shot|transferab|leave[- ]one|held[- ]out machine|without (any )?(target|normal)|generali[sz]\w* (to|across) (other|new|unseen|different)|trained on \w+ (and|but) (tested|evaluated)',re.I)
R=[]
for h in hits.values():
    x=h['title']+' '+h['abstract'];m=sorted({q.group(0).lower() for q in pat.finditer(x)});R.append([h['year'],h['title'],h['id'],'/'.join(sorted(h['src'])),'; '.join(m),h['abstract']])
R.sort(key=lambda r:(-len(r[4]),str(r[0])));csv.writer(open(H+'/search_hits_2026-12-13.csv','w',encoding='utf-8',newline='')).writerows([['year','title','id','query','screen_terms','abstract']]+R)
S=[r for r in R if r[4] and re.search(r'sound|acoust|audio',r[1]+r[5],re.I)];print('unique',len(R),'screened in',len(S))
for r in S: print(r[0],'|',r[1][:120],'|',r[2],'|',r[4][:80])
