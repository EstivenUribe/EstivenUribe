"""Animated pipeline: SPEC -> ADRs -> orchestrator -> sub-agents (with MCP tools and RAG context)
-> CI/CD -> deploy. Writes static and motion variants (en/es) into <assets>/agents/."""
import sys
from pathlib import Path

from gen_hero import CYAN, EDGE, ICON, MINT, TEAL, cubic_len, frame
from glyphs import Typesetter, _num

T = 7.2
W, H, CY = 920, 268, 140

TEXT = {
    "en": {"head": "spec-driven multi-agent pipeline", "tail": "traceable from spec to deploy",
           "orch": "orchestrator", "context": "git worktrees", "tools": "herdr · parallel panes",
           "desc": "A specification and its architecture decision records go to an orchestrator, which "
                   "runs planner, coder and reviewer agents in parallel herdr panes, each on its own git "
                   "worktree; the result passes CI/CD and is deployed."},
    "es": {"head": "pipeline multiagente guiado por especificaciones", "tail": "trazable de la spec al despliegue",
           "orch": "orquestador", "context": "git worktrees", "tools": "herdr · paneles en paralelo",
           "desc": "Una especificación y sus registros de decisiones de arquitectura llegan a un orquestador, "
                   "que corre agentes de planeación, código y revisión en paneles paralelos de herdr, cada uno "
                   "en su propia worktree de git; el resultado pasa por CI/CD y se despliega."},
}


def k(*secs):
    return ";".join(f"{s / T:.4f}" for s in secs)


def comet(d, length, a, b, color, motion):
    if not motion:
        return ""
    D, L = 14, length
    if a == 0:
        values, times = f"{D};{-L:.1f};{-L:.1f}", k(0, b, T)
    else:
        values, times = f"{D};{D};{-L:.1f};{-L:.1f}", k(0, a, b, T)
    out = []
    for width, alpha in ((6, .22), (2.3, 1)):
        out.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-opacity="{alpha}" stroke-width="{width}" '
                   f'stroke-linecap="round" stroke-dasharray="{D} {L + D:.1f}" stroke-dashoffset="{D}">'
                   f'<animate attributeName="stroke-dashoffset" values="{values}" keyTimes="{times}" dur="{T}s" '
                   f'repeatCount="indefinite"/></path>')
    return "".join(out)


def active(attr, idle, hot, a, b, motion, ramp=.15):
    """Switch an attribute to `hot` between a and b seconds of the cycle."""
    if not motion:
        return ""
    return (f'<animate attributeName="{attr}" values="{idle};{idle};{hot};{hot};{idle};{idle}" '
            f'keyTimes="{k(0, a, a + ramp, b, b + ramp, T)}" dur="{T}s" repeatCount="indefinite"/>')


