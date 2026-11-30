"""Render the contribution calendar as a small city with cars (stdlib + gh CLI only)."""
import json, random, subprocess, sys

user = sys.argv[1]
out = sys.argv[2]
q = 'query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{contributionCount weekday}}}}}}'
raw = subprocess.run(["gh", "api", "graphql", "-f", f"query={q}", "-f", f"u={user}"],
                     check=True, capture_output=True, text=True).stdout
weeks = json.loads(raw)["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]

P, B, M = 22, 16, 12          # pitch, block size, margin (road = P-B)
W, H = M * 2 + len(weeks) * P - (P - B), M * 2 + 7 * P - (P - B)
rnd = random.Random(7)         # fixed seed: stable picture between runs
BUILD = ["#4b7ea8", "#c97a4e", "#9aa7b4", "#b5533c", "#e8dcc0"]

s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
     f'<rect width="{W}" height="{H}" rx="12" fill="#3b3f46"/>']
for wi, w in enumerate(weeks):
    for d in w["contributionDays"]:
        x, y, n = M + wi * P, M + d["weekday"] * P, d["contributionCount"]
        s.append(f'<rect x="{x}" y="{y}" width="{B}" height="{B}" rx="2" fill="{"#6a9f4f" if n == 0 else "#d6c7a8"}"/>')
        if n == 0:
            s.append(f'<circle cx="{x + 5}" cy="{y + 6}" r="2.2" fill="#3f6b2f"/><circle cx="{x + 11}" cy="{y + 11}" r="2.2" fill="#3f6b2f"/>')
            continue
        k = min(4, 1 + n // 3)  # more commits -> more buildings
        cells = [(0, 0), (8, 8), (8, 0), (0, 8)][:k]
        sz = 8 if k > 1 else 12
        for cx, cy in cells:
            o = 0 if k > 1 else 2
            s.append(f'<rect x="{x + cx + o}" y="{y + cy + o}" width="{sz - (1 if k > 1 else 0)}" height="{sz - (1 if k > 1 else 0)}" rx="1" fill="{rnd.choice(BUILD)}"/>')

def car(path, dur, begin, color):
    return (f'<rect width="6" height="3.4" x="-3" y="-1.7" rx="1.2" fill="{color}">'
            f'<animateMotion path="{path}" dur="{dur}s" begin="-{begin}s" repeatCount="indefinite"/></rect>')

CARS = ["#facc15", "#ef4444", "#f8fafc", "#38bdf8", "#fb923c"]
for r in range(8):  # horizontal streets
    y = M + r * P - (P - B) / 2
    for i in range(3):
        a, b = (M - 6, W - M + 6)[::1 if (r + i) % 2 else -1]
        dur = rnd.randint(9, 16)
        s.append(car(f"M{a} {y}H{b}", dur, rnd.randint(0, dur), rnd.choice(CARS)))
for c in range(0, len(weeks) + 1, 4):  # every 4th vertical street
    x = M + c * P - (P - B) / 2
    a, b = (M - 6, H - M + 6)[::1 if c % 8 else -1]
    dur = rnd.randint(8, 12)
    s.append(car(f"M{x} {a}V{b}", dur, rnd.randint(0, dur), rnd.choice(CARS)))
s.append("</svg>")
open(out, "w", encoding="utf-8").write("\n".join(s))
