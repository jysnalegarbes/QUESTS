"""Write the inner pages of the Westhills demo from tools/content.json.

    python tools/build-pages.py      (then it runs sync-partials.py)

Pages: about, services, service-<slug> (3), blogs, blog-<n> (6), contact.
index.html is hand-written and only gets its header/footer synced.
The output is plain HTML; edit the templates here, not the generated files.
"""
import html
import io
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = json.load(io.open(os.path.join(ROOT, 'tools', 'content.json'), encoding='utf-8'))
SVC = DATA['services']
POSTS = DATA['posts']
e = html.escape

ARROW_L = '<svg viewBox="0 0 20 14" aria-hidden="true"><path d="M19 7H1M7 1 1 7l6 6" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>'
ARROW_R = '<svg viewBox="0 0 20 14" aria-hidden="true"><path d="M1 7h18M13 1l6 6-6 6" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>'


def head(title, desc, page, preload=''):
    pre = '\n  <link rel="preload" as="image" href="./assets/img/%s">' % preload if preload else ''
    return f'''<!DOCTYPE html>
<html lang="en" class="no-js">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)} — Westhills Group LLC (website design demo)</title>
  <meta name="description" content="{e(desc)}">
  <!-- A portfolio demo, not the company's site: keep it out of search results -->
  <meta name="robots" content="noindex">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;700;800&family=Inter:wght@700&family=Merriweather:wght@400;700;900&display=swap">
  <link rel="stylesheet" href="./vendor/lenis.css">
  <link rel="stylesheet" href="./css/style.css">
  <link rel="stylesheet" href="./css/pages.css">{pre}
  <script>
    document.documentElement.classList.replace('no-js', 'js');
    // Safety: never leave the page hidden if a script fails
    setTimeout(function () {{ document.documentElement.classList.add('is-ready'); }}, 2500);
  </script>
</head>

<body data-page="{page}">
  <!-- @header -->
  <!-- /@header -->

  <main id="main">
'''


def foot(extra=''):
    js = ''.join('\n  <script src="./js/%s" defer></script>' % s for s in extra.split()) if extra else ''
    return f'''  </main>

  <!-- @footer -->
  <!-- /@footer -->

  <script src="./vendor/gsap.min.js" defer></script>
  <script src="./vendor/ScrollTrigger.min.js" defer></script>
  <script src="./vendor/SplitText.min.js" defer></script>
  <script src="./vendor/lenis.min.js" defer></script>
  <script src="./js/lines-gl.js" defer></script>
  <script src="./js/site.js" defer></script>{js}
</body>
</html>
'''


def hero(crumbs, title):
    links = []
    for i, (label, href) in enumerate(crumbs):
        last = i == len(crumbs) - 1
        links.append('<span aria-current="page">%s</span>' % e(label) if last else '<a href="%s">%s</a>' % (href, e(label)))
    return f'''    <section class="page-hero" data-intro aria-labelledby="page-title">
      <div class="lines" aria-hidden="true">
        <img class="lines__img" src="./assets/img/hero-bg.webp" alt="" width="1839" height="1004">
        <canvas class="lines__gl" data-lines-gl="./assets/img/hero-bg.webp"></canvas>
      </div>
      <div class="page-hero__inner container">
        <nav class="page-hero__crumbs" aria-label="Breadcrumb">{' / '.join(links)}</nav>
        <h1 class="page-hero__title" id="page-title">{e(title)}</h1>
      </div>
    </section>
'''


def deco_lines():
    return '''      <div class="lines" aria-hidden="true">
        <img class="lines__img" src="./assets/img/hero-bg.webp" alt="" width="1839" height="1004" loading="lazy">
        <canvas class="lines__gl" data-lines-gl="./assets/img/hero-bg.webp"></canvas>
      </div>
'''


def write(name, text):
    path = os.path.join(ROOT, name)
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    print('wrote', name)


def meta(p):
    return '<p class="blog-meta"><span class="tag--green">%s</span><time datetime="2025-03-28">28 March 2025</time></p>' % e(p['tag'])


# ---------------------------------------------------------------- About

