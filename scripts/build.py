"""Draw the profile panels: python3 scripts/build.py data.json  (data.json comes from scripts/fetch.py)."""
import base64, datetime, json, math, pathlib, random, re, sys
from html import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"

BG, PANEL, INK, MUTE = "#060B08", "#0C1510", "#E9FBEA", "#9DB8A3"
NEON, LIME, PINK, PAPER, DARK = "#0BBE00", "#5CFF3B", "#FF9FB2", "#DCE8CF", "#0F2417"
KEYS = ["#16221A", "#14532A", "#128A2B", "#0BBE00", "#7CFF5E"]

# What each pinned repository does; a repository without a line here only shows its numbers.
ABOUT = {
    "BaiGiuXe_Upgrade": "Smart parking lot that reads licence plates",
    "chamcong-nhandien-camera": "Face attendance: AI cameras, mobile, ERP",
    "chamcong-nhandien-camera-desktop": "Desktop admin for the attendance system",
    "Cova_Colorization_WebApp": "Colours black and white photos with AI",
    "CovaVision": "Standalone face-recognition timekeeping",
    "Python_ImageEnhancement": "Histogram, CLAHE and Gaussian blur app",
}
SWORDS = [
    ("FRONTEND", ["HTML", "CSS", "JavaScript", "TypeScript", "React", "Bootstrap", "Figma"]),
    ("BACKEND", ["Node.js", "C#", "Java", "Python", "C++", "C", "Lua"]),
    ("DATA + TOOLS", ["MySQL", "MongoDB", "Docker", "Git", "Linux", "Postman", "Android Studio"]),
]
LANG = {"TypeScript": "#5CFF3B", "JavaScript": "#E8FF9A", "Python": "#0BBE00", "PHP": "#FF9FB2", "CSS": "#2FD6A3", "Other": "#E9FBEA"}


def b64(path):
    return base64.b64encode((OUT / path).read_bytes()).decode()


def font(family, file, weight):
    return f"@font-face{{font-family:{family};font-weight:{weight};src:url(data:font/woff2;base64,{b64('fonts/' + file)}) format('woff2')}}"


FONTS = font("Big", "BigShoulders-Bold.woff2", 700) + font("Mono", "JetBrainsMono-Regular.woff2", 400) + font("Mono", "JetBrainsMono-Bold.woff2", 700)
STYLE = FONTS + ".b{font-family:Big,Impact,sans-serif;font-weight:700}.m{font-family:Mono,Menlo,monospace}.s{font-weight:700}@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def image(name, x, y, w, h, extra=""):
    return f'<image href="data:image/webp;base64,{b64("art/" + name)}" x="{x}" y="{y}" width="{w}" height="{h}" {extra}/>'


def text(x, y, value, size, fill=INK, cls="m", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" class="{cls}" {extra}>{escape(str(value))}</text>'


def save(name, w, h, title, body, css="", bg=BG):
    back = f'<rect width="{w}" height="{h}" rx="18" fill="{bg}"/>' if bg else ""
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(title)}">'
        f"<title>{escape(title)}</title><style>{STYLE}{css}</style>{back}{body}</svg>\n")


def heading(x, y, value, size=52):
    """Section title with one sword cut under its first letters."""
    return text(x, y, value, size, INK, "b", 'letter-spacing="1"') + (
        f'<path d="M{x - 4} {y + size * .30:.0f}L{x + size * 4.4:.0f} {y + size * .16:.0f}L{x + size * .5:.0f} {y + size * .38:.0f}Z" fill="{NEON}"/>')


def petals(w, h, count, seed):
    """Falling cherry petals; returns (css, shapes)."""
    rnd, css, body = random.Random(seed), "", ""
    for i in range(count):
        x, y, size, time = rnd.uniform(.25, 1.05) * w, rnd.uniform(-.2, .5) * h, rnd.uniform(.7, 1.4), rnd.uniform(9, 17)
        css += (f"@keyframes p{i}{{0%{{transform:translate({x:.0f}px,{y - h * .4:.0f}px) rotate(0) scale({size:.2f});opacity:0}}12%,80%{{opacity:.95}}"
                f"100%{{transform:translate({x - w * .42:.0f}px,{y + h * .95:.0f}px) rotate({rnd.choice((-1, 1)) * 540}deg) scale({size:.2f});opacity:0}}}}"
                f".p{i}{{animation:p{i} {time:.1f}s linear -{rnd.uniform(0, time):.1f}s infinite}}")
        body += f'<path class="p{i}" d="M0 -6C6 -5 8 2 0 7C-8 2 -6 -5 0 -6Z" fill="{PINK}" opacity="0"/>'
    return css, body


