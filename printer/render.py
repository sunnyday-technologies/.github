"""Draw the public commit calendar as a looping, cutaway M3-CRETE gantry."""
from __future__ import annotations

import datetime as dt
import json
import math
from pathlib import Path

WIDTH = 1280
HEIGHT = 490
# Top faces, front faces and right edges. Zero is the empty fixture.
COLORS = [
    ("#192a37", "#111923", "#304251"),
    ("#289577", "#115143", "#21725f"),
    ("#35c584", "#166549", "#219966"),
    ("#70e567", "#308649", "#48b750"),
    ("#c0fd56", "#6d9f2e", "#9bda42"),
]
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
ONE = dt.timedelta(days=1)


def n(x):
    return str(round(x, 2)).removesuffix(".0")


def box(x, y, w, h, fill, radius=0, attr=""):
    return (f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" '
            f'rx="{radius}" fill="{fill}"{attr}/>')


def path(d, fill, attr=""):
    return f'<path d="{d}" fill="{fill}"{attr}/>'


def line(d, stroke, width=1, attr=""):
    return path(d, "none", f' stroke="{stroke}" stroke-width="{width}"{attr}')


def circle(x, y, r, fill):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'


def use(k, x=0, y=0):
    return f'<use xlink:href="#{k}" x="{n(x)}" y="{n(y)}"/>'


def group(x, y, content, extra=""):
    return f'<g transform="translate({n(x)} {n(y)})"{extra}>{content}</g>'


def label(x, y, text, size, color="#eaf4fb", weight=600, anchor="start", spacing=0):
    return (f'<text x="{n(x)}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" letter-spacing="{spacing}" fill="{color}">{text}</text>')


def gradient(name, colors, horizontal=False):
    direction = '' if horizontal else ' x1="0" y1="0" x2="0" y2="1"'
    stops = "".join(f'<stop offset="{i/(len(colors)-1):.3f}" stop-color="{c}"/>' for i,c in enumerate(colors))
    return f'<linearGradient id="{name}"{direction}>{stops}</linearGradient>'


def tile(k):
    # Oblique projection. Layers on the vertical face show concrete deposition.
    top, front, side = COLORS[k]
    h = [2, 4, 7, 10, 13][k]
    result = path(f'M-12.4 {7-h}h16.6V7h-16.6Z', front)
    result += path(f'M4.2 {7-h}l8.4 -14v{h}L4.2 7Z', side)
    if k:
        for dz in range(3, h, 3):
            result += line(f'M-12.4 {7-dz}h16.6l8.4 -14', '#001a1e', .9, ' opacity=".45"')
    result += path(f'M-12.4 {7-h}l8.4 -14h16.6l-8.4 14Z', top)
    result += line(f'M-12.4 {7-h}h16.6l8.4 -14', '#d9ffde', .85, ' opacity=".32"')
    return f'<g id="c{k}">{result}</g>'


def post():
    parts = [
        box(-16, 163, 32, 11, '#02070b', 3),
        box(-14, 158, 28, 9, 'url(#metal)', 2),
        box(-11, -7, 22, 168, 'url(#beamX)', 1),
        box(-8, -3, 2, 160, '#070c11'), box(5, 0, 3, 160, '#010406'),
        box(-3, 1, 3, 156, '#516574'), box(-1, 1, 2, 156, '#182532'),
        box(-13, 141, 26, 16, 'url(#clamp)', 2),
        box(-12, -16, 24, 24, 'url(#clamp)', 3), box(-9, -18, 18, 4, '#c7ff5b', 1),
        use('screw', 0, -6), use('screw', 0, 149),
    ]
    return '<g id="pillar">'+''.join(parts)+'</g>'


def rail():
    # X crossbeam travels with the carriage along both longitudinal guides.
    parts = [
        box(-12, -11, 1122, 28, '#050a11', 3),
        box(0, -11, 1098, 25, 'url(#beam)', 2),
        box(0, -9, 1098, 2, '#8799a5'), box(1, -4, 1096, 4, '#06090e'),
        box(0, 3, 1098, 5, '#0a111b'), box(0, 9, 1098, 1, '#6f879b'),
        line('M0 4H1098', '#a2bece', 1.4, ' stroke-dasharray="1 8"'),
    ]
    for end in [0, 1098]:
        parts.extend([box(end-15,-15,30,34,'url(#beamX)',3),box(end-14,-12,5,28,'#a7dc3f',1),
                      use("screw",end+5,-7),use("screw",end+5,10)])
    return "".join(parts)