def about():
    stats = [('250', '+', 'Businesses Served', ''), ('1000', '+', 'Compliance &amp; Audit Reports Completed', ''),
             ('15', '+', 'International Expansion Projects', ''), ('500', 'M+', 'In Financial Transactions Managed', '$')]
    stat_html = ''.join(
        f'<div class="stat"><strong data-count="{n}" data-suffix="{suf}" data-prefix="{pre}">{pre}{int(n):,}{suf}</strong><span>{label}</span></div>'
        for n, suf, label, pre in stats)
    serve = ['Start-ups and entrepreneurs', 'Mid-sized companies planning expansion',
             'Enterprises preparing for mergers or global transitions', 'Businesses requiring ongoing financial management and compliance']
    values = [('integrity', 'Integrity', 'We prioritize honesty and transparency in every engagement.'),
              ('excellence', 'Excellence', 'We deliver high-quality results with a meticulous eye for detail.'),
              ('partnership', 'Partnership', 'We build lasting relationships and serve as true business allies.'),
              ('adaptability', 'Adaptability', 'We stay ahead of industry shifts to keep our clients future-ready.'),
              ('growth', 'Growth-Oriented', 'Your success is our goal, and we align every service to support it.')]
    alts = {'integrity': 'Two colleagues shaking hands across a desk', 'excellence': 'A team celebrating a result together',
            'partnership': 'Business partners working side by side', 'adaptability': 'A professional adjusting plans on a tablet',
            'growth': 'A rising chart drawn over a city skyline'}
    out = head('About Us', 'About Westhills Group LLC: the team, the businesses it serves and its core values. A website design demo by Jayson Alegarbes.', 'about')
    out += hero([('Home', 'index.html'), ('About Us', '')], 'About Us')
    out += f'''
    <section class="about-intro" aria-labelledby="about-title">
      <span class="about-intro__rect" data-reveal="up" aria-hidden="true"></span>
      <div class="about-intro__photo" data-reveal="up" data-delay="0.1">
        <img src="./assets/img/about-team.webp" alt="The Westhills team going over documents together around a laptop" width="996" height="664">
      </div>
      <div class="about-intro__copy" data-reveal="right">
        <p class="eyebrow">About Westhills Group LLC</p>
        <h2 class="h-block" id="about-title">Empowering Businesses with Strategic Financial Management</h2>
        <p class="lede">At Westhills Group LLC, we believe that strong financial management is the backbone of sustainable business success. Founded on the principles of precision, integrity, and partnership, our firm delivers comprehensive financial solutions that help businesses grow, adapt, and thrive in competitive markets.</p>
        <a class="btn btn--green" href="services.html">Learn more</a>
      </div>
    </section>

    <section class="stats" aria-label="Westhills in numbers">
      <div class="stats__row">{stat_html}</div>
    </section>

    <section class="serve" aria-labelledby="serve-title">
      <div class="serve__copy">
        <div data-reveal="left">
          <p class="eyebrow">Who We Serve</p>
          <h2 class="h-block" id="serve-title">We proudly work with:</h2>
        </div>
        <ul class="serve__list" data-stagger-group>
          {''.join('<li data-stagger><span class="diamond" aria-hidden="true"></span>%s</li>' % e(s) for s in serve)}
        </ul>
      </div>
      <div class="serve__visual">
        <span class="serve__rect" data-reveal="right" aria-hidden="true"></span>
        <div class="serve__img serve__img--a" data-reveal="up" data-delay="0.15"><img src="./assets/img/serve-3.webp" alt="A team gathered around a laptop in a meeting room" width="550" height="665" loading="lazy"></div>
        <div class="serve__img serve__img--b" data-reveal="up"><img src="./assets/img/serve-1.webp" alt="A golden globe with glowing network lines over financial papers" width="996" height="663" loading="lazy"></div>
        <div class="serve__img serve__img--c" data-reveal="up" data-delay="0.25"><img src="./assets/img/serve-2.webp" alt="Two colleagues reviewing plans at a sunny desk" width="996" height="664" loading="lazy"></div>
      </div>
    </section>

    <section class="values" aria-labelledby="values-title" data-values>
      <h2 class="h-block" id="values-title" data-split>Our Core Values</h2>
      <ul class="values__list" data-stagger-group>
        {''.join(f'<li class="value" data-stagger data-value="{k}" tabindex="0"><h3>{t}</h3><p>{d}</p></li>' for k, t, d in values)}
      </ul>
      <div class="values__visual" data-values-visual data-reveal="zoom" aria-hidden="true">
        <span class="values__card"></span>
        <div class="values__photo">
          {''.join(f'<img src="./assets/img/cv-{k}.webp" alt="" data-value-img="{k}" loading="lazy">' for k, _, _ in values)}
        </div>
      </div>
    </section>
'''
    out += foot('about.js')
    write('about.html', out)