def streaks(days, today):
    """(current, longest); a day without contributions yet does not end the current run."""
    longest = run = 0
    for _, count, _ in days:
        run = run + 1 if count else 0
        longest = max(longest, run)
    tail = days[:-1] if days[-1][0] >= today and not days[-1][1] else days
    current = 0
    for _, count, _ in reversed(tail):
        if not count:
            break
        current += 1
    return current, longest


def levels(days):
    """Cut points that split the active days into four equal groups, and the five busiest dates."""
    active = sorted(count for _, count, _ in days if count)
    cuts = [active[int(len(active) * q)] for q in (.25, .5, .75)] if active else [1, 2, 3]
    busiest = {d[0] for d in sorted((d for d in days if d[1]), key=lambda d: -d[1])[:5]}
    return cuts, busiest


def hero(small):
    css, fall = petals(640 if small else 1200, 660 if small else 400, 14, 4)
    css += ("@keyframes rift{50%{opacity:.75}}.rift{opacity:.25;animation:rift 5s ease-in-out infinite}"
            "@keyframes shine{0%,55%{transform:translateX(-420px)}85%,100%{transform:translateX(760px)}}.shine{animation:shine 7s ease-in-out infinite}")
    w, h, tx, ty = (640, 660, 36, 24) if small else (1200, 400, 34, 78)
    body = (
        f'<defs><clipPath id="r"><rect width="{w}" height="{h}" rx="18"/></clipPath><linearGradient id="d" x2="0" y2="1"><stop stop-color="{BG}"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="n" x2="0" y2="1"><stop stop-color="#FFFFFF"/><stop offset=".55" stop-color="#D8FFD0"/><stop offset="1" stop-color="{LIME}"/></linearGradient>'
        '<linearGradient id="g"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<radialGradient id="f"><stop stop-color="#E9FFD9"/><stop offset=".35" stop-color="{LIME}" stop-opacity=".6"/><stop offset="1" stop-color="{NEON}" stop-opacity="0"/></radialGradient>'
        f'<mask id="t">{image("title.webp", tx, ty, 570, 190)}</mask></defs><g clip-path="url(#r)">'
        + (image("hero.webp", -800, 180, 1440, 480) + '<rect y="178" width="640" height="150" fill="url(#d)"/>' if small else image("hero.webp", 0, 0, 1200, 400)
           + '<ellipse class="rift" cx="714" cy="92" rx="150" ry="120" fill="url(#f)" style="mix-blend-mode:screen"/>')
        + f'<g mask="url(#t)"><rect x="{tx}" y="{ty}" width="570" height="190" fill="url(#n)"/><g transform="skewX(-20)"><rect class="shine" x="60" y="{ty - 8}" width="130" height="210" fill="url(#g)"/></g></g>'
        + ('<rect y="560" width="640" height="100" fill="url(#d)" transform="rotate(180 320 610)"/>' if small else "")
        + text(*((32, 602) if small else (62, 312)), "SYSTEMS ENGINEER, FOUNDER OF COVASOL STUDIO", 28 if small else 25, INK, "b", 'letter-spacing="1"')
        + text(*((32, 636) if small else (62, 344)), "@Junn4423, lost since 2022", 22 if small else 17, "#BFE3C2") + fall + "</g>")
    save("hero-small.svg" if small else "hero.svg", w, h, "Junn, @Junn4423. A green-haired swordsman and his white goat under an emerald sky", body, css)


