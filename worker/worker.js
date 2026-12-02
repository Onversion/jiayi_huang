// Cloudflare Worker: live visitor countries for the homepage globe.
//
// Returns {"countries": ["CN", "US", ...]} -- the ISO codes of countries with
// at least one visit, and nothing else. Visit counts never leave this Worker,
// so detailed stats stay in the login-only GoatCounter dashboard.
//
// Settings (Worker > Settings > Variables and Secrets):
//   GOATCOUNTER_SITE     text    GoatCounter site code, e.g. jiayi-huang
//   GOATCOUNTER_SINCE    text    count from this date, e.g. 2026-12-01
//   ALLOWED_ORIGIN       text    https://onversion.github.io
//   GOATCOUNTER_API_KEY  secret  GoatCounter API token ("Read statistics" only)
//
// Results are cached in memory for 60 s, so GoatCounter is asked at most about
// once a minute per Worker instance however many people open the page.

const TTL_MS = 60 * 1000;
let cached = null;   // {time, body}

async function fetchCountries(env) {
  const end = new Date();
  end.setUTCMinutes(0, 0, 0);   // GoatCounter wants hour-rounded times
  end.setUTCHours(end.getUTCHours() + 1);   // include the current hour
  const since = env.GOATCOUNTER_SINCE || '2026-12-01';
  const codes = new Set();
  for (let offset = 0, page = 0; page < 20; page++) {
    const url = new URL(`https://${env.GOATCOUNTER_SITE}.goatcounter.com/api/v0/stats/locations`);
    url.searchParams.set('start', `${since}T00:00:00Z`);
    url.searchParams.set('end', end.toISOString().replace(/\.\d{3}Z$/, 'Z'));
    url.searchParams.set('limit', '100');
    url.searchParams.set('offset', String(offset));
    const r = await fetch(url, {
      headers: {Authorization: `Bearer ${env.GOATCOUNTER_API_KEY}`, 'Content-Type': 'application/json'},
    });
    if (!r.ok) throw new Error(`GoatCounter ${r.status}`);
    const body = await r.json();
    const stats = body.stats || [];
    for (const s of stats) {
      const code = String(s.id || '').split('-')[0].toUpperCase();   // "US-CA" -> "US"
      if (/^[A-Z]{2}$/.test(code) && (s.count ?? 1) > 0) codes.add(code);
    }
    if (!body.more || !stats.length) break;
    offset += stats.length;
  }
  return [...codes].sort();
}

export default {
  async fetch(request, env) {
    const cors = {
      'Access-Control-Allow-Origin': env.ALLOWED_ORIGIN || '*',
      'Access-Control-Allow-Methods': 'GET, OPTIONS',
      Vary: 'Origin',
    };
    if (request.method === 'OPTIONS') return new Response(null, {status: 204, headers: cors});
    if (request.method !== 'GET') return new Response('Method not allowed', {status: 405, headers: cors});

    const now = Date.now();
    if (!cached || now - cached.time > TTL_MS) {
      try {
        cached = {time: now, body: JSON.stringify({countries: await fetchCountries(env)})};
      } catch (e) {
        // Serve the last good answer if there is one; otherwise report failure
        // (the page then falls back to the visitors.json built by Actions).
        if (!cached) {
          return new Response(JSON.stringify({error: 'unavailable'}), {
            status: 502, headers: {...cors, 'Content-Type': 'application/json'},
          });
        }
        cached = {time: now, body: cached.body};   // back off for another minute

      }
    }
    return new Response(cached.body, {
      headers: {...cors, 'Content-Type': 'application/json', 'Cache-Control': 'public, max-age=60'},
    });
  },
};
