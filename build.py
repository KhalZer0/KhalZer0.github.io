#!/usr/bin/env python3
"""jadBgames site generator.

Every page shares one header (menu) and one footer. Edit the page bodies below,
then run:  python3 build.py   (writes the .html files; no dependencies).
Placeholders: %R% = path back to the site root, so links work at any depth.
"""
import os

ROOT = os.path.dirname(os.path.abspath(__file__))

NAV = [
    ("Home", "index.html", []),
    ("Services", "services/index.html", [
        ("Game & Level Design", "services/index.html#game-level-design"),
        ("System & Economy Design", "services/index.html#system-economy-design"),
        ("UI & UX Design", "services/index.html#ui-ux-design"),
    ]),
    ("Work", "work/index.html", [
        ("Casual Games", "work/index.html#casual-games"),
        ("Virtual Reality", "work/index.html#vr"),
        ("Advergames", "work/index.html#advergames"),
        ("Personal Projects", "work/index.html#personal-projects"),
    ]),
    ("Contact", "contact/index.html", []),
]

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>%TITLE%</title>
<meta name="description" content="%DESC%">
<meta name="theme-color" content="#050506">
%EXTRA%<link rel="preconnect" href="https://api.fontshare.com">
<link rel="preconnect" href="https://cdn.fontshare.com" crossorigin>
<link rel="stylesheet" href="https://api.fontshare.com/v2/css?f[]=zodiak@300,301,400,401,700,701&f[]=switzer@400,500,600,700&display=swap">
<link rel="stylesheet" href="%R%css/site.css">
</head>
<body>
<header class="top">
  <div class="wrap">
    <a class="brand" href="%R%index.html" aria-label="jadBgames, home">jad<b>B</b>games</a>
    <ul class="menu">
%MENU%
      <li class="cv"><a href="%R%cv/Jad_Berrada_CV_EN.pdf" target="_blank" rel="noopener">CV</a></li>
    </ul>
    <details class="mnav"><summary>Menu</summary><nav aria-label="Mobile">
%MMENU%
      <a href="%R%cv/Jad_Berrada_CV_EN.pdf" target="_blank" rel="noopener">CV (PDF)</a>
    </nav></details>
  </div>
</header>
<main>
"""

FOOT = """</main>
<footer class="foot">
  <div class="wrap">
    <ul>
      <li><a href="https://www.malt.fr/profile/jadberrada" target="_blank" rel="noopener">Malt</a></li>
      <li><a href="mailto:jadberrada8@gmail.com">jadberrada8@gmail.com</a></li>
      <li><a href="tel:+33611782100">(+33) 6 11 78 21 00</a></li>
      <li><a href="https://www.linkedin.com/in/jad-b-b7395213b/" target="_blank" rel="noopener">LinkedIn</a></li>
      <li><a href="https://khal-zero.itch.io/" target="_blank" rel="noopener">Itch</a></li>
    </ul>
    <small>© 2026 Jad Berrada · jadBgames. Store visuals belong to their studios and publishers.</small>
  </div>
