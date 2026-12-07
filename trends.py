"""Weekly AI research trends for the Research page.

Fetches the Hugging Face Daily Papers of the last `weeks_kept` complete ISO weeks
(Mon-Sun), scores the themes in config/ai_trends.yml and writes data/trends.json.
No API key is needed. On failure the existing data/trends.json is kept and the
script exits 1 (the workflow step is continue-on-error, so the site still builds).
"""
from pathlib import Path
import datetime, json, re, time
import requests, yaml

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'data/trends.json'
cfg = yaml.safe_load((ROOT / 'config/ai_trends.yml').read_text(encoding='utf-8')) or {}
API = 'https://huggingface.co/api/daily_papers'


def pattern(term):
    # A term matches at the start of a word ("calibrat" -> "calibration"); short
    # terms must be a whole word, optionally plural ("rag" does not match "average").
    t = re.escape(term.lower().strip())
    return rf'\b{t}s?\b' if len(term.strip()) <= 4 else rf'\b{t}'


themes = [(t['name'], re.compile('|'.join(pattern(x) for x in t['terms']))) for t in cfg.get('themes') or []]


def fetch_week(week):
    """All daily papers submitted in ISO week `week` (e.g. '2026-W49'), 100 per page."""
    papers, page = {}, 0
    while True:
        for attempt in range(3):
            try:
                r = requests.get(API, params={'week': week, 'limit': 100, 'p': page}, timeout=60)
                r.raise_for_status(); batch = r.json(); break
            except Exception:
                if attempt == 2: raise
                time.sleep(5 * (attempt + 1))
        for x in batch:
            p = x.get('paper') or {}
            if p.get('id') and p.get('title'): papers[p['id']] = p
        if len(batch) < 100 or page >= 20: return list(papers.values())
        page += 1


def score(papers):
    stats = {name: {'papers': 0, 'heat': 0} for name, _ in themes}
    for p in papers:
        text = ' '.join([p.get('title') or ''] + list(p.get('ai_keywords') or [])).lower()   # abstracts match too broadly
        for name, rx in themes:
            if rx.search(text):
                stats[name]['papers'] += 1
                stats[name]['heat'] += 1 + int(p.get('upvotes') or 0)
    return stats


def main():
    today = datetime.date.today()
    last_monday = today - datetime.timedelta(days=today.weekday() + 7)   # start of the last complete week
    weeks = []
    for i in range(int(cfg.get('weeks_kept') or 12) - 1, -1, -1):
        start = last_monday - datetime.timedelta(weeks=i)
        y, w, _ = start.isocalendar()
        week = f'{y}-W{w:02d}'
        papers = fetch_week(week)
        total = sum(1 + int(p.get('upvotes') or 0) for p in papers) or 1
        entry = {'week': week, 'start': start.isoformat(), 'end': (start + datetime.timedelta(days=6)).isoformat(),
                 'papers': len(papers), 'themes': {k: dict(v, share=round(v['heat'] / total, 4)) for k, v in score(papers).items()}}
        if i == 0:
            top = sorted(papers, key=lambda p: int(p.get('upvotes') or 0), reverse=True)[:int(cfg.get('top_papers') or 8)]
            entry['top_papers'] = [{'id': p['id'], 'title': ' '.join(p['title'].split()), 'upvotes': int(p.get('upvotes') or 0),
                                    'authors': [a.get('name') for a in p.get('authors') or [] if a.get('name')][:4],
                                    'n_authors': len(p.get('authors') or []),
                                    'github': p.get('githubRepo') or ''} for p in top]
        weeks.append(entry)
        print(week, len(papers), 'papers')
    OUT.write_text(json.dumps({'generated': today.isoformat(), 'source': 'Hugging Face Daily Papers', 'weeks': weeks},
                              ensure_ascii=False, indent=1), encoding='utf-8')


if __name__ == '__main__':
    if not cfg.get('enabled', True): raise SystemExit(0)
    try:
        main()
    except Exception as e:
        print(f'trends: {type(e).__name__}: {e} (keeping the previous data/trends.json)'); raise SystemExit(1)
