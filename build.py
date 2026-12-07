from pathlib import Path
import json, shutil, yaml, re
from jinja2 import Environment, FileSystemLoader, select_autoescape
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'site'
profile=yaml.safe_load((ROOT/'config/profile.yml').read_text(encoding='utf-8'))
scholars=yaml.safe_load((ROOT/'config/scholars.yml').read_text(encoding='utf-8')) or []
books_file=ROOT/'config/books.yml'
books=yaml.safe_load(books_file.read_text(encoding='utf-8')) or [] if books_file.exists() else []
ids=[s['id'] for s in scholars]
assert len(ids)==len(set(ids)) and all(re.fullmatch(r'[a-z0-9-]+',i) for i in ids), 'Invalid or duplicate scholar id'
tf_file=ROOT/'config/topic_filter.yml'
topic_filter=(yaml.safe_load(tf_file.read_text(encoding='utf-8')) or {}) if tf_file.exists() else {}
def relevant(u):
    """Keep a publication if it matches the topic filter (see config/topic_filter.yml). Lab News is never filtered."""
    if not topic_filter.get('enabled') or u.get('kind')!='Publication': return True
    subs={s.lower() for s in topic_filter.get('subfields') or []}
    if subs & {s.lower() for s in u.get('subfields') or []}: return True
    if set(topic_filter.get('topics') or []) & set(u.get('topics') or []): return True
    text=' '.join([u.get('title') or '']+list(u.get('keywords') or [])).lower()
    return any(t.lower() in text for t in topic_filter.get('terms') or [])
updates=json.loads((ROOT/'data/updates.json').read_text(encoding='utf-8'))
updates=sorted([u for u in updates if u['scholar'] in ids and relevant(u)],key=lambda u:u.get('date',''),reverse=True)
lookup={s['id']:s for s in scholars}
env=Environment(loader=FileSystemLoader(ROOT/'templates'),autoescape=select_autoescape(['html']))
if OUT.exists(): shutil.rmtree(OUT)
OUT.mkdir(); shutil.copytree(ROOT/'assets',OUT/'assets')
# Visitor globe points (country coordinates only, no counts) from visitors.py.
vis=ROOT/'data/visitors.json'
(OUT/'visitors.json').write_text(vis.read_text(encoding='utf-8') if vis.exists() else '{"points":[]}',encoding='utf-8')
def render(path,template,**kw):
    dest=OUT/path; dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(env.get_template(template).render(profile=profile,scholars=scholars,lookup=lookup,**kw),encoding='utf-8')
render('index.html','home.html',base='./',page='home')
render('scholars/index.html','scholars.html',base='../',page='scholars')
# Research page: the newest `per_scholar` relevant publications of each followed scholar (0 = all of them).
# The same paper can be fetched once per followed co-author: show it once, listing every followed author.
per_scholar=int(topic_filter.get('per_scholar') or 0)
picked=[]
for s in scholars:
    pubs=[u for u in updates if u['scholar']==s['id'] and u.get('kind')=='Publication']
    picked+=pubs[:per_scholar] if per_scholar else pubs
picked+=[u for u in updates if u.get('kind')!='Publication']   # Lab News is never limited
feed,seen=[],{}
for u in sorted(picked,key=lambda u:u.get('date',''),reverse=True):
    if u['key'] in seen:
        if u['scholar'] not in seen[u['key']]['scholars']: seen[u['key']]['scholars'].append(u['scholar'])
        continue
    seen[u['key']]=dict(u,scholars=[u['scholar']]); feed.append(seen[u['key']])
# A followed co-author of a picked paper is listed on it too (even if it was not their own pick).
for u in updates:
    if u['key'] in seen and u['scholar'] not in seen[u['key']]['scholars']: seen[u['key']]['scholars'].append(u['scholar'])
# Weekly AI research trends (trends.py -> data/trends.json, config/ai_trends.yml).
def load_trends():
    tc_file=ROOT/'config/ai_trends.yml'; td_file=ROOT/'data/trends.json'
    tc=(yaml.safe_load(tc_file.read_text(encoding='utf-8')) or {}) if tc_file.exists() else {}
    if not tc.get('enabled') or not td_file.exists(): return None
    weeks=json.loads(td_file.read_text(encoding='utf-8')).get('weeks') or []
    if not weeks: return None
    last,prev=weeks[-1],(weeks[-2] if len(weeks)>1 else None)
    rows=sorted(last['themes'].items(),key=lambda kv:-kv[1]['share'])[:int(tc.get('top_themes') or 10)]
    top=rows[0][1]['share'] or 1
    out=[]
    for name,v in rows:
        hist=[w['themes'].get(name,{}).get('share',0) for w in weeks]
        hi=max(hist) or 1; n=len(hist)
        pts=' '.join(f"{(i*60/(n-1)) if n>1 else 30:.1f},{18-16*h/hi:.1f}" for i,h in enumerate(hist))
        delta=round(100*(v['share']-prev['themes'].get(name,{}).get('share',0)),1) if prev else None
        out.append(dict(name=name,papers=v['papers'],share=round(100*v['share']),bar=round(100*v['share']/top),delta=delta,spark=pts))
    return dict(week=last,themes=out,n_weeks=len(weeks))
trends=load_trends()
render('feed/index.html','feed.html',base='../',page='feed',updates=feed,books=books,trends=trends,topic_label=topic_filter.get('label') if topic_filter.get('enabled') else '')
for s in scholars:
    render(f"scholars/{s['id']}/index.html",'detail.html',base='../../',page='scholars',s=s,updates=[u for u in updates if u['scholar']==s['id']])
(OUT/'.nojekyll').touch()
