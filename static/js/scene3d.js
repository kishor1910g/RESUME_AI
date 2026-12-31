// The 3D model on the cover page: a resume linked to skills.
// Drawn with the plain 2D canvas, so no extra library or internet is needed.
(function () {
  var canvas = document.getElementById("scene3d");
  if (!canvas || !canvas.getContext) return;
  var ctx = canvas.getContext("2d");
  var calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  // Colours for day and dark mode.  Read at every drawing, so the switch
  // in the menu works at once.
  var LOOKS = {
    light: {line: "35,81,58", page: "#ffffff", edge: "#26292b", mark: "#23513a", title: "#26292b",
            sub: "#9aa09b", text: "#c6c9c1", strong: "#7d847f", tag: "#ffffff", tagEdge: "#a9aca3",
            word: "#26292b", round: 0.12, net: false},
    dark: {line: "168,223,162", page: "rgba(238,248,238,.95)", edge: "", mark: "#74b87a", title: "#1d2b20",
           sub: "#8fa393", text: "#9fb4a3", strong: "#2f4a35", tag: "#0e1a11", tagEdge: "rgb(168,223,162)",
           word: "#e6f5e4", round: 0.5, net: true}
  };
  var look = LOOKS.light;
  var names = ["Python", "SQL", "Teamwork", "Flask", "Excel", "Patient care",
               "AutoCAD", "Git", "Tally", "Teaching", "Java", "Logistics",
               "React", "Lab testing"];

  // Spread the skills evenly over a ball, and add small unnamed dots.
  function ball(count, radius, turn) {
    var points = [];
    for (var i = 0; i < count; i++) {
      var y = 1 - 2 * (i + 0.5) / count;
      var ring = Math.sqrt(1 - y * y), angle = i * 2.39996 + turn;
      points.push({x: Math.cos(angle) * ring * radius, y: y * radius,
                   z: Math.sin(angle) * ring * radius});
    }
    return points;
  }
  var skills = ball(names.length, 1, 0), dots = ball(70, 1.22, 1.3);
  var links = [];
  dots.forEach(function (a, i) {
    dots.forEach(function (b, j) {
      if (j > i && Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z) < 0.55) links.push([a, b]);
    });
  });

  var yaw = 0.5, pitch = -0.15, wantYaw = 0, wantPitch = -0.15, spin = 0.5;
  var width = 0, height = 0, size = 0, visible = true, frame = 0, clock = 0;

  function project(p) {
    var cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
    var x = p.x * cy + p.z * sy, z = p.z * cy - p.x * sy;
    var y = p.y * cp - z * sp;
    z = p.y * sp + z * cp;
    var scale = 3.6 / (3.6 - z);            // nearer things look bigger
    return {x: width / 2 + x * size * scale, y: height / 2 + y * size * scale, z: z, s: scale};
  }

  function line(a, b, alpha, thick) {
    ctx.strokeStyle = "rgba(" + look.line + "," + alpha + ")";
    ctx.lineWidth = thick;
    ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
  }

  function sheet() {
    // A flat page standing in the middle, with lines of "text" on it.
    function at(u, v) { return project({x: u, y: v, z: 0}); }
    function shape(corners, fill, edge) {
      ctx.fillStyle = fill;
      ctx.beginPath();
      corners.forEach(function (c, i) {
        var p = at(c[0], c[1]);
        if (i) ctx.lineTo(p.x, p.y); else ctx.moveTo(p.x, p.y);
      });
      ctx.closePath(); ctx.fill();
      if (edge) { ctx.strokeStyle = edge; ctx.lineWidth = 1.2; ctx.stroke(); }
    }
    shape([[-.34, -.46], [.2, -.46], [.34, -.32], [.34, .46], [-.34, .46]], look.page, look.edge);
    shape([[.2, -.46], [.34, -.32], [.2, -.32]], look.mark);
    shape([[-.26, -.38], [-.12, -.38], [-.12, -.24], [-.26, -.24]], look.mark);
    shape([[-.07, -.37], [.15, -.37], [.15, -.33], [-.07, -.33]], look.title);
    shape([[-.07, -.29], [.09, -.29], [.09, -.26], [-.07, -.26]], look.sub);
    [.44, .52, .36, .50, .30, .46, .40].forEach(function (length, i) {
      var top = -.14 + i * .077;
      shape([[-.26, top], [-.26 + length, top], [-.26 + length, top + .028], [-.26, top + .028]],
            i % 3 ? look.text : look.strong);
    });
    // A scanning line moving down the page, as if it is being read.
    var y = -.44 + (calm ? .45 : (clock * .006) % .88);
    line(at(-.38, y), at(.38, y), .95, 2);
  }

  function draw() {
    look = LOOKS[document.documentElement.getAttribute("data-bs-theme")] || LOOKS.light;
    ctx.clearRect(0, 0, width, height);
    if (look.net) links.forEach(function (pair) {
      var a = project(pair[0]), b = project(pair[1]);
      line(a, b, 0.07 + 0.09 * Math.max(0, (a.z + b.z) / 2 + 0.6), 1);
    });
    var items = [{z: 0, draw: sheet}];
    if (look.net) dots.forEach(function (dot) {
      var p = project(dot);
      items.push({z: p.z, draw: function () {
        ctx.fillStyle = "rgba(" + look.line + "," + (0.25 + 0.3 * Math.max(0, p.z + 0.6)) + ")";
        ctx.beginPath(); ctx.arc(p.x, p.y, 1.8 * p.s, 0, 7); ctx.fill();
      }});
    });
    skills.forEach(function (skill, i) {
      var p = project(skill), centre = project({x: 0, y: 0, z: 0});
      var near = Math.max(0, Math.min(1, (p.z + 1) / 2));
      items.push({z: p.z, draw: function () {
        line(centre, p, 0.12 + 0.25 * near, 1);
        if (!calm) {                       // a pulse travelling to the page
          var t = 1 - ((clock * 0.007 + i * 0.137) % 1);
          ctx.fillStyle = "rgba(" + look.line + ",.9)";
          ctx.beginPath();
          ctx.arc(centre.x + (p.x - centre.x) * t, centre.y + (p.y - centre.y) * t, 2, 0, 7);
          ctx.fill();
        }
        ctx.font = "600 " + Math.round(12 * p.s) + "px 'Segoe UI', system-ui, sans-serif";
        var wide = ctx.measureText(names[i]).width + 18 * p.s, tall = 24 * p.s;
        ctx.globalAlpha = 0.35 + 0.65 * near;
        ctx.fillStyle = look.tag; ctx.strokeStyle = look.tagEdge; ctx.lineWidth = 1;
        ctx.beginPath();
        if (ctx.roundRect) ctx.roundRect(p.x - wide / 2, p.y - tall / 2, wide, tall, tall * look.round);
        else ctx.rect(p.x - wide / 2, p.y - tall / 2, wide, tall);
        ctx.fill(); ctx.stroke();
        ctx.fillStyle = look.word; ctx.textAlign = "center"; ctx.textBaseline = "middle";
        ctx.fillText(names[i], p.x, p.y);
        ctx.globalAlpha = 1;
      }});
    });
    items.sort(function (a, b) { return a.z - b.z; }).forEach(function (item) { item.draw(); });
  }

  function resize() {
    var ratio = Math.min(window.devicePixelRatio || 1, 2);
    width = canvas.clientWidth; height = canvas.clientHeight;
    size = Math.min(width, height) * 0.34;
    canvas.width = width * ratio; canvas.height = height * ratio;
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    draw();
  }

  function tick() {
    frame = 0;
    clock++;
    if (!calm) spin += 0.003;               // slow turn when the cursor rests
    yaw += (spin + wantYaw - yaw) * 0.07;
    pitch += (wantPitch - pitch) * 0.07;
    draw();
    var settled = Math.abs(spin + wantYaw - yaw) < 0.002 && Math.abs(wantPitch - pitch) < 0.002;
    if (visible && !document.hidden && !(calm && settled)) start();
  }
  function start() { if (!frame) frame = requestAnimationFrame(tick); }

  // The cursor anywhere on the cover turns the model; a finger drags it.
  var area = canvas.closest(".cover") || canvas;
  area.addEventListener("pointermove", function (event) {
    var box = canvas.getBoundingClientRect();
    var dx = (event.clientX - box.left - box.width / 2) / box.width;
    var dy = (event.clientY - box.top - box.height / 2) / box.height;
    wantYaw = Math.max(-1.6, Math.min(1.6, dx * 2.2));
    wantPitch = Math.max(-0.9, Math.min(0.9, -dy * 1.4));
    start();
  });
  window.addEventListener("resize", resize);
  document.addEventListener("themechange", draw);
  document.addEventListener("visibilitychange", start);
  if (window.IntersectionObserver) {
    new IntersectionObserver(function (seen) {
      visible = seen[0].isIntersecting;
      if (visible) start();
    }).observe(canvas);
  }
  resize();
  start();
})();