# ---------------------------------------------------------------- Services

def services():
    out = head('Services', 'Finance and accounting, corporate strategy and human resources services from Westhills Group LLC. A website design demo by Jayson Alegarbes.', 'services')
    out += hero([('Home', 'index.html'), ('Services', '')], 'Services')
    out += '''
    <section class="svc-intro container" aria-labelledby="svc-title">
      <div data-reveal="up">
        <p class="eyebrow">Our Services</p>
        <h2 class="section-title" id="svc-title">Strategic Financial Management That Drives Sustainable Growth</h2>
      </div>
      <p class="lede" data-reveal="up" data-delay="0.1">At Westhills Group LLC, we deliver integrated financial services designed to support businesses at every stage — from start-up planning to global expansion. With a team of experienced financial professionals, we help you make informed decisions, remain compliant, and operate with confidence.</p>
    </section>

    <section class="svc-list container" aria-label="Our services">
'''
    for i, s in enumerate(SVC):
        flip = i % 2 == 1
        out += f'''      <article class="svc{' svc--flip' if flip else ''}">
        <div class="svc__body" data-reveal="{'right' if flip else 'left'}">
          <h3 class="svc__name"><a href="service-{s['slug']}.html">{e(s['title'])}</a></h3>
          <ul class="bullets">{''.join('<li>%s</li>' % e(x) for x in s['items'])}</ul>
          <a class="btn-line" href="service-{s['slug']}.html" aria-label="Know more about {e(s['title'])}">Know more</a>
        </div>
        <div class="svc__img" data-reveal="up"><img src="./assets/img/{s['img']}.webp" alt="{e(s['alt'])}" loading="lazy"></div>
      </article>
'''
    out += '    </section>\n'
    out += foot()
    write('services.html', out)


def service(i):
    s = SVC[i]
    prev_s = SVC[(i - 1) % len(SVC)]
    next_s = SVC[(i + 1) % len(SVC)]
    rel = [SVC[(i + 2) % len(SVC)], SVC[(i + 1) % len(SVC)]]
    out = head(s['title'], '%s services from Westhills Group LLC. A website design demo by Jayson Alegarbes.' % s['title'], 'services')
    out += hero([('Home', 'index.html'), ('Services', 'services.html'), ('Service Details', '')], s['title'])
    deliver = ''.join(
        f'<li data-stagger><img src="./assets/svg/check-diamond.svg" alt="" width="24" height="24"><h3>{e(t)}</h3><p>{e(d)}</p></li>'
        for t, d in s['deliver'])
    steps = ''.join(
        f'<li class="step" data-stagger><span class="step__n">{n:02d}</span><div><h3>{e(t)}</h3><p>{e(d)}</p></div></li>'
        for n, (t, d) in enumerate(s['steps'], 1))
    out += f'''
    <section class="deco" aria-labelledby="page-title">
{deco_lines()}      <div class="container">
        <p class="detail__intro lede" data-reveal="up">{e(s['intro'])}</p>
        <div class="wide-img" data-reveal="left"><img src="./assets/img/{s['img']}.webp" alt="{e(s['alt'])}"></div>
        <div class="detail__grid">
          <div class="detail__left">
            <h2 class="h-small" data-reveal="left">What We Deliver</h2>
            <ul class="deliver" data-stagger-group>{deliver}</ul>
            <a class="btn btn--green" href="contact.html" data-fade>Book a consultation</a>
          </div>
          <div class="detail__right">
            <div class="how" data-reveal="right">
              <h2 class="h-small">How We Work</h2>
              <ol class="steps" data-stagger-group>{steps}</ol>
            </div>
            <div class="why-matters" data-reveal="up">
              <h2 class="h-small">Why It Matters</h2>
              <p>{e(s['why'])}</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="related container" aria-labelledby="related-title">
      <h2 class="h-small" id="related-title" data-reveal="down">You may benefit from:</h2>
      <div class="related__rule" aria-hidden="true"></div>
      <div class="related__cards">
        <a class="related__card" href="service-{rel[0]['slug']}.html" data-reveal="left">{e(rel[0]['title'])}</a>
        <a class="related__card" href="service-{rel[1]['slug']}.html" data-reveal="right">{e(rel[1]['title'])}</a>
      </div>
      <nav class="pager" aria-label="Other services">
        <a href="service-{prev_s['slug']}.html" aria-label="Previous service: {e(prev_s['title'])}">{ARROW_L}Previous</a>
        <a href="service-{next_s['slug']}.html" aria-label="Next service: {e(next_s['title'])}">Next{ARROW_R}</a>
      </nav>
    </section>
'''
    out += foot()
    write('service-%s.html' % s['slug'], out)


