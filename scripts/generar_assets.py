#!/usr/bin/env python3
"""Genera los SVG animados del perfil de GitHub de Joaquín.
GitHub muestra los SVG como <img> a través de Camo: anda CSS @keyframes y SMIL, no JavaScript
ni fuentes externas. Por eso todo es autocontenido y con pilas de fuentes del sistema."""
import os, html

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
os.makedirs(OUT, exist_ok=True)

SANS = "Inter, 'Geist', -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, 'SF Mono', 'JetBrains Mono', Menlo, Consolas, 'DejaVu Sans Mono', monospace"
BG = "#07070a"
PANEL = "#0f0f13"
LINE = "#23232a"
TXT = "#f4f4f5"
SOFT = "#9a9aa3"
LIME = "#b9ec25"  # el acento de onCheck, usado como firma de todo el perfil


def esc(s):
    return html.escape(s, quote=True)


def write(name, body):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(body)
    print("ok", name, len(body), "bytes")


def typing_clip(cid, x, y, h, full_w, n_chars, begin, dur_type, hold, erase, cycle):
    """clipPath cuyo ancho crece de a un carácter (efecto tipeo) y luego se borra.
    Devuelve (defs, keyTimes) — todo con SMIL discreto para que se vea como tecleo."""
    vals, kts = [0.0], [0.0]
    t0 = begin / cycle
    vals.append(0.0); kts.append(t0)
    for i in range(1, n_chars + 1):
        kts.append((begin + dur_type * i / n_chars) / cycle)
        vals.append(full_w * i / n_chars)
    t_hold = begin + dur_type + hold
    kts.append(t_hold / cycle); vals.append(full_w)
    steps = 8
    for i in range(1, steps + 1):
        kts.append((t_hold + erase * i / steps) / cycle)
        vals.append(full_w * (1 - i / steps))
    kts.append(1.0); vals.append(0.0)
    kt = ";".join(f"{k:.4f}" for k in kts)
    vv = ";".join(f"{v:.1f}" for v in vals)
    clip = (f'<clipPath id="{cid}"><rect x="{x}" y="{y}" height="{h}" width="0">'
            f'<animate attributeName="width" values="{vv}" keyTimes="{kt}" dur="{cycle}s" '
            f'calcMode="discrete" repeatCount="indefinite"/></rect></clipPath>')
    cursor = (f'<animate attributeName="x" values="{";".join(f"{x+v:.1f}" for v in vals)}" keyTimes="{kt}" '
              f'dur="{cycle}s" calcMode="discrete" repeatCount="indefinite"/>')
    return clip, cursor


# ---------------------------------------------------------------- HEADER
def header():
    W, H = 1200, 400
    lines = [
        "construyo agentes que hacen trabajo de verdad",
        "full stack · automatizaciones · IA aplicada",
        "ganamos HackaTwin 2026 con onCheck",
    ]
    cycle = 13.5
    slot = cycle / len(lines)
    fs = 26
    cw = fs * 0.602
    defs, texts = [], []
    for i, ln in enumerate(lines):
        w = (len(ln) + 2) * cw
        clip, cur = typing_clip(f"t{i}", 98, 262, 44, w, len(ln) + 2, i * slot + 0.1, 1.6, 2.1, 0.45, cycle)
        defs.append(clip)
        texts.append(f'<text x="98" y="294" clip-path="url(#t{i})" class="mono typ">'
                     f'<tspan fill="{LIME}">›</tspan> {esc(ln)}</text>')
        # cursor visible solo durante su slot
        on = i * slot / cycle
        off = (i + 1) * slot / cycle
        kts = "0;" + (f"{on:.4f};" if on > 0 else "") + f"{off:.4f};1"
        vis = ("0;" if on > 0 else "") + "1;0;0"
        if on == 0:
            kts = f"0;{off:.4f};1"; vis = "1;0;0"
        texts.append(f'<rect class="cur" y="270" width="13" height="30" fill="{LIME}" x="98">{cur}'
                     f'<animate attributeName="opacity" values="{vis}" keyTimes="{kts}" dur="{cycle}s" '
                     f'calcMode="discrete" repeatCount="indefinite"/></rect>')

    # red de nodos (agentes) a la derecha
    nodes = [(880, 120), (1010, 90), (1110, 170), (960, 230), (1080, 290), (900, 330), (1150, 60)]
    edges = [(0, 1), (1, 2), (0, 3), (3, 2), (3, 4), (4, 2), (3, 5), (1, 6), (2, 6)]
    net = []
    for k, (a, b) in enumerate(edges):
        (x1, y1), (x2, y2) = nodes[a], nodes[b]
        net.append(f'<path id="e{k}" d="M{x1} {y1} L{x2} {y2}" stroke="{LINE}" stroke-width="1.5" fill="none"/>')
        d = 2.2 + (k % 4) * 0.7
        net.append(f'<circle r="3.2" fill="{LIME}" opacity="0.95"><animateMotion dur="{d:.1f}s" '
                   f'begin="{k*0.37:.2f}s" repeatCount="indefinite" rotate="auto"><mpath href="#e{k}"/>'
                   f'</animateMotion></circle>')
    for k, (x, y) in enumerate(nodes):
        net.append(f'<circle cx="{x}" cy="{y}" r="16" fill="none" stroke="{LIME}" stroke-opacity="0.35" '
                   f'class="ring" style="animation-delay:{k*0.45:.2f}s"/>')
        net.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{BG}" stroke="{TXT}" stroke-width="2"/>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Joaquín Lasca — desarrollador full stack, agentes y automatizaciones">