def head():
    # A ribbed feed hose, carriage plate, linear slide, barrel and tapered die.
    tube = 'M32 0V-15C32 -48 -5 -51 -5 -20V14'
    parts = [
        box(18,-13,28,29,'url(#beamX)',4), box(23,-16,18,6,'#a6d843',1),
        line(tube, '#050a10', 14), line(tube, '#456072', 10),
        line(tube, '#0e1922', 11,' stroke-dasharray="3 2"'),
        box(-33,-14,66,53,'#040910',5), box(-31,-14,62,50,'url(#beamX)',4),
        box(-29,-10,58,43,'#18232f',3), box(-29,-10,58,6,'#a0d638',2),
        box(-18,4,36,83,'url(#beamX)',2),
        box(-14,19,5,65,'url(#rod)',1), box(9,19,5,65,'url(#rod)',1),
        box(-21,15,42,42,'#080e14',4), box(-19,16,38,38,'url(#clamp)',3),
        box(-17,16,34,3,'#cdff69',1), box(-14,24,28,22,'#142028',2),
        *[box(-10,y,20,2,'#687981',1) for y in [28,33,38]],
        *[use('screw',x,y) for x in [-24,24] for y in [-1,27]],
        circle(24,12,3,'#bcff54'),
    ]
    return "".join(parts)


def tool():
    tip = [
        box(-9,-94,18,48,'url(#rod)'), box(-14,-74,28,46,'url(#rod)',3),
        *[box(-16,j,32,5,'url(#beam)',1) for j in [-74,-67,-60,-38]],
        box(-14,-53,28,10,'url(#clamp)',1),
        path('M-14 -33H14L6 -13H-6Z','url(#rod)'),
        box(-7,-14,14,6,'#0d151e',1), box(-5,-9,10,8,'url(#rod)',1),
        box(-4,-2,8,2,'#e4ff96'),
    ]
    return "".join(tip)


def defs():
    items = [
        gradient("back", ['#101b27','#08121e','#080f18']),
        gradient("metal",['#597082','#273747','#121f2b','#030910']),
        gradient("beam",['#7f96a8','#2c3d4c','#101a25','#354655','#0b121c']),
        gradient("beamX",['#7c8e9c','#344959','#14202d','#334253','#101925','#040a11'],True),
        gradient("clamp",['#618c17','#baf44a','#87bc28','#588116'],True),
        gradient("rod",['#384f5d','#a4bcc5','#f0faf8','#7b929e','#354954','#14212d'],True),
        '<radialGradient id="light"><stop stop-color="#ddff80" stop-opacity=".95"/>'
        '<stop offset=".4" stop-color="#a9fc51" stop-opacity=".25"/><stop offset="1" stop-color="#93ff75" stop-opacity="0"/></radialGradient>',
        '<pattern id="grid" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="#7bb3d5" opacity=".16"/></pattern>',
        '<g id="screw">'+circle(0,0,4,'#09121b')+circle(0,0,2.7,'#9aabb4')+circle(0,0,1.5,'#243342')+'</g>',
        post(), '<g id="slide">'+rail()+'</g>', '<g id="head">'+head()+'</g>',
        '<g id="tool">'+tool()+'</g>', *[tile(i) for i in range(5)]
    ]
    return '<defs>'+''.join(items)+'</defs>'


