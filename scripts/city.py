"""Render weekly contributions as a small city with cars and a legend (stdlib + gh CLI only)."""
import datetime, json, random, subprocess, sys

user, out = sys.argv[1], sys.argv[2]
q = 'query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{contributionCount date}}}}}}'
raw = subprocess.run(["gh", "api", "graphql", "-f", f"query={q}", "-f", f"u={user}"],
                     check=True, capture_output=True, text=True).stdout
weeks = json.loads(raw)["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
weeks = weeks[-52:]  # 52 weeks = 4 rows x 13
counts = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
# street name = ISO calendar week of the block (Monday of that week)
kw = [datetime.date.fromisoformat(w["contributionDays"][-1]["date"]).isocalendar()[1] for w in weeks]

COLS, ROWS, B, R, M = 13, 4, 40, 12, 14          # columns, rows, block size, road width, margin
P = B + R
LEG = 46                                          # legend strip height
W, H = M * 2 + COLS * P - R, M * 2 + ROWS * P - R + LEG
TIERS = [(0, "0"), (1, "1–4"), (2, "5–14"), (3, "15–29"), (4, "30+")]
def tier(n): return 0 if n == 0 else 1 if n < 5 else 2 if n < 15 else 3 if n < 30 else 4
BUILD = ["#4b7ea8", "#c97a4e", "#9aa7b4", "#b5533c", "#e8dcc0"]
rnd = random.Random(7)                            # fixed seed: stable picture between runs

def block(x, y, t, rnd):
    if t == 0:
        return (f'<rect x="{x}" y="{y}" width="{B}" height="{B}" rx="4" fill="#6a9f4f"/>'
                f'<circle cx="{x + 12}" cy="{y + 14}" r="4" fill="#3f6b2f"/><circle cx="{x + 28}" cy="{y + 27}" r="4" fill="#3f6b2f"/>')
    s = [f'<rect x="{x}" y="{y}" width="{B}" height="{B}" rx="4" fill="#d6c7a8"/>']
    for cx, cy in [(4, 4), (22, 22), (22, 4), (4, 22)][:t]:
        s.append(f'<rect x="{x + cx}" y="{y + cy}" width="14" height="14" rx="2" fill="{rnd.choice(BUILD)}"/>')
    return "".join(s)

def car(path, dur, begin, color):
    return (f'<rect width="8" height="4.4" x="-4" y="-2.2" rx="1.5" fill="{color}">'
            f'<animateMotion path="{path}" dur="{dur}s" begin="-{begin}s" repeatCount="indefinite"/></rect>')

s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI, Arial, sans-serif">',
     f'<rect width="{W}" height="{H}" rx="12" fill="#3b3f46"/>']
for i, n in enumerate(counts):
    s.append(block(M + (i % COLS) * P, M + (i // COLS) * P, tier(n), rnd))

for i, n in enumerate(kw):  # week number printed on the road above each block
    s.append(f'<text x="{M + (i % COLS) * P + B / 2}" y="{M + (i // COLS) * P - 3}" fill="#cbd5e1" fill-opacity=".85" font-size="8" text-anchor="middle">KW{n}</text>')

CARS = ["#facc15", "#ef4444", "#f8fafc", "#38bdf8", "#fb923c"]
for r in range(ROWS + 1):                         # horizontal streets
    y = M + r * P - R / 2
    for k in range(2):
        a, b = (M - 8, W - M + 8)[::1 if (r + k) % 2 else -1]
        dur = rnd.randint(10, 16)
        s.append(car(f"M{a} {y}H{b}", dur, rnd.randint(0, dur), rnd.choice(CARS)))
for c in range(0, COLS + 1, 3):                   # every 3rd vertical street
    x = M + c * P - R / 2
    a, b = (M - 8, M * 2 + ROWS * P - R - M + 8)[::1 if c % 2 else -1]
    dur = rnd.randint(8, 12)
    s.append(car(f"M{x} {a}V{b}", dur, rnd.randint(0, dur), rnd.choice(CARS)))

ly = H - LEG + 8                                  # legend
s.append(f'<text x="{M}" y="{ly + 14}" fill="#e2e8f0" font-size="12" font-weight="600">Commits pro Woche:</text>')
x = M + 128
for t, label in TIERS:
    s.append(block(x, ly, t, random.Random(t)).replace(f'width="{B}"', 'width="22"').replace(f'height="{B}"', 'height="22"')
             if t == 0 else f'<rect x="{x}" y="{ly}" width="22" height="22" rx="3" fill="#d6c7a8"/>'
             + "".join(f'<rect x="{x + dx}" y="{ly + dy}" width="8" height="8" rx="1" fill="{BUILD[(i + t) % 5]}"/>'
                       for i, (dx, dy) in enumerate([(2, 2), (12, 12), (12, 2), (2, 12)][:t])))
    if t == 0:  # smaller park legend swatch needs its own trees
        s[-1] = (f'<rect x="{x}" y="{ly}" width="22" height="22" rx="3" fill="#6a9f4f"/>'
                 f'<circle cx="{x + 7}" cy="{ly + 8}" r="2.4" fill="#3f6b2f"/><circle cx="{x + 15}" cy="{ly + 15}" r="2.4" fill="#3f6b2f"/>')
    s.append(f'<text x="{x + 28}" y="{ly + 15}" fill="#e2e8f0" font-size="12">{label}</text>')
    x += 28 + 8 * len(label) + 22
s.append(f'<rect x="{x}" y="{ly + 8}" width="14" height="7" rx="2" fill="#facc15"/>'
         f'<text x="{x + 20}" y="{ly + 15}" fill="#e2e8f0" font-size="12">Autos = Verkehr</text>')
s.append("</svg>")
open(out, "w", encoding="utf-8").write("\n".join(s))
