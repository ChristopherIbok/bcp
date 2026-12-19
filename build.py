"""Builds the BCP website (index.html + legal pages) from the brand logo data. Run: python3 build.py"""
import json, os, re, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
LOGO = json.load(open(os.path.join(SKILL, "BCP YouTube Intro Outro/src/logoData.json")))
SVG = os.path.join(SKILL, "BCP Brand System/svg")
SITE_OLD = os.path.join(SKILL, "BCP Site")

os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
for f in ("bcp-favicon.svg", "bcp-horizontal-white.svg", "bcp-mark-white.svg"):
    shutil.copy(os.path.join(SVG, f), os.path.join(HERE, "img", f))


def logo_svg(cls, title=True):
    body = f'<path class="lg-body" d="{LOGO["mark"][0]}"/>'
    bars = "".join(f'<path class="lg-bar lg-bar{i}" d="{d}"/>' for i, d in enumerate(LOGO["mark"][1:], 1))
    lines = "".join(f'<g class="lg-line lg-line{i}">{p}</g>' for i, p in enumerate(LOGO["lines"], 1))
    t = '<title>Business Carpentry Podcast</title>' if title else ''
    return (f'<svg class="{cls}" viewBox="0 0 177.684 72.4" role="img" aria-label="Business Carpentry Podcast" '
            f'fill="currentColor">{t}<g class="lg-mark">{body}{bars}</g><g class="lg-words">{lines}</g></svg>')


EPISODES = [
    dict(n="03", id="lDmTi0t4nnw", q="Can you start a food business for under $10?",
         guest="Emem Sampson", role="CEO, GeeCee Home Foods"),
    dict(n="02", id="ueBZzeAKEHk", q="Should you ever owe your staff salaries?",
         guest="Ambassador Emmanuel Chigbogu", role="GMD, LEIL Group"),
    dict(n="01", id="xMqmva4NfWM", q="How did he make his first million singing in Ibibio?",
         guest="Progress Effiong", role="Gospel artist and music entrepreneur"),
]
RUN = [  # stage, segment, what happens, minutes
    ("01", "Cold open", "A short preview of the best moment in the episode.", 0.45, "0:27"),
    ("02", "Host opening", "Esther introduces the topic of the day.", 0.5, "0:30"),
    ("03", "Guest intro", "Who the guest is and what they have built.", 1, "1:00"),
    ("04", "Conversation, part 1", "How the business started and where the money comes from.", 17, "≈ 17 min"),
    ("05", "Conversation, part 2", "Systems, staff and the lessons they learned.", 18, "≈ 18 min"),
    ("06", "Conversation, part 3", "Mistakes, what they would do differently, and leadership.", 18, "≈ 18 min"),
    ("07", "Takeaway", "One closing question and the key lesson to remember.", 2, "2:00"),
    ("08", "Thanks and outro", "Thanks to sponsors, then links to watch next.", 1.3, "1:20"),
]
RATES = [
    ("Intro", "Title sponsor", "Opening ad read, logo, pinned link", 150000),
    ("Foundation", "", "“Presented by” mention, branded topic, lower-third logo", 120000),
    ("Toolbox", "", "30–60 second ad or demo, product visual, promo code", 90000),
    ("The Workshop", "Guest spotlight", "Guest introduction, tagline, social clip", 60000),
    ("Community or Q&A", "", "Shoutout, sponsored question or giveaway", 40000),
    ("Outro", "", "Call-to-action mention, end-card logo", 25000),
]
SOCIAL = [
    ("YouTube", "https://www.youtube.com/@businesscarpentry", "Full episodes"),
    ("Instagram", "https://www.instagram.com/businesscarpentry", "Reels and posts"),
    ("TikTok", "https://www.tiktok.com/@businesscarpentry", "Short clips"),
    ("Facebook", "https://www.facebook.com/businesscarpentry", "Clips and community"),
]
EMAIL = "businesscarpentrypodcast@gmail.com"
YT = SOCIAL[0][1]

# next episode teaser (Coming Soon section); switches to "Out now" by itself once the time passes
NEXT = dict(n="04", day="Tuesday 22 December", iso="2026-12-22T17:00:00Z", gcal="20261222T170000Z/20261222T180000Z",
            times="5pm UK · 6pm Lagos · 12pm New York", q="Who takes the chair next?")
