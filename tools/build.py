import re, os, json, html, shutil, datetime
SRC = '/home/claude/src'; OUT = '/home/claude/site'
DOMAIN = 'https://hotelcuore.jp'
EXEC = "https://script.google.com/macros/s/AKfycbxIJPOIJW3tJWaDmjMEChXwtmYRNz1wgjLwrcbSN8sT3iAa0bHmTGbAqKNr3puPiOL7Gw/exec"
TODAY = datetime.date.today().isoformat()
EXT = {f.split('.')[0]: f.split('.')[1] for f in os.listdir(OUT + '/assets/img')}

PAGES = {  # key: (path, src stem)
 'home': ('', 'Main'), 'rooms': ('rooms/', 'Rooms'), 'dogs': ('dogs/', 'Dogs'), 'experience': ('experience/', 'Experience'),
 'tour': ('tour/', 'Tour'), 'faq': ('faq/', 'FAQ'), 'privacy': ('privacy/', 'Privacy')}
META = {
 'ja': {
  'home': ('Lakeside Hotel Cuore｜裏磐梯・曽原湖畔の宿 ワンちゃんと泊まれる', '福島・裏磐梯、曽原湖のほとりに建つ宿。ワンちゃん・猫ちゃんと泊まれる3つの棟、湖を眺めるサウナ、会津牛のディナー、カヌーやSUP。冬は凍った湖を歩けます。'),
  'rooms': ('客室｜Lakeside Hotel Cuore（裏磐梯）', '湖畔に建つ3つの棟。ペットと泊まれる1号館・3号館、和室とセルフキッチンの2号館。素泊まり9,700円から。部屋ごとの広さと料金をご案内します。'),
  'dogs': ('ワンちゃんと泊まる｜Lakeside Hotel Cuore（裏磐梯）', '小型犬から超大型犬まで、大きさの制限なし。1頭1泊2,200円。ドッグシャワー、湖畔のお庭、愛犬とのカヌー・SUP。棟ごとの貸切もできます。'),
  'experience': ('食事・サウナ・湖遊び｜Lakeside Hotel Cuore（裏磐梯）', '会津牛のディナー、湖を眺める木造サウナ（日帰りも可）、カヌー・SUP・桟橋。曽原湖のほとりで過ごす一日をご案内します。'),
  'tour': ('裏磐梯ネイチャーツアー｜ワンちゃんと森を歩く｜Lakeside Hotel Cuore', '宿のスタッフと裏磐梯の森や湖のほとりを歩く少人数のツアー。冬はスノーシュー。ゆっくり歩きたい方、シニアのワンちゃんも。ご宿泊の方限定です。'),
  'faq': ('よくある質問｜Lakeside Hotel Cuore（裏磐梯）', 'チェックイン、ペット、食事、サウナ、アクセス・送迎など、よくいただくご質問への答えをまとめました。'),
  'privacy': ('プライバシーポリシー｜Lakeside Hotel Cuore', '有限会社サードが運営する Lakeside Hotel Cuore の個人情報の取扱いについて。')},
 'en': {
  'home': ('Lakeside Hotel Cuore | Dog-friendly lakeside stay in Urabandai, Fukushima', 'A small hotel of three houses on Lake Sohara in Urabandai, Fukushima. Stay with your dog or cat, enjoy a lakeside wooden sauna, Aizu beef dinners, canoes and SUP — and walk the frozen lake in winter.'),
  'rooms': ('Rooms | Lakeside Hotel Cuore, Urabandai', 'Three houses by the lake: Houses 1 and 3 welcome pets; House 2 has Japanese-style rooms and a self-catering kitchen. Room only from 9,700 JPY per person.'),
  'dogs': ('Staying with your dog | Lakeside Hotel Cuore, Urabandai', 'No size limit, from small dogs to giant breeds. 2,200 JPY per pet per night. Dog showers, a lakeside garden, canoe and SUP with your dog, and whole-house bookings.'),
  'experience': ('Dining, sauna & lake | Lakeside Hotel Cuore, Urabandai', 'Aizu beef dinners, a lakeside wood-fired sauna (day visits welcome), canoes, SUP and our own pier on Lake Sohara.'),
  'tour': ('Urabandai Nature Tour with your dog | Lakeside Hotel Cuore', 'A small-group guided walk through the Urabandai forest and along the lakeshore, at the pace of the slowest walker. Snowshoeing in winter. For hotel guests.'),
  'faq': ('FAQ | Lakeside Hotel Cuore, Urabandai', 'Check-in times, pets, meals, sauna, access and pick-up: answers to the questions we are asked most often.'),
  'privacy': ('Privacy Policy | Lakeside Hotel Cuore', 'How 3rd Co., Ltd., operator of Lakeside Hotel Cuore, handles personal information.')}}

