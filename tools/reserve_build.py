"""予約ページ（宿泊・サウナ・宿泊者名簿）を hotelcuore.jp 用に組み立てる。
元: tools/reserve-src/*.src.html（Apps Script の request.html / saunapage.html / roster.html をそのまま写したもの）
先: reserve/index.html（宿泊）, reserve/sauna/index.html（サウナ）, reserve/roster/index.html（宿泊者名簿）
google.script.run を、Apps Script の doPost を呼ぶ同じ形の小さな置き換えに差し替える。
使い方: python3 tools/reserve_build.py <サイトのルート>
"""
import os, sys
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
HERE = os.path.dirname(os.path.abspath(__file__))
EXEC = 'https://script.google.com/macros/s/AKfycbxIJPOIJW3tJWaDmjMEChXwtmYRNz1wgjLwrcbSN8sT3iAa0bHmTGbAqKNr3puPiOL7Gw/exec'
FNS = ['getPublicConfig', 'getAvailability', 'createRequest', 'getSaunaPublic', 'getSaunaGuest', 'createSaunaRequest']

SHIM = """<script>
/* Apps Script の google.script.run と同じ書き方で、hotelcuore.jp から予約システムを呼ぶ */
(function () {
  var API = '%s', FNS = %s;
  function call(fn, args, ok, ng) {
    fetch(API, { method: 'POST', body: JSON.stringify({ fn: fn, args: args }) })
      .then(function (r) { return r.json(); })
      .then(function (d) { if (d && d.ok) { if (ok) ok(d.result); } else if (ng) ng(new Error((d && d.error) || 'error')); })
      .catch(function (e) { if (ng) ng(e); });
  }
  function runner(ok, ng) {
    var o = {
      withSuccessHandler: function (h) { return runner(h, ng); },
      withFailureHandler: function (h) { return runner(ok, h); }
    };
    FNS.forEach(function (n) { o[n] = function () { call(n, Array.prototype.slice.call(arguments), ok, ng); }; });
    return o;
  }
  window.google = { script: { run: runner(null, null) } };
})();
var QS = new URLSearchParams(location.search);
function qsDate(k) { var v = QS.get(k) || ''; return /^\\d{4}-\\d{2}-\\d{2}$/.test(v) ? v : ''; }
</script>
""" % (EXEC, repr(FNS).replace("'", '"'))

HEAD = """<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="canonical" href="https://hotelcuore.jp%s">
"""

def build(src, dst, title, desc, path, repl, shim=None):
    s = open(os.path.join(HERE, 'reserve-src', src), encoding='utf-8').read()
    for a, b in repl:
        assert s.count(a) == 1, (src, a, s.count(a))
        s = s.replace(a, b)
    assert '<?' not in s, src
    s = s.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + HEAD % (title, desc, path), 1)
    s = s.replace('<script>', (shim or SHIM) + '<script>', 1)
    os.makedirs(os.path.dirname(os.path.join(ROOT, dst)), exist_ok=True)
    open(os.path.join(ROOT, dst), 'w', encoding='utf-8').write(s)
    print('wrote', dst, len(s))

LANG = "var lang = QS.get('lang') === 'en' ? 'en' : 'ja';"
build('request.src.html', 'reserve/index.html',
      '空室状況と予約リクエスト｜Lakeside Hotel Cuore',
      '裏磐梯・曽原湖畔の宿 Lakeside Hotel Cuore の空室状況と予約リクエスト。Availability and booking requests.',
      '/reserve/',
      [('var lang = <?= lang ?>;', LANG),
       ('var prefill = { arr: <?= pfArr ?>, dep: <?= pfDep ?>, pets: <?= pfPets ?> };',
        "var prefill = { arr: qsDate('arr'), dep: qsDate('dep'), pets: String(Math.min(10, Math.max(0, parseInt(QS.get('pets'), 10) || 0))) };"),
       ('<h1>Lakeside Hotel Cuore</h1>', '<h1><a href="/" style="color: inherit; text-decoration: none">Lakeside Hotel Cuore</a></h1>')])
build('saunapage.src.html', 'reserve/sauna/index.html',
      'サウナの予約｜Lakeside Hotel Cuore',
      'Lakeside Hotel Cuore のサウナ予約（宿泊者・日帰り）。Sauna booking.',
      '/reserve/sauna/',
      [("var lang = '<?!= lang ?>';", LANG),
       ("var token = '<?!= token ?>';", "var token = String(QS.get('t') || '').replace(/[^A-Za-z0-9-]/g, '').slice(0, 64);")])
# 宿泊者名簿：呼べるのは名簿の2つの関数だけ
ROSTER_SHIM = SHIM.replace(repr(FNS).replace("'", '"'), repr(['getRosterInit', 'submitRoster']).replace("'", '"'))
assert ROSTER_SHIM != SHIM
build('roster.src.html', 'reserve/roster/index.html',
      '宿泊者名簿｜Lakeside Hotel Cuore',
      'Lakeside Hotel Cuore 宿泊者名簿のご入力。Guest registration.',
      '/reserve/roster/',
      [("var lang = '<?!= lang ?>';", LANG),
       ("var token = '<?!= token ?>';", "var token = String(QS.get('t') || '').replace(/[^A-Za-z0-9-]/g, '').slice(0, 64);"),
       ('<base target="_top">', '<base target="_top">\n<meta name="robots" content="noindex, nofollow">')],
      ROSTER_SHIM)