from urllib.parse import quote
gcal = ("https://calendar.google.com/calendar/render?action=TEMPLATE&text=" + quote(f"Business Carpentry Podcast: Episode {NEXT['n']} premiere")
        + f"&dates={NEXT['gcal']}&details=" + quote(f"New episode on YouTube: {YT}") + "&location=" + quote(YT))

ep_html = "".join(f'''
<a class="ep" data-reveal href="https://youtu.be/{e["id"]}" target="_blank" rel="noopener">
  <span class="ep-img"><img src="img/ep-{e["id"]}.jpg" alt="Episode {e["n"]} thumbnail" loading="lazy" width="1280" height="720"><span class="play" aria-hidden="true"></span></span>
  <span class="ep-n">Episode {e["n"]}</span>
  <span class="ep-q">{e["q"]}</span>
  <span class="ep-g">with {e["guest"]}, {e["role"]}</span>
</a>''' for e in EPISODES)

total = sum(r[3] for r in RUN)
run_bar = "".join(f'<span style="--w:{max(r[3] / total * 100, 1.6):.2f}%" class="seg seg-{i}" title="{r[1]}"></span>' for i, r in enumerate(RUN))
run_rows = "".join(f'''<li data-reveal><b>{r[0]}</b><span><strong>{r[1]}</strong>{r[2]}</span><em>{r[4]}</em></li>''' for r in RUN)
rate_rows = "".join(f'''<li data-reveal class="{"top" if i == 0 else ""}"><span class="r-n">{i + 1:02d}</span>
<span class="r-t"><strong>{r[0]}</strong>{f'<i>{r[1]}</i>' if r[1] else ''}<small>{r[2]}</small></span>
<span class="r-p">₦<b data-count="{r[3]}">{r[3]:,}</b></span></li>''' for i, r in enumerate(RATES))
soc_html = "".join(f'<a class="soc" data-reveal href="{u}" target="_blank" rel="noopener"><strong>{n}</strong><span>{d}</span><i aria-hidden="true">→</i></a>' for n, u, d in SOCIAL)

css = open(os.path.join(HERE, "site.css")).read()
js = open(os.path.join(HERE, "site.js")).read()

html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Business Carpentry Podcast</title>
<meta name="description" content="A video podcast about how real businesses are built. Each episode, host Esther Nicholas talks with one business owner about the money, the people, the mistakes and the lessons.">
<meta property="og:title" content="Business Carpentry Podcast">
<meta property="og:description" content="Honest conversations with people who built real businesses.">
<meta property="og:image" content="https://business-carpentry-podcast.netlify.app/img/og.png">
<meta property="og:type" content="website">
<meta property="og:url" content="https://business-carpentry-podcast.netlify.app/">
<link rel="canonical" href="https://business-carpentry-podcast.netlify.app/">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#6910E8">
<link rel="icon" href="img/bcp-favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400;12..96,600;12..96,800&family=Chivo+Mono:wght@400;500&family=Instrument+Sans:ital,wght@0,400;0,500;0,600;1,500&display=swap" rel="stylesheet">
<script>document.documentElement.classList.add('js')</script>
<style>{css}</style>
</head>
<body id="top">
<a class="skip" href="#main">Skip to content</a>
<header class="nav" id="nav">
  <a class="nav-logo" href="#top" aria-label="Business Carpentry Podcast, back to top">{logo_svg("logo-sm", False)}</a>
  <button class="menu" id="menu" aria-expanded="false" aria-controls="links"><span></span><span></span><span class="sr">Menu</span></button>
  <nav id="links" aria-label="Main">
    <a href="#show">The show</a><a href="#studio">On set</a><a href="#episodes">Episodes</a><a href="#run">Episode format</a><a href="#sponsor">Sponsor</a><a href="#contact">Contact</a>
    <a class="btn btn-y nav-cta" href="{YT}" target="_blank" rel="noopener">Watch on YouTube</a>
  </nav>
</header>