</footer>
<script src="%R%js/site.js"></script>
</body>
</html>
"""


def menu(cur):
    out, mob = [], []
    for label, href, subs in NAV:
        active = cur == href or any(cur == s[1] for s in subs)
        aria = ' aria-current="page"' if active else ""
        if subs:
            items = "".join(f'<li><a href="%R%{h}">{l}</a></li>' for l, h in subs)
            out.append(f'      <li class="has-sub"><a href="%R%{href}"{aria}>{label}</a><ul class="sub">{items}</ul></li>')
        else:
            out.append(f'      <li><a href="%R%{href}"{aria}>{label}</a></li>')
        mob.append(f'      <a href="%R%{href}">{label}</a>')
        mob += [f'      <a class="indent" href="%R%{h}">{l}</a>' for l, h in subs]
    return "\n".join(out), "\n".join(mob)


def page(path, title, desc, body, extra=""):
    depth = path.count("/")
    r = "../" * depth
    m, mm = menu(path)
    html = (HEAD.replace("%MENU%", m).replace("%MMENU%", mm) + body + FOOT)
    html = html.replace("%TITLE%", title).replace("%DESC%", desc).replace("%EXTRA%", extra).replace("%R%", r)
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", path)


def pagehead(title, sub="", text=""):
    s = f'<span>{sub}</span>' if sub else ""
    t = f'<p class="lead">{text}</p>' if text else ""
    return (f'<section class="pagehead"><div class="wrap"><p class="eyebrow">jadBgames</p>'
            f'<h1>{title}{s}</h1>{t}</div></section>\n')


def spec(id_, num, title, sub="", text=""):
    s_ = f"<span>{sub}</span>" if sub else ""
    t_ = f"<p>{text}</p>" if text else ""
    return (f'<section class="spec" id="{id_}"><div class="wrap"><b class="num">{num}</b>'
            f'<div><h2>{title}{s_}</h2>{t_}</div></div></section>\n')


def anchors(items):
    return ('<nav class="anchors" aria-label="On this page"><div class="wrap">'
            + "".join(f'<a href="#{i}">{l}</a>' for i, l in items) + "</div></nav>\n")


def redirect(path, target):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(f'<!doctype html><meta charset="utf-8"><title>jadBgames</title>'
                f'<meta http-equiv="refresh" content="0; url={target}"><link rel="canonical" href="{target}">'
                f'<a href="{target}">jadBgames</a>\n')


def cta(text, href, fill=True, block=True):
    cls = "btn" + (" fill" if fill else "") + (" block" if block else "")
    return f'<a class="{cls}" href="{href}">{text}</a>'


def examples(eyebrow, title, slots, light=False):
    """Example slots. Drop images/examples/<slug>.jpg and rebuild: the screenshot replaces the sketch."""
    cards = []
    for slug, kind, name, sub, href in slots:
        img = os.path.join(ROOT, "images", "examples", slug + ".jpg")
        if os.path.exists(img):
            vis = f'<img src="%R%images/examples/{slug}.jpg" alt="{name}: {sub}" loading="lazy">'
        else:
            vis = f'<span class="sk sk-{kind}" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i></span>'
        go = '<span class="go">Open →</span>' if href else '<span class="soon">Screenshot coming</span>'
        inner = f'<div class="frame">{vis}</div><div class="cap"><strong>{name}</strong><span>{sub}</span>{go}</div>'
        if href:
            cards.append(f'<a class="ex" href="{href}" target="_blank" rel="noopener">{inner}</a>')
        else:
            cards.append(f'<div class="ex">{inner}</div>')
    cls = "sec light" if light else "sec dark-2 slab"
    return (f'<section class="{cls} examples"><div class="wrap"><div class="head"><p class="eyebrow">{eyebrow}</p>'
            f'<h2>{title}</h2></div><div class="exgrid">{"".join(cards)}</div></div></section>\n')


# ---------------------------------------------------------------- HOME
SCREENS = [
    ("mahjong", "Mahjong Wonder", "Built + first live event", "Mahjong Wonder gameplay: matching tiles on a sunset board"),
    ("bubble-shooter", "Bubble Shooter Rainbow", "+30% revenue", "Bubble Shooter Rainbow gameplay: aiming and popping colored bubbles"),
    ("tricky-tracks", "Tricky Tracks", "348 levels", "Tricky Tracks gameplay: drawing roads so the cabs get home"),
    ("word-search", "Word Search Quest", "Live monetization", "Word Search Quest gameplay: finding words in a letter grid"),
    ("merge-royale", "Merge Royale", "D1 53%", "Merge Royale gameplay: merge tower defense on a green island"),
]
screens = "\n".join(
    f'''      <li><figure>
        <div class="screen"><video data-play src="%R%images/hero/{f}.mp4" poster="%R%images/hero/{f}.jpg" muted loop playsinline preload="metadata" width="360" height="780" aria-label="{a}"></video></div>
        <figcaption><span>{n}</span><b>{m}</b></figcaption>
      </figure></li>''' for f, n, m, a in SCREENS)

LOGOS = [("wagram", "Wagram Music"), ("persistant", "Persistant Studios"), ("digital-human", "Digital & Human"),
         ("mwm", "MWM"), ("acrab", "Acrab Studio"), ("wesave", "WeSave")]
logos = "\n".join(f'      <li><img src="%R%images/brand/logos/{f}.png" alt="{a}" loading="lazy" height="64"></li>' for f, a in LOGOS)

MOSAIC = ["games/tricky-tracks/icon.jpg", "games/bubble-shooter-rainbow/icon.jpg", "games/merge-royale/icon.jpg", "games/mahjong-wonder/icon.jpg",
          "games/word-search-quest/icon.jpg", "games/dominoes/icon.jpg", "games/boxing-fighters/icon.jpg", "games/icons/one-army-man.jpg",
          "games/icons/shoot-and-survive.jpg", "games/icons/robber-master.jpg", "games/icons/stack-your-blobs.jpg", "games/icons/tiny-trains.jpg",
          "games/icons/gun-and-climb.jpg", "games/icons/epic-music-battle.jpg", "games/icons/pixel-guesser.jpg", "games/icons/dash-royale.jpg"]
mosaic = "\n".join(f'    <img src="%R%images/{p}" alt="" loading="lazy" width="120" height="120">' for p in MOSAIC)

HOME = f"""<section class="hero">
  <div class="oil" aria-hidden="true"><canvas id="oil"></canvas></div>
  <div class="wrap hero-in">
    <p class="eyebrow">Jad Berrada</p>
    <h1>Senior <em>Game</em><br>Designer<span>Specialized in mobile games</span></h1>
    <div class="hero-foot">
      <p class="tags">Game Design · System Design · Economy Design · Level Design · UI/UX</p>
      <a class="down" href="#playing">Now playing</a>
    </div>
  </div>
</section>

