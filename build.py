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
def render(path,template,**kw):
    dest=OUT/path; dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(env.get_template(template).render(profile=profile,scholars=scholars,lookup=lookup,**kw),encoding='utf-8')
render('index.html','home.html',base='./',page='home')
render('scholars/index.html','scholars.html',base='../',page='scholars')
# The same paper can be fetched once per followed co-author: show it once on the Research page, listing every followed author.
feed,seen=[],{}
for u in updates:
    if u['key'] in seen: seen[u['key']]['scholars'].append(u['scholar']); continue
    seen[u['key']]=dict(u,scholars=[u['scholar']]); feed.append(seen[u['key']])
render('feed/index.html','feed.html',base='../',page='feed',updates=feed,books=books,topic_label=topic_filter.get('label') if topic_filter.get('enabled') else '')
for s in scholars:
    render(f"scholars/{s['id']}/index.html",'detail.html',base='../../',page='scholars',s=s,updates=[u for u in updates if u['scholar']==s['id']])
(OUT/'.nojekyll').touch()
