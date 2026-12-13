// jadBgames: shared behaviour for every page.
(function () {
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Videos: play only when visible, never with reduced motion (posters stay).
  var vids = document.querySelectorAll('video[data-play]');
  if (!reduce && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.play().catch(function () {}); } else { e.target.pause(); } });
    }, { threshold: .25 });
    document.querySelectorAll('.screens video').forEach(function (v, i) {
      v.addEventListener('loadeddata', function () { try { v.currentTime = i * 1.3 % 8; } catch (e) {} }, { once: true });
    });
    vids.forEach(function (v) { io.observe(v); });
  }

  // Wall of games
  var wall = document.getElementById('wall');
  if (wall) {
    var root = wall.getAttribute('data-root') || '';
    var cats = [
      { name: 'Casual', items: [['tricky-tracks','Tricky Tracks','games/tricky-tracks/icon.jpg'],['bubble-shooter-rainbow','Bubble Shooter Rainbow','games/bubble-shooter-rainbow/icon.jpg'],['merge-royale','Merge Royale','games/merge-royale/icon.jpg'],['mahjong-wonder','Mahjong Wonder','games/mahjong-wonder/icon.jpg'],['boxing-fighters','Boxing Fighters','games/boxing-fighters/icon.jpg'],['dominoes','Dominoes','games/dominoes/icon.jpg'],['barventure','Barventure!'],['epic-music-battle','Epic Music Battle'],['pet-fighters','Pet Fighters!'],['tiny-trains','Tiny Trains'],['cutter-master-3d','Cutter Master 3D'],['dual-smash','Dual Smash']] },
      { name: 'Hybrid casual', items: [['one-army-man','One Army Man'],['shoot-and-survive','Shoot & Survive'],['shoot-and-survive-pvp','Shoot and Survive PVP'],['robber-master','Robber Master'],['stack-your-blobs','Stack Your Blobs'],['puzzle-formation','Puzzle Formation'],['tactical-draw','Tactical Draw'],['dash-royale','Dash Royale!'],['metro-crowd','Metro Crowd']] },
      { name: 'Hypercasual', items: [['gun-and-climb','Gun and Climb!!'],['free-shooter-rush-3d','Free Shooter Rush 3D'],['geo-boat-wars','Geo Boat Wars'],['miner-digger','Miner Digger'],['miner-raid','Miner Raid'],['rocket-infinity','Rocket Infinity'],['match-3-pusher','Match 3 Pusher!'],['snowman-rush','Snowman Rush!'],['fluffy-roll','Fluffy Roll'],['pool-run','Pool Run!'],['zombies-royale','Zombies Royale']] },
      { name: 'Trivia / puzzle', items: [['word-search-quest','Word Search Quest','games/word-search-quest/icon.jpg'],['pixel-guesser','Pixel Guesser'],['semantword','Semantword'],['sudo-square','Sudo Square']] }
    ];
    cats.forEach(function (c) {
      var box = document.createElement('div'); box.className = 'cat';
      var h = document.createElement('h3'); h.textContent = c.name;
      var n = document.createElement('span'); n.textContent = c.items.length; h.appendChild(n); box.appendChild(h);
      var grid = document.createElement('div'); grid.className = 'icons';
      c.items.forEach(function (it) {
        var f = document.createElement('figure');
        var img = document.createElement('img');
        img.src = root + 'images/' + (it[2] || ('games/icons/' + it[0] + '.jpg'));
        img.alt = it[1] + ' icon'; img.loading = 'lazy'; img.width = 96; img.height = 96;
        var cap = document.createElement('figcaption'); cap.textContent = it[1];
        f.appendChild(img); f.appendChild(cap); grid.appendChild(f);
      });
      box.appendChild(grid); wall.appendChild(box);
    });
  }

  // Lab preview: fake head-coupled parallax with the pointer
  var win = document.getElementById('window-preview'), room = document.getElementById('room');
  if (!reduce && win && room) {
    win.addEventListener('pointermove', function (e) {
      var r = win.getBoundingClientRect();
      var x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height - 0.5;
      room.style.transform = 'rotateY(' + (x * 14) + 'deg) rotateX(' + (-y * 10) + 'deg) translateZ(20px)';
    });
    win.addEventListener('pointerleave', function () { room.style.transform = ''; });
  }

  // Copy email
  var btn = document.getElementById('copy');
  if (btn) {
    btn.addEventListener('click', function () {
      var el = document.getElementById('mail');
      var done = function () { btn.textContent = 'Copied'; setTimeout(function () { btn.textContent = 'Copy'; }, 1600); };
      var fallback = function () { var r = document.createRange(); r.selectNodeContents(el); var s = getSelection(); s.removeAllRanges(); s.addRange(r); };
      try { navigator.clipboard.writeText(el.textContent).then(done, fallback); } catch (e) { fallback(); }
    });
  }
})();

