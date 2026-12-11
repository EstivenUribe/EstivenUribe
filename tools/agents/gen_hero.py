"""Animated cover for the GitHub profile: the name is the orchestrator at the centre, and
messages travel to agents (left) and MCP tools (right) and back.

Writes desktop/mobile x static/motion x en/es variants into <assets>/agents/."""
import math
import sys
from pathlib import Path

from glyphs import Typesetter, _num

CYAN, TEAL, MINT, ICON, EDGE = "#7dd3fc", "#5eead4", "#86efac", "#9fd8f5", "#2b4c6f"
T = 4.8  # one orchestration cycle (s)

TEXT = {
    "en": {
        "title": "CHIEF AGENT OFFICER · IN THE MAKING",
        "stack": "AI coding agents with herdr · Node.js / TypeScript",
        "status": "orchestrator online · 4 agents · 4 worktrees",
        "status_short": "orchestrator online",
        "hub": "orchestrator",
        "desc": "Rafael Estiven Uribe Álvarez, Chief Agent Officer in the making. AI coding agents "
                "coordinated with herdr, Node.js and TypeScript. The name sits at the centre as the "
                "orchestrator; messages travel to coding agents and the delivery pipeline and back.",
    },
    "es": {
        "title": "CHIEF AGENT OFFICER · EN FORMACIÓN",
        "stack": "Agentes de código con herdr · Node.js / TypeScript",
        "status": "orquestador en línea · 4 agentes · 4 worktrees",
        "status_short": "orquestador en línea",
        "hub": "orquestador",
        "desc": "Rafael Estiven Uribe Álvarez, Chief Agent Officer en formación. Agentes de código "
                "coordinados con herdr, Node.js y TypeScript. El nombre está al centro como orquestador; "
                "los mensajes viajan a los agentes de código y al flujo de entrega y regresan.",
    },
}
PROMPT = "> orchestrate --spec SPEC.md --adr docs/adr/"

ICONS = {
    "planner": "M-5 -4h10M-5 0h10M-5 4h6",
    "coder": "M-2.5 -4.5L-6.5 0L-2.5 4.5M2.5 -4.5L6.5 0L2.5 4.5",
    "tester": "M-2.5 -6.5h5M-1.5 -6.5v4L-6 5.2c-.4.8.1 1.3.9 1.3h10.2c.8 0 1.3-.5.9-1.3L1.5 -2.5v-4M-4.2 2.5h8.4",
    "reviewer": "M-5.5 0L-1.8 3.8L5.5 -4.2",
    "worktrees": "M-5.3 -5a1.8 1.8 0 1 0 3.6 0a1.8 1.8 0 1 0 -3.6 0M-5.3 5a1.8 1.8 0 1 0 3.6 0a1.8 1.8 0 1 0 -3.6 0"
                 "M1.7 -2.5a1.8 1.8 0 1 0 3.6 0a1.8 1.8 0 1 0 -3.6 0M-3.5 -3.2V3.2M3.5 -0.7C3.5 2 -3.5 1 -3.5 3.2",
    "git": "M-7 0h3.6M3.4 0H7M-3.4 0a3.4 3.4 0 1 0 6.8 0a3.4 3.4 0 1 0 -6.8 0",
    "ci/cd": "M5.5 0a5.5 5.5 0 1 1 -1.6 -3.9M5.5 -5.5v4h-4",
    "deploy": "M0 4V-6M-4 -2L0 -6L4 -2M-5.5 6.5h11",
}


def cubic_len(p0, p1, p2, p3, steps=160):
    def pt(t):
        mt = 1 - t
        return (mt**3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t**3 * p3[0],
                mt**3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t**3 * p3[1])
    total, prev = 0.0, pt(0)
    for i in range(1, steps + 1):
        cur = pt(i / steps)
        total += math.dist(prev, cur)
        prev = cur
    return total