<section class="playing" id="playing">
  <div class="wrap">
    <div class="head"><p class="eyebrow">Now playing</p><h2>Five of my <em>games</em></h2></div>
    <ul class="screens" aria-label="Five of my games, playing">
{screens}
    </ul>
  </div>
</section>

<section class="split light">
  <div class="txt">
    <h2>Double proficiency in <em>design</em> and <em>business</em></h2>
    <p class="lead">Game/Level Design · System Design · Economy Design · UI/UX</p>
    <p>I design the fun and the business model together: monetization, live ops, new games.</p>
    {cta("Check Services", "%R%services/index.html")}
  </div>
  <div class="pic collage" aria-label="Design and business work: level design, balancing, monetization, UA ads">
    <figure class="c-design"><img src="%R%images/local/tricky-tracks/play-1.jpg" alt="Tricky Tracks level 17" loading="lazy"><figcaption>Level design</figcaption></figure>
    <figure class="c-design"><img src="%R%images/games/merge-royale/shot-1.jpg" alt="Merge Royale battle with merged units" loading="lazy"><figcaption>Balancing</figcaption></figure>
    <figure class="c-biz"><img src="%R%images/more/word-search-wheel.jpg" alt="Word Search Quest Lucky Wheel" loading="lazy"><figcaption>Monetization</figcaption></figure>
    <figure class="c-biz"><img src="%R%images/more/mahjong-ads.jpg" alt="Mahjong Wonder UA ad" loading="lazy"><figcaption>UA ads</figcaption></figure>
    <span class="x" aria-hidden="true">Design <i>×</i> Business</span>
  </div>
</section>

<section class="split rev dark">
  <div class="txt">
    <h2><em>Broad</em> game design experience</h2>
    <p class="lead">Casual · Hybrid casual · Hypercasual · Trivia · VR · Advergames</p>
    <div class="stats">
      <div class="stat"><b>30+</b><span>games shipped</span></div>
      <div class="stat"><b>+20%</b><span>revenue on live games</span></div>
      <div class="stat"><b>7</b><span>years in game design</span></div>
      <div class="stat"><b>4</b><span>studios: 52 Entertainment, MWM, Homa, Persistant</span></div>
    </div>
    {cta("Check Portfolio", "%R%work/index.html")}
  </div>
  <div class="pic mosaic" aria-label="Icons of games I worked on">
{mosaic}
  </div>
</section>

<section class="split light">
  <div class="txt">
    <h2>About <em>me</em></h2>
    <p>Double proficiency in design and business: Master's in Creative Industries Management and Master's in Interactive Design.</p>
    <div class="stack">
      {cta("More to know", "%R%contact/index.html")}
      {cta("Book a meeting", "mailto:jadberrada8@gmail.com?subject=Meeting", fill=False)}
    </div>
  </div>
  <div class="pic fiche">
    <div>
      <p class="eyebrow">Companies I worked for</p>
      <ol>
        <li>52 Entertainment</li>
        <li>MWM</li>
        <li>Homa Games</li>
        <li>Persistant Studios</li>
      </ol>
    </div>
    <p class="sign"><span>Design × Business</span><span class="brand" aria-hidden="true">jad<b>B</b>games</span></p>
  </div>
</section>

<section class="logos" aria-label="Studios and clients">
  <div class="wrap">
    <ul>
      <li class="word">52 Entertainment</li>
{logos}
    </ul>
  </div>
</section>
"""

# ---------------------------------------------------------------- SERVICES

BOOK = '<div style="margin-top:28px">' + '<a class="btn fill" href="mailto:jadberrada8@gmail.com?subject=Meeting">Book a slot</a></div>'

GLD = f"""
<section class="sec slab">
  <div class="wrap">
    <div class="head"><p class="eyebrow">Game design</p><h2>Design documentation</h2></div>
    <div class="feats">
      <div><h3>Clear and precise</h3><p>Docs that state the vision and the goals of the game.</p></div>
      <div><h3>Well organized</h3><p>Structured plans that make development and teamwork easier.</p></div>
      <div><h3>Trend aware</h3><p>Up to date with market trends and tools, to bring modern techniques in.</p></div>
      <div><h3>Pitches and specs</h3><p>WarLordZ Tycoon · World Wide Word (52 Entertainment) · Piano · Boxing Game.</p></div>
    </div>
  </div>
</section>
<section class="sec light">
  <div class="wrap">
    <div class="head"><p class="eyebrow">Level design</p><h2>Levels that are fun and fair</h2></div>
    <div class="feats">
      <div><h3>Player first</h3><p>Levels built for engagement: fun, rewarding, memorable.</p></div>
      <div><h3>Balanced gameplay</h3><p>Each level mixes challenge and pleasure to keep players going.</p></div>
      <div><h3>Adaptable</h3><p>Works across genres and styles, in line with the game and its audience.</p></div>
      <div><h3>Creative problem solving</h3><p>Unique puzzles and obstacles that make players think.</p></div>
    </div>
    <div class="proofbox" style="background:#fff;border-color:#D4D0C7"><b style="color:var(--ink)">348</b><p style="color:#44433F">levels in 6 worlds on Tricky Tracks, each verified as optimal by a solver.</p></div>
  </div>