def housing():
    out = [
        box(1,1,1278,488,'url(#back)',22,' stroke="#293847" stroke-width="2"'),
        box(9,80,1262,354,'url(#grid)',10),
        use('pillar',124,110), use('pillar',1222,110),
        box(120,101,1106,21,'url(#beam)',3),box(126,107,1094,4,'#0c1520'),
        box(127,114,1090,2,'#111a24'), box(145,103,1048,1,'#7791a0'),
    ]
    for x in (124,1222):
        out += [
            line(f'M{x} 110l-71.4 119','#080d16',22),
            line(f'M{x} 110l-71.4 119','#485d6d',16),
            line(f'M{x} 110l-71.4 119','#142431',12),
            line(f'M{x} 110l-71.4 119','#819197',3),
            line(f'M{x} 269l-71.4 119','#0c141e',18),
            line(f'M{x} 269l-71.4 119','#687c88',6),
            box(x-10,98,20,25,'url(#clamp)',3),use('screw',x,110),
        ]
    out.extend([
        path('M124 273H1222L1150.6 392V400H52.6V392Z','#050910'),
        path('M124 267H1222L1150.6 386H52.6Z','#627987'),
        path('M126 269H1220L1150.6 385H54.6Z','#0e1925'),
        box(52.6,386,1098,15,'url(#beam)',1),
        line("M1206 273l-64 108","#9ab14f",8,' stroke-dasharray="2 5"'),
        box(52.6,388,1098,2,'#617483'), box(52.6,396,1098,3,'#0b141e'),
    ])
    return "".join(out)


def fascia():
    parts = []
    for x in (52.6,1150.6):
        parts += [use('pillar',x,229), box(x-15,217,30,28,'url(#beamX)',3),
                  box(x-12,220,24,6,'#b0e044',1),use('screw',x,236)]
    return "".join(parts)


def motion(points, duration):
    # Key times use real head travel distances. Suppress constant intermediate keys.
    simplified = [points[0]] + [p for before,p,after in zip(points,points[1:],points[2:])
                                if not before[1] == p[1] == after[1]] + [points[-1]]
    times = ";".join(n(t/duration) if t in (0,duration) else f'{t/duration:.6f}' for t,_ in simplified)
    values = ";".join(f'{n(x)} {n(y)}' for _,(x,y) in simplified)
    return (f'<animateTransform attributeName="transform" type="translate" dur="{duration}s" '
            f'repeatCount="indefinite" keyTimes="{times}" values="{values}"/>')


def gantry(events, duration, still=False):
    def move(fn):
        x,y = fn(*events[0][1:])
        ani = "" if still else motion([(t,fn(a,b,c)) for t,a,b,c in events],duration)
        return f'<g transform="translate({n(x)} {n(y)})">'+ani
    parts = [move(lambda x,y,z:(124-y*.6,110+y)),use("slide"),
             move(lambda x,y,z:(x,0)),move(lambda x,y,z:(0,158-z))]
    if not still:
        parts += ['<ellipse rx="21" ry="13" fill="url(#light)"/>']
    parts += [use('tool'),'</g>',use('head'),'</g></g>']
    return "".join(parts)


def plan(cells):
    # Traverse alternating rows, visiting only days with contributions.
    # Lift the die on long traverses and home it clear of the printed bed.
    home = (524, 15, 25)
    events = [(0,*home),(.75,*home)]
    placed = {}
    for row in reversed(range(7)):
        order = sorted([c for c in cells if c[1] == row and c[2]],reverse=row%2==0)
        for x,_,level in order:
            depth = row*17+8.5
            h = 1+3*level
            t,px,py,pz = events[-1]
            distance = math.hypot(x-px,depth-py)
            if distance > 40 or py != depth:
                events.append((t+.042,px,py,21))
                dt_move = .045 + distance / 740
                t += dt_move + .042
                events.append((t,x,depth,21))
                t += .047
            else:
                t += .047
            events.append((t,x,depth,h+1))
            placed[x,row] = t
            events.append((t+.068,x,depth,h+1))
    t,x,y,z = events[-1]
    events += [(t+.18,x,y,36), (t+.9,*home)]
    # Keep the visualization legible on unusually busy calendars.
    scale = min(1, 16.25 / (t + .9 - .75))

    def clock(stamp):
        return stamp if stamp <= .75 else .75 + (stamp - .75) * scale

    events = [(clock(stamp), x, y, height) for stamp, x, y, height in events]
    duration = round(events[-1][0] + 5.5, 3)
    events.append((duration, *home))
    return events, {key: clock(stamp) for key, stamp in placed.items()}, duration