<defs>
<style>
.sans{{font-family:{SANS}}} .mono{{font-family:{MONO}}}
.typ{{font-size:{fs}px;fill:{TXT}}}
.fade{{animation:up .9s cubic-bezier(.2,.7,.2,1) backwards}}
@keyframes up{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
.ring{{transform-box:fill-box;transform-origin:center;animation:ring 3.2s ease-out infinite}}
@keyframes ring{{0%{{transform:scale(.5);opacity:.9}}100%{{transform:scale(2.2);opacity:0}}}}
.dot{{animation:blink 1.6s ease-in-out infinite}}
@keyframes blink{{50%{{opacity:.25}}}}
.scan{{animation:scan 6s linear infinite}}
@keyframes scan{{from{{transform:translateX(-400px)}}to{{transform:translateX(1300px)}}}}
.orb{{animation:orb 14s ease-in-out infinite alternate}}
@keyframes orb{{from{{transform:translate(0,0)}}to{{transform:translate(160px,40px)}}}}
.name{{background:none}}
.shine{{animation:shine 5s ease-in-out infinite}}
@keyframes shine{{0%,60%{{transform:translateX(-500px)}}100%{{transform:translateX(900px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.fade{{opacity:1}}}}
</style>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#ffffff" stroke-opacity="0.045"/></pattern>
<radialGradient id="glow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{LIME}" stop-opacity=".22"/><stop offset="1" stop-color="{LIME}" stop-opacity="0"/></radialGradient>
<linearGradient id="fadeR" x1="0" x2="1"><stop offset="0" stop-color="{BG}" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>
<linearGradient id="nameShine" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="r"><rect width="{W}" height="{H}" rx="22"/></clipPath>
<clipPath id="nameClip"><text x="94" y="210" class="sans" font-size="92" font-weight="800" letter-spacing="-3">Joaquín Lasca</text></clipPath>
{"".join(defs)}
</defs>
<g clip-path="url(#r)">
<rect width="{W}" height="{H}" fill="{BG}"/>
<rect width="{W}" height="{H}" fill="url(#grid)"/>
<circle class="orb" cx="300" cy="120" r="300" fill="url(#glow)"/>
<rect class="scan" x="0" y="0" width="300" height="{H}" fill="url(#fadeR)"/>
{"".join(net)}
<g class="fade" style="animation-delay:.1s">
<rect x="98" y="54" width="250" height="34" rx="17" fill="{PANEL}" stroke="{LINE}"/>
<circle class="dot" cx="120" cy="71" r="5" fill="{LIME}"/>
<text x="136" y="77" class="mono" font-size="16" fill="{SOFT}">buenos aires · ar</text>
</g>
<g class="fade" style="animation-delay:.35s">
<text x="94" y="210" class="sans" font-size="92" font-weight="800" letter-spacing="-3" fill="{TXT}">Joaquín Lasca</text>
<g clip-path="url(#nameClip)"><rect class="shine" x="0" y="120" width="260" height="110" fill="url(#nameShine)" opacity=".55"/></g>
</g>
{"".join(texts)}
<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="22" fill="none" stroke="{LINE}"/>
</g>
</svg>'''


# ---------------------------------------------------------------- SOBRE MÍ (terminal)
def about():
    W = 1200
    rows = [
        ("cmd", "whoami"),
        ("out", "joaquín · desarrollador full stack · buenos aires"),
        ("gap", ""),
        ("cmd", "cat ahora.txt"),
        ("arr", "automatizaciones y herramientas de IA en Tungsten Advertising"),
        ("arr", "Licenciatura en Sistemas en UADE · técnico egresado de ORT"),
        ("arr", "hackatones: ganamos HackaTwin 2026 y el track de Avalanche"),
        ("arr", "armé hackathonsarg.com.ar para juntar a la comunidad"),
        ("gap", ""),
        ("cmd", "cat como-trabajo.txt"),
        ("arr", "el modelo propone, el código decide"),
        ("arr", "decir claro qué es real y qué es simulado"),
        ("arr", "si no tiene tests ni demo, no está terminado"),
    ]
    top = 96
    lh = 38
    H = top + len(rows) * lh + 80
    out = []
    t = 0.4
    y = top
    for kind, s in rows:
        if kind == "gap":
            y += lh; t += 0.15; continue
        if kind == "cmd":
            n = len(s)
            cw = 22 * 0.602
            out.append(f'<g class="ln" style="animation-delay:{t:.2f}s"><text x="56" y="{y}" class="mono" font-size="22">'
                       f'<tspan fill="{LIME}">~</tspan><tspan fill="{SOFT}"> $ </tspan></text></g>')
            # comando tipeado
            x0 = 56 + 4 * cw
            out.append(f'<clipPath id="c{y}"><rect x="{x0}" y="{y-26}" height="34" width="{n*cw+4:.1f}" class="tp" '
                       f'style="animation-delay:{t+.15:.2f}s;animation-timing-function:steps({n})"/></clipPath>')
            out.append(f'<text x="{x0:.1f}" y="{y}" class="mono" font-size="22" fill="{TXT}" clip-path="url(#c{y})">{esc(s)}</text>')
            t += 0.15 + n * 0.03 + 0.2
        elif kind == "out":
            out.append(f'<text x="56" y="{y}" class="mono ln" font-size="22" fill="{TXT}" style="animation-delay:{t:.2f}s">{esc(s)}</text>')
            t += 0.25
        else:
            out.append(f'<text x="56" y="{y}" class="mono ln" font-size="22" style="animation-delay:{t:.2f}s">'
                       f'<tspan fill="{LIME}">→</tspan><tspan fill="#d4d4d8"> {esc(s)}</tspan></text>')
            t += 0.22
        y += lh
    out.append(f'<g class="ln" style="animation-delay:{t:.2f}s"><text x="56" y="{y}" class="mono" font-size="22">'
               f'<tspan fill="{LIME}">~</tspan><tspan fill="{SOFT}"> $ </tspan></text>'
               f'<rect x="{56+4*22*0.602:.1f}" y="{y-21}" width="12" height="26" fill="{LIME}" class="blink"/></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Sobre mí">
<defs><style>
.mono{{font-family:{MONO}}} .sans{{font-family:{SANS}}}
.ln{{animation:in .35s ease-out backwards}}
@keyframes in{{from{{opacity:0;transform:translateX(-8px)}}to{{opacity:1;transform:none}}}}
.tp{{transform-box:fill-box;transform-origin:left;animation:tp .45s backwards}}
@keyframes tp{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
.blink{{animation:bl 1s steps(1) infinite}}
@keyframes bl{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.ln{{opacity:1}}.tp{{transform:none}}}}
</style>
<linearGradient id="bar" x1="0" x2="1"><stop offset="0" stop-color="{LIME}" stop-opacity=".0"/><stop offset=".5" stop-color="{LIME}" stop-opacity=".8"/><stop offset="1" stop-color="{LIME}" stop-opacity="0"/></linearGradient>
</defs>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="18" fill="{BG}" stroke="{LINE}"/>
<path d="M.5 52 H{W-.5}" stroke="{LINE}"/>
<circle cx="32" cy="26" r="7" fill="#ff5f57"/><circle cx="56" cy="26" r="7" fill="#febc2e"/><circle cx="80" cy="26" r="7" fill="#28c840"/>
<text x="{W/2}" y="32" text-anchor="middle" class="mono" font-size="16" fill="{SOFT}">joaquin@lasca — sobre-mi — zsh</text>
<rect y="51" width="240" height="2" fill="url(#bar)"><animate attributeName="x" values="-240;{W}" dur="4s" repeatCount="indefinite"/></rect>
{"".join(out)}
</svg>'''


# ---------------------------------------------------------------- onCheck (destacado)
def oncheck():
    W, H = 1200, 640
    # flujo: pyme -> agente -> reglas -> contrato -> inversor
    fx = [660, 760, 860, 960, 1060]
    # nodos en zigzag sobre el panel derecho
    pts = [(710, 150), (910, 150), (1070, 260), (910, 370), (710, 370)]
    labels = [("Pyme", "sube el cheque"), ("Agente", "BCRA · balance"), ("Reglas", "11 de 11"),
              ("Contrato", "ERC-4626"), ("Inversor", "cuotapartes")]
    path_d = "M710 150 L910 150 L1070 260 L910 370 L710 370"
    flow = [f'<path id="flow" d="{path_d}" fill="none" stroke="{LINE}" stroke-width="2"/>',
            f'<path d="{path_d}" fill="none" stroke="{LIME}" stroke-width="2.5" class="draw"/>']
    for k in range(4):
        flow.append(f'<circle r="5" fill="{LIME}"><animateMotion dur="4.8s" begin="{k*1.2}s" repeatCount="indefinite" '
                    f'keyPoints="0;1" keyTimes="0;1" calcMode="linear"><mpath href="#flow"/></animateMotion></circle>')
    for i, ((x, y), (a, b)) in enumerate(zip(pts, labels)):
        flow.append(f'<g class="pop" style="animation-delay:{.5+i*.25:.2f}s">'
                    f'<circle cx="{x}" cy="{y}" r="30" fill="{LIME}" opacity=".12" class="pulse" style="animation-delay:{i*.96:.2f}s"/>'
                    f'<rect x="{x-66}" y="{y-29}" width="132" height="58" rx="14" fill="{PANEL}" stroke="#34343c"/>'
                    f'<text x="{x}" y="{y-3}" text-anchor="middle" class="sans" font-size="19" font-weight="700" fill="{TXT}">{a}</text>'
                    f'<text x="{x}" y="{y+18}" text-anchor="middle" class="mono" font-size="13" fill="{LIME if i==2 else SOFT}">{esc(b)}</text></g>')

    # checklist de reglas que se van tildando
    rules = ["≤ 10 % por emisor", "≤ 25 % por industria", "≥ 15 % de liquidez", "KYC para invertir"]
    chk = []
    for i, r in enumerate(rules):
        y = 470 + i * 34
        d = 1.2 + i * 0.6
        chk.append(f'<g class="pop" style="animation-delay:{d:.2f}s"><rect x="660" y="{y-18}" width="22" height="22" rx="6" fill="{LIME}"/>'
                   f'<path d="M665 {y-7} l5 5 l8 -9" stroke="#000" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                   f'<text x="694" y="{y}" class="mono" font-size="17" fill="#d4d4d8">{esc(r)}</text></g>')
    chk.append(f'<text x="940" y="490" class="mono" font-size="14" fill="{SOFT}">reglas del fondo,</text>'
               f'<text x="940" y="512" class="mono" font-size="14" fill="{SOFT}">aplicadas por el contrato</text>'
               f'<text x="940" y="560" class="sans" font-size="40" font-weight="800" fill="{LIME}">11/11</text>'
               f'<text x="940" y="584" class="mono" font-size="14" fill="{SOFT}">chequeos por compra</text>')

    chips = ["Solidity · Foundry", "ERC-4626 + ERC-721", "Next.js 16 · viem", "Base · Arbitrum · Avalanche"]
    cx = 64
    chip_svg = []
    for i, c in enumerate(chips):
        w = len(c) * 9.6 + 30
        chip_svg.append(f'<g class="pop" style="animation-delay:{1+i*.12:.2f}s"><rect x="{cx}" y="520" width="{w:.0f}" height="34" rx="17" fill="{PANEL}" stroke="{LINE}"/>'
                        f'<text x="{cx+15}" y="542" class="mono" font-size="15" fill="#d4d4d8">{esc(c)}</text></g>')
        cx += w + 10
        if i == 1:
            cx = 64
    # re-layout chips in 2 rows
    chip_svg = []
    rowsxy = [(64, 470), (64, 514)]
    idx = 0
    for row, (x0, y0) in enumerate(rowsxy):
        x = x0
        for c in chips[row*2:row*2+2]:
            w = len(c) * 9.6 + 30
            chip_svg.append(f'<g class="pop" style="animation-delay:{1+idx*.12:.2f}s"><rect x="{x}" y="{y0}" width="{w:.0f}" height="34" rx="17" fill="{PANEL}" stroke="{LINE}"/>'
                            f'<text x="{x+15}" y="{y0+22}" class="mono" font-size="15" fill="#d4d4d8">{esc(c)}</text></g>')
            x += w + 10; idx += 1

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="onCheck — fondo de cheques y pagarés de pymes onchain, ganador de HackaTwin 2026">
<defs><style>
.sans{{font-family:{SANS}}} .mono{{font-family:{MONO}}}
.pop{{animation:pop .6s cubic-bezier(.2,.8,.2,1.2) backwards}}
@keyframes pop{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}
.pulse{{transform-box:fill-box;transform-origin:center;animation:pl 4.8s ease-out infinite}}
@keyframes pl{{0%{{transform:scale(1);opacity:.5}}20%{{transform:scale(1.9);opacity:0}}100%{{opacity:0}}}}
.draw{{stroke-dasharray:1000;animation:draw 2.2s .3s ease-in-out backwards}}
@keyframes draw{{from{{stroke-dashoffset:1000}}to{{stroke-dashoffset:0}}}}
.glint{{animation:gl 4s ease-in-out infinite}}
@keyframes gl{{0%,55%{{transform:translateX(-200px)}}100%{{transform:translateX(420px)}}}}
.beam{{animation:beam 8s ease-in-out infinite alternate}}
@keyframes beam{{from{{transform:translate(0,0)}}to{{transform:translate(-120px,60px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.pop{{opacity:1}}.draw{{stroke-dashoffset:0}}}}
</style>
<radialGradient id="g1"><stop offset="0" stop-color="{LIME}" stop-opacity=".18"/><stop offset="1" stop-color="{LIME}" stop-opacity="0"/></radialGradient>
<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="#fff" fill-opacity=".07"/></pattern>
<linearGradient id="gl" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="badge"><rect x="64" y="58" width="372" height="40" rx="20"/></clipPath>
<clipPath id="all"><rect width="{W}" height="{H}" rx="24"/></clipPath>
</defs>
<g clip-path="url(#all)">
<rect width="{W}" height="{H}" fill="#000"/>
<rect width="{W}" height="{H}" fill="url(#dots)"/>
<circle class="beam" cx="900" cy="230" r="380" fill="url(#g1)"/>
<rect x="612" y="40" width="548" height="{H-80}" rx="18" fill="#0a0a0c" fill-opacity=".85" stroke="{LINE}"/>
<text x="636" y="74" class="mono" font-size="13" fill="{SOFT}">cómo se mueve un cheque</text>

<g class="pop" style="animation-delay:.05s">
<rect x="64" y="58" width="372" height="40" rx="20" fill="{LIME}"/>
<text x="84" y="84" class="sans" font-size="17" font-weight="700" fill="#000">🏆 Ganador HackaTwin 2026 · Avalanche</text>
<g clip-path="url(#badge)"><rect class="glint" x="64" y="58" width="120" height="40" fill="url(#gl)"/></g>
</g>
<g class="pop" style="animation-delay:.2s">
<text x="60" y="190" class="sans" font-size="88" font-weight="800" letter-spacing="-3" fill="{TXT}">on<tspan fill="{LIME}">Check</tspan></text>
</g>
<g class="pop" style="animation-delay:.35s">
<text x="64" y="240" class="sans" font-size="30" font-weight="600" fill="{TXT}">El cheque, a la vista.</text>
</g>
<g class="pop" style="animation-delay:.5s">
<text class="sans" font-size="20" fill="{SOFT}">
<tspan x="64" y="292">Fondo onchain que compra cheques y pagarés</tspan>
<tspan x="64" y="320">de pymes sin aval de SGR. Un agente analiza al</tspan>
<tspan x="64" y="348">librador, propone y explica; el contrato hace</tspan>
<tspan x="64" y="376">cumplir las reglas. Hecho en 12 horas.</tspan>
</text>
</g>
<g class="pop" style="animation-delay:.7s">
<text x="64" y="436" class="mono" font-size="16" fill="{LIME}">yo armé el agente de automatización →</text>
</g>
{"".join(chip_svg)}
<g class="pop" style="animation-delay:1.5s">
<rect x="64" y="572" width="232" height="40" rx="12" fill="{TXT}"/>
<text x="180" y="598" text-anchor="middle" class="sans" font-size="17" font-weight="700" fill="#000">Ver demo en vivo ↗</text>
</g>
{"".join(flow)}
{"".join(chk)}
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="24" fill="none" stroke="#2a2a30"/>
</g>
</svg>'''


# ---------------------------------------------------------------- tarjetas de proyecto
def card(name, title, tag, desc_lines, stack, accent, art, aria):
    W, H = 600, 330
    desc = "".join(f'<tspan x="34" y="{150+i*27}">{esc(l)}</tspan>' for i, l in enumerate(desc_lines))
    return name, f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(aria)}">
<defs><style>
.sans{{font-family:{SANS}}} .mono{{font-family:{MONO}}}
.pop{{animation:pop .6s cubic-bezier(.2,.8,.2,1) backwards}}
@keyframes pop{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
.edge{{stroke-dasharray:80 1900;animation:edge 6s linear infinite}}
@keyframes edge{{to{{stroke-dashoffset:-1980}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.pop{{opacity:1}}}}
</style>
<radialGradient id="a"><stop offset="0" stop-color="{accent}" stop-opacity=".22"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>
<clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#c)">
<rect width="{W}" height="{H}" fill="{BG}"/>
<circle cx="520" cy="60" r="220" fill="url(#a)"/>
{art}
<g class="pop"><text x="34" y="56" class="mono" font-size="15" fill="{accent}">{esc(tag)}</text></g>
<g class="pop" style="animation-delay:.12s"><text x="32" y="104" class="sans" font-size="38" font-weight="800" letter-spacing="-1" fill="{TXT}">{esc(title)}</text></g>
<g class="pop" style="animation-delay:.24s"><text class="sans" font-size="19" fill="{SOFT}">{desc}</text></g>
<g class="pop" style="animation-delay:.4s"><text x="34" y="296" class="mono" font-size="15" fill="#d4d4d8">{esc(stack)}</text></g>
</g>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="18" fill="none" stroke="{LINE}"/>
<rect class="edge" x=".5" y=".5" width="{W-1}" height="{H-1}" rx="18" fill="none" stroke="{accent}" stroke-width="2"/>
</svg>'''


def cards():
    out = []
    # Regateo: ofertas que bajan y se marcan CUMPLE / NO CUMPLE
    AMB = "#f5a524"
    bars = []
    for i, (w0, w1, ok) in enumerate([(150, 92, True), (150, 118, False), (150, 104, True)]):
        y = 40 + i * 30
        col = AMB if ok else "#ef4444"
        bars.append(f'<rect x="410" y="{y}" height="16" rx="5" fill="{LINE}" width="{w0}"/>'
                     f'<rect x="410" y="{y}" height="16" rx="5" fill="{col}" width="{w0}">'
                     f'<animate attributeName="width" values="{w0};{w0};{w1};{w1};{w0}" keyTimes="0;.15;.45;.9;1" dur="5s" begin="{i*.3}s" repeatCount="indefinite"/></rect>'
                     f'<text x="575" y="{y+13}" text-anchor="end" class="mono" font-size="11" fill="{col}" opacity="0">{"CUMPLE" if ok else "NO"}'
                     f'<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.42;.5;.9;1" dur="5s" begin="{i*.3}s" repeatCount="indefinite"/></text>')
    out.append(card("regateo.svg", "Regateo", "agente · negociación",
                     ["Un agente que negocia compras para una", "pyme: pide cotizaciones, regatea con cada",
                      "proveedor y recomienda. Las reglas del", "dueño las hace cumplir el servidor."],
                     "TypeScript · Next.js · Gemini · evals", AMB, "".join(bars),
                     "Regateo — agente que negocia compras para pymes"))

    # hackathonsarg: tarjetas de eventos que suben en loop
    SKY = "#38bdf8"
    ev = []
    for i, lab in enumerate(["próximo hackatón", "buscando equipo", "inscripción abierta"]):
        ev.append(f'<g opacity="0"><rect x="392" y="28" width="180" height="34" rx="10" fill="{PANEL}" stroke="{SKY}" stroke-opacity=".5"/>'
                  f'<circle cx="410" cy="45" r="5" fill="{SKY}"/><text x="424" y="50" class="mono" font-size="13" fill="#e4e4e7">{lab}</text>'
                  f'<animateTransform attributeName="transform" type="translate" values="0 90;0 45;0 0;0 -20" keyTimes="0;.33;.66;1" dur="6s" begin="{i*2}s" repeatCount="indefinite"/>'
                  f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.2;.7;1" dur="6s" begin="{i*2}s" repeatCount="indefinite"/></g>')
    out.append(card("hackathonsarg.svg", "hackathonsarg", "comunidad · con Rama",
                     ["Todos los hackatones de Argentina en un", "solo lugar: encontrás eventos, te anotás",
                      "y armás equipo, sin buscar en mil grupos", "de WhatsApp."],
                     "hackathonsarg.com.ar", SKY, "".join(ev),
                     "hackathonsarg.com.ar — los hackatones de Argentina en un solo lugar"))

    # Creative Video Generator: frames de película deslizándose
    VIO = "#a78bfa"
    frames = []
    for i in range(6):
        frames.append(f'<rect x="{400+i*62}" y="26" width="50" height="64" rx="8" fill="{PANEL}" stroke="{VIO}" stroke-opacity=".55"/>'
                      f'<path d="M{418+i*62} 49 l15 9 l-15 9z" fill="{VIO}" opacity=".75"/>')
    film = (f'<clipPath id="fc"><rect x="396" y="20" width="190" height="76" rx="10"/></clipPath>'
            f'<g clip-path="url(#fc)"><g><animateTransform attributeName="transform" type="translate" values="0 0;-62 0" dur="2.2s" repeatCount="indefinite"/>'
            f'{"".join(frames)}</g></g>')
    out.append(card("creative-video.svg", "Creative Video", "brief → video",
                     ["Herramienta para diseñadores publicitarios:", "de un brief salen conceptos, storyboard,",
                      "prompts optimizados y el video generado,", "con costo y procedencia de cada pieza."],
                     "Next.js · Supabase · OpenRouter · Runway", VIO, film,
                     "Creative Video Generator — de un brief a un video"))

    # Ajedrez: caballo saltando en un tablero
    WH = "#e4e4e7"
    sq = []
    for r in range(3):
        for c in range(4):
            sq.append(f'<rect x="{420+c*38}" y="{24+r*38}" width="38" height="38" fill="#fff" opacity="{.10 if (r + c) % 2 == 0 else .03}"/>')
    knight = (f'<text class="sans" font-size="30" fill="{WH}" x="0" y="0">♞'
              f'<animateTransform attributeName="transform" type="translate" '
              f'values="425 52;425 52;501 90;501 90;539 14;539 14;463 52;463 52;425 52" '
              f'keyTimes="0;.1;.22;.35;.47;.6;.72;.88;1" dur="6s" repeatCount="indefinite"/></text>')
    out.append(card("ajedrez.svg", "Ajedrez", "arquitectura · 69 tests",
                     ["Ajedrez completo con el núcleo separado", "de la interfaz: consola, ventana y tests",
                      "usan las mismas reglas. Command, Strategy", "y Observer donde hacen falta."],
                     "Python · stdlib · unittest · Tkinter", WH, "".join(sq) + knight,
                     "TPO Ajedrez — ajedrez con arquitectura limpia"))
    for n, s in out:
        write(n, s)


# ---------------------------------------------------------------- STACK (marquesina)
def stack():
    W, H = 1200, 190
    r1 = ["TypeScript", "Next.js", "React", "Node.js", "Python", "Solidity", "Foundry", "viem", "Tailwind"]
    r2 = ["Claude Code", "Gemini", "OpenRouter", "Runway", "ElevenLabs", "Supabase", "PostgreSQL", "Vercel", "Vitest"]

    def row(items, y, cls):
        x = 0
        g = []
        for rep in range(2):
            for it in items:
                w = len(it) * 11.2 + 44
                hl = it in ("Claude Code", "Solidity", "TypeScript")
                g.append(f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="46" rx="23" fill="{PANEL}" stroke="{LIME if hl else LINE}" stroke-opacity="{.7 if hl else 1}"/>'
                         f'<circle cx="{x+22:.0f}" cy="{y+23}" r="4" fill="{LIME if hl else SOFT}"/>'
                         f'<text x="{x+34:.0f}" y="{y+29}" class="mono" font-size="17" fill="{TXT}">{esc(it)}</text>')
                x += w + 14
        half = x / 2
        return f'<g class="{cls}" style="--w:{-half:.0f}px">{"".join(g)}</g>', half

    a, wa = row(r1, 30, "m1")
    b, wb = row(r2, 108, "m2")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Stack: {esc(", ".join(r1+r2))}">
<defs><style>
.mono{{font-family:{MONO}}}
.m1{{animation:m1 28s linear infinite}} .m2{{animation:m2 32s linear infinite}}
@keyframes m1{{from{{transform:translateX(0)}}to{{transform:translateX({-wa:.0f}px)}}}}
@keyframes m2{{from{{transform:translateX({-wb:.0f}px)}}to{{transform:translateX(0)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<linearGradient id="f" x1="0" x2="1"><stop offset="0" stop-color="{BG}"/><stop offset=".1" stop-color="{BG}" stop-opacity="0"/><stop offset=".9" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{BG}"/></linearGradient>
<clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#c)">
<rect width="{W}" height="{H}" fill="{BG}"/>
{a}{b}
<rect width="{W}" height="{H}" fill="url(#f)"/>
</g>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="18" fill="none" stroke="{LINE}"/>
</svg>'''


# ---------------------------------------------------------------- separador y pie
def divider():
    W, H = 1200, 24
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" aria-hidden="true">
<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{LIME}" stop-opacity="0"/><stop offset=".5" stop-color="{LIME}"/><stop offset="1" stop-color="{LIME}" stop-opacity="0"/></linearGradient></defs>
<rect y="11" width="{W}" height="1.5" fill="#8b8b95" opacity=".25"/>
<rect y="10" width="300" height="3.5" rx="2" fill="url(#g)"><animate attributeName="x" values="-300;{W}" dur="5s" repeatCount="indefinite"/></rect>
</svg>'''


def footer():
    W, H = 1200, 160
    waves = []
    for i, (op, dur, amp) in enumerate([(.05, 9, 18), (.09, 7, 12), (.16, 5.5, 8)]):
        y = 96 + i * 16
        d1 = f"M0 {y} C 200 {y-amp} 400 {y+amp} 600 {y} S 1000 {y-amp} 1200 {y} V{H} H0Z"
        d2 = f"M0 {y} C 200 {y+amp} 400 {y-amp} 600 {y} S 1000 {y+amp} 1200 {y} V{H} H0Z"
        waves.append(f'<path fill="{LIME}" fill-opacity="{op}" d="{d1}"><animate attributeName="d" values="{d1};{d2};{d1}" dur="{dur}s" repeatCount="indefinite"/></path>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Gracias por pasar">
<defs><style>.mono{{font-family:{MONO}}}</style><clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath></defs>
<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{BG}"/>{"".join(waves)}
<text x="{W/2}" y="52" text-anchor="middle" class="mono" font-size="18" fill="{SOFT}">gracias por pasar · <tspan fill="{LIME}">desde buenos aires</tspan></text></g>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="18" fill="none" stroke="{LINE}"/>
</svg>'''


write("header.svg", header())
write("about.svg", about())
write("oncheck.svg", oncheck())
cards()
write("stack.svg", stack())
write("divider.svg", divider())
write("footer.svg", footer())
