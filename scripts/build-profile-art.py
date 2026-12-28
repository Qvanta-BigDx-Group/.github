#!/usr/bin/env python3
"""Draw profile/snake.svg and profile/stack.svg.

    python3 scripts/build-profile-art.py REPO_DIR [REPO_DIR ...]

The snake eats the real commits on origin/main of the given repositories, one
square per day (UTC) for the last 26 weeks. Only daily totals are drawn: no
repository names, messages or authors. Pass every public and private clone.
"""
import collections, datetime as dt, subprocess, sys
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
    groups = [("CRYPTOGRAPHY", ["ML-KEM · FIPS 203", "ML-DSA · FIPS 204", "AES-256 · FIPS 197", "SHA-2 · FIPS 180-4"]),
              ("FORMAL PROOFS", ["Lean 4", "Mathlib"]), ("APPS", ["Swift", "iOS"]),
              ("AI AND RESEARCH", ["Python"]), ("WEB", ["JavaScript", "Cloudflare"]), ("DIGITAL ASSETS", ["Algorand"])]
    spots = [(40, 70, 1040), (40, 200, 510), (570, 200, 510), (40, 330, 330), (395, 330, 330), (750, 330, 330)]
    s = f'<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="480" viewBox="0 0 1120 480" role="img" aria-label="What we build with: {"; ".join(g + ": " + ", ".join(i) for g, i in groups)}">\n<rect width="1120" height="480" rx="24" fill="#061A1D"/>\n<text x="560" y="42" text-anchor="middle" {FONT} font-size="15" font-weight="600" letter-spacing="3" fill="#7FE0D2">WHAT WE BUILD WITH</text>\n'
    for (name, items), (x, y, w) in zip(groups, spots):
        s += f'<rect x="{x}" y="{y}" width="{w}" height="110" rx="18" fill="#0C2C2F" stroke="#FFFFFF" stroke-opacity="0.09"/><text x="{x + 24}" y="{y + 36}" {FONT} font-size="13" font-weight="700" letter-spacing="1.5" fill="#7FE0D2">{name}</text>'
        cx = x + 24
        for i in items:
            cw = round(len(i) * 8.6 + 30)
            s += f'<rect x="{cx}" y="{y + 54}" width="{cw}" height="34" rx="17" fill="#7FE0D2" fill-opacity="0.12" stroke="#7FE0D2" stroke-opacity="0.35"/><text x="{cx + cw / 2}" y="{y + 76}" text-anchor="middle" {FONT} font-size="15" font-weight="600" fill="#F2F4F8">{i}</text>'
            cx += cw + 12
        s += "\n"
    return s + "</svg>\n"


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    OUT.joinpath("snake.svg").write_text(snake(commits(args), dt.datetime.now(dt.timezone.utc).date(), "our public and private repositories"))
    OUT.joinpath("stack.svg").write_text(stack())