# ---------------------------------------------------------------- Blogs

def card(p, tag='h2'):
    return f'''        <article class="post-card" data-stagger>
          <a class="post-card__img" href="blog-{p['n']}.html" tabindex="-1" aria-hidden="true"><img src="./assets/img/{p['img']}.webp" alt="" loading="lazy"></a>
          {meta(p)}
          <{tag}><a href="blog-{p['n']}.html">{e(p['title'])}</a></{tag}>
          <a class="btn-line" href="blog-{p['n']}.html" aria-label="Read more: {e(p['title'])}">Read more</a>
        </article>
'''


def blogs():
    out = head('Blogs', 'Insights from Westhills Group LLC on compliance, growth and financial strategy. A website design demo by Jayson Alegarbes.', 'blogs')
    out += hero([('Home', 'index.html'), ('Blogs', '')], 'Blogs')
    out += '''
    <section class="container" aria-labelledby="blogs-title">
      <div class="blogs-intro">
        <h2 class="section-title" id="blogs-title" data-reveal="left">Insights &amp; Expertise from the Financial Frontline</h2>
        <p class="lede" data-reveal="right">Stay updated with the latest industry trends, expert advice, and actionable strategies to help your business thrive in today’s evolving financial landscape.</p>
      </div>
      <div class="post-grid" data-stagger-group>
'''
    out += ''.join(card(p) for p in POSTS)
    out += '      </div>\n    </section>\n'
    out += foot()
    write('blogs.html', out)


POST_1 = '''          <h2>Introduction</h2>
          <p>Financial compliance is more than just ticking boxes—it's a strategic necessity that protects your business from legal risks, financial penalties, and reputational damage. Whether you're a startup or a growing enterprise, understanding the pillars of compliance can be the difference between sustainable growth and costly oversights.</p>
          <h2>Why Financial Compliance Matters</h2>
          <p>Regulatory bodies such as the SEC and IRS impose strict standards to ensure transparency, prevent fraud, and maintain market integrity. Non-compliance can result in:</p>
          <ul>
            <li>Hefty fines and penalties</li>
            <li>Audits or investigations</li>
            <li>Loss of investor or client trust</li>
            <li>Operational disruptions</li>
          </ul>
          <p>The goal is to establish internal policies and procedures that align with industry regulations and adapt to changes in the financial landscape.</p>
          <h2>Common Mistakes That Lead to Non-Compliance</h2>
          <ol>
            <li><strong>Inadequate Documentation:</strong><span>Failure to properly record transactions and financial decisions can raise red flags during audits.</span></li>
            <li><strong>Poor Communication Across Departments:</strong><span>When finance, legal, and operations aren’t aligned, compliance gaps are more likely to occur.</span></li>
            <li><strong>Ignoring Regulatory Updates:</strong><span>Compliance standards evolve. Not staying updated with changes in laws can lead to accidental breaches.</span></li>
            <li><strong>Lack of Regular Internal Audits:</strong><span>Without routine checks, discrepancies and inefficiencies can go unnoticed until it’s too late.</span></li>
          </ol>
          <h2>Steps to Strengthen Your Compliance Framework</h2>
          <dl>
            <div><dt>✅ Conduct Regular Risk Assessments</dt><dd>Identify and address vulnerabilities before they become violations.</dd></div>
            <div><dt>✅ Implement Clear Policies and Procedures</dt><dd>Ensure that everyone from executives to entry-level staff knows what’s expected and how to execute.</dd></div>
            <div><dt>✅ Invest in Training and Awareness</dt><dd>A well-informed team is your first line of defense against non-compliance.</dd></div>
            <div><dt>✅ Leverage Audit Support Services</dt><dd>Work with experienced professionals to prepare for external audits and maintain year-round readiness.</dd></div>
          </dl>
'''