</section>
"""

SED = f"""
<section class="sec slab">
  <div class="wrap">
    <div class="head"><p class="eyebrow">Systems design</p><h2>Game balancing</h2></div>
    <div class="feats">
      <div><h3>Balancing expertise</h3><p>Fair, balanced and competitive gameplay for every player.</p></div>
      <div><h3>Continuous tuning</h3><p>Game data and player feedback to refine the balance over time.</p></div>
      <div><h3>Automated balancing</h3><p>Systems that automate balancing and cut development time. Merge Royale, Boxing Fighters.</p></div>
      <div><h3>Adaptive systems</h3><p>Difficulty that reacts to player behavior and segments.</p></div>
      <div><h3>Balancing tools</h3><p>Sheets and tools that let other designers balance fast.</p></div>
      <div><h3>Team friendly</h3><p>Shared tools that keep design, data and dev aligned.</p></div>
    </div>
    <div class="proofbox"><b>29</b><p>unit types balanced with power ratings on Merge Royale.</p></div>
  </div>
</section>
<section class="sec light">
  <div class="wrap">
    <div class="head"><p class="eyebrow">Economy design</p><h2>Economies that pay</h2></div>
    <div class="feats">
      <div><h3>Business models</h3><p>IAP offers, rewarded video, subscriptions, ad capping.</p></div>
      <div><h3>Progression</h3><p>Chests, cards and upgrades that drive IAP and rewarded video.</p></div>
      <div><h3>Data driven</h3><p>KPI and A/B analysis with Data: ROAS, LTV/CPI, eCPM, retention.</p></div>
      <div><h3>Dynamic difficulty</h3><p>Segment-based DDA that lifts booster sales on hard levels.</p></div>
    </div>
    <div class="chips" style="margin-top:24px"><span class="chip"><b>+30%</b> revenue, Bubble Shooter Rainbow</span><span class="chip"><b>+30%</b> LTV, Merge Royale</span><span class="chip"><b>+20%</b> portfolio revenue</span></div>
  </div>
</section>
"""

UIUX = f"""
<section class="sec slab">
  <div class="wrap">
    <div class="feats">
      <div><h3>Fast, iterative prototypes</h3><p>Interactive Figma prototypes to test and validate ideas quickly.</p></div>
      <div><h3>Clear workflows</h3><p>Logical flows that make the game easy to navigate.</p></div>
      <div><h3>Real-time collaboration</h3><p>Working live with developers and stakeholders, one design language.</p></div>
      <div><h3>Onboarding</h3><p>First minutes designed to teach without words. Tricky Tracks, Merge Royale.</p></div>
    </div>
  </div>