def plot(cells, placed, duration, still=False):
    items = []
    for x,row,level in sorted(cells, key=lambda item:(item[1],item[0])):
        depth = row*17+8.5
        px,py = 124+x-.6*depth,110+depth+158
        if not still or not level:
            items.append(use("c0",px,py))
        if not level:
            continue
        if still:
            items.append(use("c"+str(level),px,py))
            continue
        arrive = placed[x,row]
        timing = f"0;{.5/duration:.6f};{.75/duration:.6f};{arrive/duration:.6f};{(arrive+.065)/duration:.6f};{(arrive+.35)/duration:.6f};1"
        items.append(
            f'<g transform="translate({n(px)} {n(py)})"><g>'
            f'<animate attributeName="opacity" values="1;1;.32;.32;1;1;1" keyTimes="{timing}" dur="{duration}s" repeatCount="indefinite"/>'
            +use("c"+str(level))+
            f'<ellipse rx="15" ry="9" cy="{-level*3}" fill="url(#light)" opacity="0">'
            f'<animate attributeName="opacity" values="0;0;0;0;1;0;0" keyTimes="{timing}" dur="{duration}s" repeatCount="indefinite"/></ellipse></g></g>')
    return "".join(items)


def render(calendar):
    dates = sorted(dt.date.fromisoformat(k) for k in calendar)
    if not dates or not all(type(v) is int and v >= 0 for v in calendar.values()):
        raise ValueError("bad day counts")
    start = dates[0] - ONE * ((dates[0].weekday()+1)%7)
    end = dates[-1]
    weeks = (end-start).days//7+1
    if not 50 <= weeks <= 54 or len(dates)!=(end-dates[0]).days+1:
        raise ValueError("incomplete calendar")
    step = 982 / weeks
    cells, months = [],[]
    for day in dates:
        col,row = divmod((day-start).days,7)
        x = round(22+step*(col+.5),3)
        amount = calendar[day.isoformat()]
        cells.append((x,row,sum(amount>=k for k in [1,3,6,11])))
        if day.day==1 and x>24 and x<1005:
            months.append(label(x+47,428,MONTHS[day.month-1],18,"#98afbf",500,"middle"))
    events, placed, duration = plan(cells)
    title = "M3-CRETE prints Sunnyday Technologies’ public commit activity"
    active = len(placed)
    total = sum(calendar.values())
    def short(day):
        return f"{MONTHS[day.month-1]} {day.day}, {day.year}"
    period = short(dates[0]) + " – " + short(end)
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        'viewBox="0 0 1280 490" width="1280" height="490" role="img" aria-labelledby="title desc" '
        'font-family="Arial,Helvetica,sans-serif">',
        f'<title id="title">{title}</title>',
        f'<desc id="desc">{period}. {total:,} non-merge commits on {active} days across public project repositories. '
        'The printer deposits a taller, brighter tile on days with more commits.</desc>',
        '<style>.still{display:none}@media (prefers-reduced-motion:reduce){.run{display:none}.still{display:inline}}</style>',
        defs(),housing(),
        group(41,24,''.join(path(f'M0 {y+6}l17 -6 17 6 -17 6Z',color)
                             for y,color in [(19,'#3c843b'),(10,'#73cb46'),(1,'#b8f655')])),
        label(91,52,"M3-CRETE",32,"#f4f8fa",800,"start",.7),
        box(302,29,2,26,"#3d5262"),label(325,51,"Public project commits",24,"#b2c4cf",500),
        label(1238,51,f"{total:,} commits  ·  {active} active days",23,"#cae1ea",600,"end"),
        '<g class="run">',plot(cells,placed,duration),gantry(events,duration),'</g>',
        '<g class="still">',plot(cells,placed,duration,True),gantry(events,duration,True),'</g>',
        fascia(), *months,
        label(43,467,period,19,"#97afbf",500),
        label(1072,467,'Less',18,'#97afbf',500,'end'),
        *[box(1082+i*22,452,17,17,t[0],3) for i,t in enumerate(COLORS)],
        label(1198,467,"More",18,"#97afbf",500),
        '</svg>',
    ]
    return '\n'.join(parts)+'\n'


if __name__ == "__main__":
    data = json.loads(Path("calendar.json").read_text(encoding="utf-8"))
    Path("m3-crete.svg").write_text(render(data), encoding="utf-8", newline="\n")
