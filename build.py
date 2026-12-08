# Inlines subset copies of the fonts (Syne, JetBrains Mono; both SIL Open Font License) into each SVG,
# so GitHub shows the real type. Run: python build.py (needs fonttools + brotli). Reads src/*.svg, writes img/*.svg
import base64, glob, io, os, re
from fontTools import subset
from fontTools.ttLib import TTFont
FACES = {'SY': {400: 'syne-latin-400-normal.woff2', 700: 'syne-latin-700-normal.woff2', 800: 'syne-latin-800-normal.woff2'},
         'JB': {400: 'jetbrains-mono-latin-400-normal.woff2', 600: 'jetbrains-mono-latin-600-normal.woff2', 700: 'jetbrains-mono-latin-700-normal.woff2'}}
os.makedirs('img', exist_ok=True)

def face(name, weight, text):
    f = TTFont(os.path.join('fonts', FACES[name][weight]))
    s = subset.Subsetter(subset.Options(flavor='woff2', layout_features=['kern']))
    s.populate(text=text); s.subset(f)
    b = io.BytesIO(); f.flavor = 'woff2'; f.save(b)
    return "@font-face{font-family:'%s';src:url(data:font/woff2;base64,%s) format('woff2');font-weight:%d}" % (name, base64.b64encode(b.getvalue()).decode(), weight)

for src in sorted(glob.glob('src/*.svg')):
    svg = open(src).read()
    text = ''.join(re.findall(r'>([^<>]+)<', re.sub(r'<style>.*?</style>', '', svg, flags=re.S))) + ' '
    text = re.sub(r'&amp;', '&', re.sub(r'&lt;', '<', re.sub(r'&gt;', '>', text)))
    css = ''.join(face(n, wt, text) for n in FACES if f"'{n}'" in svg for wt in FACES[n])
    out = 'img/' + os.path.basename(src)
    open(out, 'w').write(svg.replace('/*FONTS*/', css))
    print(out, round(os.path.getsize(out) / 1024), 'KB')