<main id="main">
<section class="hero">
  <div class="hero-photo" aria-hidden="true"><img src="img/hero-set.jpg" alt="" width="1400" height="554" data-parallax="0.12"></div>
  <div class="hero-in">
    <div class="hero-txt">
      <a class="pill" data-reveal href="#soon"><b>Coming soon</b><span>Episode {NEXT["n"]} drops {NEXT["day"].split()[0]} {" ".join(NEXT["day"].split()[1:])}</span><i aria-hidden="true">→</i></a>
      <p class="kicker" data-reveal>Long-form video podcast · New episodes on YouTube</p>
      <h1 data-reveal>What does it take to build a business that lasts?</h1>
      <p class="lede" data-reveal>Each episode, host Esther Nicholas sits down with one business owner for an honest conversation about how they built it: the money, the people, the mistakes and what they would do differently.</p>
      <div class="cta" data-reveal>
        <a class="btn btn-y" href="https://youtu.be/{EPISODES[0]["id"]}" target="_blank" rel="noopener">Watch the latest episode</a>
        <a class="btn btn-o" href="#sponsor">Sponsor a segment</a>
      </div>
    </div>
    <div class="hero-art" aria-hidden="true">
      <a href="#top" tabindex="-1" class="hero-logo-link">{logo_svg("logo-hero", False)}</a>
      <p class="type" id="type" data-text="Measure twice. Build once."></p>
    </div>
  </div>
</section>

<section class="soon" id="soon" aria-labelledby="soon-h">
  <div class="soon-bg" aria-hidden="true"><img src="img/hero-set.jpg" alt="" width="1400" height="554" loading="lazy" data-parallax="0.1"></div>
  <div class="soon-glow" aria-hidden="true"></div>
  <div class="wrap soon-in">
    <p class="soon-tag" data-reveal><span class="live-dot" aria-hidden="true"></span><span id="soon-tag">Episode {NEXT["n"]} · New episode</span></p>
    <h2 class="soon-h" id="soon-h"><span class="sw1">Coming</span> <span class="sw2"><span>Soon</span></span></h2>
    <p class="soon-q" data-reveal id="soon-q">{NEXT["q"]}</p>
    <p class="soon-date" data-reveal><b>{NEXT["day"]}</b><span>{NEXT["times"]}</span></p>
    <div class="cd" id="cd" data-target="{NEXT["iso"]}" data-reveal role="timer" aria-label="Time until Episode {NEXT["n"]} goes live">
      <div><b data-u="d">--</b><span>Days</span></div><div><b data-u="h">--</b><span>Hours</span></div><div><b data-u="m">--</b><span>Minutes</span></div><div><b data-u="s">--</b><span>Seconds</span></div>
    </div>
    <div class="cta" data-reveal id="soon-cta">
      <a class="btn btn-y" href="{YT}?sub_confirmation=1" target="_blank" rel="noopener">Subscribe so you don't miss it</a>
      <a class="btn btn-o" href="{gcal}" target="_blank" rel="noopener">Add to calendar</a>
    </div>
  </div>
</section>

<div class="band" aria-hidden="true"><div class="band-in"><span>Real business owners</span><span>Honest conversations</span><span>Practical lessons</span><span>New episodes on YouTube</span><span>Real business owners</span><span>Honest conversations</span><span>Practical lessons</span><span>New episodes on YouTube</span></div></div>

<section class="show" id="show">
  <div class="wrap two">
    <div>
      <p class="label" data-reveal>The show</p>
      <h2 data-reveal>Honest conversations with people who built real businesses.</h2>
      <figure class="ph host-ph" data-reveal style="--dl:.15s"><div class="ph-in"><img src="img/host-esther.jpg" alt="Host Esther Nicholas on the Business Carpentry Podcast set" width="720" height="900" loading="lazy" data-parallax="0.06"></div><figcaption><b>Esther Nicholas</b><span>Host</span></figcaption></figure>
    </div>
    <div>
      <p data-reveal>Business Carpentry Podcast is a video podcast about how real businesses are built. In each episode, host Esther Nicholas talks with one founder or business owner who has done the work, and they explain what it really took.</p>
      <p data-reveal>No overnight-success stories. Plain words, honest mistakes, and one practical takeaway you can use on Monday.</p>
      <dl class="facts">
        <div data-reveal><dt>Format</dt><dd>Video podcast, about 60 minutes</dd></div>
        <div data-reveal><dt>Host</dt><dd>Esther Nicholas</dd></div>
        <div data-reveal><dt>Guests</dt><dd>Founders, operators and makers</dd></div>
        <div data-reveal><dt>Watch</dt><dd>YouTube, plus clips on Instagram, TikTok and Facebook</dd></div>
      </dl>
    </div>
  </div>