def post(p):
    out = head(p['title'], '%s. A blog post from the Westhills Group LLC website design demo by Jayson Alegarbes.' % p['title'], 'blogs')
    out += hero([('Home', 'index.html'), ('Blogs', 'blogs.html'), ('Blog Details', '')], p['title'])
    if p.get('full'):
        body = POST_1
    else:
        body = f'''          <h2>Overview</h2>
          <p>{e(p['summary'])}</p>
          <p class="post__note">Only the first article was written for this design, so this post shows the layout with a short summary. <a href="blog-1.html">Read the full sample article</a>.</p>
'''
    recent = ''.join(
        f'''<li><a href="blog-{r['n']}.html"{' aria-current="page"' if r['n'] == p['n'] else ''}><span class="recent__img"><img src="./assets/img/{r['img']}.webp" alt="" loading="lazy"></span><span class="recent__txt"><span class="tag--green">{e(r['tag'])}</span><strong>{e(r['title'])}</strong><time datetime="2025-03-28">28 March 2025</time></span></a></li>'''
        for r in POSTS[:3])
    out += f'''
    <section class="deco" aria-labelledby="page-title">
{deco_lines()}      <div class="post container">
        <article>
          <div class="post__hero" data-reveal="left"><img src="./assets/img/{p['img']}.webp" alt="{e(p['alt'])}"></div>
          <div class="post__body" data-reveal="up">
            {meta(p)}
{body}          </div>
        </article>
        <aside class="post__side" data-reveal="right" aria-labelledby="recent-title">
          <h2 class="h-small" id="recent-title">Recent Posts</h2>
          <ul class="recent">{recent}</ul>
        </aside>
      </div>
    </section>
'''
    out += foot()
    write('blog-%d.html' % p['n'], out)


# ---------------------------------------------------------------- Contact