def edge(hub, node, r, side):
    """Cubic from the hub port to the node rim. side=-1 (left) or +1 (right)."""
    hx, hy = hub
    nx, ny = node
    end = (nx - side * r, ny)
    c1 = (hx + side * 36, hy)
    c2 = (end[0] - side * 40, ny)
    d = (f"M{_num(hx)} {_num(hy)}C{_num(c1[0])} {_num(c1[1])} {_num(c2[0])} {_num(c2[1])} "
         f"{_num(end[0])} {_num(end[1])}")
    return d, cubic_len(hub, c1, c2, end)


def comets(d, length, offset, motion):
    """Base edge plus, in motion, a task packet (cyan, hub->node) and a result (mint, node->hub)."""
    base = f'<path d="{d}" fill="none" stroke="{EDGE}" stroke-width="1.2"/>'
    if not motion:
        return base
    D, L = 16, length
    out = [base]
    for color, values, times, start in (
        (CYAN, f"{D};{-L:.1f};{-L:.1f}", "0;.1875;1", D),
        (MINT, f"{-L:.1f};{-L:.1f};{D};{D}", "0;.3125;.5;1", -L),
    ):
        for width, alpha in ((6, .22), (2.2, 1)):
            out.append(
                f'<path d="{d}" fill="none" stroke="{color}" stroke-opacity="{alpha}" stroke-width="{width}" '
                f'stroke-linecap="round" stroke-dasharray="{D} {L + D:.1f}" stroke-dashoffset="{start:.1f}">'
                f'<animate attributeName="stroke-dashoffset" values="{values}" keyTimes="{times}" '
                f'dur="{T}s" begin="{offset:.2f}s" repeatCount="indefinite"/></path>')
    return "".join(out)


def node(ts, name, x, y, r, label_dy, offset, motion, label_size=10):
    icon = (f'<path d="{ICONS[name]}" transform="translate({_num(x)} {_num(y)})" fill="none" '
            f'stroke="{ICON}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">')
    if motion:
        icon += (f'<animate attributeName="stroke" values="{ICON};{ICON};{TEAL};{TEAL};{ICON};{ICON}" '
                 f'keyTimes="0;.18;.2;.3;.33;1" dur="{T}s" begin="{offset:.2f}s" repeatCount="indefinite"/>')
    icon += "</path>"
    parts = [
        f'<circle cx="{_num(x)}" cy="{_num(y)}" r="{r + 8}" fill="url(#halo)"/>',
        f'<circle cx="{_num(x)}" cy="{_num(y)}" r="{r}" fill="#0b1b2e" stroke="#35618c" stroke-width="1.3"/>',
        icon,
    ]
    if motion:
        parts.append(
            f'<circle cx="{_num(x)}" cy="{_num(y)}" r="{r}" fill="none" stroke="{TEAL}" stroke-width="1.5" opacity="0">'
            f'<animate attributeName="r" values="{r};{r};{r + 11};{r + 11}" keyTimes="0;.1875;.36;1" '
            f'dur="{T}s" begin="{offset:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0;.9;0;0" keyTimes="0;.1875;.19;.36;1" '
            f'dur="{T}s" begin="{offset:.2f}s" repeatCount="indefinite"/></circle>')
    parts.append(ts.run(name, label_size, x, y + label_dy, anchor="middle", fill="#8aa4c0")[0])
    return "".join(parts)


def pulse_ring(x, y, r0, r1, motion):
    if not motion:
        return ""
    return (f'<circle cx="{_num(x)}" cy="{_num(y)}" r="{r0}" fill="none" stroke="{TEAL}" stroke-width="1.2">'
            f'<animate attributeName="r" values="{r0};{r1}" dur="1.6s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values=".8;0" dur="1.6s" repeatCount="indefinite"/></circle>')