</section>
"""


GLD += examples("Examples", "Level design, in the tools", [
    ("level-editor", "grid", "Level editor", "Tricky Tracks · tool editor", None),
    ("level-solver", "grid", "Solver check", "Tricky Tracks · every level proven optimal", None),
    ("level-progression", "sheet", "Difficulty curve", "Tricky Tracks · 348 levels, 6 worlds", None),
])
GLD += examples("Examples", "Design documents", [
    ("doc-warlordz", "doc", "WarLordZ Tycoon", "Pitch deck", "https://drive.google.com/file/d/1yr5MBhUb8MvKovDDt0-LjpHQ-R6-giY-/view"),
    ("doc-world-wide-word", "doc", "World Wide Word", "Game design deck · 52 Entertainment", "https://docs.google.com/presentation/d/1edWEOYxByuuU2rK8rDtkriO_0OwJ0_p9Z5mDbI0Y-KU/present"),
    ("doc-piano", "doc", "Piano", "Game design doc", "https://drive.google.com/file/d/1Sikpp8sdZ4Ie82xGWpsU-XbGm1_eyLKH/view"),
    ("doc-boxing", "doc", "Boxing Game", "Game design doc", "https://drive.google.com/file/d/1HIaLIK65rpdv7pz_nwTogIlpBagAuuh5/view"),
], light=True)

SED += examples("Examples", "Balancing sheets", [
    ("sheet-merge-royale", "sheet", "Merge Royale", "Balancing v0.8 · 29 units, power ratings", "https://drive.google.com/file/d/1QnU6b3bCq7tRVp3ABVczxEHJL201RmUH/view"),
    ("sheet-boxing-fighters", "sheet", "Boxing Fighters", "Automated balancing sheet", "https://drive.google.com/file/d/1WHwCdvaa3nardMlXhJpr9gSi422Z8EdU/view"),
    ("sheet-bob-shooter", "sheet", "Bob Shooter", "Balancing v1", None),
    ("economy-model", "flow", "Economy model", "Sources, sinks and offers", None),
])

UIUX += examples("Examples", "Wireframes and prototypes", [
    ("ux-world-wide-word", "wire", "World Wide Word", "Figma prototype", "https://www.figma.com/proto/1vmcZVoUcsecugIKSj9xbW/WORLD-WIDE-WORD?page-id=0%3A1"),
    ("ux-triviai", "wire", "TriviAI", "Figma prototype", "https://www.figma.com/proto/tDNSkGiFqqLT8HNTH3B3Vu/TriviAI-(1)?page-id=0%3A1"),
    ("ux-wireframes", "wire", "UX wireframes", "Screen flow, first session", None),
], light=True)

# ---------------------------------------------------------------- WORK

CASUAL = """
<section class="sec slab">
  <div class="wrap">
    <article class="case">
      <div class="case-text">
        <div class="game-id"><img src="%R%images/local/tricky-tracks/icon.png" alt="" width="56" height="56"><div><strong>Tricky Tracks</strong><span>Road puzzle · iOS &amp; Android · 2026</span></div></div>
        <h3>348 levels, shipped with one developer and AI agents</h3>
        <dl class="meta"><dt>Role</dt><dd>Product Owner, game design, art direction</dd><dt>Team</dt><dd>1 Unity developer + my AI agents</dd><dt>Studio</dt><dd>52 Entertainment</dd></dl>
        <ul>
          <li>6 worlds, one mechanic each, 348 solver-verified levels.</li>
          <li>New York world map and onboarding.</li>
          <li>No-Ads IAP and rewarded lives.</li>
          <li>AI-assisted art direction and UA creatives.</li>
        </ul>
        <div class="chips"><span class="chip"><b>6</b> worlds</span><span class="chip"><b>348</b> levels</span><span class="chip"><b>1</b> developer</span></div>
        <div class="links-row"><a class="btn small" href="https://apps.apple.com/us/app/tricky-tracks/id6810664770" target="_blank" rel="noopener">App Store</a><a class="btn small" href="https://play.google.com/store/apps/details?id=com.loop.railconnect" target="_blank" rel="noopener">Google Play</a></div>
      </div>
      <div class="media">
        <div class="phones">
          <img src="%R%images/local/tricky-tracks/play-1.jpg" alt="Tricky Tracks level 17: three roads drawn to the exit" width="738" height="1600" loading="lazy">
          <img src="%R%images/local/tricky-tracks/play-2.jpg" alt="Tricky Tracks night level completed" width="738" height="1600" loading="lazy">
          <img src="%R%images/local/tricky-tracks/play-3.jpg" alt="Tricky Tracks level 40 at night: drawing a road between cabs" width="738" height="1600" loading="lazy">
        </div>
        <figure style="margin:0">
          <div class="wide"><video data-play src="%R%images/local/tricky-tracks/video-diorama-six-worlds.mp4" poster="%R%images/local/tricky-tracks/diorama-six-worlds.jpg" muted loop playsinline preload="metadata" width="1600" height="1000"></video></div>
          <figcaption>The six worlds as a Blender diorama, built with my AI agents.</figcaption>
        </figure>
      </div>
    </article>

    <article class="case flip">
      <div class="case-text">
        <div class="game-id"><img src="%R%images/games/bubble-shooter-rainbow/icon.jpg" alt="" width="56" height="56"><div><strong>Bubble Shooter Rainbow</strong><span>Casual puzzle · Live · 2025–now</span></div></div>
        <h3>+30% revenue on a live game</h3>
        <dl class="meta"><dt>Role</dt><dd>Product Owner, game design</dd><dt>Studio</dt><dd>52 Entertainment (Blackout Lab)</dd></dl>
        <ul>
          <li>Monetization updates: rewarded video +70% Android, +200% iOS.</li>
          <li>Segment-based difficulty (DDA) that lifts booster sales on hard levels.</li>
          <li>Now designing live events.</li>
        </ul>
        <div class="chips"><span class="chip"><b>+30%</b> revenue</span><span class="chip"><b>+70%</b> RV Android</span><span class="chip"><b>+200%</b> RV iOS</span></div>
        <div class="links-row"><a class="btn small" href="https://play.google.com/store/apps/details?id=com.blackout.bubble" target="_blank" rel="noopener">Google Play</a><a class="btn small" href="https://apps.apple.com/us/app/bubble-shooter-rainbow/id1504361627" target="_blank" rel="noopener">App Store</a></div>
      </div>
      <div class="media">
        <div class="phones">
          <img src="%R%images/games/bubble-shooter-rainbow/shot-1.jpg" alt="Bubble Shooter Rainbow level with boosters" width="738" height="1600" loading="lazy">
          <img src="%R%images/games/bubble-shooter-rainbow/shot-2.jpg" alt="Bubble Shooter Rainbow level" width="738" height="1600" loading="lazy">
          <img src="%R%images/games/bubble-shooter-rainbow/shot-3.jpg" alt="Bubble Shooter Rainbow level" width="738" height="1600" loading="lazy">
        </div>
      </div>
    </article>

    <article class="case">
      <div class="case-text">
        <div class="game-id"><img src="%R%images/games/merge-royale/icon.jpg" alt="" width="56" height="56"><div><strong>Merge Royale</strong><span>Merge tower defense · Voodoo · 2022–23</span></div></div>
        <h3>D1 53% and +30% LTV</h3>
        <dl class="meta"><dt>Role</dt><dd>Game &amp; economy design, balancing up to v1.5</dd><dt>Studio</dt><dd>MWM, published by Voodoo</dd></dl>
        <ul>
          <li>Power ratings for 29 units and auto-balancing that cut QA time.</li>
          <li>A/B-tested difficulty layer: +30% LTV.</li>
          <li>Chest and card progression driving IAP and rewarded video.</li>
        </ul>
        <div class="chips"><span class="chip">D1 <b>53%</b></span><span class="chip">LTV <b>+30%</b></span><span class="chip">CPI <b>1.47</b></span><span class="chip">Playtime D3 <b>96 min</b></span></div>
      </div>
      <div class="media">
        <div class="phones">
          <img src="%R%images/games/merge-royale/shot-1.jpg" alt="Merge Royale wave 2 of 8 with merged units" width="738" height="1600" loading="lazy">
          <img src="%R%images/games/merge-royale/shot-2.jpg" alt="Merge Royale battle" width="738" height="1600" loading="lazy">
          <img src="%R%images/games/merge-royale/shot-3.jpg" alt="Merge Royale units" width="738" height="1600" loading="lazy">
        </div>
      </div>
    </article>
  </div>