</section>

<section class="studio" id="studio">
  <div class="wrap">
    <div class="head"><div><p class="label" data-reveal>On set</p><h2 data-reveal>Who sits in the chair across from the host?</h2></div>
    <p class="studio-note" data-reveal>Real founders, real conversations, filmed on set in 4K. These are stills from the episodes.</p></div>
    <div class="gal">
      <figure class="ph g1" data-reveal><div class="ph-in"><img src="img/set-ep01-wide.jpg" alt="Progress Effiong and host Esther Nicholas in conversation on set" width="1600" height="900" loading="lazy" data-parallax="0.08"></div><figcaption><b>Ep 01</b><span>Progress Effiong with Esther Nicholas</span></figcaption></figure>
      <figure class="ph g2" data-reveal style="--dl:.08s"><div class="ph-in"><img src="img/set-ep01-host.jpg" alt="Host Esther Nicholas opening Episode 01" width="1000" height="563" loading="lazy" style="object-position:53% 50%"></div><figcaption><b>Host</b><span>Esther Nicholas</span></figcaption></figure>
      <figure class="ph g3" data-reveal style="--dl:.16s"><div class="ph-in"><img src="img/set-ep02-guest.jpg" alt="Ambassador Emmanuel Chigbogu speaking on Episode 02" width="1000" height="563" loading="lazy" style="object-position:40% 50%"></div><figcaption><b>Ep 02</b><span>Amb. Emmanuel Chigbogu</span></figcaption></figure>
      <figure class="ph g4" data-reveal style="--dl:.24s"><div class="ph-in"><img src="img/set-ep01-guest.jpg" alt="Progress Effiong explaining his music business" width="1000" height="563" loading="lazy"></div><figcaption><b>Ep 01</b><span>Progress Effiong</span></figcaption></figure>
      <figure class="ph g5" data-reveal><div class="ph-in"><img src="img/set-ep02-host.jpg" alt="Host Esther Nicholas listening on Episode 02" width="1000" height="563" loading="lazy" style="object-position:50% 70%"></div><figcaption><b>Ep 02</b><span>Esther Nicholas</span></figcaption></figure>
      <figure class="ph g6" data-reveal style="--dl:.1s"><div class="ph-in"><img src="img/set-ep01-guest-close.jpg" alt="Close-up of Progress Effiong on set" width="1000" height="563" loading="lazy" style="object-position:50% 40%"></div><figcaption><b>Ep 01</b><span>Progress Effiong</span></figcaption></figure>
    </div>
  </div>
</section>

<section class="episodes" id="episodes">
  <div class="wrap">
    <div class="head"><div><p class="label" data-reveal>Episodes</p><h2 data-reveal>Watch the latest conversations.</h2></div>
    <a class="btn btn-y" data-reveal href="{YT}" target="_blank" rel="noopener">All episodes on YouTube</a></div>
    <div class="eps">{ep_html}</div>
  </div>
</section>

<section class="run" id="run">
  <div class="wrap">
    <p class="label" data-reveal>Episode format</p>
    <h2 data-reveal>What happens in each episode?</h2>
    <div class="blueprint" data-reveal>
      <div class="tb"><span>About 60 minutes</span></div>
      <div class="bar">{run_bar}</div>
      <div class="stages"><span>Start</span><span>Main conversation</span><span>End</span></div>
    </div>
    <ol class="rows">{run_rows}</ol>
  </div>
</section>

<section class="sponsor" id="sponsor">
  <div class="wrap two">
    <div class="sp-l">
      <p class="label" data-reveal>Sponsor rate card</p>
      <h2 data-reveal>Put your brand in front of business owners.</h2>
      <p data-reveal>Six segments per episode, priced from the highest-attention slot down. One sponsor per segment. Launch pricing in Nigerian Naira.</p>
      <div class="deals" data-reveal>
        <p><span>Intro + Toolbox + Outro</span><b>₦230,000</b></p>
        <p><span>3 or more episodes</span><b>15% off</b></p>
        <p><span>Full season, 10 episodes</span><b>25% off</b></p>
        <p><span>Founding sponsor</span><b>Rate locked</b></p>
      </div>
      <p class="total" data-reveal>All six segments: <b>₦485,000</b> per episode</p>
      <div class="cta" data-reveal><a class="btn btn-p" href="mailto:{EMAIL}?subject=Sponsoring%20Business%20Carpentry%20Podcast">Book a segment</a><button class="btn btn-o2 copy" data-copy="{EMAIL}" type="button">Copy email</button></div>
    </div>
    <ol class="rates">{rate_rows}</ol>
  </div>
