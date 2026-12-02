// Rotating visitor globe. Land outlines come from assets/land-110m.json
// (world-atlas, Natural Earth). Visitor countries come live from the
// Cloudflare Worker in worker/ (data-api), refreshed every minute; if it is
// unavailable, from visitors.json, which visitors.py builds in Actions.
// Neither source carries visit counts.
(function () {
  var canvas = document.getElementById('visitor-globe');
  if (!canvas || !window.d3 || !window.topojson) return;
  var base = canvas.getAttribute('data-base') || './';
  var api = canvas.getAttribute('data-api') || '';
  var REFRESH_MS = 60 * 1000;
  var size = canvas.clientWidth || 200;
  var dpr = window.devicePixelRatio || 1;
  canvas.width = size * dpr;
  canvas.height = size * dpr;
  var ctx = canvas.getContext('2d');
  ctx.scale(dpr, dpr);

  // Layout inside the square canvas: globe slightly above centre, room
  // around it for the halo and a soft shadow underneath.
  var R = size * 0.40, CX = size / 2, CY = size * 0.45;
  var projection = d3.geoOrthographic().scale(R).translate([CX, CY]).clipAngle(90);
  var path = d3.geoPath(projection, ctx);
  var graticule = d3.geoGraticule10();
  var land = null, points = [], centroids = {};
  var rotation = [-100, -20];   // start over East Asia, tilted slightly
  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var now = 0;   // animation clock (ms), drives the point pulse

  function radial(x0, y0, r0, x1, y1, r1, stops) {
    var g = ctx.createRadialGradient(x0, y0, r0, x1, y1, r1);
    stops.forEach(function (s) { g.addColorStop(s[0], s[1]); });
    return g;
  }
  // Static paint, built once.
  var shadowFill = radial(0, 0, 0, 0, 0, R * 0.8,   // drawn squashed, see draw()
    [[0, 'rgba(10,30,60,0.30)'], [1, 'rgba(10,30,60,0)']]);
  var haloFill = radial(CX, CY, R * 0.96, CX, CY, R * 1.12,
    [[0, 'rgba(60,220,255,0.55)'], [1, 'rgba(60,220,255,0)']]);
  var oceanFill = radial(CX - R * 0.35, CY - R * 0.4, R * 0.1, CX, CY, R,
    [[0, '#a8f4ff'], [0.5, '#3fd4f5'], [1, '#0a8fc9']]);
  var limbFill = radial(CX - R * 0.3, CY - R * 0.35, R * 0.5, CX, CY, R * 1.02,
    [[0, 'rgba(0,60,110,0)'], [0.75, 'rgba(0,60,110,0.12)'], [1, 'rgba(0,60,110,0.40)']]);
  var glossFill = radial(CX - R * 0.38, CY - R * 0.48, 0, CX - R * 0.38, CY - R * 0.48, R * 0.75,
    [[0, 'rgba(255,255,255,0.55)'], [0.35, 'rgba(255,255,255,0.15)'], [1, 'rgba(255,255,255,0)']]);

  function sphere() { ctx.beginPath(); ctx.arc(CX, CY, R, 0, 2 * Math.PI); }

  function draw() {
    projection.rotate(rotation);
    ctx.clearRect(0, 0, size, size);

    // Shadow on the "ground" and the atmosphere halo.
    ctx.save(); ctx.translate(CX, CY + R * 1.13); ctx.scale(1, 0.22);
    ctx.beginPath(); ctx.arc(0, 0, R * 0.8, 0, 2 * Math.PI);
    ctx.fillStyle = shadowFill; ctx.fill();
    ctx.restore();
    ctx.beginPath(); ctx.arc(CX, CY, R * 1.12, 0, 2 * Math.PI);
    ctx.fillStyle = haloFill; ctx.fill();

    // Ocean, grid, land.
    sphere(); ctx.fillStyle = oceanFill; ctx.fill();
    ctx.save(); sphere(); ctx.clip();
    ctx.beginPath(); path(graticule);
    ctx.strokeStyle = 'rgba(255,255,255,0.22)'; ctx.lineWidth = 0.5; ctx.stroke();
    if (land) {
      ctx.beginPath(); path(land);
      ctx.fillStyle = '#b4ff8c'; ctx.fill();   // fluorescent light green
      ctx.strokeStyle = 'rgba(40,150,70,0.6)'; ctx.lineWidth = 0.5; ctx.stroke();
    }
    // Shade toward the edge so it reads as a ball, then the glossy highlight.
    ctx.fillStyle = limbFill; ctx.fillRect(0, 0, size, size);
    ctx.fillStyle = glossFill; ctx.fillRect(0, 0, size, size);
    ctx.restore();

    // Visitor points: glowing dot plus a slow pulsing ring.
    var center = [-rotation[0], -rotation[1]];
    var phase = reduceMotion ? 0 : (now % 2400) / 2400;
    points.forEach(function (p) {
      var d = d3.geoDistance(p, center);
      if (d > Math.PI / 2 - 0.05) return;   // far side
      var xy = projection(p);
      var fade = Math.min(1, (Math.PI / 2 - d) / 0.35);   // dim near the edge
      if (!reduceMotion) {
        ctx.beginPath(); ctx.arc(xy[0], xy[1], 3 + phase * 7, 0, 2 * Math.PI);
        ctx.strokeStyle = 'rgba(255,140,40,' + (0.7 * (1 - phase) * fade) + ')';
        ctx.lineWidth = 1.2; ctx.stroke();
      }
      ctx.save();
      ctx.shadowColor = 'rgba(255,150,40,' + 0.9 * fade + ')'; ctx.shadowBlur = 6;
      ctx.beginPath(); ctx.arc(xy[0], xy[1], 3, 0, 2 * Math.PI);
      ctx.fillStyle = 'rgba(255,122,26,' + fade + ')'; ctx.fill();
      ctx.restore();
      ctx.beginPath(); ctx.arc(xy[0], xy[1], 3, 0, 2 * Math.PI);
      ctx.strokeStyle = 'rgba(255,255,255,' + 0.9 * fade + ')'; ctx.lineWidth = 0.8; ctx.stroke();
    });

    // Thin bright rim.
    sphere(); ctx.strokeStyle = 'rgba(150,240,255,0.8)'; ctx.lineWidth = 0.8; ctx.stroke();
  }

  // Auto-rotate; pause while dragging, off-screen or in a hidden tab.
  var dragging = false, visible = true, last = null;
  function tick(t) {
    now = t;
    if (last !== null && visible && !document.hidden) {
      if (!dragging) rotation[0] = (rotation[0] + (t - last) * 0.012) % 360;
      draw();
    }
    last = t;
    requestAnimationFrame(tick);
  }
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (e) { visible = e[0].isIntersecting; }).observe(canvas);
  }

  d3.select(canvas).call(d3.drag()
    .on('start', function () { dragging = true; })
    .on('drag', function (e) {
      rotation[0] += e.dx * 0.5;
      rotation[1] = Math.max(-60, Math.min(60, rotation[1] - e.dy * 0.5));
      draw();
    })
    .on('end', function () { dragging = false; }));

  function getJSON(url) {
    return fetch(url, {cache: 'no-cache'}).then(function (r) {
      if (!r.ok) throw new Error(r.status);
      return r.json();
    });
  }

  // Live countries from the Worker -> [lng, lat] points; else visitors.json.
  function loadPoints() {
    var live = api ? getJSON(api).then(function (d) {
      if (!Array.isArray(d.countries)) throw new Error('bad response');
      return d.countries.filter(function (c) { return centroids[c]; })
        .map(function (c) { return [centroids[c][1], centroids[c][0]]; });
    }) : Promise.reject(new Error('no api'));
    return live.catch(function () {
      return getJSON(base + 'visitors.json').then(function (d) { return d.points || []; });
    }).then(function (p) { points = p; draw(); }, function () {});
  }

  Promise.all([
    getJSON(base + 'assets/land-110m.json'),
    getJSON(base + 'assets/country_centroids.json').catch(function () { return {}; })
  ]).then(function (res) {
    land = topojson.feature(res[0], res[0].objects.land);
    centroids = res[1];
    draw();
    if (!reduceMotion) requestAnimationFrame(tick);
    loadPoints();
    setInterval(function () { if (!document.hidden) loadPoints(); }, REFRESH_MS);
  }).catch(draw);
  draw();
})();