def url(lang, key):
    return DOMAIN + '/' + ('en/' if lang == 'en' else '') + PAGES[key][0]
def rel(lang, key):
    return '/' + ('en/' if lang == 'en' else '') + PAGES[key][0]

HOTEL = {
 "@context": "https://schema.org", "@type": "Hotel", "name": "Lakeside Hotel Cuore", "sameAs": ["https://www.instagram.com/lakesidehotels_kuore/", "https://lin.ee/pwn1j9kv"],
 "alternateName": ["Lakeside Hotels Kuore", "湖畔のホテル クオレ", "クオレ"],
 "url": DOMAIN + "/", "telephone": "+81-241-32-3536", "email": "info@hotelcuore.jp",
 "address": {"@type": "PostalAddress", "postalCode": "969-2701", "addressRegion": "福島県", "addressLocality": "耶麻郡北塩原村", "streetAddress": "檜原曽原山1096-442", "addressCountry": "JP"},
 "checkinTime": "15:00", "checkoutTime": "10:00", "petsAllowed": True, "priceRange": "¥9,700〜",
 "image": DOMAIN + "/assets/img/d4ae137c2e67a4d9877a36348380eba9.jpg",
 "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": n, "value": True} for n in ["Sauna", "Free Wi-Fi", "Free parking", "Self-catering kitchen", "Dog shower"]],
 "parentOrganization": {"@type": "Organization", "name": "有限会社サード (3rd Co., Ltd.)"}}

