// Rotating visitor globe. Land outlines come from assets/land-110m.json
// (world-atlas, Natural Earth), visitor points from visitors.json, which
// visitors.py builds from GoatCounter. Points carry no visit counts.
(function () {
  var canvas = document.getElementById('visitor-globe');
  if (!canvas || !window.d3 || !window.topojson) return;
  var base = canvas.getAttribute('data-base') || './';
  var size = canvas.clientWidth || 200;
  var dpr = window.devicePixelRatio || 1;
  canvas.width = size * dpr;
  canvas.height = size * dpr;
  var ctx = canvas.getContext('2d');
  ctx.scale(dpr, dpr);

  var projection = d3.geoOrthographic().fitExtent([[2, 2], [size - 2, size - 2]], {type: 'Sphere'}).clipAngle(90);
  var path = d3.geoPath(projection, ctx);
  var graticule = d3.geoGraticule10();
  var land = null, points = [];
  var rotation = [-100, -20];   // start over East Asia, tilted slightly
  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function draw() {
    projection.rotate(rotation);
    ctx.clearRect(0, 0, size, size);
    ctx.beginPath(); path({type: 'Sphere'});
    ctx.fillStyle = '#dceaf7'; ctx.fill();
    ctx.beginPath(); path(graticule);
    ctx.strokeStyle = 'rgba(40,90,150,0.12)'; ctx.lineWidth = 0.5; ctx.stroke();
    if (land) {
      ctx.beginPath(); path(land);
      ctx.fillStyle = '#7aa6d6'; ctx.fill();
    }
    var center = [-rotation[0], -rotation[1]];
    points.forEach(function (p) {
      if (d3.geoDistance(p, center) > Math.PI / 2 - 0.05) return;   // far side
      var xy = projection(p);
      ctx.beginPath(); ctx.arc(xy[0], xy[1], 3.2, 0, 2 * Math.PI);
      ctx.fillStyle = '#e8590c'; ctx.fill();
      ctx.lineWidth = 1; ctx.strokeStyle = '#fff'; ctx.stroke();
    });
    ctx.beginPath(); path({type: 'Sphere'});
    ctx.strokeStyle = 'rgba(40,90,150,0.45)'; ctx.lineWidth = 1; ctx.stroke();
  }

  // Auto-rotate; pause while dragging, off-screen or in a hidden tab.
  var dragging = false, visible = true, last = null;
  function tick(t) {
    if (last !== null && !dragging && visible && !document.hidden) {
      rotation[0] = (rotation[0] + (t - last) * 0.012) % 360;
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

  Promise.all([
    fetch(base + 'assets/land-110m.json').then(function (r) { return r.json(); }),
    fetch(base + 'visitors.json').then(function (r) { return r.ok ? r.json() : {points: []}; })
      .catch(function () { return {points: []}; })
  ]).then(function (res) {
    land = topojson.feature(res[0], res[0].objects.land);
    points = res[1].points || [];
    draw();
    if (!reduceMotion) requestAnimationFrame(tick);
  }).catch(draw);
  draw();
})();