def wanted(data, days, today, small):
    current, longest = streaks(days, today)
    best = max(count for _, count, _ in days)
    stats = [(f"{data['year']:,}", "in the last 12 months"), (sum(1 for d in days if d[1]), "active days"), (best, "on the busiest day"),
             (longest, "days, longest streak"), (current, "days, current streak"), (data["repos"], "public repositories")]
    poster = (
        f'<path d="M4 3L118 0L236 4L356 1L358 120L355 246L359 372L356 478L240 475L121 479L2 476L5 350L1 232L4 116Z" fill="{PAPER}"/>'
        f'<path d="M14 13H346V466H14Z" fill="none" stroke="{DARK}" stroke-width="2.5"/>'
        + text(180, 74, "WANTED", 66, DARK, "b", 'text-anchor="middle" letter-spacing="8"')
        + f'<rect x="30" y="90" width="300" height="236" fill="{DARK}"/>'
        + f'<svg x="33" y="93" width="294" height="230" viewBox="0 0 300 235">{image("wanted.webp", 0, 0, 300, 300)}</svg>'
        + text(180, 349, "CODING OR ASLEEP", 21, DARK, "b", 'text-anchor="middle" letter-spacing="4"')
        + text(180, 403, "JUNN", 58, DARK, "b", 'text-anchor="middle" letter-spacing="6"')
        + text(180, 449, f"{data['all'] * 1000:,}", 44, DARK, "b", 'text-anchor="middle" letter-spacing="2"'))
    peak = max(data["hours"]) or 1
    top = data["hours"].index(peak)

    def hours(x, y, w, h, size):
        step, bars = w / 24, ""
        for i, value in enumerate(data["hours"]):
            height = max(3, value / peak * h)
            bars += f'<rect x="{x + i * step:.1f}" y="{y + h - height:.1f}" width="{step * .62:.1f}" height="{height:.1f}" rx="2" fill="{PINK if i == top else NEON}"/>'
        for i in (0, 6, 12, 18, 23):
            bars += text(f"{x + i * step + step * .31:.1f}", y + h + size * 1.5, f"{i}h", size, MUTE, "m", 'text-anchor="middle"')
        return bars

    note = f"Bounty: 1,000 for every contribution since {data['since']}."
    clock = f"Latest public commits by hour in Vietnam. Sharpest at {top}h."
    if small:
        body = f'<g transform="translate(116 34) rotate(-2 180 240) scale(1.14)">{poster}</g>' + text(320, 628, note, 19, MUTE, "m", 'text-anchor="middle"')
        for i, (value, label) in enumerate(stats):
            x, y = 44 + i % 2 * 290, 716 + i // 2 * 118
            body += text(x, y, value, 70, LIME if i == 0 else INK, "b") + text(x, y + 32, label, 20, MUTE)
        body += hours(44, 1070, 552, 110, 20) + text(44, 1258, clock.replace("Latest public c", "C"), 18, MUTE)
        return save("wanted-small.svg", 640, 1290, "Bounty poster and GitHub numbers", body)
    body = f'<g transform="translate(46 26) rotate(-2.2 180 240)">{poster}</g>' + heading(470, 78, "THE BOUNTY") + text(470, 126, note, 17, MUTE)
    for i, (value, label) in enumerate(stats):
        x, y = 470 + i % 3 * 236, 206 + i // 3 * 100
        body += text(x, y, value, 62, LIME if i == 0 else INK, "b") + text(x, y + 26, label, 15.5, MUTE)
    body += hours(470, 372, 690, 76, 14) + text(470, 505, clock, 15.5, MUTE)
    save("wanted.svg", 1200, 532, "Bounty poster and GitHub numbers", body)


def swords(small):
    css = "@keyframes cut{0%,60%{transform:translateX(0);opacity:0}64%{opacity:.9}84%,100%{transform:translateX(900px);opacity:0}}.cut{animation:cut 8s ease-in infinite}"
    glint = lambda i, y: (f'<ellipse class="cut" style="animation-delay:{i * .35}s" cx="270" cy="{y}" rx="52" ry="3.5" fill="#fff" opacity="0"/>')
    if small:
        body = heading(34, 74, "THREE-SWORD STYLE", 58)
        for i, (name, skills) in enumerate(SWORDS):
            y = 128 + i * 214
            body += image(f"sword-{i + 1}.webp", 24, y, 592, 59) + text(34, y + 104, name, 42, LIME, "b", 'letter-spacing="1"')
            body += text(34, y + 138, ", ".join(skills[:4]), 23) + text(34, y + 168, ", ".join(skills[4:]), 23)
        return save("swords-small.svg", 640, 770, "Skills: frontend, backend, data and tools", body)
    body = heading(46, 78, "THREE-SWORD STYLE")
    for i, (name, skills) in enumerate(SWORDS):
        y = 122 + i * 138
        body += image(f"sword-{i + 1}.webp", 40, y, 760, 76) + glint(i, y + 40)
        body += text(836, y + 38, name, 38, LIME, "b", 'letter-spacing="1"')
        body += text(836, y + 66, ", ".join(skills[:4]), 15.5) + text(836, y + 89, ", ".join(skills[4:]), 15.5)
    save("swords.svg", 1200, 540, "Skills: frontend, backend, data and tools", body, css)