def typing(ts, text, size, cx, y, motion, clip_id):
    """Terminal prompt that types itself in a loop (motion) or is fully shown (static)."""
    svg, x0, w = ts.run(text, size, cx, y, anchor="middle", fill=CYAN)
    char = w / len(text)
    ch = size * 1.05
    if not motion:
        return svg + (f'<rect x="{_num(x0 + w + 3)}" y="{_num(y - ch + 2)}" width="{_num(char * .9)}" '
                      f'height="{_num(ch)}" fill="{TEAL}"/>'), ""
    cycle, t0, t1, n = 2 * T, .4, 2.6, len(text)
    widths = [0.0] + [char * (i + 1) for i in range(n)] + [0.0, 0.0]
    times = [0.0] + [(t0 + (t1 - t0) * i / (n - 1)) / cycle for i in range(n)] + [(cycle - .5) / cycle, 1.0]
    k = ";".join(f"{t:.4f}" for t in times)
    w_vals = ";".join(_num(v) for v in widths)
    x_vals = ";".join(_num(x0 + v + 3) for v in widths)
    clip = (f'<clipPath id="{clip_id}"><rect x="{_num(x0 - 2)}" y="{_num(y - size)}" width="0" '
            f'height="{_num(size * 1.4)}"><animate attributeName="width" values="{w_vals}" keyTimes="{k}" '
            f'calcMode="discrete" dur="{cycle}s" repeatCount="indefinite"/></rect></clipPath>')
    cur = (f'<rect x="{_num(x0 + 3)}" y="{_num(y - ch + 2)}" width="{_num(char * .9)}" height="{_num(ch)}" '
           f'fill="{TEAL}"><animate attributeName="x" values="{x_vals}" keyTimes="{k}" calcMode="discrete" '
           f'dur="{cycle}s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0" '
           f'calcMode="discrete" dur="1s" repeatCount="indefinite"/></rect>')
    return f'<g clip-path="url(#{clip_id})">{svg}</g>' + cur, clip


def title_block(ts, text, size, cx, y, tracking, motion, canvas):
    """Gradient title: glyphs act as a mask over a gradient rect, so the gradient spans the whole
    line (a gradient used directly as fill would restart on every glyph)."""
    glyphs, x0, w = ts.run(text, size, cx, y, weight="b", anchor="middle", tracking=tracking, fill="#fff")
    anim = ""
    if motion:
        anim = (f'<animate attributeName="x1" values="{_num(x0 - w)};{_num(x0 + w)}" dur="6s" repeatCount="indefinite"/>'
                f'<animate attributeName="x2" values="{_num(x0)};{_num(x0 + 2 * w)}" dur="6s" repeatCount="indefinite"/>')
    defs = (f'<linearGradient id="titleg" gradientUnits="userSpaceOnUse" x1="{_num(x0)}" x2="{_num(x0 + w)}" '
            f'y1="0" y2="0" spreadMethod="reflect"><stop offset="0" stop-color="{TEAL}"/>'
            f'<stop offset=".45" stop-color="{CYAN}"/><stop offset=".55" stop-color="#e0f2fe"/>'
            f'<stop offset="1" stop-color="#a5b4fc"/>{anim}</linearGradient>'
            f'<mask id="titlemask" maskUnits="userSpaceOnUse" x="0" y="0" width="{canvas[0]}" height="{canvas[1]}">'
            f'{glyphs}</mask>')
    body = (f'<rect x="{_num(x0 - 4)}" y="{_num(y - size)}" width="{_num(w + 8)}" height="{_num(size * 1.5)}" '
            f'fill="url(#titleg)" mask="url(#titlemask)"/>')
    return body, defs


def status_dot(x, y, motion):
    anim = '<animate attributeName="opacity" values="1;.35;1" dur="2s" repeatCount="indefinite"/>' if motion else ""
    return f'<circle cx="{_num(x)}" cy="{_num(y)}" r="3.2" fill="{MINT}">{anim}</circle>'