</section>

<section class="sec dark-2 slab">
  <div class="wrap">
    <div class="head"><p class="eyebrow">Also at 52 Entertainment</p><h2>Live and new casual games</h2><p>Live updates across the portfolio: +20% revenue.</p></div>
    <div class="more">
      <article>
        <div class="shot"><div class="device" style="aspect-ratio:9/16"><video data-play src="%R%images/more/mahjong-ads.mp4" poster="%R%images/more/mahjong-ads.jpg" muted loop playsinline preload="none" width="360" height="640" aria-label="Two Mahjong Wonder ads: beat Grandma's time, and don't let the tray fill up"></video></div></div>
        <div class="body"><p class="eyebrow">UA ads</p><h3>Mahjong Wonder</h3><p>Built the game and its first live event. Market fit with UA and Creative (ROAS, LTV/CPI).</p></div>
      </article>
      <article>
        <div class="shot"><div class="device" style="aspect-ratio:400/508"><video data-play src="%R%images/more/word-search-wheel.mp4" poster="%R%images/more/word-search-wheel.jpg" muted loop playsinline preload="none" width="400" height="508" aria-label="Word Search Quest Lucky Wheel: free spin and premium spin"></video></div></div>
        <div class="body"><p class="eyebrow">Lucky Wheel, in game</p><h3>Word Search Quest</h3><p>Monetization, progression and difficulty updates on a live word game.</p></div>
      </article>
      <article>
        <div class="shot">
          <div class="subsys" aria-label="Dominoes No-Ads subscription system">
            <p class="eyebrow">No-Ads subscription</p>
            <div class="plans">
              <div class="plan hot"><b>Weekly</b><span>3-day free trial</span></div>
              <div class="plan"><b>Monthly</b><span>no trial</span></div>
              <div class="plan"><b>Yearly</b><span>no trial</span></div>
            </div>
            <ol class="flow"><li>Play</li><li>Paywall, capped</li><li>Ad-free game</li></ol>
            <p class="small">A/B by remote config: paywall screen · price · capping</p>
          </div>
        </div>
        <div class="body"><p class="eyebrow">Subscription system</p><h3>Dominoes</h3><p>Designed the No-Ads subscription and the ad capping model (eCPM, retention, playtime).</p></div>
      </article>
    </div>
  </div>
</section>

<section class="sec slab">
  <div class="wrap">
    <div class="head"><p class="eyebrow">30+ games</p><h2>Casual, hybrid casual, hypercasual, trivia</h2><p>At MWM, Homa Games and 52 Entertainment.</p></div>
    <div class="cats" id="wall" data-root="%R%"></div>
  </div>
</section>
"""

VR = """
<section class="sec slab">
  <div class="wrap">
    <div class="tiles" style="--cols:2">
      <div><div class="cover"><img src="%R%images/projects/do-you-speak-vr/cover.jpg" alt="Do You Speak VR" loading="lazy"></div><strong>Do You Speak VR</strong><span>Co-design, specs and UI flows, UX tests with B2B clients.</span></div>
      <div><div class="cover"><img src="%R%images/projects/meeting-simulator/cover.jpg" alt="Meeting Simulator" loading="lazy"></div><strong>Meeting Simulator</strong><span>VR training game for companies.</span></div>
    </div>
  </div>