def keyboard(data, days, small):
    cuts, busiest = levels(days)
    weeks = data["weeks"][-26:] if small else data["weeks"]
    pitch, cap = (21.6, 18.6) if small else (20.9, 17.9)
    w, h = (640, 590) if small else (1200, 486)
    left, top = (w - pitch * len(weeks)) / 2, 312 if small else 232
    lip = top - 66
    css = "@keyframes glow{50%{opacity:.62}}" + "".join(f".c{i}{{animation:glow 4.5s ease-in-out {i * .09:.2f}s infinite}}" for i in range(len(weeks)))
    css += "@keyframes nap{50%{transform:translateY(-3px)}}.goat{animation:nap 4s ease-in-out infinite}"
    board = (f'<rect x="{left - 26:.0f}" y="{lip}" width="{pitch * len(weeks) + 52:.0f}" height="{pitch * 7 + 116:.0f}" rx="20" fill="#C6CDDD"/>'
             f'<rect x="{left - 22:.0f}" y="{lip}" width="{pitch * len(weeks) + 44:.0f}" height="{pitch * 7 + 106:.0f}" rx="17" fill="#EEF2EE"/>'
             f'<rect x="{left - 8:.0f}" y="{top - 9}" width="{pitch * len(weeks) + 13:.0f}" height="{pitch * 7 + 15:.0f}" rx="8" fill="#050906"/>')
    month = None
    for i, week in enumerate(weeks):
        for date, count, weekday in week:
            x, y = left + i * pitch, top + weekday * pitch
            level = 0 if not count else 1 + sum(count >= c for c in cuts)
            blossom = date in busiest
            color = PINK if blossom else KEYS[level]
            shade = f'<rect x="{x:.1f}" y="{y:.1f}" width="{cap}" height="{cap}" rx="4" fill="{color}"/><rect x="{x + 2.4:.1f}" y="{y + 1.4:.1f}" width="{cap - 4.8:.1f}" height="{cap - 6:.1f}" rx="2.6" fill="#fff" opacity="{.05 if not level else .2}"/>'
            if blossom:
                cx, cy = x + cap / 2, y + cap / 2
                shade += "".join(f'<circle cx="{cx + 3.5 * math.cos(a):.1f}" cy="{cy + 3.5 * math.sin(a):.1f}" r="2.7" fill="#fff"/>' for a in (k * math.tau / 5 - math.pi / 2 for k in range(5))) + f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.5" fill="#E0416A"/>'
            board += f'<g class="c{i}">{shade}</g>' if level and not blossom else shade
        first = week[0][0]
        if first[5:7] != month and int(first[8:]) <= 7 and i < len(weeks) - 1:
            month = first[5:7]
            board += text(f"{left + i * pitch:.0f}", f"{top + pitch * 7 + 27:.0f}", datetime.date.fromisoformat(first).strftime("%b"), 19 if small else 15, "#3C4A41", "m s")
    board += (f'<circle cx="{left + 16:.0f}" cy="{lip + 30}" r="19" fill="#A9B2C4"/><circle cx="{left + 16:.0f}" cy="{lip + 28}" r="16" fill="#E3E7EE"/><path d="M{left + 16:.0f} {lip + 16}v9" stroke="{NEON}" stroke-width="3.5" stroke-linecap="round"/>'
              + text(f"{left + 50:.0f}", lip + 38, "JUNN4423", 24, "#5A6B60", "b", 'letter-spacing="3"'))
    legend = lambda x, y, size: text(x, y, "less", size, MUTE) + "".join(
        f'<rect x="{x + size * 2.9 + i * (size + 5):.0f}" y="{y - size * .85:.0f}" width="{size}" height="{size}" rx="3" fill="{c}"/>' for i, c in enumerate(KEYS)) + text(f"{x + size * 3.2 + 5 * (size + 5):.0f}", y, "more", size, MUTE)
    if small:
        body = heading(34, 74, "KEYBOARD AFTER DARK", 54) + text(34, 128, "The last 26 weeks. One key is one day,", 21, MUTE) + text(34, 156, "blossoms are the 5 busiest of the year.", 21, MUTE)
        body += board + f'<g class="goat">{image("goat.webp", 326, lip - 80, 286, 111)}</g>' + legend(34, 566, 21)
        return save("keyboard-small.svg", w, h, f"{data['year']:,} contributions in 12 months, one key per day", body, css)
    body = heading(46, 78, "KEYBOARD AFTER DARK") + text(46, 126, f"{data['year']:,} contributions in 12 months. One key is one day, blossoms the 5 busiest.", 16, MUTE)
    body += board + f'<g class="goat">{image("goat.webp", 846, lip - 84, 300, 117)}</g>' + legend(948, 464, 15)
    save("keyboard.svg", w, h, f"{data['year']:,} contributions in 12 months, one key per day", body, css)