def frame(width, height, body, defs, title, desc):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="t d">
<title id="t">{title}</title>
<desc id="d">{desc} Lettering: Space Mono (SIL Open Font License).</desc>
<defs>
<linearGradient id="ink" x2="1" y2=".15"><stop stop-color="#091322"/><stop offset=".6" stop-color="#0c1a2c"/><stop offset="1" stop-color="#102139"/></linearGradient>
<pattern id="grid" width="26" height="26" patternUnits="userSpaceOnUse"><path d="M0 26V0h26" fill="none" stroke="#294260" stroke-width=".7"/><circle r="1.1" fill="#456181"/></pattern>
<radialGradient id="halo"><stop offset="0" stop-color="{TEAL}" stop-opacity=".22"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></radialGradient>
<clipPath id="panel"><rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="14"/></clipPath>
{defs}
</defs>
<g clip-path="url(#panel)">
<rect width="{width}" height="{height}" fill="url(#ink)"/>
<rect width="{width}" height="{height}" fill="url(#grid)" mask="url(#gridfade)"/>
{body}
</g>
<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="14" fill="none" stroke="#294260" stroke-width="1.2"/>
</svg>
'''


def desktop(lang, motion):
    ts, txt, W, H = Typesetter(), TEXT[lang], 920, 300
    body, defs = [], []
    hubL, hubR, r = (266, 124), (654, 124), 17
    left = [("planner", 182, 62, -27), ("coder", 104, 106, -27), ("tester", 104, 172, 31), ("reviewer", 182, 216, 31)]
    right = [("worktrees", 738, 62, -27), ("git", 816, 106, -27), ("ci/cd", 816, 172, 31), ("deploy", 738, 216, 31)]
    order = [left[0], right[0], left[1], right[1], left[2], right[2], left[3], right[3]]
    offsets = {n[0]: i * (T / 8) for i, n in enumerate(order)}
    for group, hub, side in ((left, hubL, -1), (right, hubR, 1)):
        for name, x, y, _ in group:
            d, length = edge(hub, (x, y), r, side)
            body.append(comets(d, length, offsets[name], motion))
    for group in (left, right):
        for name, x, y, ldy in group:
            body.append(node(ts, name, x, y, r, ldy, offsets[name], motion))
    for hx, hy in (hubL, hubR):
        body.append(f'<circle cx="{hx}" cy="{hy}" r="5" fill="{TEAL}"/>' + pulse_ring(hx, hy, 5, 12, motion))
    prompt, clip = typing(ts, PROMPT, 13, W / 2, 60, motion, "type")
    defs.append(clip)
    body.append(prompt)
    for line, y in (("Rafael Estiven", 114), ("Uribe Álvarez", 162)):
        body.append(ts.run(line, 40, W / 2, y, weight="b", anchor="middle", fill="#f0f6fc")[0])
    tbody, tdefs = title_block(ts, txt["title"], 14.5, W / 2, 202, 1.6, motion, (W, H))
    defs.append(tdefs)
    body.append(tbody)
    body.append(ts.run(txt["stack"], 12.5, W / 2, 232, anchor="middle", fill="#9fb3c8")[0])
    body.append(ts.run("~/EstivenUribe", 11.5, 26, 34, fill="#8aa4c0")[0])
    body.append(status_dot(30, 274.5, motion) + ts.run(txt["status"], 10, 40, 278, fill="#6f88a3")[0])
    body.append(ts.run("MEDELLÍN · COLOMBIA", 10, W - 26, 278, anchor="end", tracking=1.2, fill="#6f88a3")[0])
    body.append('<path d="M884 16h20v20" fill="none" stroke="#3b5b7e" stroke-width="1.2"/>')
    defs.append('<radialGradient id="fadeg" cx="460" cy="146" r="470" gradientUnits="userSpaceOnUse">'
                '<stop offset=".40" stop-color="#000"/><stop offset=".72" stop-color="#fff" stop-opacity=".5"/>'
                '<stop offset="1" stop-color="#fff" stop-opacity=".75"/></radialGradient>'
                f'<mask id="gridfade"><rect width="{W}" height="{H}" fill="url(#fadeg)"/></mask>')
    return frame(W, H, "\n".join(body), ts.defs() + "\n" + "\n".join(defs),
                 "Rafael Estiven Uribe Álvarez · Chief Agent Officer", txt["desc"])


def mobile(lang, motion):
    ts, txt, W, H = Typesetter(), TEXT[lang], 460, 440
    body, defs = [], []
    hub, r = (230, 132), 15
    names = ["planner", "coder", "tester", "worktrees", "ci/cd", "deploy"]
    angles = [165, 135, 105, 75, 45, 15]
    offsets = {n: i * (T / 6) for i, n in enumerate(names)}
    pts = []
    for name, a in zip(names, angles):
        x = hub[0] + 168 * math.cos(math.radians(a))
        y = hub[1] - 92 * math.sin(math.radians(a))
        pts.append((name, x, y))
        dx, dy = x - hub[0], y - hub[1]
        dist = math.hypot(dx, dy)
        ux, uy = dx / dist, dy / dist
        s = (hub[0] + ux * 22, hub[1] + uy * 22)
        e = (x - ux * r, y - uy * r)
        m = ((s[0] + e[0]) / 2, (s[1] + e[1]) / 2 - 10)
        d = f"M{_num(s[0])} {_num(s[1])}Q{_num(m[0])} {_num(m[1])} {_num(e[0])} {_num(e[1])}"
        c1 = (s[0] + 2 / 3 * (m[0] - s[0]), s[1] + 2 / 3 * (m[1] - s[1]))
        c2 = (e[0] + 2 / 3 * (m[0] - e[0]), e[1] + 2 / 3 * (m[1] - e[1]))
        body.append(comets(d, cubic_len(s, c1, c2, e), offsets[name], motion))
    for name, x, y in pts:
        body.append(node(ts, name, x, y, r, -22, offsets[name], motion, label_size=9.5))
    body.append(f'<circle cx="{hub[0]}" cy="{hub[1]}" r="34" fill="url(#halo)"/>'
                f'<circle cx="{hub[0]}" cy="{hub[1]}" r="20" fill="#0b1b2e" stroke="{TEAL}" stroke-width="1.6"/>'
                + pulse_ring(hub[0], hub[1], 20, 30, motion))
    body.append(ts.run("EU", 15, hub[0], hub[1] + 5.5, weight="b", anchor="middle", fill="#f0f6fc")[0])
    body.append(ts.run(txt["hub"], 9.5, hub[0], hub[1] + 36, anchor="middle", fill=TEAL)[0])
    prompt, clip = typing(ts, PROMPT, 11.5, W / 2, 206, motion, "type")
    defs.append(clip)
    body.append(prompt)
    for line, y in (("Rafael Estiven", 252), ("Uribe Álvarez", 292)):
        body.append(ts.run(line, 34, W / 2, y, weight="b", anchor="middle", fill="#f0f6fc")[0])
    tbody, tdefs = title_block(ts, txt["title"], 12.5, W / 2, 330, 1.0, motion, (W, H))
    defs.append(tdefs)
    body.append(tbody)
    body.append(ts.run(txt["stack"], 11, W / 2, 358, anchor="middle", fill="#9fb3c8")[0])
    sw = ts.width(txt["status_short"], 9.5)
    body.append(status_dot(W / 2 - sw / 2 - 8, 397.5, motion)
                + ts.run(txt["status_short"], 9.5, W / 2, 401, anchor="middle", fill="#6f88a3")[0])
    body.append(ts.run("MEDELLÍN · COLOMBIA", 9.5, W / 2, 422, anchor="middle", tracking=1.2, fill="#6f88a3")[0])
    defs.append('<linearGradient id="fadeg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".7"/>'
                '<stop offset=".40" stop-color="#fff" stop-opacity=".3"/><stop offset=".48" stop-color="#000"/></linearGradient>'
                f'<mask id="gridfade"><rect width="{W}" height="{H}" fill="url(#fadeg)"/></mask>')
    return frame(W, H, "\n".join(body), ts.defs() + "\n" + "\n".join(defs),
                 "Rafael Estiven Uribe Álvarez · Chief Agent Officer", txt["desc"])


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "assets"
    out = root / "agents"
    out.mkdir(parents=True, exist_ok=True)
    for lang in ("en", "es"):
        for motion in (False, True):
            tag = "-motion" if motion else ""
            (out / f"orchestra-hero{tag}.{lang}.svg").write_text(desktop(lang, motion), encoding="utf-8")
            (out / f"orchestra-hero-mobile{tag}.{lang}.svg").write_text(mobile(lang, motion), encoding="utf-8")
    for f in sorted(out.glob("orchestra-hero*.svg")):
        print(f"{f.name:40s} {f.stat().st_size / 1024:6.1f} KB")
