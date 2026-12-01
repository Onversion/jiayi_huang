from pathlib import Path
import os,json,yaml,requests,hashlib,datetime,calendar
import feedparser
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parent
path=ROOT/'data/updates.json'
items={(x['scholar'],x['key']):x for x in json.loads(path.read_text(encoding='utf-8'))}
key=os.environ.get('OPENALEX_API_KEY','')
def safe(url):
    return url if url and urlparse(url).scheme in ('http','https') else ''
def add(s,k,title,date,url,kind,summary='',**meta):
    if not title or not safe(url): return
    idx=(s['id'],k)
    items[idx]={'scholar':s['id'],'key':k,'title':title,'date':date,'url':url,'kind':kind,'summary':summary,**meta}
def topic_meta(w):
    # OpenAlex classification, used by build.py's topic filter (config/topic_filter.yml)
    tops=w.get('topics') or []
    return {'topics':[t['id'].rstrip('/').split('/')[-1] for t in tops],
            'subfields':sorted({t['subfield']['display_name'] for t in tops if t.get('subfield')}),
            'keywords':[k['display_name'] for k in w.get('keywords') or []]}
errors=[]
for s in yaml.safe_load((ROOT/'config/scholars.yml').read_text(encoding='utf-8')) or []:
    if s.get('openalex'):
        try:
            if not key: raise ValueError('OPENALEX_API_KEY missing')
            aid=s['openalex'].rstrip('/').split('/')[-1]
            r=requests.get('https://api.openalex.org/works',params={'api_key':key,'filter':f'author.id:{aid}','sort':'publication_date:desc','per_page':50},timeout=40); r.raise_for_status()
            for w in r.json()['results']:
                inv=w.get('abstract_inverted_index') or {}; words=sorted((pos,word) for word,positions in inv.items() for pos in positions)
                add(s,w['id'],w.get('title'),w.get('publication_date') or '',w.get('doi') or w['id'],'Publication',' '.join(word for _,word in words),**topic_meta(w))
        except Exception as e: errors.append(f"{s['id']} OpenAlex: {type(e).__name__}")
    for url in s.get('rss',[]):
        try:
            r=requests.get(url,timeout=30); r.raise_for_status(); feed=feedparser.parse(r.content)
            if feed.bozo and not feed.entries: raise ValueError('Invalid feed')
            for e in feed.entries:
                link=e.get('link',''); stamp=e.get('published_parsed') or e.get('updated_parsed'); date=datetime.datetime.fromtimestamp(calendar.timegm(stamp),datetime.timezone.utc).date().isoformat() if stamp else ''
                add(s,'rss:'+hashlib.sha256((link or e.get('id','')).encode()).hexdigest(),e.get('title'),date,link,'Lab News')
        except Exception as e: errors.append(f"{s['id']} RSS: {type(e).__name__}")
path.write_text(json.dumps(list(items.values()),ensure_ascii=False,indent=2),encoding='utf-8')
if errors:
    print('\n'.join(errors)); raise SystemExit(1)