</section>
"""

ADVER = """
<section class="sec slab">
  <div class="wrap">
    <div class="tiles" style="--cols:2">
      <a href="https://bleutoucan.itch.io/sous-les-jupes" target="_blank" rel="noopener"><div class="cover"><img src="%R%images/projects/sous-les-jupes/cover.jpg" alt="Sous les jupes" loading="lazy"></div><strong>Interactive Music Video</strong><span class="url">bleutoucan.itch.io/sous-les-jupes</span></a>
      <a href="https://heur.itch.io/la-saison-des-lilas" target="_blank" rel="noopener"><div class="cover"><img src="%R%images/projects/la-saison-des-lilas/shot-1.jpg" alt="La Saison des Lilas" loading="lazy"></div><strong>Colorful side-scroller</strong><span class="url">heur.itch.io/la-saison-des-lilas</span></a>
    </div>
  </div>
</section>
"""

PERSO = """
<section class="sec slab">
  <div class="wrap">
    <p class="eyebrow group-title">Cnam-Enjmin student games · 2019–21</p>
    <div class="tiles" style="--cols:2">
      <a href="https://heur.itch.io/the-brittle-ones" target="_blank" rel="noopener"><div class="cover"><img src="%R%images/projects/the-brittle-ones/shot-1.jpg" alt="The Brittle Ones" loading="lazy"></div><strong>The Brittle Ones</strong><span>A dodge-them-all in a brittle, mystical porcelain world.</span><span class="url">heur.itch.io/the-brittle-ones</span></a>
      <a href="https://heur.itch.io/path-of-esthesia" target="_blank" rel="noopener"><div class="cover"><img src="%R%images/projects/path-of-esthesia/shot-1.jpg" alt="Path of Esthesia" loading="lazy"></div><strong>Path of Esthesia</strong><span>A survival game with a sensory-hypersensitive heroine.</span><span class="url">heur.itch.io/path-of-esthesia</span></a>
    </div>
    <p class="eyebrow group-title">Jams</p>
    <div class="tiles">
      <a href="https://khal-zero.itch.io/space-escape" target="_blank" rel="noopener"><div class="cover"><img src="%R%images/projects/space-escape/cover.jpg" alt="Space Escape" loading="lazy"></div><strong>Space Escape</strong><span>Flappy Bird-like made with Processing.</span></a>
      <a href="https://victorcouturieux.itch.io/vayh" target="_blank" rel="noopener"><div class="cover"><img src="%R%images/projects/vayh/shot-3.jpg" alt="VAYH" loading="lazy"></div><strong>VAYH</strong><span>Made during Global Game Jam 2020.</span></a>
      <a href="https://khal-zero.itch.io/like-a-sparkling-daylight" target="_blank" rel="noopener"><div class="cover"><img src="%R%images/projects/like-a-sparkling-daylight/cover.jpg" alt="Like a Sparkling Daylight" loading="lazy"></div><strong>Like a Sparkling Daylight</strong><span>Unity, 2019.</span></a>
      <a href="https://khal-zero.itch.io/furious-parry" target="_blank" rel="noopener"><div class="cover"><img src="%R%images/projects/furious-parry/shot-1.jpg" alt="Furious Parry" loading="lazy"></div><strong>Furious Parry</strong><span>Parry every attack, store Fury, punish.</span></a>
      <a href="https://theatrevignon.itch.io/trauma" target="_blank" rel="noopener"><div class="cover"><img src="%R%images/projects/trauma/cover.jpg" alt="TRAUMA" loading="lazy"></div><strong>T R A U M A</strong><span>Global Game Jam: a 3D/2D game about recovering senses.</span></a>
    </div>
  </div>
</section>

<section class="sec dark-2 slab" id="lab">
  <div class="wrap lab">
    <a class="window" href="%R%lab/fenetre/index.html" aria-label="Open the Window prototype" id="window-preview">
      <div class="room" id="room">
        <div class="wall w-back"></div><div class="wall w-ceil"></div><div class="wall w-floor"></div><div class="wall w-left"></div><div class="wall w-right"></div>
        <span class="ball b1"></span><span class="ball b2"></span><span class="ball b3"></span><span class="star"></span>
      </div>
      <span class="lab-badge">Move your mouse</span>
    </a>
    <div class="lab-text">
      <p class="eyebrow">Lab · Prototype</p>
      <h2>Window: a toy box you look into</h2>
      <p>Your webcam tracks your head, on your device. The 3D view follows you: lean to find the 3 hidden stars.</p>
      <ol class="steps">
        <li>MediaPipe face tracking, smoothed with a One Euro filter.</li>
        <li>Off-axis projection in three.js.</li>
        <li>Mouse or gyroscope fallback. Nothing leaves your device.</li>
      </ol>
      <div><a class="btn fill" href="%R%lab/fenetre/index.html">Open the Window</a></div>
    </div>
  </div>
