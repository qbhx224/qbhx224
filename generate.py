from pathlib import Path
import json
import re
import sys
from urllib.request import urlopen

if len(sys.argv) == 4:
    repos, followers, following = sys.argv[1:]
else:
    with urlopen('https://api.github.com/users/qbhx224', timeout=20) as response:
        user = json.load(response)
    repos, followers, following = (user[k] for k in ('public_repos','followers','following'))

assets = Path('assets')
assets.mkdir(exist_ok=True)
portrait = Path('portrait.txt').read_text().splitlines()
font = 'Consolas, &quot;Liberation Mono&quot;, monospace'

def dark_portrait(row):
    # Reverse the density ramp only for grayscale pixels. Preserve cyan accents.
    ramp = str.maketrans('@$W8#ox+=;:,.', '..:;-+=ox#W%M')
    parts = row.split('[')
    result = parts[0].translate(ramp)
    for part in parts[1:]:
        accent, rest = part.split(']')
        result += '[' + accent + ']' + rest.translate(ramp)
    return result

def render(theme, bg, ink, key, blue, muted, art, cyan):
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 582" width="1120" height="582">',
           f'<rect width="1120" height="582" rx="18" fill="{bg}"/>',
           f'<g font-family="{font}" font-size="9" fill="{art}" xml:space="preserve">']
    for i, row in enumerate(portrait):
        if theme == 'dark':
            row = re.sub(r'[.:]+', r'<tspan fill="#72879e">\g<0></tspan>', dark_portrait(row).replace(' ', '&#160;'))
        else:
            row = row.replace(' ', '&#160;')
        row = row.replace('[', f'<tspan fill="{cyan}">').replace(']', '</tspan>')
        svg.append(f'<text x="15" y="{27+i*10.85:.2f}">{row}</text>')
    svg.append(f'</g><g font-family="{font}" font-size="19">')

    def label(x,y,s,color,extra=''):
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" {extra}>{s}</text>')

    def heading(y,title,color=ink):
        label(540,y,title,color,'font-weight="bold"')
        x = 555 + 11.5*len(title)
        svg.append(f'<path d="M{x} {y-6}H1089" stroke="{muted}"/>')

    def field(y,name,value):
        value = str(value)
        label(540,y,name,key)
        label(1090,y,value,blue,'text-anchor="end"')
        left = 553 + len(name)*11.6
        right = 1077 - sum(11.6 if ord(c)<128 else 20 for c in value)
        if right>left:
            svg.append(f'<path d="M{left} {y-4}H{right}" stroke="{muted}" stroke-width="2" stroke-dasharray="2 8"/>')

    heading(45,'qbhx224@github',cyan)
    field(76,'Name','千杯寒雪')
    field(102,'Role','Student / Developer')
    field(128,'School',"Ma'anshan University")
    field(154,'Location',"Ma'anshan, Anhui, China")
    field(180,'GitHub Since','Feb 2023')

    field(223,'Focus','Software Engineering, AI')
    field(249,'Languages','Swift, Dart, TypeScript, Python')
    field(275,'Mobile','Swift, Flutter')
    field(301,'Web','Vue.js, Next.js, Node.js')
    field(327,'Projects','ReSDW-Launcher, apksinstaller')

    heading(372,'Contact')
    field(400,'Blog','blog.qbhx123.top')
    field(426,'Email','qbhx2580@outlook.com')

    heading(470,'GitHub Stats')
    field(498,'Public Repos',repos)
    field(524,'Followers',followers)
    field(550,'Following',following)
    svg.append('</g></svg>')
    (assets/f'profile-{theme}.svg').write_text('\n'.join(svg)+'\n',encoding='utf-8')

render('dark','#10171f','#edf3fa','#ffab78','#c5e1fa','#526577','#fff2e8','#48d6e8')
render('light','#f6f8fa','#182535','#a34213','#193857','#95a5b3','#263649','#007e99')

icons = {
    'blog':'M1 2h22v15H1z M12 17v5 M6 22h12 M5 7l3 3-3 3 M11 13h6',
    'bilibili':'M4 6h16q3 0 3 3v10q0 3-3 3H4q-3 0-3-3V9q0-3 3-3 M6 1l5 5 M18 1l-5 5 M8 12v4 M16 12v4',
    'email':'M1 4h22v16H1z M1 5l11 9L23 5',
}
for name, path in icons.items():
    color = '#48d6e8' if name=='bilibili' else '#ffab78'
    (assets/f'{name}.svg').write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" width="360" height="60" viewBox="0 0 360 60">
<rect width="360" height="60" rx="7" fill="#19232e"/>
<path stroke="{color}" stroke-width="3" d="M5 58H355"/>
<g transform="translate({154-len(name)*5} 17)">
<path d="{path}" stroke="{color}" stroke-width="2" fill="none" stroke-linejoin="round"/>
<text x="38" y="19" font-family="{font}" font-size="20" fill="#edf3fa">{name.upper()}</text>
</g></svg>
""")