def cube(cx, cy, s, colors):
    """A 3x3x3 cube seen from a corner; `colors` fills its 27 visible stickers, top face first."""
    ex, ey = (s * .866, s * .5), (-s * .866, s * .5)
    down, out = (0, s), ""
    faces = [((cx, cy - 3 * s), ex, ey), ((cx - 3 * s * .866, cy - 1.5 * s), (s * .866, s * .5), down), ((cx, cy), (s * .866, -s * .5), down)]
    for f, (o, u, v) in enumerate(faces):
        for r in range(3):
            for c in range(3):
                pts = [(o[0] + u[0] * (c + a) + v[0] * (r + b), o[1] + u[1] * (c + a) + v[1] * (r + b)) for a, b in ((.06, .06), (.94, .06), (.94, .94), (.06, .94))]
                out += f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{colors[f * 9 + r * 3 + c]}" stroke="{colors[f * 9 + r * 3 + c]}" stroke-width="3" stroke-linejoin="round" opacity="{(1, .82, .66)[f]}"/>'
    hull = [(cx, cy - 3 * s), (cx + 2.598 * s, cy - 1.5 * s), (cx + 2.598 * s, cy + 1.5 * s), (cx, cy + 3 * s), (cx - 2.598 * s, cy + 1.5 * s), (cx - 2.598 * s, cy - 1.5 * s)]
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in hull)}" fill="#020403" stroke="#020403" stroke-width="10" stroke-linejoin="round"/>' + out


def shares(languages):
    total = sum(size for _, size in languages) or 1
    top = [(name, size / total) for name, size in languages[:5]]
    return top + [("Other", max(0, 1 - sum(s for _, s in top)))]


def stickers(parts, count=27):
    """Largest-remainder split, so the stickers add up to exactly `count`."""
    raw = [share * count for _, share in parts]
    n = [int(r) for r in raw]
    for i in sorted(range(len(raw)), key=lambda i: n[i] - raw[i])[:count - sum(n)]:
        n[i] += 1
    return n