def build(lang, motion):
    ts, txt = Typesetter(), TEXT[lang]
    body, defs = [], []
    label = lambda s, x, y=CY + 52, size=10.5, fill="#8aa4c0": ts.run(s, size, x, y, anchor="middle", fill=fill)[0]

    # header
    body.append(ts.run(txt["head"], 11, 26, 32, fill="#8aa4c0")[0])
    body.append(ts.run(txt["tail"], 10, W - 26, 32, anchor="end", fill="#6f88a3")[0])

    # edges (drawn first, under the nodes)
    straight = lambda x1, x2: (f"M{x1} {CY}H{x2}", float(x2 - x1))
    def curve(x1, y1, x2, y2):
        mid = (x1 + x2) / 2
        return (f"M{x1} {y1}C{_num(mid)} {y1} {_num(mid)} {y2} {x2} {y2}",
                cubic_len((x1, y1), (mid, y1), (mid, y2), (x2, y2)))
    agent_y = [CY - 56, CY, CY + 56]
    e1, e2, e5 = straight(104, 170), straight(226, 304), straight(728, 800)
    e3 = [curve(372, CY, 452, y) for y in agent_y]
    e4 = [curve(580, y, 678, CY) for y in agent_y]
    for d, _ in [e1, e2, e5, *e3, *e4]:
        body.append(f'<path d="{d}" fill="none" stroke="{EDGE}" stroke-width="1.3"/>')

    # shared context bus: MCP tools above, RAG below, dashed through the agent column
    bus = f'<path d="M516 50V234" stroke="{CYAN}" stroke-width="1.2" stroke-dasharray="3 5" stroke-opacity=".45" fill="none">'
    if motion:
        bus += ('<animate attributeName="stroke-dashoffset" values="0;-16" dur="1s" repeatCount="indefinite"/>'
                + active("stroke-opacity", ".45", "1", 2.5, 3.9, motion))
    body.append(bus + "</path>")
    for text, y in ((txt["tools"], 40), (txt["context"], 244)):
        w = ts.width(text, 10) + 22
        body.append(f'<rect x="{_num(516 - w / 2)}" y="{y - 11}" width="{_num(w)}" height="22" rx="11" fill="#0c2236" '
                    f'stroke="#35618c" stroke-width="1.1">{active("stroke", "#35618c", CYAN, 2.5, 3.9, motion)}</rect>')
        body.append(label(text, 516, y + 3.5, 10, "#a9c4dd"))

    # 1. SPEC document
    doc = ('<path d="M58 110h30l12 12v46a4 4 0 0 1 -4 4h-38a4 4 0 0 1 -4 -4v-54a4 4 0 0 1 4 -4z" fill="#0b1b2e" '
           f'stroke="#35618c" stroke-width="1.3">{active("stroke", "#35618c", TEAL, 0, .7, motion)}</path>'
           '<path d="M88 110v12h12" fill="none" stroke="#35618c" stroke-width="1.3"/>'
           f'<path d="M64 134h26M64 143h26M64 152h18M64 161h22" stroke="{ICON}" stroke-width="1.6" stroke-linecap="round"/>')
    body.append(doc + label("SPEC.md", 78))
    # 2. ADR stack
    for i, dx in enumerate((8, 4, 0)):
        stroke = "#2b4c6f" if i < 2 else "#35618c"
        anim = active("stroke", "#35618c", TEAL, .7, 1.4, motion) if i == 2 else ""
        body.append(f'<rect x="{176 + dx}" y="{112 - dx}" width="42" height="56" rx="4" fill="#0b1b2e" stroke="{stroke}" stroke-width="1.3">{anim}</rect>')
    body.append(ts.run("ADR", 11, 197, 135, weight="b", anchor="middle", fill=ICON)[0])
    body.append(f'<path d="M184 146h26M184 155h20" stroke="{ICON}" stroke-width="1.6" stroke-linecap="round"/>')
    body.append(label("ADR-*.md", 199))
    # 3. orchestrator
    ox = 338
    body.append(f'<circle cx="{ox}" cy="{CY}" r="44" fill="url(#halo)"/>')
    ring = f'<circle cx="{ox}" cy="{CY}" r="36" fill="none" stroke="{TEAL}" stroke-width="1.2" stroke-dasharray="4 7" opacity=".7">'
    if motion:
        ring += f'<animateTransform attributeName="transform" type="rotate" from="0 {ox} {CY}" to="360 {ox} {CY}" dur="14s" repeatCount="indefinite"/>'
    body.append(ring + "</circle>")
    body.append(f'<circle cx="{ox}" cy="{CY}" r="28" fill="#0b1b2e" stroke="#35618c" stroke-width="1.5">'
                f'{active("stroke", "#35618c", TEAL, 1.4, 4.4, motion)}</circle>')
    body.append(f'<path d="M{ox} {CY}L{ox - 11} {CY - 9}M{ox} {CY}L{ox + 12} {CY - 7}M{ox} {CY}L{ox + 1} {CY + 13}" '
                f'stroke="{ICON}" stroke-width="1.5"/>'
                f'<circle cx="{ox}" cy="{CY}" r="4.5" fill="{TEAL}"/>'
                + "".join(f'<circle cx="{ox + dx}" cy="{CY + dy}" r="3.2" fill="#0b1b2e" stroke="{ICON}" stroke-width="1.4"/>'
                          for dx, dy in ((-11, -9), (12, -7), (1, 13))))
    if motion:
        body.append(f'<circle cx="{ox}" cy="{CY}" r="28" fill="none" stroke="{TEAL}" stroke-width="1.5" opacity="0">'
                    f'<animate attributeName="r" values="28;28;46;46" keyTimes="{k(0, 1.4, 2.1, T)}" dur="{T}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values="0;0;.9;0;0" keyTimes="{k(0, 1.4, 1.45, 2.1, T)}" dur="{T}s" repeatCount="indefinite"/></circle>')
    body.append(label(txt["orch"], ox, CY + 58))
    # 4. agents with progress bars
    for (name, a, b), y in zip((("planner", 2.4, 3.3), ("coder", 2.5, 3.9), ("reviewer", 2.6, 4.2)), agent_y):
        body.append(f'<rect x="452" y="{y - 16}" width="128" height="32" rx="9" fill="#0b1b2e" stroke="#35618c" stroke-width="1.3">'
                    f'{active("stroke", "#35618c", TEAL, a, b, motion)}</rect>')
        body.append(ts.run(name, 11.5, 466, y + 4, fill="#cfe3f5")[0])
        body.append(f'<rect x="532" y="{y - 2}" width="36" height="4" rx="2" fill="#1d3550"/>')
        if motion:
            body.append(f'<rect x="532" y="{y - 2}" width="0" height="4" rx="2" fill="{TEAL}">'
                        f'<animate attributeName="width" values="0;0;36;36;0" keyTimes="{k(0, a, b, 6.9, T)}" dur="{T}s" repeatCount="indefinite"/></rect>')
        else:
            body.append(f'<rect x="532" y="{y - 2}" width="36" height="4" rx="2" fill="{TEAL}"/>')
    # 5. CI/CD gear
    gx, gr = 702, 20
    teeth = []
    for i in range(8):
        teeth.append(f'<rect x="{gx - 3.5}" y="{CY - gr - 5}" width="7" height="8" rx="1.5" transform="rotate({i * 45} {gx} {CY})"/>')
    gear = (f'<g fill="#0b1b2e" stroke="#35618c" stroke-width="1.3">{"".join(teeth)}'
            f'<circle cx="{gx}" cy="{CY}" r="{gr}"/>{active("stroke", "#35618c", TEAL, 4.9, 5.8, motion)}'
            f'<circle cx="{gx}" cy="{CY}" r="7" stroke="{ICON}"/>')
    if motion:
        gear += (f'<animateTransform attributeName="transform" type="rotate" values="0 {gx} {CY};0 {gx} {CY};180 {gx} {CY};180 {gx} {CY}" '
                 f'keyTimes="{k(0, 4.9, 5.8, T)}" dur="{T}s" repeatCount="indefinite"/>')
    body.append(gear + "</g>" + label("ci/cd", gx))
    # 6. deploy cloud + check
    cloud = ("M818 158h44a14 14 0 0 0 2 -27.9a20 20 0 0 0 -38.4 -5.6a15 15 0 0 0 -7.6 33.5z")
    body.append(f'<path d="{cloud}" fill="#0b1b2e" stroke="#35618c" stroke-width="1.4" stroke-linejoin="round">'
                f'{active("stroke", "#35618c", MINT, 6.2, 7.05, motion, ramp=.1)}</path>')
    check = "M829 141l7 7l13 -14"
    if motion:
        body.append(f'<path d="{check}" fill="none" stroke="{MINT}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" '
                    f'stroke-dasharray="30" stroke-dashoffset="30"><animate attributeName="stroke-dashoffset" values="30;30;0;0;30" '
                    f'keyTimes="{k(0, 6.2, 6.6, 7.05, T)}" dur="{T}s" repeatCount="indefinite"/></path>')
    else:
        body.append(f'<path d="{check}" fill="none" stroke="{MINT}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')
    body.append(label("deploy", 840) + label("aws · docker", 840, CY + 68, 9.5, "#6f88a3"))

    # packets
    body.append(comet(e1[0], e1[1], 0, .7, CYAN, motion))
    body.append(comet(e2[0], e2[1], .7, 1.4, CYAN, motion))
    for d, length in e3:
        body.append(comet(d, length, 1.8, 2.45, CYAN, motion))
    for d, length in e4:
        body.append(comet(d, length, 4.2, 4.9, MINT, motion))
    body.append(comet(e5[0], e5[1], 5.7, 6.25, MINT, motion))

    defs.append('<linearGradient id="fadeg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".45"/>'
                '<stop offset="1" stop-color="#fff" stop-opacity=".25"/></linearGradient>'
                f'<mask id="gridfade"><rect width="{W}" height="{H}" fill="url(#fadeg)"/></mask>')
    return frame(W, H, "\n".join(body), ts.defs() + "\n" + "\n".join(defs), txt["head"].capitalize(), txt["desc"])


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "assets"
    out = root / "agents"
    out.mkdir(parents=True, exist_ok=True)
    for lang in ("en", "es"):
        for motion in (False, True):
            tag = "-motion" if motion else ""
            (out / f"spec-to-deploy{tag}.{lang}.svg").write_text(build(lang, motion), encoding="utf-8")
    for f in sorted(out.glob("spec-to-deploy*.svg")):
        print(f"{f.name:34s} {f.stat().st_size / 1024:6.1f} KB")