</section>
"""

CONTACT = pagehead("About me", "", "Who are you dealing with?") + """
<section class="sec slab">
  <div class="wrap about">
    <div class="bio">
      <p><strong>Senior Game Designer, mobile F2P, Paris.</strong> 7 years in games, 5 in mobile: new and live games at 52 Entertainment and MWM (published by Voodoo).</p>
      <p>Finance (Panthéon-Sorbonne), management (TBS), then game design (Cnam-Enjmin). I design the fun and the business model together, and I prototype with my own AI agents.</p>
      <p>Off work: interactive art, music and DJing, drawing, football, dance, boxing.</p>
      <p><strong>Open to senior roles and freelance missions.</strong></p>
      <div class="contact-row">
        <span class="mail"><span id="mail">jadberrada8@gmail.com</span><button class="btn small fill" id="copy" type="button">Copy</button></span>
        <a class="btn" href="tel:+33611782100">(+33) 6 11 78 21 00</a>
      </div>
      <div class="contact-row">
        <a class="btn fill" href="mailto:jadberrada8@gmail.com?subject=Meeting">Book a meeting</a>
        <a class="btn" href="https://www.malt.fr/profile/jadberrada" target="_blank" rel="noopener">Malt</a>
        <a class="btn" href="https://www.linkedin.com/in/jad-b-b7395213b/" target="_blank" rel="noopener">LinkedIn</a>
        <a class="btn" href="https://khal-zero.itch.io/" target="_blank" rel="noopener">Itch</a>
        <a class="btn" href="%R%cv/Jad_Berrada_CV_EN.pdf" target="_blank" rel="noopener">CV</a>
      </div>
    </div>
    <ol class="timeline">
      <li class="now"><small>2024 – now</small><strong>52 Entertainment · Senior Game Designer</strong><span>New &amp; live games</span></li>
      <li><small>2022 – 2023</small><strong>MWM · Game Designer</strong><span>New games, balancing, monetization</span></li>
      <li><small>2021</small><strong>Homa Games · Game Design Assistant</strong><span>Prototypes, monetization features</span></li>
      <li><small>2019 – 2021</small><strong>Cnam-Enjmin · Master's in Game Design</strong><span>Unity, Unreal Engine 4</span></li>
      <li><small>2018 – 2019</small><strong>Persistant Studios · Junior Product Owner, VR</strong><span>Two educational VR games</span></li>
    </ol>
  </div>
</section>
"""

D = "Jad Berrada, senior game designer, mobile F2P: new and live casual games, monetization, live ops, prototyping with AI agents."
SEARCH = ('<meta name="claude:search" content="Portfolio site of a senior mobile game designer, black-on-black textured style with serif titles '
          'and paper-white sections. Visitors watch looping gameplay of casual mobile games, browse services and work pages, '
          'and find contact links. A game designer showcase and resume site.">\n'
          '<link rel="artifact-thumbnail" href="images/hero/tricky-tracks.jpg">\n')

page("index.html", "jadBgames · Jad Berrada, Senior Game Designer", D, HOME, SEARCH)
SERVICES = (pagehead("Services", "", "Three specialities, one goal: games that are fun and that pay.")
    + anchors([("game-level-design", "Game & Level Design"), ("system-economy-design", "System & Economy Design"), ("ui-ux-design", "UI & UX Design")])
    + spec("game-level-design", "01", "Game Design", "& Level Design", "Docs that align a team, levels that teach.") + GLD
    + spec("system-economy-design", "02", "Systems Design", "& Economy Design", "Balancing, progression, monetization.") + SED
    + spec("ui-ux-design", "03", "UI/UX Design", "Optimal user experience", "Fast Figma prototypes and clean flows.") + UIUX
    + '<section class="sec slab endcta"><div class="wrap"><h2>A game to design or to fix?</h2>'
      '<a class="btn fill" href="mailto:jadberrada8@gmail.com?subject=Meeting">Book a meeting</a></div></section>\n')

WORK = (pagehead("Work", "", "30+ games, VR, advergames and personal projects.")
    + anchors([("casual-games", "Casual Games"), ("vr", "Virtual Reality"), ("advergames", "Advergames"), ("personal-projects", "Personal Projects")])
    + spec("casual-games", "01", "Casual Games", "", "From v0.0 prototypes to live titles. KPIs under NDA are shown as relative changes.") + CASUAL
    + spec("vr", "02", "Virtual Reality", "", "Educational VR games · Persistant Studios (Digital &amp; Human) · 2018–19") + VR
    + spec("advergames", "03", "Advergames", "", "An interactive music video and a side-scroller.") + ADVER
    + spec("personal-projects", "04", "Personal Projects", "", "Student games, game jams and my lab.") + PERSO)

page("services/index.html", "Services · jadBgames", D, SERVICES)
page("work/index.html", "Work · jadBgames", D, WORK)
for old, tgt in [("services/game-level-design", "../index.html#game-level-design"), ("services/system-economy-design", "../index.html#system-economy-design"),
                 ("services/ui-ux-design", "../index.html#ui-ux-design"), ("work/casual-games", "../index.html#casual-games"),
                 ("work/vr", "../index.html#vr"), ("work/advergame", "../index.html#advergames"), ("work/personal-projects", "../index.html#personal-projects")]:
    redirect(old + "/index.html", tgt)
page("contact/index.html", "About & Contact · jadBgames", D, CONTACT)