def charts(data, days, small):
    parts = shares(data["languages"])
    fallback = iter(["#8CF5C6", "#C9FF6B", "#41E06B", "#FFC2CE", "#1F9E5A"])
    tint = {name: LANG.get(name) or next(fallback) for name, _ in parts}
    fill = [tint[name] for (name, _), n in zip(parts, stickers(parts)) for _ in range(n)]
    random.Random(44).shuffle(fill)
    month = days[-31:]
    peak = max(c for _, c, _ in month) or 1

    def area(x, y, w, h, size):
        pts = [(x + i * w / (len(month) - 1), y + h - c / peak * h) for i, (_, c, _) in enumerate(month)]
        line = "L".join(f"{a:.1f} {b:.1f}" for a, b in pts)
        i = max(range(len(month)), key=lambda i: month[i][1])
        anchor = "end" if i > len(month) * .7 else "start"
        day = lambda d: datetime.date.fromisoformat(d).strftime("%-d %b")
        return (f'<defs><linearGradient id="a" x2="0" y2="1"><stop stop-color="{NEON}" stop-opacity=".55"/><stop offset="1" stop-color="{NEON}" stop-opacity="0"/></linearGradient></defs>'
                f'<path d="M{x} {y + h}L{line}L{x + w} {y + h}Z" fill="url(#a)"/><path d="M{line}" fill="none" stroke="{LIME}" stroke-width="3" stroke-linejoin="round"/>'
                f'<circle cx="{pts[i][0]:.1f}" cy="{pts[i][1]:.1f}" r="6" fill="{PINK}"/>'
                + text(f"{pts[i][0] + (-14 if anchor == 'end' else 14):.0f}", f"{pts[i][1] + size * .4:.0f}", f"{month[i][1]} on {day(month[i][0])}", size, PINK, "m s", f'text-anchor="{anchor}"')
                + text(x, y + h + size * 1.7, day(month[0][0]), size, MUTE) + text(x + w, y + h + size * 1.7, day(month[-1][0]), size, MUTE, "m", 'text-anchor="end"'))

    def legend(x, y, gap, size, edge):
        return "".join(
            f'<rect x="{x}" y="{y + i * gap - size * .82:.0f}" width="{size}" height="{size}" rx="4" fill="{tint[name]}"/>' + text(x + size * 1.6, y + i * gap, name, size)
            + text(edge, y + i * gap, f"{share * 100:.0f}%", size, INK, "m s", 'text-anchor="end"') for i, (name, share) in enumerate(parts))

    total = sum(c for _, c, _ in month)
    if small:
        body = heading(34, 74, "LANGUAGE CUBE", 58) + cube(166, 254, 44, fill) + legend(328, 166, 41, 23, 606)
        body += heading(34, 482, "LAST 31 DAYS", 58) + text(34, 536, f"{total:,} contributions", 22, MUTE) + area(34, 580, 572, 170, 22)
        return save("charts-small.svg", 640, 820, "Languages in public repositories and contributions in the last 31 days", body)
    body = heading(46, 78, "LANGUAGE CUBE") + cube(174, 266, 42, fill) + legend(330, 178, 36, 18, 566)
    body += heading(650, 78, "LAST 31 DAYS") + text(650, 126, f"{total:,} contributions", 17, MUTE) + area(650, 164, 504, 190, 16)
    save("charts.svg", 1200, 432, "Languages in public repositories and contributions in the last 31 days", body)


def repos(data):
    rows = []
    for i, repo in enumerate(data["pinned"]):
        name, about = repo["name"], ABOUT.get(repo["name"], "")
        facts = ", ".join(x for x in (repo["language"], f"{repo['commits']} commit{'s' if repo['commits'] != 1 else ''}", f"{repo['stars']} stars" if repo["stars"] else "") if x)
        color = LANG.get(repo["language"], NEON)
        size = min(42, 1010 / max(1, len(name)))
        body = (f'<path d="M0 18A18 18 0 0 1 18 0H34L14 160H18A18 18 0 0 1 0 142Z" fill="{color}"/>'
                + text(50, 58, name, f"{size:.1f}", INK, "b", 'letter-spacing=".5"') + text(50, 95, about, 20, "#C6DCC9") + text(50, 131, facts, 19, MUTE))
        save(f"repo-{i + 1}.svg", 590, 160, f"{name}. {about}. {facts}", body, bg=PANEL)
        tiny = (f'<path d="M0 18A18 18 0 0 1 18 0H26L14 130H18A18 18 0 0 1 0 112Z" fill="{color}"/>' + text(36, 48, name, f"{min(33, 490 / max(1, len(name))):.1f}", INK, "b")
                + "".join(text(36, 80 + 28 * j, line, 20, MUTE if j else "#C6DCC9") for j, line in enumerate(facts.split(", ")[:2])))
        save(f"repo-{i + 1}-small.svg", 300, 130, f"{name}. {about}. {facts}", tiny, bg=PANEL)
        rows.append(f'<a href="{escape(repo["url"]) if "url" in repo else f"https://github.com/Junn4423/{name}"}"><picture><source media="(max-width: 640px)" srcset="assets/repo-{i + 1}-small.svg" /><img src="assets/repo-{i + 1}.svg" width="49%" alt="{escape(name)}. {escape(about or facts)}" /></picture></a>')
    readme = ROOT / "README.md"
    if readme.exists():
        block = "\n".join(f'<p align="center">\n  {"".join(chr(10) + "  " + r if j else r for j, r in enumerate(rows[k:k + 2]))}\n</p>' for k in range(0, len(rows), 2))
        readme.write_text(re.sub(r"(<!-- repos -->\n).*?(\n<!-- /repos -->)", lambda m: m[1] + block + m[2], readme.read_text(), flags=re.S))


