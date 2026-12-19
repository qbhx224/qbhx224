from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path
import json
import re
import sys
from xml.etree import ElementTree
from activity import calendar_svg
from stats import collect

start, exam = date(2026,10,11), date(2027,12,25)  # Estimated exam date
today = datetime.now(timezone(timedelta(hours=8))).date()
data = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig')) if len(sys.argv)>1 else collect()
assets = Path('assets')
portrait = Path('portrait.txt').read_text().splitlines()
font = 'Consolas, &quot;Liberation Mono&quot;, monospace'

def uptime(d):
    months = 12*(d.year-2023)+d.month-2-int(d.day<6)
    anchor = date(2023+(months+1)//12,(months+1)%12+1,6)
    return f'{months//12}y {months%12}m {(d-anchor).days}d'

def save(name, content):
    ElementTree.fromstring(content)
    (assets/name).write_text(content, encoding='utf-8')

def dark_portrait(row):
    # Reverse the density ramp only for grayscale pixels. Preserve cyan accents.
    ramp = str.maketrans('@$W8#ox+=;:,.', '..:;-+=ox#W%M')
    parts = row.split('[')
    result = parts[0].translate(ramp)
    for part in parts[1:]:
        accent, rest = part.split(']')
        result += '[' + accent + ']' + rest.translate(ramp)
    return result


def render(theme,bg,ink,key,blue,muted,art,cyan):
    dark = theme=='dark'
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="844" viewBox="0 0 1120 844">',
           """<style>
           @keyframes load{from{opacity:.55}to{opacity:1}}
           @keyframes blink{0%,53%,56%,100%{opacity:1}54%,55%{opacity:0}}
           @keyframes cursor{50%{opacity:0}}
           .eyes{animation:blink 5s infinite}
           .cursor{animation:cursor 1s steps(1) infinite}
           .line{animation:load .15s both}
           @media(prefers-reduced-motion:reduce){.line,.cursor,.eyes{animation:none}}
           </style>""",
           f'<rect width="1120" height="844" rx="18" fill="{bg}"/>',
           f'<g font-family="{font}" font-size="7.1" fill="{art}" xml:space="preserve">']
    for i,row in enumerate(portrait):
        if dark:
            row = dark_portrait(row)
        row = row.replace(' ','&#160;')
        if dark:
            row = re.sub(r'[.:]+', r'<tspan fill="#72879e">\g<0></tspan>',row)
        eyes = ' class="eyes"' if 20<=i<=26 else ''
        row = row.replace('[', f'<tspan{eyes} fill="{cyan}">').replace(']','</tspan>')
        svg.append(f'<text class="line" style="animation-delay:{i*11}ms" x="16" y="{31+i*8.55:.2f}">{row}</text>')
    svg.append(f'</g><g font-family="{font}" font-size="19">')

    def label(x,y,s,color=ink,extra=''):
        svg.append(f'<text class="line" style="animation-delay:{y}ms" x="{x}" y="{y}" fill="{color}" {extra}>{escape(str(s))}</text>')

    def heading(y,title,color=ink,x=540,end=1090):
        label(x,y,title,color,'font-weight="bold"')
        svg.append(f'<path d="M{x+16+11.6*len(title)} {y-6}H{end}" stroke="{muted}"/>')

    def field(y,name,value,x=540,end=1090):
        value = str(value)
        label(x,y,name,key)
        label(end,y,value,blue,'text-anchor="end"')
        left = x+13+len(name)*11.6
        right = end-13-sum(11.6 if ord(c)<128 else 20 for c in value)
        if right>left:
            svg.append(f'<path d="M{left} {y-4}H{right}" stroke="{muted}" stroke-width="2" stroke-dasharray="2 8"/>')

    heading(40,'qbhx224@github',cyan)
    for i,(name,value) in enumerate([
        ('Name','千杯寒雪'),('OS','Windows, Ubuntu'),('Uptime',uptime(today)),
        ('Host',"Ma'anshan University"),('Kernel','Student / Developer'),
        ('IDE','VS Code, IDEA, Xcode'),('Shell','pwsh, zsh'),
        ('Location',"Ma'anshan, Anhui, China")]):
        field(69+i*25,name,value)
    field(283,'Focus.Current','AI, Cross-platform')
    field(308,'Languages','Swift, Dart, TypeScript, Python')
    field(333,'Stack','Flutter, Vue.js, Next.js, Node.js')
    field(358,'Projects','ReSDW-Launcher, apksinstaller')
    field(383,'Status','Always Learning')
    heading(424,'Contact')
    field(452,'Blog','blog.qbhx123.top')
    field(477,'Email','qbhx2580@outlook.com')
    heading(520,'GitHub Stats')
    for i,(a,b,c,d) in enumerate([
        ('Public Repos','repos','Stars','stars'),
        ('Commits','commits','Followers','followers'),
        ('Contrib. Repos','contributed','Pull Requests','prs')]):
        field(549+i*26,a,data[b],540,793)
        field(549+i*26,c,data[d],832,1090)
    field(627,'Line Changes',f"+{data['additions']:,}  /  -{data['deletions']:,}")
    heading(574,'Languages by bytes',ink,30,496)
    langs = list(data['languages'].items())
    total = sum(v for _,v in langs) or 1
    for i,(name,n) in enumerate(langs[:5]+[('Other',sum(v for _,v in langs[5:]))]):
        y = 607+i*29
        label(30,y,name,key)
        label(496,y,f'{n/total:.1%}',blue,'text-anchor="end"')
        for j in range(24):
            color = cyan if j<round(n/total*24) else muted
            svg.append(f'<rect x="{175+j*10}" y="{y-13}" width="7" height="14" fill="{color}" opacity="{1 if color==cyan else .34}"/>')

    heading(670,'Mission / 2028 考研  ',ink)
    field(700,'Target','NUIST')
    days = (exam-today).days
    field(726,'Est. '+exam.isoformat(), f'{days} days left' if days>0 else 'Exam date reached')
    pct = max(0,min(1,(today-start)/(exam-start)))
    label(540,752,'Progress',key)
    label(1090,752,f'{pct:.1%}',blue,'text-anchor="end"')
    for j in range(34):
        svg.append(f'<rect x="{671+j*10}" y="739" width="7" height="14" fill="{cyan if j<round(pct*34) else muted}" opacity="{1 if j<round(pct*34) else .34}"/>')
    svg.append(f'<path d="M30 783H1090" stroke="{muted}"/>')
    label(30,819,'qbhx224@github:~$',cyan)
    label(242,819,'echo "o(TヘTo)~"')
    svg.append(f'<rect class="cursor" x="436" y="802" width="10" height="20" fill="{key}"/>')
    save(f'profile-{theme}.svg','\n'.join(svg+['</g></svg>','']))
    save(f'activity-{theme}.svg',calendar_svg(data['calendar'],bg,ink,muted,cyan,dark))

render('dark','#10171f','#edf3fa','#ffab78','#c5e1fa','#526577','#fff2e8','#48d6e8')
render('light','#f6f8fa','#182535','#a34213','#193857','#95a5b3','#263649','#007e99')
