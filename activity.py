from datetime import date

def calendar_svg(calendar, bg, ink, muted, cyan, dark):
    weeks = calendar['weeks']
    colors = (['#202e3c','#17475a','#17718a','#29a8bf',cyan] if dark else
              ['#e1e8ef','#bceaf0','#83d1de','#35a7ba',cyan])
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="252" viewBox="0 0 1120 252">',
           '<style>@media(prefers-reduced-motion:reduce){.chase{display:none}}</style>',
           f'<rect width="1120" height="252" fill="{bg}" rx="16"/>',
           f'<g fill="{ink}" font-size="16" font-family="Consolas,monospace">',
           f'<text x="24" y="32">{calendar["totalContributions"]:,} contributions in the last year</text>',
           f'<text x="1094" y="32" text-anchor="end" fill="{cyan}">qbhx224 / activity</text>']
    for i, day in enumerate(['Mon','Wed','Fri']):
        svg.append(f'<text x="20" y="{98+39*i}" font-size="14">{day}</text>')
    for col, week in enumerate(weeks):
        x = 60 + 19.5*col
        for day in week['contributionDays']:
            d = date.fromisoformat(day['date'])
            if d.day == 1 and col < 52:
                svg.append(f'<text x="{x}" y="58" font-size="14">{d:%b}</text>')
            y = 66 + (d.weekday()+1)%7*19.5
            n = day['contributionCount']
            color = colors[sum(n>=t for t in (1,3,6,10))]
            svg.append(f'<rect x="{x}" y="{y}" width="16" height="16" rx="3" fill="{color}"><title>{d} · {n}</title></rect>')
    svg.append('<text x="900" y="232" font-size="14">Less</text>')
    for i, color in enumerate(colors):
        svg.append(f'<rect x="{946+i*21}" y="219" width="16" height="16" rx="3" fill="{color}"/>')
    svg.append('<text x="1056" y="232" font-size="14">More</text></g>')
    # An original pixel cat follows a small fish along the contribution grid.
    path = 'M-80 172 H245 V133 H440 V94 H635 V152.5 H888.5 V113.5 H1200'
    cat = ['..x....x.', '..xx..xx.', '..xxxxxx.', 'x.xoxxox.', 'x.xxxxxx.', '.xxxxxx..', '..x..x...']
    fish = ['....xx...', 'x..xxxx..','xxxxxxxxx','x..xxxx..','....xx...']
    for sprite, color, start in [(fish,'#ff975c','-4s'),(cat,'#43cfec','-3.25s')]:
        svg.append(f'<g class="chase" fill="{color}"><animateMotion path="{path}" dur="16s" begin="{start}" repeatCount="indefinite"/>')
        for row, cells in enumerate(sprite):
            for col, cell in enumerate(cells):
                if cell!='.':
                    fill = color if cell=='x' else '#10202d'
                    svg.append(f'<rect x="{3*col-12}" y="{3*row-9}" width="3" height="3" fill="{fill}"/>')
        svg.append('</g>')
    return '\n'.join(svg+['</svg>',''])
