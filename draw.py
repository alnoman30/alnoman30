# Draws every card of the profile README into src/: the hand-made ones (hero, buttons, terminal, stack) and the ones
# from live GitHub data (stats, heatmap, months, languages). Run: GH_TOKEN=... python draw.py && python build.py
# (build.py embeds the fonts). A GitHub Action runs both every night, so the numbers stay current.
# Card style adapted from github.com/iberezh/iberezh.
import datetime as dt, json, os, random, re, subprocess, urllib.request
from collections import defaultdict
from fontTools.ttLib import TTFont

LOGIN = 'alnoman30'
ACC, ON_ACC = '#48d8aa', '#08140f'          # mint from the banner GIF, and the text colour that sits on it
FG, MUTED, DIM, LINE, TILE = '#f1f1ec', '#9d9da5', '#7f7f88', '#26262d', '#15151a'

HEAD = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{a}">
<style>
/*FONTS*/
.s{{font-family:'SY',-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}}
.m{{font-family:'JB',ui-monospace,SFMono-Regular,Menlo,monospace}}
.up{{animation:up .7s cubic-bezier(.2,.8,.2,1) both}}
@keyframes up{{from{{opacity:0;transform:translateY(12px)}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
'''
DOTS = '<defs><pattern id="g" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="#1e1e25"/></pattern></defs>'
def card(w, h):
    return f'<rect width="{w}" height="{h}" rx="22" fill="#0e0e11"/><rect width="{w}" height="{h}" rx="22" fill="url(#g)"/><rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="21.5" fill="none" stroke="{LINE}"/>'
def esc(t): return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
def w(name, s): open(f'src/{name}.svg', 'w').write(re.sub(r'aria-label="([^"]*)"', lambda m: 'aria-label="%s"' % esc(m.group(1)), s, count=1))

# real text widths from the fonts, so boxes and chips fit their words
_fonts = {}
def tw(text, size, face='JB', weight=400):
    f = {'JB': 'jetbrains-mono-latin-%d-normal.woff2', 'SY': 'syne-latin-%d-normal.woff2'}[face] % weight
    if f not in _fonts:
        t = TTFont(os.path.join('fonts', f)); _fonts[f] = (t.getBestCmap(), t['hmtx'], t['head'].unitsPerEm)
    cmap, hmtx, upm = _fonts[f]
    return sum(hmtx[cmap.get(ord(c), cmap[32])][0] for c in text) * size / upm

# ---- hero ----
NAME, SUB = 'Noman', 'Frontend developer from Bangladesh. I build fast, animated websites with clean code.'
chips = [('frontend developer', 1), ('Tailwind CSS', 0), ('React + Laravel', 0), ('animation-first UI', 0)]
x, cs = 208, []
for i, (t, hot) in enumerate(chips):
    cw = tw(t, 14) + 30
    cs.append(f'<g class="up" style="animation-delay:{.45 + i*.08:.2f}s"><rect x="{x:.1f}" y="214" width="{cw:.0f}" height="36" rx="18" fill="{TILE}" stroke="{ACC if hot else "#2c2c34"}"/><text x="{x + 15:.1f}" y="237" class="m" font-size="14" fill="{FG}">{t}</text></g>')
    x += cw + 12
HS = 56
hi = tw("Hi, I'm ", HS, 'SY', 800)
nw = tw(NAME, HS, 'SY', 800)
site = 'alnoman.vercel.app'
sw = tw(site, 17, 'JB', 700) + 36
MONO = f'''<rect x="48" y="60" width="128" height="128" rx="30" fill="{TILE}" stroke="{ACC}" stroke-width="3"/>
<text x="112" y="134" class="s" font-size="40" font-weight="800" fill="{FG}" text-anchor="middle">AN</text>
<rect x="84" y="158" width="56" height="7" rx="3.5" fill="{ACC}"/>'''
w('hero', HEAD.format(w=1200, h=300, a=f"Hi, I'm Abdullah Al Noman. {SUB}",
  css='.st{transform-box:fill-box;transform-origin:center;animation:st .6s cubic-bezier(.34,1.56,.64,1) .7s both}@keyframes st{from{opacity:0;transform:rotate(-14deg) scale(.6)}}') + DOTS + card(1200, 300) + f'''
<g class="up">{MONO}</g>
<text x="206" y="118" class="s up" font-size="{HS}" font-weight="800" fill="{FG}" style="animation-delay:.1s">Hi, I'm</text>
<rect x="{206 + hi - 6:.0f}" y="66" width="{nw + 26:.0f}" height="70" rx="12" fill="{ACC}" class="up" style="animation-delay:.2s"/>
<text x="{206 + hi + 7:.0f}" y="118" class="s up" font-size="{HS}" font-weight="800" fill="{ON_ACC}" style="animation-delay:.2s">{NAME}</text>
<text x="208" y="176" class="s up" font-size="21" fill="#b9b9c0" style="animation-delay:.3s">{SUB}</text>
{''.join(cs)}
<g class="st"><g transform="rotate(-4 {1152 - sw/2:.0f} 70)"><rect x="{1152 - sw:.0f}" y="44" width="{sw:.0f}" height="50" rx="10" fill="{ACC}"/><text x="{1152 - sw/2:.0f}" y="76" class="m" font-size="17" font-weight="700" fill="{ON_ACC}" text-anchor="middle">{site}</text></g></g>
</svg>''')

# ---- link buttons ----
for name, label, sub, hot in [('btn-site', 'Portfolio', 'alnoman.vercel.app', 1), ('btn-linkedin', 'LinkedIn', '', 0),
                              ('btn-email', 'Email', 'say hi', 0), ('btn-github', 'Repos', '', 0)]:
    bw = int(tw(label, 17, 'JB', 700) + (tw(sub, 14) + 14 if sub else 0) + 44)
    fg, bg, bd, sc = (ON_ACC, ACC, ACC, '#17463a') if hot else (FG, TILE, '#2c2c34', MUTED)
    w(name, HEAD.format(w=bw, h=46, a=label, css='') + f'''<rect x="1" y="1" width="{bw-2}" height="44" rx="12" fill="{bg}" stroke="{bd}"/>
<text x="22" y="29" class="m" font-size="17" font-weight="700" fill="{fg}">{label}{f'<tspan font-weight="400" fill="{sc}" font-size="14" dx="14">{sub}</tspan>' if sub else ''}</text>
</svg>''')

# ---- terminal ----
lines = [('$', 'whoami', 'p'), ('', 'noman  ·  frontend developer  ·  Bangladesh', 'b'),
         ('', 'I turn designs into fast, animated, responsive websites.', 'o'),
         ('$', 'cat now.txt', 'p'),
         ('→', 'building MemoryVault AI: a Next.js + Supabase document vault with AI chat', 'n'),
         ('→', 'redesigning my portfolio at alnoman.vercel.app', 'n'),
         ('→', 'going deeper on full stack: Laravel APIs with React front ends', 'n'),
         ('→', 'open to collaborating on web projects', 'n')]
y, out = 112, []
for i, (p, t, k) in enumerate(lines):
    if k == 'p' and i: y += 12
    d = .4 + i * .35
    pc = ACC if p == '$' else DIM
    tc = {'p': FG, 'b': FG, 'o': '#b9b9c0', 'n': '#d9d9d4'}[k]
    fw = '700' if k in 'pb' else '400'
    out.append(f'<g class="ty" style="animation-delay:{d:.2f}s">' + (f'<text x="64" y="{y}" class="m" font-size="18" font-weight="700" fill="{pc}">{p}</text>' if p else '') +
               f'<text x="{90 if p else 64}" y="{y}" class="m" font-size="18" font-weight="{fw}" fill="{tc}">{esc(t)}</text></g>')
    y += 34
H = y + 52
out.append(f'<g class="ty" style="animation-delay:{.4 + len(lines)*.35:.2f}s"><text x="64" y="{y + 12}" class="m" font-size="18" font-weight="700" fill="{ACC}">$</text><rect x="90" y="{y - 3}" width="11" height="20" fill="{ACC}" class="bl"/></g>')
w('terminal', HEAD.format(w=1200, h=H + 20, a='whoami: Noman, frontend developer from Bangladesh. Now: building MemoryVault AI, redesigning my portfolio, going deeper on Laravel and React, open to collaborating.',
  css='.ty{animation:ty .5s steps(18) both}@keyframes ty{from{clip-path:inset(0 100% 0 0)}}.bl{animation:bl 1.1s steps(1) infinite}@keyframes bl{50%{opacity:0}}') + DOTS + card(1200, H + 20) + f'''
<rect x="24" y="24" width="1152" height="{H - 28}" rx="14" fill="#121217" stroke="{LINE}"/>
<circle cx="50" cy="52" r="6" fill="#ff6b6b"/><circle cx="70" cy="52" r="6" fill="#3a3a42"/><circle cx="90" cy="52" r="6" fill="{ACC}"/>
<text x="600" y="57" class="m" font-size="14" fill="{DIM}" text-anchor="middle">noman@alnoman30: ~</text>
<line x1="24" y1="76" x2="1176" y2="76" stroke="{LINE}"/>
{''.join(out)}
</svg>''')

# ---- tech stack ----
STACK = [('FRONTEND', [('HTML5', '#e34f26'), ('CSS3', '#1572b6'), ('JavaScript', '#f7df1e'), ('React', '#61dafb')]),
         ('STYLING', [('Tailwind CSS', '#06b6d4'), ('Bootstrap', '#7952b3')]),
         ('BACKEND', [('PHP', '#777bb4'), ('Laravel', '#ff2d20'), ('MySQL', '#4479a1')]),
         ('DEPLOY & SERVER', [('cPanel', '#ff6c2c'), ('Vercel', '#f1f1ec'), ('Git & GitHub', '#f05032')])]
rows, y = [], 128
for r, (group, items) in enumerate(STACK):
    rows.append(f'<text x="48" y="{y + 26}" class="m up" font-size="13" font-weight="600" fill="{DIM}" letter-spacing=".5" style="animation-delay:{.1 + r*.08:.2f}s">{esc(group)}</text>')
    x = 270
    for i, (t, c) in enumerate(items):
        cw = tw(t, 16, 'JB', 600) + 58
        rows.append(f'<g class="up" style="animation-delay:{.15 + r*.08 + i*.05:.2f}s"><rect x="{x:.1f}" y="{y}" width="{cw:.0f}" height="42" rx="12" fill="{TILE}" stroke="#2c2c34"/>'
                    f'<circle cx="{x + 22:.1f}" cy="{y + 21}" r="6" fill="{c}"/><text x="{x + 38:.1f}" y="{y + 27}" class="m" font-size="16" font-weight="600" fill="{FG}">{esc(t)}</text></g>')
        x += cw + 12
    y += 60
SH = y + 30
w('stack', HEAD.format(w=1200, h=SH, a='Tech stack: ' + '; '.join(g + ': ' + ', '.join(t for t, _ in it) for g, it in STACK), css='') + DOTS + card(1200, SH) + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-.5" fill="{FG}">What I build <tspan fill="{ACC}">with</tspan></text>
{''.join(rows)}
</svg>''')

# ---- live GitHub numbers ----
def gql(q):
    token = os.environ.get('GH_TOKEN') or subprocess.run(['gh', 'auth', 'token'], capture_output=True, text=True).stdout.strip()
    req = urllib.request.Request('https://api.github.com/graphql', json.dumps({'query': q}).encode(), {'Authorization': f'bearer {token}', 'User-Agent': 'profile-readme'})
    res = json.load(urllib.request.urlopen(req))
    if 'errors' in res: raise SystemExit(res['errors'])
    return res['data']['user']

if os.environ.get('DEMO'):   # local preview only: random numbers, never committed
    random.seed(3); end = dt.date.today(); start = end - dt.timedelta(days=370)
    while start.weekday() != 6: start += dt.timedelta(days=1)
    ds = [start + dt.timedelta(days=i) for i in range((end - start).days + 1)]
    cal = {'totalContributions': 0, 'weeks': [{'contributionDays': [{'date': d.isoformat(), 'contributionCount': random.choice([0, 0, 1, 2, 3, 5, 8, 13])} for d in ds[i:i+7]]} for i in range(0, len(ds), 7)]}
    cal['totalContributions'] = sum(d['contributionCount'] for w_ in cal['weeks'] for d in w_['contributionDays'])
    repos = [{'languages': {'edges': [{'size': s, 'node': {'name': n, 'color': c}}]}} for n, c, s in
             [('JavaScript', '#f1e05a', 900), ('HTML', '#e34c26', 700), ('CSS', '#663399', 400), ('PHP', '#4F5D95', 300), ('Blade', '#f7523f', 120), ('TypeScript', '#3178c6', 260)]]
else:
    u = gql('{ user(login:"%s"){ contributionsCollection{ contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } } }'
            ' repositories(first:100, ownerAffiliations:OWNER, isFork:false){ nodes{ languages(first:10, orderBy:{field:SIZE, direction:DESC}){ edges{ size node{ name color } } } } } } }' % LOGIN)
    cal = u['contributionsCollection']['contributionCalendar']; repos = u['repositories']['nodes']

weeks = [[(dt.date.fromisoformat(d['date']), d['contributionCount']) for d in w_['contributionDays']] for w_ in cal['weeks']]
days = [d for w_ in weeks for d in w_]
today = days[-1][0]
fmt = lambda n: f'{n:,}'
stamp = f'redrawn every night · {today.day} {today.strftime("%b %Y")}'

months = defaultdict(int)
for d, n in days: months[(d.year, d.month)] += n
full = {k: v for k, v in months.items() if k != (today.year, today.month)} or {(today.year, today.month): months[(today.year, today.month)]}
bk = max(full, key=full.get)

# stats: 3 tiles
yr = [(d, n) for d, n in days if d > today - dt.timedelta(days=365)]
bd_day, bd_n = max(yr, key=lambda x: x[1])
tiles = [(fmt(cal['totalContributions']), ['contributions in', 'the last year'], 1),
         (fmt(full[bk]), ['my most productive month,', dt.date(bk[0], bk[1], 1).strftime("%B %Y")], 0),
         (fmt(bd_n), ['my record for a single day,', f'{bd_day.day} {bd_day.strftime("%b %Y")}'], 0)]
ts = []
for i, (big, small, hot) in enumerate(tiles):
    x = 48 + i * 376
    fg, sub, bg = (ON_ACC, '#17463a', ACC) if hot else (FG, MUTED, TILE)
    ts.append(f'''<g class="up" style="animation-delay:{.15 + i*.1:.2f}s"><rect x="{x}" y="108" width="352" height="168" rx="16" fill="{bg}" stroke="{ACC if hot else LINE}"/>
<text x="{x+22}" y="182" class="s" font-size="64" font-weight="800" letter-spacing="-2" fill="{fg}">{big}</text>
<text x="{x+22}" y="220" class="m" font-size="14" fill="{sub}">{small[0]}</text><text x="{x+22}" y="242" class="m" font-size="14" fill="{sub}">{small[1]}</text></g>''')
w('stats', HEAD.format(w=1200, h=316, a=f"On GitHub: {tiles[0][0]} contributions in the last year, {tiles[1][0]} in my most productive month, {tiles[2][0]} as my record for a single day.", css='') + DOTS + card(1200, 316) + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-.5" fill="{FG}">On GitHub</text>
<text x="1152" y="70" class="m up" font-size="14" fill="{DIM}" text-anchor="end">{stamp}</text>
{''.join(ts)}
</svg>''')

# heatmap: the last 26 weeks, one cell per day with its count
last = weeks[-26:]
vals = sorted(n for w_ in last for _, n in w_ if n)
cut = [vals[int(len(vals) * f)] for f in (.25, .5, .75)] if vals else [1, 2, 3]
SHADES = [('#123a2f', '#a8e6d2'), ('#1d6b55', FG), ('#30a583', ON_ACC), (ACC, ON_ACC)]
def shade(n):
    if not n: return '#17171c', '#3a3a42'
    return SHADES[sum(n > c for c in cut)]
cells, labels, seen = [], [], set()
for ci, w_ in enumerate(last):
    x = 48 + ci * 42.4
    for d, n in w_:
        if d.month not in seen and (d.day <= 7 or ci == 0):
            seen.add(d.month); labels.append(f'<text x="{x:.1f}" y="112" class="m" font-size="14" fill="{MUTED}">{d.strftime("%b")}</text>')
        y = 128 + ((d.weekday() + 1) % 7) * 42.4
        bg, fg = shade(n)
        cells.append(f'<g class="pop" style="animation-delay:{ci*.025:.3f}s"><rect x="{x:.1f}" y="{y:.1f}" width="38" height="38" rx="7" fill="{bg}"/>' + (f'<text x="{x+19:.1f}" y="{y+24:.1f}" class="m" font-size="{12 if n < 100 else 11}" font-weight="600" fill="{fg}" text-anchor="middle">{n}</text>' if n else '') + '</g>')
six = sum(n for w_ in last for _, n in w_)
legend = ''.join(f'<rect x="{1000 + k*22}" y="453" width="16" height="16" rx="4" fill="{c}"/>' for k, c in enumerate(['#17171c'] + [s[0] for s in SHADES]))
w('heatmap', HEAD.format(w=1200, h=490, a=f'{fmt(six)} contributions in the last 6 months, shown per day.', css='.pop{transform-box:fill-box;transform-origin:center;animation:pop .45s cubic-bezier(.34,1.56,.64,1) both}@keyframes pop{from{opacity:0;transform:scale(.4)}}') + DOTS + card(1200, 490) + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-.5" fill="{ACC}">{fmt(six)}<tspan fill="{FG}" font-size="22" font-weight="700" letter-spacing="0" dx="10">contributions in the last 6 months</tspan></text>
{''.join(labels)}{''.join(cells)}
<text x="48" y="466" class="m" font-size="14" fill="{DIM}">contributions per day</text>
<text x="990" y="466" class="m" font-size="14" fill="{DIM}" text-anchor="end">less</text>{legend}<text x="1112" y="466" class="m" font-size="14" fill="{DIM}">more</text>
</svg>''')

# months: the last 12 months as bars, the current month marked "so far"
keys = sorted(months)[-12:]
top = max(months[k] for k in keys) or 1
bars = []
for i, k in enumerate(keys):
    n = months[k]; h = max(3, 190 * n / top); x = 48 + i * 92.5; y = 300 - h
    hot = k == bk
    bars.append(f'''<rect x="{x+12:.1f}" y="{y:.1f}" width="66" height="{h:.1f}" rx="6" fill="{ACC if hot else '#2e2e36'}" class="bar" style="animation-delay:{.1 + i*.06:.2f}s"/>
<text x="{x+45:.1f}" y="{y-10:.1f}" class="m up" font-size="14" font-weight="600" fill="{ACC if hot else '#d9d9d4'}" text-anchor="middle" style="animation-delay:{.5 + i*.06:.2f}s">{fmt(n)}</text>
<text x="{x+45:.1f}" y="326" class="m" font-size="14" fill="{MUTED}" text-anchor="middle">{dt.date(k[0], k[1], 1).strftime("%b")}</text>''' + (f'<text x="{x+45:.1f}" y="346" class="m" font-size="12" fill="{DIM}" text-anchor="middle">so far</text>' if k == (today.year, today.month) else ''))
w('months', HEAD.format(w=1200, h=370, a=f'Contributions per month over the last 12 months, best month {fmt(full[bk])}.', css='.bar{transform-box:fill-box;transform-origin:bottom;animation:gr .9s cubic-bezier(.2,.8,.2,1) both}@keyframes gr{from{transform:scaleY(0)}}') + DOTS + card(1200, 370) + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-.5" fill="{FG}">Up to <tspan fill="{ACC}">{fmt(full[bk])}</tspan> contributions a month</text>
<line x1="48" y1="300.5" x2="1152" y2="300.5" stroke="{LINE}"/>
{''.join(bars)}
</svg>''')

# languages: share of code across my own repos, one stacked bar and a legend
size = defaultdict(int); color = {}
for r in repos:
    for e in (r.get('languages') or {}).get('edges', []):
        size[e['node']['name']] += e['size']; color[e['node']['name']] = e['node']['color'] or '#8b8b93'
tot = sum(size.values()) or 1
top6 = sorted(size, key=size.get, reverse=True)[:6]
rest = tot - sum(size[k] for k in top6)
parts = [(k, size[k] / tot, color[k]) for k in top6] + ([('Other', rest / tot, '#3a3a42')] if rest / tot >= .005 else [])
x, segs, leg = 48.0, [], []
for i, (k, p, c) in enumerate(parts):
    sw_ = 1104 * p
    segs.append(f'<rect x="{x:.1f}" y="112" width="{max(sw_ - 3, 2):.1f}" height="22" rx="5" fill="{c}"/>')
    x += sw_
    lx, ly = 48 + (i % 4) * 276, 182 + (i // 4) * 44
    leg.append(f'<g class="up" style="animation-delay:{.3 + i*.06:.2f}s"><circle cx="{lx + 7}" cy="{ly - 5}" r="7" fill="{c}"/><text x="{lx + 24}" y="{ly}" class="m" font-size="16" font-weight="600" fill="{FG}">{esc(k)}<tspan fill="{MUTED}" font-weight="400" dx="10">{p:.0%}</tspan></text></g>')
LH = 182 + ((len(parts) - 1) // 4) * 44 + 44
w('languages', HEAD.format(w=1200, h=LH, a='Languages across my repositories: ' + ', '.join(f'{k} {p:.0%}' for k, p, _ in parts),
  css='.bar{transform-box:fill-box;transform-origin:left;animation:gr 1.1s cubic-bezier(.2,.8,.2,1) .15s both}@keyframes gr{from{transform:scaleX(0)}}') + DOTS + card(1200, LH) + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-.5" fill="{FG}">Languages <tspan fill="{ACC}">I ship in</tspan></text>
<text x="1152" y="70" class="m up" font-size="14" fill="{DIM}" text-anchor="end">by code size · own repos</text>
<g class="bar">{''.join(segs)}</g>
{''.join(leg)}
</svg>''')
print('drawn', today, '| last year:', cal['totalContributions'], '| top month:', full[bk], '| languages:', ', '.join(top6))
