"""Fetch visitor countries from GoatCounter for the homepage globe.

Writes data/visitors.json with only the coordinates of countries that have
had visitors -- no visit counts, so nothing about traffic volume is published.
The detailed numbers stay in the (login-protected) GoatCounter dashboard.

Needs the GOATCOUNTER_API_KEY environment variable (a GoatCounter API token
with the "Read statistics" permission). If it is missing or the API fails,
the points already published on the live site are reused, so a hiccup never
empties the globe.
"""
import json, os, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests
import yaml

ROOT = Path(__file__).parent
OUT = ROOT / 'data/visitors.json'
profile = yaml.safe_load((ROOT / 'config/profile.yml').read_text(encoding='utf-8'))
site = profile.get('goatcounter')
since = str(profile.get('goatcounter_since') or '2026-12-01')
live_url = profile.get('site_url', '').rstrip('/') + '/visitors.json'
centroids = json.loads((ROOT / 'assets/country_centroids.json').read_text(encoding='utf-8'))


def fetch_countries(token):
    """Return the set of ISO country codes with at least one visit."""
    api = f'https://{site}.goatcounter.com/api/v0/stats/locations'
    # Hour-rounded, and one hour ahead so the current hour's visits count.
    end = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
    params = {'start': f'{since}T00:00:00Z', 'end': end.strftime('%Y-%m-%dT%H:%M:%SZ'), 'limit': 100}
    headers = {'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'}
    codes, offset = set(), 0
    while True:
        r = requests.get(api, params={**params, 'offset': offset}, headers=headers, timeout=30)
        r.raise_for_status()
        body = r.json()
        stats = body.get('stats') or []
        for s in stats:
            code = (s.get('id') or '').split('-')[0].upper()  # "US-CA" -> "US"
            if code and s.get('count', 1) > 0:
                codes.add(code)
        if not body.get('more') or not stats:
            return codes
        offset += len(stats)


def previous_points():
    """Points currently published on the live site (fallback)."""
    try:
        r = requests.get(live_url, timeout=30)
        r.raise_for_status()
        return r.json().get('points', [])
    except Exception as e:
        print(f'visitors: could not read live points ({e})', file=sys.stderr)
        return []


def main():
    token = os.environ.get('GOATCOUNTER_API_KEY')
    points = None
    if site and token:
        try:
            codes = fetch_countries(token)
            unknown = sorted(c for c in codes if c not in centroids)
            if unknown:
                print(f'visitors: no coordinates for {unknown}', file=sys.stderr)
            # [lng, lat] pairs, sorted so the file only changes when countries do.
            points = sorted([centroids[c][1], centroids[c][0]] for c in codes if c in centroids)
            print(f'visitors: {len(points)} countries')
        except Exception as e:
            print(f'visitors: GoatCounter request failed ({e}); keeping live points', file=sys.stderr)
    else:
        print('visitors: goatcounter / GOATCOUNTER_API_KEY not set; keeping live points', file=sys.stderr)
    if points is None:
        points = previous_points()
    OUT.write_text(json.dumps({'points': points}, separators=(',', ':')), encoding='utf-8')


if __name__ == '__main__':
    main()
