#!/usr/bin/env python3
"""Draw profile/snake.svg and profile/stack.svg.

    python3 scripts/build-profile-art.py REPO_DIR [REPO_DIR ...]

The snake eats the real commits on origin/main of the given repositories, one
square per day (UTC) for the last 26 weeks. Only daily totals are drawn: no
repository names, messages or authors. Pass every public and private clone.
"""
import collections, datetime as dt, json, subprocess, sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "profile"
FONT = 'font-family="ui-sans-serif, system-ui, Segoe UI, Helvetica, Arial"'
WEEKS, CELL, GAP, X0, Y0 = 26, 24, 8, 146, 92
P = CELL + GAP


def commits(repos):
    days = collections.Counter()
    for r in repos:
        out = subprocess.run(["git", "-C", r, "log", "origin/main", "--format=%at"], check=True, capture_output=True, text=True).stdout
        for t in out.split():
            days[dt.datetime.fromtimestamp(int(t), dt.timezone.utc).date()] += 1
    return days


def snake(days, today, label):
    start = today - dt.timedelta(days=(today.weekday() + 1) % 7 + 7 * (WEEKS - 1))
    shades = ["#0C2C2F", "#14504F", "#1F7F79", "#45B5A8", "#7FE0D2"]
    level = lambda n: 0 if n == 0 else 1 if n < 3 else 2 if n < 8 else 3 if n < 20 else 4
    w, h = X0 * 2 + WEEKS * P - GAP, Y0 + 7 * P + 44
    # Up and down each column, entering on the left and leaving on the right.
    path = [(-6, 0)] + [(c, r) for c in range(WEEKS) for r in (range(7) if c % 2 == 0 else range(6, -1, -1))]
    path += [(WEEKS + 11, path[-1][1])]
    at, dist = [0], 0
    for a, b in zip(path, path[1:]):
        dist += abs(a[0] - b[0]) + abs(a[1] - b[1]); at.append(dist)
    secs = dist * 0.09
    pct = lambda d: f"{100 * d / dist:.3f}%"
    css, cells, total = [], [], 0
    for i, (c, r) in enumerate(path[1:-1], 1):
        day = start + dt.timedelta(days=7 * c + r)
        if day > today:
            continue
        n = days.get(day, 0); total += n
        x, y = X0 + c * P, Y0 + r * P
        cells.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="6" fill="{shades[level(n)]}"' + (f' class="e" style="animation-name:c{i}"' if n else "") + "/>")
        if n:
            css.append(f"@keyframes c{i}{{0%,{pct(at[i])}{{fill:{shades[level(n)]}}}{pct(at[i] + .6)},99%{{fill:{shades[0]}}}100%{{fill:{shades[level(n)]}}}}}")
    corners = [i for i in range(len(path)) if i in (0, len(path) - 1) or (path[i][0] - path[i-1][0], path[i][1] - path[i-1][1]) != (path[i+1][0] - path[i][0], path[i+1][1] - path[i][1]) or i in (1, len(path) - 2)]
    css.append("@keyframes s{" + "".join(f"{pct(at[i])}{{transform:translate({X0 + path[i][0] * P}px,{Y0 + path[i][1] * P}px)}}" for i in corners) + "}")
    body = "".join(f'<rect class="s" x="{k}" y="{k}" width="{CELL - 2 * k}" height="{CELL - 2 * k}" rx="8" fill="{f}" style="animation-delay:{.09 * k:.2f}s"/>' for k, f in reversed(list(enumerate(["#F2F4F8", "#C9F3EC", "#A4EADF", "#7FE0D2", "#5CC9BC"]))))
    months, last = "", None
    for c in range(WEEKS):
        d = start + dt.timedelta(days=7 * c)
        if d.month != last:
            if c < WEEKS - 1 and (d + dt.timedelta(days=7)).month == d.month:
                months += f'<text x="{X0 + c * P}" y="{Y0 - 12}" {FONT} font-size="13" fill="#97A3B6">{d:%b}</text>'
            last = d.month
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{total} commits to {label} in the last {WEEKS} weeks, being eaten by a teal snake">
<style>.e,.s{{animation-duration:{secs:.2f}s;animation-iteration-count:infinite;animation-timing-function:linear}}.s{{animation-name:s;animation-fill-mode:backwards}}{"".join(css)}@media (prefers-reduced-motion:reduce){{.e{{animation:none}}.s{{display:none}}}}</style>
<clipPath id="k"><rect width="{w}" height="{h}" rx="24"/></clipPath><g clip-path="url(#k)"><rect width="{w}" height="{h}" fill="#061A1D"/>
<text x="{w // 2}" y="42" text-anchor="middle" {FONT} font-size="15" font-weight="600" letter-spacing="3" fill="#7FE0D2">COMMITS</text>
{months}
{"".join(cells)}
{body}
<text x="{w // 2}" y="{h - 18}" text-anchor="middle" {FONT} font-size="13" fill="#97A3B6">{total} commits to {label}, last {WEEKS} weeks, as of {today:%B} {today.day}, {today.year}</text></g></svg>
'''


def stack():
    logo = json.loads(Path(__file__).with_name("stack-icons.json").read_text())
    line = 'fill="none" stroke="#7FE0D2" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"'
    # Drawn here, not official logos: these have no logo in Simple Icons.
    own = {
        "key": f'<g {line}><circle cx="8" cy="8" r="5"/><path d="M11.6 11.6 21 21M17 17l3-3M14 14l2.5-2.5"/></g>',
        "sign": f'<g {line}><path d="M4 16 15.5 4.5l4 4L8 20H4zM13 7l4 4M12 21h9"/></g>',
        "lock": f'<g {line}><rect x="4" y="10.5" width="16" height="11" rx="2.5"/><path d="M7.5 10.5V7a4.5 4.5 0 0 1 9 0v3.5M12 15v2.5"/></g>',
        "hash": f'<g {line}><path d="M9.5 3 7 21M17 3l-2.5 18M4 9h17M3 15.5h17"/></g>',
        "rattle": f'<g {line}><circle cx="15" cy="9" r="6"/><path d="M10.7 13.3 3.5 20.5M2.5 18.5l3 3M12 9h6"/></g>',
        "circuit": f'<g {line}><path d="M2 7h4M12 7h10M2 17h15"/><rect x="6" y="4" width="6" height="6" rx="1.2"/><circle cx="17" cy="17" r="3"/><path d="M17 7v13M20 17h2"/></g><circle cx="17" cy="7" r="1.8" fill="#F2F4F8"/>',
        "penny": f'<g {line}><circle cx="12" cy="12" r="9.5"/><path d="M9.5 17.5v-11h3.2a3.2 3.2 0 0 1 0 6.4H9.5"/></g>',
        "qsharp": f'<g {line}><circle cx="7.5" cy="12" r="5.5"/><path d="M9 14.5l4 4M17 6.5l-1.5 11M21 6.5l-1.5 11M14.5 10h8M14 14h8"/></g>',
        "wave": f'<g {line}><path d="M1.5 12c1.5 0 1.5-2 3-2s1.7 6 3.2 6S10 3 12 3s2.800 13 4.300 13 1.700-6 3.200-6 1.500 2 3 2"/><path d="M2 21h20" stroke-opacity=".5"/></g>',
        "forall": f'<g {line}><path d="M3.5 3.5 12 21l8.5-17.5M6.8 10.5h10.4"/></g>',
        "sum": f'<g {line}><path d="M19 6.5V3.5H5l7.5 8.5L5 20.5h14v-3"/></g>',
        "matrix": f'<g {line}><path d="M7 3H3.5v18H7M17 3h3.5v18H17"/></g><g fill="#F2F4F8"><circle cx="9" cy="8" r="1.6"/><circle cx="15" cy="8" r="1.6"/><circle cx="9" cy="16" r="1.6"/><circle cx="15" cy="16" r="1.6"/></g>',
    }
    rows = [
        [("CRYPTOGRAPHY", [("ML-KEM", "FIPS 203", "key", ""), ("ML-DSA", "FIPS 204", "sign", ""), ("AES-256", "FIPS 197", "lock", ""), ("SHA-2", "FIPS 180-4", "hash", "")])],
        [("LANGUAGES", [("C++", "", "cplusplus", "#659AD2"), ("Rust", "", "rust", "#F2F4F8"), ("Rattle", "", "rattle", ""), ("Python", "", "python", "#5A9FD4"), ("Swift", "", "swift", "#F05138"), ("JavaScript", "", "javascript", "#F7DF1E"), ("TypeScript", "", "typescript", "#4B8FDB")])],
        [("MATHEMATICS AND PROOFS", [("Lean 4", "", "forall", ""), ("Mathlib", "", "sum", ""), ("Mathematica", "", "wolframmathematica", "#E8473F"), ("MATLAB", "", "matrix", ""), ("LaTeX", "", "latex", "#3FA7A7")])],
        [("QUANTUM", [("Qiskit", "", "qiskit", "#8A7CFF"), ("Cirq", "", "circuit", ""), ("PennyLane", "", "penny", ""), ("CUDA-Q", "", "nvidia", "#76B900"), ("Q#", "", "qsharp", ""), ("QuTiP", "", "wave", "")])],
        [("APPS", [("iOS", "", "ios", "#F2F4F8")]), ("WEB", [("Cloudflare", "", "cloudflare", "#F38020")]), ("DIGITAL ASSETS", [("Algorand", "", "algorand", "#F2F4F8")])],
    ]
    label = "; ".join(g + ": " + ", ".join(i[0] for i in items) for row in rows for g, items in row)
    y, body = 70, ""
    for row in rows:
        w = (1040 - 20 * (len(row) - 1)) / len(row)
        sub = any(i[1] for _, items in row for i in items)
        th = 112 if sub else 96
        for n, (name, items) in enumerate(row):
            x = 40 + n * (w + 20)
            body += f'<rect x="{x:g}" y="{y}" width="{w:g}" height="{th + 72}" rx="18" fill="#0C2C2F" stroke="#FFFFFF" stroke-opacity="0.09"/><text x="{x + 24:g}" y="{y + 34}" {FONT} font-size="13" font-weight="700" letter-spacing="1.5" fill="#7FE0D2">{name}</text>'
            tw = (w - 48 - 14 * (len(items) - 1)) / len(items)
            for k, (text, small, icon, color) in enumerate(items):
                tx, ty = x + 24 + k * (tw + 14), y + 50
                art = own.get(icon) or f'<path fill="{color}" d="{logo[icon]}"/>'
                body += f'<rect x="{tx:.1f}" y="{ty}" width="{tw:.1f}" height="{th}" rx="14" fill="#7FE0D2" fill-opacity="0.07" stroke="#7FE0D2" stroke-opacity="0.22"/><g transform="translate({tx + tw / 2 - 18:.1f} {ty + 16}) scale(1.5)">{art}</g><text x="{tx + tw / 2:.1f}" y="{ty + 77}" text-anchor="middle" {FONT} font-size="15" font-weight="600" fill="#F2F4F8">{text}</text>'
                if small:
                    body += f'<text x="{tx + tw / 2:.1f}" y="{ty + 97}" text-anchor="middle" {FONT} font-size="12.5" fill="#97A3B6">{small}</text>'
            body += "\n"
        y += th + 92
    h = y + 20
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="{h}" viewBox="0 0 1120 {h}" role="img" aria-label="What we build with: {label}">\n<rect width="1120" height="{h}" rx="24" fill="#061A1D"/>\n<text x="560" y="42" text-anchor="middle" {FONT} font-size="15" font-weight="600" letter-spacing="3" fill="#7FE0D2">WHAT WE BUILD WITH</text>\n{body}</svg>\n'


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    OUT.joinpath("snake.svg").write_text(snake(commits(args), dt.datetime.now(dt.timezone.utc).date(), "our public and private repositories"))
    OUT.joinpath("stack.svg").write_text(stack())
