#!/usr/bin/env python3
"""Draws the icon proposals (SVG) and a sheet to compare them. Usage: python3 draw.py"""
import math
# Shape of macOS icons: 824 a side inside 1024, with continuous corners.
def slab(x, y, l, n=5.0, h=None):
    h = h or l; p = []
    for i in range(240):
        t = 2*math.pi*i/240; c, s = math.cos(t), math.sin(t)
        p.append(f"{x+l/2+l/2*math.copysign(abs(c)**(2/n),c):.1f},{y+h/2+h/2*math.copysign(abs(s)**(2/n),s):.1f}")
    return "M" + "L".join(p) + "Z"
def pour(x0, x1, y0, drips, top):
    """Blood hanging from y0. drips: (centre, width, how far down)."""
    d = f"M{x0},{top}V{y0}"
    for cx, w, end in drips:
        r = w/2; k = min(34, w*.55)
        d += f"H{cx-r-k}Q{cx-r},{y0} {cx-r},{y0+k}V{end-r}A{r},{r} 0 0 0 {cx+r},{end-r}V{y0+k}Q{cx+r},{y0} {cx+r+k},{y0}"
    return d + f"H{x1}V{top}Z"
def tab(x, y, w, g):
    """The tab arrow: a stroke g thick, centred on x,y."""
    a = w*.27; e = x+w/2
    return f"M{x-w/2},{y}H{e-g*1.25}M{e-g*1.25-a},{y-a}L{e-g*1.25},{y}L{e-g*1.25-a},{y+a}M{e},{y-a*1.12}V{y+a*1.12}"
L = slab(100, 100, 824)
DEFS = f'''<defs>
<linearGradient id="night" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2b2024"/><stop offset="1" stop-color="#0f0a0c"/></linearGradient>
<linearGradient id="red" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff3b46"/><stop offset=".55" stop-color="#d30f22"/><stop offset="1" stop-color="#8d0414"/></linearGradient>
<linearGradient id="bone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffaf4"/><stop offset="1" stop-color="#e6dad0"/></linearGradient>
<linearGradient id="side" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d8c9be"/><stop offset="1" stop-color="#a8948a"/></linearGradient>
<radialGradient id="drop" cx=".38" cy=".62" r=".75"><stop offset="0" stop-color="#ff4a52"/><stop offset=".5" stop-color="#d81025"/><stop offset="1" stop-color="#7e0312"/></radialGradient>
<filter id="s" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="14" stdDeviation="14" flood-opacity=".32"/></filter>
<filter id="s2" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="18" stdDeviation="20" flood-color="#000" flood-opacity=".5"/></filter>
<filter id="b"><feGaussianBlur stdDeviation="9"/></filter>
<clipPath id="cl"><path d="{L}"/></clipPath></defs>'''
def svg(c): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024">{DEFS}{c}</svg>'
def base(f): return f'<path d="{L}" fill="{f}" filter="url(#s)"/>'
def arrow(x, y, w, g, c): return f'<path d="{tab(x,y,w,g)}" fill="none" stroke="{c}" stroke-width="{g}" stroke-linecap="round" stroke-linejoin="round"/>'
def shine(x, y, h, w=13, o=.5): return f'<path d="M{x},{y}v{h}" stroke="#fff" stroke-opacity="{o}" stroke-width="{w}" stroke-linecap="round"/>'
icons = {}
# A. The Tab key, bleeding.
T = slab(212, 186, 600, 5.5, 560)
icons["A"] = svg(base("url(#night)") + f'''<path d="{slab(188,206,648,5.5,640)}" fill="url(#side)" filter="url(#s2)"/>
<path d="{T}" fill="url(#bone)"/><clipPath id="t"><path d="{T}"/></clipPath>''' + arrow(462, 580, 330, 52, "#1c1416") +
 f'<g clip-path="url(#t)"><path d="{pour(180,850,292,[(296,72,470),(420,54,378),(552,84,412),(732,72,656)],150)}" fill="url(#red)"/>{shine(278,330,92)}{shine(714,340,250)}{shine(532,325,40)}</g>')
# B. Two windows: the front one bleeds from its title bar.
def titled_window(id, x, y, w, h, body, inner, r=52): return f'<clipPath id="{id}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/></clipPath><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{body}" filter="url(#s2)"/><g clip-path="url(#{id})">{inner}</g>'
icons["B"] = svg(base("url(#night)") + titled_window("v1", 372, 236, 440, 370, "#6b5257", '<rect x="372" y="236" width="440" height="84" fill="#8a6c71"/>') +
 titled_window("v2", 212, 366, 520, 428, "url(#bone)", f'<path d="{pour(200,740,470,[(292,60,610),(404,46,548),(530,68,700),(658,54,590)],360)}" fill="url(#red)"/>{shine(277,500,76,11)}{shine(513,500,160,11)}' + "".join(f'<circle cx="{270+i*56}" cy="418" r="17" fill="#fff" fill-opacity=".92"/>' for i in range(3))))
# C. A drop with the tab arrow.
G = "M512,170C560,290 742,436 742,612A230,230 0 0 1 282,612C282,436 464,290 512,170Z"
icons["C"] = svg(base("url(#bone)") + f'<path d="{G}" fill="url(#drop)" filter="url(#s)"/>' + arrow(508, 622, 250, 44, "#fff6f0") + '<path d="M352,560C362,500 398,446 436,398" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width="22" stroke-linecap="round"/>')
# D. The arrow is the blood: it drips over dark red.
d = tab(512, 440, 520, 92)
dripping = "".join(f'<path d="M{x},440V{y}" stroke="url(#redD)" stroke-width="{w}" stroke-linecap="round"/>' for x, y, w in [(330, 640, 46), (438, 560, 34), (772, 700, 92)])
icons["D"] = svg('<defs><linearGradient id="redD" gradientUnits="userSpaceOnUse" x1="0" y1="260" x2="0" y2="780"><stop offset="0" stop-color="#ff4b53"/><stop offset=".5" stop-color="#e01228"/><stop offset="1" stop-color="#a30618"/></linearGradient></defs>' + base("url(#night)") + dripping + f'<path d="{d}" fill="none" stroke="url(#redD)" stroke-width="92" stroke-linecap="round" stroke-linejoin="round"/>' + '<path d="M262,418H560" stroke="#fff" stroke-opacity=".38" stroke-width="15" stroke-linecap="round"/>')
if __name__ == "__main__":
    for k, v in icons.items(): open(f"{k}.svg", "w").write(v)
    f = "".join(f'<div><h2>{k}</h2><img src="{k}.svg" width="330"><p><img src="{k}.svg" width="64"><img src="{k}.svg" width="32"><img src="{k}.svg" width="16"></p></div>' for k in icons)
    open("sheet.html", "w").write(f'<meta charset="utf-8"><style>body{{margin:0;background:linear-gradient(90deg,#c9ced6,#59606c);font:600 22px system-ui;display:grid;grid-template-columns:repeat(4,1fr);text-align:center;width:1440px;height:560px;align-items:center}}h2{{margin:0;font-size:24px}}p{{display:flex;gap:18px;justify-content:center;align-items:center;margin:0}}</style>{f}')
