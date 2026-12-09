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
        img.src = root + 'images/' + (it[2] || ('games/icons/' + it[0] + '.png'));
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