// ---------- OIL: raw WebGL, one fragment shader, no library ----------
(function () {
  var c = document.getElementById('oil'); if (!c) return;
  var gl = null;
  try { gl = c.getContext('webgl', { antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'low-power', preserveDrawingBuffer: false }); } catch (e) {}
  if (!gl) return;                                   // CSS oil stays as the fallback
  var hp = gl.getShaderPrecisionFormat(gl.FRAGMENT_SHADER, gl.HIGH_FLOAT);
  var VS = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
  var FS = 'precision ' + (hp && hp.precision > 0 ? 'highp' : 'mediump') + ' float;' + [
    'uniform vec2 R;uniform float T;uniform vec3 M;',           // M.xy pointer (0..1, eased), M.z its strength
    'float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}',
    'float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);',
    ' return mix(mix(h(i),h(i+vec2(1.,0.)),f.x),mix(h(i+vec2(0.,1.)),h(i+vec2(1.,1.)),f.x),f.y);}',
    'const mat2 m=mat2(1.6,1.2,-1.2,1.6);',                      // rotate + scale 2 between octaves
    'float f2(vec2 p){return .62*n(p)+.38*n(m*p);}',             // 2 octaves: the slow folds
    'float f3(vec2 p){float s=.56*n(p);p=m*p;s+=.29*n(p);p=m*p;return s+.15*n(p);}',
    // height of the oil surface: fbm of a twice-warped domain, time only moves the warp
    'float H(vec2 p,float t){',
    ' vec2 q=vec2(f2(p+vec2(0.,t)),f2(p+vec2(5.2,1.3)-t));',
    ' vec2 r=vec2(f2(p+2.4*q+vec2(1.7,9.2)+.7*t),f2(p+2.4*q+vec2(8.3,2.8)-.6*t));',
    ' return f3(p+2.2*r);}',
    'void main(){',
    ' vec2 uv=(gl_FragCoord.xy-.5*R)/R.y;',
    ' vec2 d=uv-(M.xy-.5)*vec2(R.x/R.y,1.);',
    ' vec2 p=uv*1.15+vec2(3.1,1.7)+d*exp(-dot(d,d)*5.)*.16*M.z;',   // the pointer pushes the surface, very gently
    ' float t=T*.03,e=.02;',
    ' float a=H(p,t),bx=H(p+vec2(e,0.),t),by=H(p+vec2(0.,e),t);',
    ' vec3 N=normalize(vec3((a-bx)/e*.5,(a-by)/e*.5,1.));',
    ' vec3 L=normalize(vec3(.42+(M.x-.5)*.25*M.z,.5+(M.y-.5)*.25*M.z,.76));',
    ' float nh=max(dot(N,normalize(L+vec3(0.,0.,1.))),0.);',
    ' float fr=1.-N.z;',
    ' vec3 col=mix(vec3(.008,.010,.013),vec3(.026,.024,.022),a);',   // cool black in the hollows, warm black on the swells
    ' col+=pow(nh,14.)*vec3(.026,.030,.036);',                        // wide cold sheen
    ' vec3 film=.5+.5*cos(6.2832*(a*2.6+fr*2.2+vec3(0.,.33,.67)));',
    ' col+=film*.10*smoothstep(.02,.22,fr)*pow(nh,3.);',              // thin-film, ~10%, only on lit slopes
    ' col+=pow(nh,90.)*.46;',                                         // one soft white specular = the light
    ' col*=1.-.55*smoothstep(.35,1.25,length(uv));',
    ' col+=(h(gl_FragCoord.xy)-.5)*.006;',                            // dither against banding
    ' gl_FragColor=vec4(col,1.);}'
  ].join('\n');
  function sh(type, src) { var s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return gl.getShaderParameter(s, gl.COMPILE_STATUS) ? s : null; }
  var v = sh(gl.VERTEX_SHADER, VS), f = sh(gl.FRAGMENT_SHADER, FS); if (!v || !f) return;
  var pr = gl.createProgram(); gl.attachShader(pr, v); gl.attachShader(pr, f); gl.linkProgram(pr);
  if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return;
  gl.useProgram(pr);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);   // one big triangle
  var loc = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  var uR = gl.getUniformLocation(pr, 'R'), uT = gl.getUniformLocation(pr, 'T'), uM = gl.getUniformLocation(pr, 'M');

  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var SCALE = .5, MAXW = 960;                        // DPR ignored on purpose: the oil is soft, CSS upscales it
  var seen = true, raf = 0, last = 0, clock = 40, mx = .68, my = .62, tx = mx, ty = my, ms = 0, ts = 0, shown = false;
  function size() {
    var w = c.clientWidth, hh = c.clientHeight, s = Math.min(SCALE, MAXW / Math.max(w, 1));
    var W = Math.max(2, Math.round(w * s)), Hh = Math.max(2, Math.round(hh * s));
    if (c.width !== W || c.height !== Hh) { c.width = W; c.height = Hh; gl.viewport(0, 0, W, Hh); }
    gl.uniform2f(uR, c.width, c.height);
  }
  function draw() {
    gl.uniform1f(uT, clock); gl.uniform3f(uM, mx, my, ms); gl.drawArrays(gl.TRIANGLES, 0, 3);
    if (!shown) { shown = true; c.classList.add('on'); }
  }
  function frame(now) {
    raf = requestAnimationFrame(frame);
    var dt = now - last; if (dt < 30) return;        // ~30 fps is plenty for slow oil
    last = now; clock += Math.min(dt, 100) * .001;
    mx += (tx - mx) * .04; my += (ty - my) * .04; ms += (ts - ms) * .03;
    draw();
  }
  function run() { cancelAnimationFrame(raf); raf = 0; if (seen && !document.hidden && !reduce) { last = performance.now(); raf = requestAnimationFrame(frame); } }
  size(); draw();                                    // first frame; the only frame under reduced motion
  addEventListener('resize', function () { size(); if (!raf) draw(); });
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { seen = es[0].isIntersecting; run(); }).observe(c);
  document.addEventListener('visibilitychange', run);
  c.addEventListener('webglcontextlost', function (e) { e.preventDefault(); cancelAnimationFrame(raf); raf = 0; c.classList.remove('on'); });
  if (!reduce && matchMedia('(hover: hover) and (pointer: fine)').matches) {
    var hero = c.closest('.hero');
    hero.addEventListener('pointermove', function (e) { var r = hero.getBoundingClientRect(); tx = (e.clientX - r.left) / r.width; ty = 1 - (e.clientY - r.top) / r.height; ts = 1; });
    hero.addEventListener('pointerleave', function () { ts = 0; });
  }
  run();
})();