def contact():
    out = head('Contact Us', 'Contact page of the Westhills Group LLC website design demo by Jayson Alegarbes. The form never sends anything.', 'contact')
    out += hero([('Home', 'index.html'), ('Contact Us', '')], 'We Want to Hear From You!')

    def field(fid, label, kind='input', typ='text', auto=''):
        ctrl = (f'<textarea id="{fid}" name="{fid}" placeholder=" " required></textarea>' if kind == 'area' else
                f'<input id="{fid}" name="{fid}" type="{typ}" placeholder=" "{(" autocomplete=%s" % chr(34) + auto + chr(34)) if auto else ""}>')
        return f'<div class="ffield">{ctrl}<label for="{fid}">{label}</label><span class="ffield__error" id="{fid}-err"></span></div>'

    out += f'''
    <section class="deco" aria-label="Get in touch">
{deco_lines()}      <div class="container">
        <p class="detail__intro lede" data-reveal="up">At Westhills Group LLC, we’re committed to providing responsive, knowledgeable, and personalized financial support for your business. Whether you’re seeking expert guidance on compliance, auditing, or strategic financial planning — our team is here to help.</p>
        <div class="wide-img" data-reveal="right"><img src="./assets/img/contact-hero.webp" alt="A smiling support specialist with a headset waving on a video call"></div>
        <div class="contact-grid">
          <form class="cform" novalidate data-contact data-reveal="left">
            <h2 class="h-small">Contact Form</h2>
            <p>Fill out the form below and we’ll get back to you within one business day.</p>
            <div class="cform__fields">
              {field('c-name', 'Full Name', auto='name')}
              {field('c-phone', 'Phone Number', typ='tel', auto='tel')}
              {field('c-email', 'Email', typ='email', auto='email')}
              {field('c-msg', 'Your Message', kind='area')}
            </div>
            <button class="btn btn--green" type="submit">Send message</button>
          </form>
          <div class="reach" data-reveal="right">
            <h2 class="h-small">Let’s Start a Conversation</h2>
            <p>Do you have questions about our services or want to schedule a consultation? Reach out to us and one of our specialists will respond promptly.</p>
            <ul class="reach__cards">
              <li class="reach__card"><span class="reach__icon"><img src="./assets/svg/contact-location.svg" alt="" width="36" height="50"></span><div><h3>Office Address</h3><p>100 Example Street, San Jose, CA (placeholder)</p></div></li>
              <li class="reach__card"><span class="reach__icon"><img src="./assets/svg/contact-phone.svg" alt="" width="50" height="50"></span><div><h3>Phone Number</h3><p>408-555-0100</p></div></li>
              <li class="reach__card"><span class="reach__icon"><img src="./assets/svg/contact-email.svg" alt="" width="50" height="50"></span><div><h3>Email Address</h3><p>hello@westhills.example</p></div></li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <!-- Illustrated stand-in for the design's map screenshot -->
    <section class="map" aria-label="Office location (illustration)">
      <svg viewBox="0 0 1920 451" preserveAspectRatio="xMidYMid slice" aria-hidden="true" data-map>
        <rect width="1920" height="451" fill="#eef0ee"/>
        <path d="M1200 0h720v451h-560c30-60-20-110 20-170 40-58 120-60 130-130 8-58-60-90-50-151z" fill="#dff3e4"/>
        <path d="M1520 0c-20 60 30 110 10 170-18 56-90 70-100 130-8 52 40 100 30 151" fill="none" stroke="#9fd2ea" stroke-width="6" stroke-linecap="round" data-draw/>
        <g fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round">
          <path d="M0 120c260 30 520-20 760 20s420 120 700 90" data-draw/>
          <path d="M420 451c40-120 120-200 160-320S640-10 700 0" data-draw/>
          <path d="M980 451c-20-90 40-160 20-260S940 40 990 0" data-draw/>
          <path d="M0 330c300-20 560 30 820 0s420-80 640-40" data-draw/>
        </g>
        <g fill="none" stroke="#c9ced6" stroke-width="5" stroke-linecap="round">
          <path d="M0 120c260 30 520-20 760 20s420 120 700 90" data-draw/>
          <path d="M420 451c40-120 120-200 160-320S640-10 700 0" data-draw/>
        </g>
        <g fill="none" stroke="#e1e4e8" stroke-width="2">
          <path d="M120 0v451M240 0v451M360 0v451M540 0v451M660 0v451M820 0v451M900 0v451M1080 0v451"/>
          <path d="M0 60h1180M0 200h1180M0 260h1180M0 400h1180"/>
        </g>
      </svg>
      <div class="map__pin" data-pin>
        <svg viewBox="0 0 34 44" aria-hidden="true"><path d="M17 43s16-14.6 16-26.4C33 7.4 25.8 1 17 1S1 7.4 1 16.6C1 28.4 17 43 17 43z" fill="#e8433a" stroke="#b72a22" stroke-width="1.5"/><circle cx="17" cy="16.5" r="6" fill="#8e1c16"/></svg>
        <span class="map__ring" data-ring></span>
      </div>
      <p class="map__label" data-map-label><strong>Westhills Group LLC</strong><br>San Jose, CA</p>
    </section>

    <div class="thanks" role="dialog" aria-modal="true" aria-labelledby="thanks-title" data-thanks hidden>
      <div class="thanks__panel" tabindex="-1">
        <button class="thanks__close" type="button" aria-label="Close" data-thanks-close>
          <svg viewBox="0 0 14 14" width="14" height="14" aria-hidden="true"><path d="M1 1l12 12M13 1 1 13" stroke="#000" stroke-width="1.6"/></svg>
        </button>
        <img src="./assets/svg/success-illustration.svg" alt="" width="337" height="225">
        <h2 id="thanks-title">Thanks for reaching out!</h2>
        <p>We’ll get back to you shortly.</p>
        <small>This is a design demo: your message wasn’t sent anywhere.</small>
      </div>
    </div>
'''
    out += foot('contact.js')
    write('contact.html', out)


about()
services()
for i in range(len(SVC)):
    service(i)
blogs()
for p in POSTS:
    post(p)
contact()
subprocess.check_call([sys.executable, '-I', os.path.join(ROOT, 'tools', 'sync-partials.py')])