def faq_ld(body, lang):
    items = []
    for m in re.finditer(r'<details[^>]*>\s*<summary[^>]*>(.*?)</summary>(.*?)</details>', body, re.S):
        q = html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip()
        a = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', m.group(2)))).strip()
        items.append({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}})
    return {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": lang, "mainEntity": items}

SEARCH_JS = """<script>
document.querySelectorAll('[role=search]').forEach(function (box) {
  var a = box.querySelector('a[data-base]'); if (!a) return;
  var ai = box.querySelector('[name=arr]'), di = box.querySelector('[name=dep]');
  function ymd(d) { return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
  var now = new Date(), today = ymd(now);
  if (ai) ai.min = today;
  if (di) di.min = ymd(new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1));
  function fix() {
    if (ai && ai.value && ai.value < today) ai.value = '';
    if (ai && di && ai.value) {
      var p = ai.value.split('-'), next = ymd(new Date(+p[0], +p[1] - 1, +p[2] + 1));
      di.min = next; if (di.value && di.value < next) di.value = next;
    }
    if (di && di.value && di.value < di.min) di.value = '';
  }
  function upd() {
    fix();
    var q = [], v = function (n) { var el = box.querySelector('[name=' + n + ']'); return el ? el.value : ''; };
    if (v('arr')) q.push('arr=' + v('arr')); if (v('dep')) q.push('dep=' + v('dep'));
    if (v('pets') && v('pets') !== '0') q.push('pets=' + v('pets'));
    if (a.dataset.lang) q.push('lang=' + a.dataset.lang);
    a.href = a.dataset.base + (q.length ? '?' + q.join('&') : '');
  }
  box.addEventListener('change', upd); box.addEventListener('input', upd); upd();
});
</script>"""

NAV = {'ja': [('home', 'トップ'), ('rooms', '客室'), ('dogs', '犬と泊まる'), ('experience', '食事・サウナ・湖'), ('tour', 'ネイチャーツアー'), ('faq', 'よくある質問'), ('privacy', 'プライバシーポリシー')],
       'en': [('home', 'Home'), ('rooms', 'Rooms'), ('dogs', 'Pets'), ('experience', 'Dining, sauna & lake'), ('tour', 'Nature tour'), ('faq', 'FAQ'), ('privacy', 'Privacy')]}

def build(lang, key):
    stem = PAGES[key][1]; f = SRC + '/' + ('EN_' if lang == 'en' else '') + stem + '.dc.html'
    s = open(f).read()
    inner = s.split('<x-dc>', 1)[1].split('</x-dc>', 1)[0]
    helmet = re.search(r'<helmet>(.*?)</helmet>', inner, re.S).group(1)
    body = re.sub(r'<helmet>.*?</helmet>', '', inner, flags=re.S)
    body = re.sub(r'/_blob/([0-9a-f]{32})', lambda m: '/assets/img/%s.%s' % (m.group(1), EXT[m.group(1)]), body)
    # search box
    body = body.replace('href="{{ searchUrl }}"', 'href="%s" data-base="%s"%s' % (EXEC + ('?lang=en' if lang == 'en' else ''), EXEC, ' data-lang="en"' if lang == 'en' else ''))
    body = re.sub(r' onChange="\{\{ \w+ \}\}"', '', body)
    assert '{{' not in body, (lang, key)
    other = 'ja' if lang == 'en' else 'en'
    L = {'#top': rel(lang, 'home') if key != 'home' else '#top',
         '#dog-rules': rel(lang, 'dogs'), '#dog-walks': rel(lang, 'tour'), '#faq': rel(lang, 'faq') + ('#pet' if key == 'dogs' else ''),
         '#privacy': rel(lang, 'privacy'), '#en': rel(other, key), '#journal-all': '#journal'}
    if key == 'home':
        L.update({'#stay': rel(lang, 'rooms'), '#eat': rel(lang, 'experience') + '#eat', '#sauna': rel(lang, 'experience') + '#sauna', '#dogs': rel(lang, 'dogs')})
    def fix(m):
        h = m.group(1)
        return 'href="%s"' % L.get(h, h)
    # only rewrite nav links in header for home (#stay etc. appear once, in nav)
    body = re.sub(r'href="(#[\w-]+)"', fix, body)
    # language switch + footer nav for subpages
    if key != 'home':
        logo = re.search(r'<a href="[^"]*" style="color: (#[0-9a-f]{6}); text-decoration: none; display: flex', body)
        col = logo.group(1) if logo else '#123d47'
        sw = '<a href="%s" lang="%s" style="color: %s; font-size: 13px; text-decoration: none">%s</a>' % (rel(other, key), other, col, 'English' if lang == 'ja' else '日本語')
        body, n = re.subn(r'(<a href="https://script\.google\.com[^"]*"[^>]*>(?:予約する|Book)</a>)', r'<div style="display: flex; align-items: center; gap: 20px">' + sw.replace('\\', '\\\\') + r'\1</div>', body, count=1)
        assert n == 1, (lang, key)
    links = ' '.join('<a href="%s" style="color: #cfdcda; text-decoration: none">%s</a>' % (rel(lang, k), t) for k, t in NAV[lang])
    fnav = '<nav aria-label="%s" style="display: flex; flex-wrap: wrap; justify-content: center; gap: 8px 24px; margin-bottom: 16px; font-size: 13px">%s</nav>' % ('サイト内のページ' if lang == 'ja' else 'Site pages', links)
    if key != 'home':
        body, n = re.subn(r'(<footer[^>]*>)', r'\1' + fnav.replace('\\', '\\\\'), body, count=1); assert n == 1
    title, desc = META[lang][key]
    alt = ''.join('<link rel="alternate" hreflang="%s" href="%s">\n' % (l, url(l, key)) for l in ('ja', 'en')) + '<link rel="alternate" hreflang="x-default" href="%s">\n' % url('ja', key)
    ld = []
    if key == 'home':
        h = dict(HOTEL); h['url'] = url(lang, 'home'); h['inLanguage'] = lang
        h['description'] = desc; ld.append(h)
    if key in ('faq',):
        ld.append(faq_ld(body, lang))
    ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Lakeside Hotel Cuore", "item": url(lang, 'home')}] + ([] if key == 'home' else [
        {"@type": "ListItem", "position": 2, "name": title.split('｜')[0].split(' | ')[0], "item": url(lang, key)}])})
    ldtxt = ''.join('<script type="application/ld+json">%s</script>\n' % json.dumps(x, ensure_ascii=False) for x in ld)
    robots = '<meta name="robots" content="noindex">\n' if key == 'privacy' else ''
    head = f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
{robots}<link rel="canonical" href="{url(lang, key)}">
{alt}<meta property="og:type" content="{'website' if key == 'home' else 'article'}">
<meta property="og:site_name" content="Lakeside Hotel Cuore">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url(lang, key)}">
<meta property="og:image" content="{DOMAIN}/assets/img/d4ae137c2e67a4d9877a36348380eba9.jpg">
<meta property="og:locale" content="{'ja_JP' if lang == 'ja' else 'en_US'}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
{ldtxt}{helmet.strip()}
</head>
<body>
'''
    tail = '\n' + (SEARCH_JS if key == 'home' else '') + '\n</body>\n</html>\n'
    # lazy-load images except first
    cnt = [0]
    def lazy(m):
        cnt[0] += 1
        return m.group(0) if cnt[0] <= 1 or 'loading=' in m.group(0) else m.group(0).replace('<img ', '<img loading="lazy" decoding="async" ', 1)
    body = re.sub(r'<img [^>]*>', lazy, body)
    path = OUT + '/' + ('en/' if lang == 'en' else '') + PAGES[key][0]
    os.makedirs(path, exist_ok=True)
    body = body.replace('href="#line"', 'href="https://lin.ee/pwn1j9kv" target="_blank" rel="noopener"')
    body = body.replace('href="#instagram"', 'href="https://www.instagram.com/lakesidehotels_kuore/" target="_blank" rel="noopener"')
    body = body.replace('© 有限会社サード', '© 3rd Co., Ltd.')
    open(path + 'index.html', 'w').write(head + body.strip() + tail)

for lang in ('ja', 'en'):
    for key in PAGES:
        build(lang, key)

# sitemap, robots, CNAME, favicon, 404, llms
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
for lang in ('ja', 'en'):
    for key in PAGES:
        if key == 'privacy': continue
        alts = ''.join('<xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (l, url(l, key)) for l in ('ja', 'en'))
        sm.append('<url><loc>%s</loc><lastmod>%s</lastmod>%s</url>' % (url(lang, key), TODAY, alts))
sm.append('</urlset>')
open(OUT + '/sitemap.xml', 'w').write('\n'.join(sm) + '\n')
open(OUT + '/robots.txt', 'w').write('User-agent: *\nAllow: /\n\nUser-agent: GPTBot\nAllow: /\n\nUser-agent: ClaudeBot\nAllow: /\n\nUser-agent: PerplexityBot\nAllow: /\n\nUser-agent: Google-Extended\nAllow: /\n\nSitemap: %s/sitemap.xml\n' % DOMAIN)
open(OUT + '/CNAME', 'w').write('hotelcuore.jp\n')
open(OUT + '/.nojekyll', 'w').write('')
open(OUT + '/favicon.svg', 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="12" fill="#123d47"/><text x="32" y="44" font-family="Georgia,serif" font-size="38" text-anchor="middle" fill="#ffffff">C</text></svg>\n')
open(OUT + '/404.html', 'w').write('<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>ページが見つかりません｜Lakeside Hotel Cuore</title><meta name="robots" content="noindex"></head><body style="margin:0;font-family:sans-serif;background:#fbfbf9;color:#17211f;display:flex;min-height:100vh;align-items:center;justify-content:center;text-align:center"><div><p style="font-family:Georgia,serif;font-size:32px;margin:0 0 12px">Cuore</p><p>お探しのページが見つかりませんでした。<br>The page you are looking for was not found.</p><p><a href="/" style="color:#123d47">トップへ</a>　<a href="/en/" style="color:#123d47">English</a></p></div></body></html>\n')
print('built')

# ---- launch cleanup: remove design-only samples and unfinished placeholders ----
MAP = '<iframe src="https://www.google.com/maps?q=%E7%A6%8F%E5%B3%B6%E7%9C%8C%E8%80%B6%E9%BA%BB%E9%83%A1%E5%8C%97%E5%A1%A9%E5%8E%9F%E6%9D%91%E6%AA%9C%E5%8E%9F%E6%9B%BD%E5%8E%9F%E5%B1%B11096-442&amp;output=embed" title="TITLE" loading="lazy" referrerpolicy="no-referrer-when-downgrade" style="width: 100%; flex: 1 1 auto; border: 0"></iframe>'
def clean(path, lang):
    s = open(path).read(); o = s
    s = re.sub(r'<div style="position: absolute; right: clamp\(16px,4vw,48px\); top: 112px;[^"]*">(?:\s*<div[^>]*>[^<]*</div>){3}\s*</div>', '', s)
    s = re.sub(r'<div class="slots"[^>]*>(?:\s*<div[^>]*>.*?</div>){5}\s*</div>\s*<p[^>]*>[^<]*</p>', '', s, flags=re.S)
    s = re.sub(r'<section id="journal".*?</section>', '', s, flags=re.S)
    s = re.sub(r'<a href="#journal"[^>]*>[^<]*</a>', '', s)
    s = re.sub(r'<span>(?:［Googleマップを埋め込む場所］|\[Google Map goes here\])</span>', MAP.replace('TITLE', 'Lakeside Hotel Cuore の地図' if lang == 'ja' else 'Map of Lakeside Hotel Cuore'), s)
    s = re.sub(r'<article[^>]*>(?:(?!</article>).)*?(?:コース説明待ち|Details coming).*?</article>', '', s, flags=re.S)
    s = re.sub(r'<section aria-labelledby="guide".*?</section>', '', s, flags=re.S)
    s = re.sub(r'<li>(?:［レンタル用具は準備中］|\[Rental equipment: to be announced\])</li>', '', s)
    s = re.sub(r'<p[^>]*>(?:［写真は仮。[^<]*|\[Temporary photo[^<]*)</p>', '', s)
    s = re.sub(r'<div class="ph"[^>]*>[^<]*</div>', '', s)
    s = s.replace('［詳しいコース説明が届き次第、追記］', '').replace(' [Details to come]', '')
    s = re.sub(r'<p style="margin: 40px 0 0;[^"]*">(?:ご参加の前に、|Before joining, please read the ).*?</p>', '', s, flags=re.S)
    open(path, 'w').write(s)
    left = re.findall(r'［[^］]*］|\[[A-Z][^\]]{3,60}\]', re.sub(r'<script.*?</script>', '', s, flags=re.S))
    return left
for lang in ('ja', 'en'):
    for key in PAGES:
        p = OUT + '/' + ('en/' if lang == 'en' else '') + PAGES[key][0] + 'index.html'
        l = clean(p, lang)
        if l: print('LEFT', lang, key, l)

# ---- navigation: full menu on every page, mobile menu, home footer nav ----
MENU = {'ja': [('home', 'トップ', ''), ('rooms', '客室', ''), ('dogs', '犬と泊まる', ''), ('experience', '食事・サウナ・湖', ''), ('tour', 'ネイチャーツアー', ''), ('faq', 'よくある質問', ''), ('home', 'アクセス', '#access')],
        'en': [('home', 'Home', ''), ('rooms', 'Rooms', ''), ('dogs', 'Staying with pets', ''), ('experience', 'Dining, sauna & lake', ''), ('tour', 'Nature tour', ''), ('faq', 'FAQ', ''), ('home', 'Access', '#access')]}
MCSS = '<style>.mmenu{position:relative}.mmenu.mobile{display:none}@media (max-width:900px){.mmenu.mobile{display:block}}.mmenu summary{list-style:none;cursor:pointer;font-size:13px;padding:8px 2px}.mmenu summary::-webkit-details-marker{display:none}.mmenu .panel{position:absolute;right:0;top:40px;background:#ffffff;box-shadow:0 8px 24px rgba(0,0,0,0.16);min-width:230px;padding:8px 0;z-index:20}.mmenu .panel a{display:block;padding:12px 20px;color:#17211f;text-decoration:none;font-size:15px}.mmenu .panel a:hover{background:#f1f4f1}.mmenu summary,header a[target=_blank]{white-space:nowrap}.mmenu .panel .plang{display:none}@media (max-width:560px){.hlang{display:none!important}.mmenu .panel .plang{display:block;border-top:1px solid #e4e8e6}header a[target=_blank]{padding:10px 14px!important;font-size:13px!important}header a > span + span{display:none}}</style>'
CUR = ['home']
def menu_html(lang, color, mobile_only):
    items = ''.join('<a href="%s%s">%s</a>' % (rel(lang, k), a, t) for k, t, a in MENU[lang])
    items += '<a class="plang" href="%s" lang="%s">%s</a>' % (rel('en' if lang == 'ja' else 'ja', CUR[0]), 'en' if lang == 'ja' else 'ja', 'English' if lang == 'ja' else '日本語')
    return '<details class="mmenu%s"><summary style="color: %s">%s</summary><nav class="panel" aria-label="%s">%s</nav></details>' % (
        ' mobile' if mobile_only else '', color, 'メニュー' if lang == 'ja' else 'Menu', 'メニュー' if lang == 'ja' else 'Menu', items)
for lang in ('ja', 'en'):
    for key in PAGES:
        p = OUT + '/' + ('en/' if lang == 'en' else '') + PAGES[key][0] + 'index.html'
        s = open(p).read()
        s = s.replace('</head>', MCSS + '\n</head>', 1)
        CUR[0] = key
        s, n = re.subn(r'<a href="(/(?:en/)?[a-z]*/?)"( lang="[a-z]+")? style="color: (#[0-9a-f]{6}); font-size: 13px; text-decoration: none">', lambda m: '<a class="hlang" href="%s"%s style="color: %s; font-size: 13px; text-decoration: none">' % (m.group(1), m.group(2) or '', m.group(3)), s, count=1); assert n == 1, (key, lang)
        if key == 'home':
            extra = ''.join('<a href="%s" style="color: #ffffff; text-decoration: none">%s</a>\n      ' % (rel(lang, k), t)
                            for k, t in ([('tour', 'ツアー'), ('faq', 'よくある質問')] if lang == 'ja' else [('tour', 'Tour'), ('faq', 'FAQ')]))
            s, n = re.subn(r'(<nav class="nav"[^>]*>.*?)(</nav>)', lambda m: m.group(1) + extra + m.group(2), s, count=1, flags=re.S); assert n == 1
            s, n = re.subn(r'(<div style="display: flex; align-items: center; gap: 16px">\s*<a class="hlang" href="/(?:en/)?"[^>]*>[^<]*</a>)', lambda m: m.group(1) + menu_html(lang, '#ffffff', True), s, count=1); assert n == 1, ('home', lang)
            fnav = '<nav aria-label="%s" style="display: flex; flex-wrap: wrap; gap: 8px 24px; margin-bottom: 32px; font-size: 14px">%s</nav>' % (
                'サイト内のページ' if lang == 'ja' else 'Site pages', ' '.join('<a href="%s%s" style="color: #cfdcda; text-decoration: none">%s</a>' % (rel(lang, k), a, t) for k, t, a in MENU[lang]))
            s, n = re.subn(r'(<footer[^>]*>\s*<div class="wrap"[^>]*>)', lambda m: m.group(1) + fnav, s, count=1)
            if n == 0:
                s, n = re.subn(r'(<footer[^>]*>)', lambda m: m.group(1) + '<div class="wrap">' + fnav + '</div>', s, count=1)
        else:
            logo = re.search(r'<a href="/(?:en/)?" style="color: (#[0-9a-f]{6}); text-decoration: none; display: flex', s)
            col = logo.group(1) if logo else '#123d47'
            s, n = re.subn(r'(<div style="display: flex; align-items: center; gap: 20px">)', lambda m: m.group(1) + menu_html(lang, col, False), s, count=1); assert n == 1, (key, lang)
        open(p, 'w').write(s)
print('nav done')

# ---- hero video: let a tap start it when the browser blocks autoplay (e.g. iPhone low power mode) ----
VJS = """<script>
(function () {
  var v = document.querySelector('#top video'); if (!v) return;
  v.muted = true; v.defaultMuted = true; v.setAttribute('muted', '');
  function play() { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
  play();
  ['touchstart', 'click', 'scroll'].forEach(function (ev) { window.addEventListener(ev, play, { once: true, passive: true }); });
  document.addEventListener('visibilitychange', function () { if (!document.hidden) play(); });
})();
</script>"""
for lang in ('ja', 'en'):
    p = OUT + '/' + ('en/' if lang == 'en' else '') + 'index.html'
    s = open(p).read()
    s, n = re.subn(r'<video autoplay="" muted="" loop="" playsinline=""', '<video autoplay muted loop playsinline preload="auto" disablepictureinpicture', s, count=1); assert n == 1, lang
    s, n = re.subn(r'(</video>\s*<div style="position: absolute; inset: 0;)', r'\1 pointer-events: none;', s, count=1); assert n == 1, lang
    s = s.replace('</body>', VJS + '\n</body>', 1)
    open(p, 'w').write(s)
print('video done')

# ---- header: Instagram / LINE icons, language link kept visible on phones ----
IG = 'https://www.instagram.com/lakesidehotels_kuore/'
LN = 'https://lin.ee/pwn1j9kv'
IG_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.4" cy="6.6" r="1.1" fill="currentColor" stroke="none"/></svg>'
LN_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M12 3.5c-5 0-9 3.2-9 7.2 0 3.6 3.2 6.6 7.5 7.1l-.4 2.7 3.6-2.8c4.2-.6 7.3-3.5 7.3-7 0-4-4-7.2-9-7.2z"/><path d="M7.6 9v3.6h1.8M11 9v3.6M13 12.6V9l2.4 3.6V9M18.6 9h-1.8v3.6h1.8M16.8 10.8h1.6" stroke-width="1.3"/></svg>'
SCSS = '<style>.sns{display:flex;align-items:center;gap:14px}.sns a{display:flex;line-height:0}.sns svg{width:21px;height:21px}.hlang{white-space:nowrap}header .sns a[target=_blank]{padding:0!important}@media (max-width:560px){.hlang{display:inline!important;font-size:12px!important}.sns{gap:10px}.sns svg{width:19px;height:19px}header > div > div{gap:10px!important}}</style>'
XCSS = '<style>@media (max-width:560px){.hlang[data-s]{font-size:0!important}.hlang[data-s]::after{content:attr(data-s);font-size:12px;letter-spacing:0.04em}header > div > a > span:first-child{font-size:25px!important}}@media (max-width:390px){header > div{padding-left:14px!important;padding-right:14px!important}header > div > div{gap:8px!important}.sns{gap:8px}header a[target=_blank]{padding:9px 10px!important;font-size:12px!important}header > div > a > span:first-child{font-size:23px!important}}</style>'
def add_sns(path, lang):
    s = open(path).read()
    if 'class="sns"' in s: return
    def rep(m):
        col = m.group(2)
        a = '<span class="sns"><a href="%s" target="_blank" rel="noopener" aria-label="Instagram" style="color: %s">%s</a><a href="%s" target="_blank" rel="noopener" aria-label="%s" style="color: %s">%s</a></span>' % (
            IG, col, IG_SVG, LN, 'LINE公式アカウント' if lang == 'ja' else 'LINE official account', col, LN_SVG)
        return a + m.group(1)
    s, n = re.subn(r'(<a class="hlang" href="[^"]*"(?: lang="[a-z]+")? style="color: (#[0-9a-f]{6});)', rep, s, count=1); assert n == 1, path
    s = re.sub(r'<a class="hlang" ', '<a class="hlang" data-s="%s" ' % ('JP' if lang == 'en' else 'EN'), s, count=1)
    s = s.replace('</head>', SCSS + XCSS + '\n</head>', 1)
    open(path, 'w').write(s)
for lang in ('ja', 'en'):
    for key in PAGES:
        add_sns(OUT + '/' + ('en/' if lang == 'en' else '') + PAGES[key][0] + 'index.html', lang)
print('sns done')

# ---- home: Google reviews block just above Access ----
GV = 'https://g.page/r/Cdur5es5evftEBM'
GW = 'https://g.page/r/Cdur5es5evftEBM/review'
REV = {
    'ja': ('お客様の声', 'Googleの口コミ', 'ご宿泊いただいた方の感想は、Googleの口コミでご覧いただけます。お泊まりのあとに、ひとことお寄せいただけるとうれしいです。', '口コミを見る', '口コミを書く'),
    'en': ('Guest reviews', 'Reviews on Google', 'Read what our guests say on Google. If you have stayed with us, we would love to hear a few words from you.', 'Read reviews', 'Write a review'),
}
def add_reviews(path, lang):
    s = open(path).read()
    if 'id="reviews"' in s: return
    h, sub, body, b1, b2 = REV[lang]
    blk = ('<section id="reviews" aria-label="%s" style="padding: 96px 0">\n  <div class="wrap" style="max-width: 760px; text-align: center">\n'
           '    <p style="margin: 0 0 8px; font-size: 13px; letter-spacing: 0.12em; color: #5b6866">%s</p>\n'
           '    <h2 style="margin: 0 0 16px; font-family: \'Zen Old Mincho\', serif; font-weight: 500; font-size: 32px">%s</h2>\n'
           '    <p style="margin: 0 0 32px; color: #4a5654">%s</p>\n'
           '    <div style="display: flex; gap: 12px; justify-content: center; flex-wrap: wrap">'
           '<a href="%s" target="_blank" rel="noopener" style="display: inline-block; min-width: 180px; padding: 14px 24px; border: 1px solid #123d47; color: #123d47; text-decoration: none; font-size: 14px; font-weight: 600">%s</a>'
           '<a href="%s" target="_blank" rel="noopener" style="display: inline-block; min-width: 180px; padding: 14px 24px; background: #123d47; color: #ffffff; text-decoration: none; font-size: 14px; font-weight: 600">%s</a></div>\n'
           '  </div>\n</section>\n\n') % (h, sub, h, body, GV, b1, GW, b2)
    s, n = re.subn(r'(<section id="access")', lambda m: blk + m.group(1), s, count=1); assert n == 1, path
    open(path, 'w').write(s)
for lang in ('ja', 'en'):
    add_reviews(OUT + '/' + ('en/' if lang == 'en' else '') + 'index.html', lang)
print('reviews done')

# ---- booking links: point to hotelcuore.jp/reserve/ (pages built by tools/reserve_build.py) ----
def relink(path):
    s = open(path).read(); o = s
    E = re.escape(EXEC)
    s = re.sub(E + r'\?page=sauna&amp;lang=en', '/reserve/sauna/?lang=en', s)
    s = re.sub(E + r'\?page=sauna', '/reserve/sauna/', s)
    s = re.sub(E + r'\?pets=1&amp;lang=en', '/reserve/?pets=1&amp;lang=en', s)
    s = re.sub(E + r'\?pets=1', '/reserve/?pets=1', s)
    s = re.sub(E + r'\?lang=en', '/reserve/?lang=en', s)
    s = s.replace(EXEC, '/reserve/')
    if path.endswith('llms.txt'): s = s.replace('：/reserve/', '：https://hotelcuore.jp/reserve/').replace(': /reserve/', ': https://hotelcuore.jp/reserve/')
    if s != o: open(path, 'w').write(s)
import glob as _g
for _p in _g.glob(OUT + '/**/*.html', recursive=True) + [OUT + '/llms.txt']:
    if os.path.exists(_p): relink(_p)
import subprocess as _sp
_sm = open(OUT + '/sitemap.xml').read()
if '/reserve/' not in _sm: open(OUT + '/sitemap.xml', 'w').write(_sm.replace('</urlset>', '<url><loc>%s/reserve/</loc></url>\n<url><loc>%s/reserve/sauna/</loc></url>\n</urlset>' % (DOMAIN, DOMAIN)))
_sp.run(['python3', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'reserve_build.py') if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'reserve_build.py')) else '/home/claude/cuore-site/tools/reserve_build.py', OUT], check=True)
print('relink done')