// ---------- MOTION: reveal, count-up, tilt, magnetic buttons, active anchor, easter egg ----------
(function () {
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = matchMedia('(hover: hover) and (pointer: fine)').matches;

  // Count-up for stats ("30+", "+20%", "7"): keeps prefix and suffix, lands on the real text.
  function count(el) {
    var m = el.textContent.match(/^(\D*)(\d+)(\D*)$/); if (!m || reduce) return;
    var to = +m[2], t0 = performance.now(), dur = 1400;
    (function f(t) { var p = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - p, 4);
      el.textContent = m[1] + Math.round(to * e) + m[3]; if (p < 1) requestAnimationFrame(f); })(t0);
  }

  // Reveal on first view. Only JS adds the hidden state, so without JS everything shows.
  if (!reduce && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        e.target.classList.add('in');
        e.target.querySelectorAll('.stat b').forEach(count);
        io.unobserve(e.target);
      });
    }, { threshold: .15, rootMargin: '0px 0px -6% 0px' });
    var groups = ['.head', '.split .txt > *', '.split .pic', '.spec .wrap', '.cards > *', '.tiles > *', '.more > *',
                  '.exgrid > *', '.case', '.feats > div', '.cat', '.lab > *', '.about > *', '.endcta .wrap', '.logos ul'];
    document.querySelectorAll(groups.join(',')).forEach(function (el) {
      var i = Array.prototype.indexOf.call(el.parentNode.children, el);
      el.classList.add('rv'); el.style.setProperty('--d', Math.min(i, 6) * 70 + 'ms');
      if (el.getBoundingClientRect().top < innerHeight * .9) { el.classList.add('in'); return; }  // already on screen: no flash
      io.observe(el);
    });
  }

  if (fine && !reduce) {
    // Cards: slight tilt + a soft light under the pointer
    document.querySelectorAll('.card, .ex, .more article').forEach(function (c) {
      var raf = 0;
      c.addEventListener('pointermove', function (e) {
        if (raf) return;
        raf = requestAnimationFrame(function () {
          raf = 0;
          var r = c.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
          c.classList.add('is-tilting');
          c.style.setProperty('--ry', ((x - .5) * 5).toFixed(2) + 'deg');
          c.style.setProperty('--rx', ((.5 - y) * 5).toFixed(2) + 'deg');
          c.style.setProperty('--mx', (x * 100).toFixed(1) + '%');
          c.style.setProperty('--my', (y * 100).toFixed(1) + '%');
        });
      });
      c.addEventListener('pointerleave', function () { c.classList.remove('is-tilting'); c.style.setProperty('--rx', '0deg'); c.style.setProperty('--ry', '0deg'); });
    });
    // Buttons: pulled a little toward the pointer
    document.querySelectorAll('.btn').forEach(function (b) {
      b.addEventListener('pointermove', function (e) {
        var r = b.getBoundingClientRect();
        b.classList.add('is-mag');
        b.style.setProperty('--bx', ((e.clientX - r.left - r.width / 2) * .18).toFixed(1) + 'px');
        b.style.setProperty('--by', ((e.clientY - r.top - r.height / 2) * .3).toFixed(1) + 'px');
      });
      b.addEventListener('pointerleave', function () { b.classList.remove('is-mag'); b.style.setProperty('--bx', '0px'); b.style.setProperty('--by', '0px'); });
    });
  }

  // One-pagers: the anchor of the section being read lights up
  var bar = document.querySelector('.anchors');
  if (bar) {
    var links = {}; bar.querySelectorAll('a[href^="#"]').forEach(function (a) { links[a.getAttribute('href').slice(1)] = a; });
    var secs = Object.keys(links).map(function (id) { return document.getElementById(id); }).filter(Boolean);
    var mark = function () {
      var cur = null;
      secs.forEach(function (s) { if (s.getBoundingClientRect().top < innerHeight * .4) cur = s.id; });
      Object.keys(links).forEach(function (id) { links[id].classList.toggle('on', id === cur); });
    };
    var ticking = false;
    addEventListener('scroll', function () { if (ticking) return; ticking = true; requestAnimationFrame(function () { ticking = false; mark(); }); }, { passive: true }); mark();
  }

  // Easter egg: click the brand 5 times, or type "gg"
  var toast = document.createElement('div'); toast.className = 'toast'; toast.setAttribute('role', 'status'); document.body.appendChild(toast);
  function gg() { toast.textContent = 'GG. You found the secret level.'; toast.classList.add('on'); setTimeout(function () { toast.classList.remove('on'); }, 2600); }
  var n = 0, t, brand = document.querySelector('.top .brand');
  if (brand) brand.addEventListener('click', function (e) { if (++n >= 5) { e.preventDefault(); n = 0; gg(); } clearTimeout(t); t = setTimeout(function () { n = 0; }, 900); });
  var buf = '';
  addEventListener('keydown', function (e) {
    if (/input|textarea/i.test((e.target && e.target.tagName) || '')) return;
    buf = (buf + e.key).slice(-2).toLowerCase(); if (buf === 'gg') gg();
  });
})();