</section>

<section class="contact" id="contact">
  <div class="wrap">
    <p class="label" data-reveal>Follow and contact</p>
    <h2 data-reveal>Know a business owner who should watch this?</h2>
    <div class="socs">{soc_html}</div>
    <div class="mail" data-reveal>
      <p>Guests, sponsors and press</p>
      <a href="mailto:{EMAIL}">{EMAIL}</a>
      <button class="btn btn-y copy" data-copy="{EMAIL}" type="button">Copy email</button>
    </div>
  </div>
</section>
</main>

<footer class="foot">
  <div class="wrap foot-in">
    <a class="foot-logo" href="#top" aria-label="Back to top">{logo_svg("logo-ft", False)}</a>
    <nav aria-label="Legal"><a href="privacy.html">Privacy Policy</a><a href="terms.html">Terms of Service</a><a href="privacy.html#data-deletion">Data deletion</a></nav>
    <p>© 2026 Business Carpentry Podcast · Measure twice. Build once.</p>
  </div>
</footer>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<script>{js}</script>
</body>
</html>
'''
open(os.path.join(HERE, "index.html"), "w").write(html)

# legal pages: reuse the existing copy, restyle with the brand
legal_css = """:root{--purple:#6910E8;--yellow:#FFF200;--ink:#0E0A14;--lilac:#F1E8FE}
*{box-sizing:border-box}body{margin:0;font:17px/1.65 "Instrument Sans",system-ui,sans-serif;color:var(--ink);background:#fff}
header{background:var(--purple);color:#fff;padding:28px 24px 40px;background-image:linear-gradient(rgba(255,255,255,.07) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.07) 1px,transparent 1px);background-size:40px 40px}
header .wrap,main,footer{max-width:760px;margin:0 auto}
header a.brand{display:inline-block}header a.brand img{height:44px;display:block}
header h1{font:800 clamp(32px,5vw,48px)/1.05 "Bricolage Grotesque",sans-serif;margin:28px 0 0;letter-spacing:-.02em}
header .bar{display:block;width:64px;height:6px;background:var(--yellow);margin-top:18px}
main{padding:40px 24px}h2{font:600 22px/1.2 "Bricolage Grotesque",sans-serif;color:var(--purple);margin-top:2em}
a{color:var(--purple)}nav a{margin-right:18px;font-weight:600}
footer{padding:24px;border-top:1px solid #eee;font-size:.9rem;color:#555}.muted{color:#555}"""
open(os.path.join(HERE, "legal.css"), "w").write(legal_css)
FONT = '<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,800&family=Instrument+Sans:wght@400;600&display=swap" rel="stylesheet"><link rel="icon" href="img/bcp-favicon.svg" type="image/svg+xml">'
for f in ("privacy.html", "terms.html"):
    s = open(os.path.join(SITE_OLD, f)).read()
    s = s.replace('<link rel="stylesheet" href="style.css">', FONT + '<link rel="stylesheet" href="legal.css">')
    s = re.sub(r'<a class="brand" href="index.html">[^<]*</a>', '<a class="brand" href="index.html"><img src="img/bcp-horizontal-white.svg" alt="Business Carpentry Podcast, home"></a>', s)
    open(os.path.join(HERE, f), "w").write(s)
print("built")

# deployable folder (no build sources)
DIST = os.path.join(HERE, "dist")
shutil.rmtree(DIST, ignore_errors=True)
os.makedirs(os.path.join(DIST, "img"))
for f in ("index.html", "privacy.html", "terms.html", "legal.css"):
    shutil.copy(os.path.join(HERE, f), DIST)
for f in os.listdir(os.path.join(HERE, "img")):
    shutil.copy(os.path.join(HERE, "img", f), os.path.join(DIST, "img"))
open(os.path.join(DIST, "404.html"), "w").write('<!DOCTYPE html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=/"><title>Business Carpentry Podcast</title><a href="/">Back to Business Carpentry Podcast</a>')
print("dist ready")