def keycap(x, y, w, h, lines, size, top="#EAF3E4", side="#A9BBA6", ink=DARK):
    body = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{side}"/><rect x="{x + 9}" y="{y + 5}" width="{w - 18}" height="{h - 24}" rx="11" fill="{top}"/>'
    start = y + 5 + (h - 24) / 2 - (len(lines) - 1) * size * .5 + size * .34
    return body + "".join(text(x + w / 2, f"{start + i * size:.0f}", line, size, ink, "b", 'text-anchor="middle" letter-spacing=".5"') for i, line in enumerate(lines))


def certificates(small):
    caps = [["BUILT", "WITH LOVE"], ["POWERED", "BY COFFEE"], ["CTRL C", "CTRL V"], ["NOT A BUG,", "A FEATURE"], ["WORKS ON", "MY MACHINE"], ["APPROVED", "BY MY MOM"]]
    tone = [{}, dict(top="#8FC79A", side="#4E8A5C"), dict(top="#1C3325", side="#0F1D15", ink=LIME), dict(top="#FFC4CF", side="#CF8496"), dict(top="#8FC79A", side="#4E8A5C"), {}]
    if small:
        body = heading(34, 74, "LEGIT CERTIFICATES", 58)
        for i, lines in enumerate(caps):
            body += f'<rect x="{42 + i % 2 * 286}" y="{140 + i // 2 * 158}" width="270" height="140" rx="16" fill="{NEON}" opacity=".5"/>' + keycap(34 + i % 2 * 294, 122 + i // 2 * 158, 278, 146, lines, 42, **tone[i])
        return save("certificates-small.svg", 640, 624, "Joke certificates on keycaps", body)
    body = heading(46, 78, "LEGIT CERTIFICATES")
    for i, lines in enumerate(caps):
        x = 46 + i * 187
        body += f'<rect x="{x + 6}" y="140" width="161" height="124" rx="16" fill="{NEON}" opacity=".5"/>' + keycap(x, 122, 173, 134, lines, 27, **tone[i])
    save("certificates.svg", 1200, 300, "Joke certificates on keycaps", body)


def links():
    for name in ("Facebook", "Instagram", "LinkedIn", "Covasol"):
        body = keycap(0, 0, 210, 70, [name], 29, top="#1D6B35", side="#0E3D1D", ink="#FFFFFF")
        save(f"link-{name.lower()}.svg", 210, 70, name, body, bg=None)


def ending(small):
    w, h = (640, 610) if small else (1200, 400)
    css, fall = petals(w, h, 9, 9)
    size, sub, x, y = (46, 21, 320, 548) if small else (42, 18, 850, 176)
    body = (f'<defs><clipPath id="r"><rect width="{w}" height="{h}" rx="18"/></clipPath></defs><g clip-path="url(#r)">'
            + (image("nap.webp", 0, 0, 1440, 480) if small else image("nap.webp", 0, 0, 1200, 400))
            + text(x, y, "TOOK A WRONG TURN AT MAIN.", size, INK, "b", 'text-anchor="middle" letter-spacing="1"')
            + text(x, y + 36, "If it works on my machine, ship the machine.", sub, "#CDE9CF", "m", 'text-anchor="middle"') + fall + "</g>")
    save("ending-small.svg" if small else "ending.svg", w, h, "The swordsman and the goat asleep under a cherry tree. Took a wrong turn at main.", body, css)


def main():
    data = json.loads(pathlib.Path(sys.argv[1]).read_text())
    days = [day for week in data["weeks"] for day in week]
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    assert streaks([["a", 1, 0], ["b", 1, 0], ["c", 0, 0], ["d", 2, 0], [today, 0, 0]], today) == (1, 2)
    assert sum(stickers(shares(data["languages"]))) == 27
    repos(data), links()
    for small in (False, True):
        hero(small), ending(small), wanted(data, days, today, small), swords(small), keyboard(data, days, small), charts(data, days, small), certificates(small)


if __name__ == "__main__":
    main()
