#!/usr/bin/env python3
"""Draws Simi's GitHub profile cards (SVG) from her real GitHub contributions
and the public numbers on simibharaj.me. Re-run daily; it only reads public pages.
Usage: python3 render_cards.py [out_dir]"""
import base64, json, re, sys, urllib.request, datetime as dt, os
from collections import OrderedDict

OUT = sys.argv[1] if len(sys.argv) > 1 else "cards"
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)
SINCE = dt.date(2026, 10, 1)
INK, PINK, LIME, TINT, SOFT, PAPER = "#141414", "#ff4f9a", "#c6f432", "#f6f5f3", "#5d5a55", "#ffffff"
PINKS = ["#fbe3ee", "#ffc2dc", "#ff8fbf", "#ff4f9a", "#d81b72"]  # level 0..4

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=30).read().decode()

def b64(path):
    return base64.b64encode(open(os.path.join(HERE, path), "rb").read()).decode()

FONTS = {"Anton": "fonts/Anton-400.sub.woff2", "Inter Tight": "fonts/InterTight-400.sub.woff2",
         "JetBrains Mono": "fonts/JetBrainsMono-500.sub.woff2"}
def style(*fams):
    css = "".join(f"@font-face{{font-family:'{f}';src:url(data:font/woff2;base64,{b64(FONTS[f])}) format('woff2');font-weight:100 900}}" for f in fams)
    return f"<style>{css}.a{{font-family:Anton,Impact,sans-serif}}.i{{font-family:'Inter Tight',Helvetica,Arial,sans-serif}}.m{{font-family:'JetBrains Mono',Menlo,monospace}}</style>"

def svg(w, h, body, fams=("Anton", "Inter Tight", "JetBrains Mono"), label=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{label}">{style(*fams)}{body}</svg>')

def agent_tag(x, y, w, h, tag, color, delay=0):
    """Outlined box with corner handles and a label, like the agents on simibharaj.me."""
    hs = "".join(f'<rect x="{cx-3}" y="{cy-3}" width="6" height="6" fill="#fff" stroke="{color}" stroke-width="1.2"/>'
                 for cx, cy in [(x, y), (x+w, y), (x, y+h), (x+w, y+h)])
    tw = 10 + len(tag) * 5.9
    return (f'<g opacity="0"><animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.08;.85;1" dur="7s" begin="{delay}s" repeatCount="indefinite"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" fill-opacity=".06" stroke="{color}" stroke-width="1.5"/>{hs}'
            f'<rect x="{x}" y="{y-20}" width="{tw}" height="18" rx="4" fill="{color}"/>'
            f'<text x="{x+5}" y="{y-7}" class="i" font-size="11" font-weight="600" fill="#fff">{tag}</text></g>')

# ---------- data ----------
h = get("https://github.com/users/simibharaj/contributions")
ids = {i: d for d, i, l in re.findall(r'data-date="([0-9-]+)" id="(contribution-day-component-[0-9-]+)" data-level="([0-9])"', h)}
level = {d: int(l) for d, i, l in re.findall(r'data-date="([0-9-]+)" id="(contribution-day-component-[0-9-]+)" data-level="([0-9])"', h)}
count = {}
for fr, txt in re.findall(r'for="(contribution-day-component-[0-9-]+)"[^>]*>([^<]*)', h):
    m = re.match(r"(\d+) contribution", txt)
    count[ids[fr]] = int(m.group(1)) if m else 0
days = [d for d in sorted(count) if dt.date.fromisoformat(d) >= SINCE]
total = sum(count[d] for d in days)
active = sum(1 for d in days if count[d])
busiest = max(count[d] for d in days)
best = cur = 0
for d in days:
    cur = cur + 1 if count[d] else 0
    best = max(best, cur)
site = json.loads(get("https://simibharaj.me/data/site.json"))["counts"]
live = json.loads(get("https://simibharaj.me/data/live.json"))
editions = len(live.get("editions_live", []))
today = dt.date.fromisoformat(days[-1])
STATS = dict(total=total, active=active, days=len(days), busiest=busiest, best=best, builds=site["builds"],
             agents=site["agents"], subs=site["subs"], editions=editions, updated=str(today))

# ---------- cards ----------
W = 840
def hero():
    photo = base64.b64encode(open(os.path.join(HERE, "photo.jpg"), "rb").read()).decode()
    b = (f'<rect width="{W}" height="380" rx="28" fill="{TINT}"/>'
         f'<rect x="44" y="44" width="270" height="290" rx="22" fill="{PINK}"/>'
         f'<clipPath id="p"><rect x="32" y="32" width="270" height="290" rx="22"/></clipPath>'
         f'<image href="data:image/jpeg;base64,{photo}" x="22" y="32" width="290" height="290" preserveAspectRatio="xMidYMid slice" clip-path="url(#p)"/>'
         f'<text x="350" y="148" class="a" font-size="112" fill="{INK}" letter-spacing="1">SIMI</text>'
         f'<text x="350" y="262" class="a" font-size="112" fill="{INK}" letter-spacing="1">BHARAJ</text>'
         f'<text x="352" y="300" class="i" font-size="19" fill="{INK}">Forward Deployed Engineer.</text>'
         f'<text x="352" y="326" class="i" font-size="19" fill="{INK}">Making intelligence operational.</text>'
         f'<text x="{W-44}" y="326" class="m" font-size="13" fill="{PINK}" text-anchor="end">simibharaj.me ↗</text>'
         + agent_tag(342, 52, 340, 222, "agent-001 · layout", PINK, 0)
         + agent_tag(342, 282, 300, 54, "agent-004 · copy", "#f59e0b", 2.3)
         + agent_tag(28, 28, 278, 298, "agent-006 · qa", "#22a06b", 4.6))
    # blinking cursor after BHARAJ
    b += f'<rect x="684" y="172" width="8" height="92" fill="{PINK}"><animate attributeName="opacity" values="1;0;1" dur="1.1s" repeatCount="indefinite"/></rect>'
    return svg(W, 380, b, label="Simi Bharaj. Forward Deployed Engineer. Making intelligence operational.")

def heatmap():
    """Daily pulse: one capsule per day since SINCE, mirrored like a sound wave."""
    act = [d for d in days if count[d]]
    n = len(act); mx = max(count[d] for d in act) or 1
    left, right = 44, W - 44
    step = (right - left) / n; cw = max(4, step * 0.62)
    mid, amp = 205, 92
    b = f'<rect x="0" y="8" width="{W}" height="344" rx="28" fill="{TINT}"/>'
    b += f'<text x="44" y="70" class="a" font-size="40" fill="{INK}">THE <tspan fill="{PINK}">PULSE</tspan></text>'
    b += f'<text x="{W-44}" y="66" class="m" font-size="12" fill="{SOFT}" text-anchor="end" letter-spacing="1">ONE LINE PER SHIP DAY · LIVE</text>'
    for k, d in enumerate(act):
        v = count[d]
        hh = 6 if v == 0 else 14 + (2 * amp - 14) * (v / mx) ** 0.5
        x = left + k * step + (step - cw) / 2
        col = "#dcd8d3" if v == 0 else PINKS[max(1, level.get(d, 1))]
        b += (f'<rect x="{x:.1f}" y="{mid-hh/2:.1f}" width="{cw:.1f}" height="{hh:.1f}" rx="{cw/2:.1f}" fill="{col}">'
              f'<animate attributeName="height" from="0" to="{hh:.1f}" dur=".7s" begin="{k*0.025:.2f}s" fill="freeze"/>'
              f'<animate attributeName="y" from="{mid}" to="{mid-hh/2:.1f}" dur=".7s" begin="{k*0.025:.2f}s" fill="freeze"/></rect>')
    lx = left + (n - 1) * step + step / 2
    b += f'<circle cx="{lx:.1f}" cy="{mid-amp-14}" r="4" fill="{PINK}"><animate attributeName="opacity" values="1;.2;1" dur="1.4s" repeatCount="indefinite"/></circle>'
    b += f'<text x="{lx-10:.1f}" y="{mid-amp-10}" class="m" font-size="11" fill="{PINK}" text-anchor="end">latest</text>'
    return svg(W, 360, b, label="Daily activity since Oct 1, 2026, drawn as a pulse, refreshed daily")

def activity():
    run, pts = 0, []
    for d in days:
        run += count[d]; pts.append(run)
    b = f'<rect x="0" y="8" width="{W}" height="326" rx="28" fill="{TINT}"/>'
    b += f'<text x="44" y="62" class="m" font-size="12" fill="{SOFT}" letter-spacing="1">ON GITHUB SINCE OCT 1, 2026</text>'
    b += f'<text x="44" y="122" class="a" font-size="58" fill="{INK}">{total:,} <tspan fill="{PINK}">CONTRIBUTIONS</tspan></text>'
    x0, x1, base, top = 44, 540, 290, 150
    xy = [(x0 + (x1 - x0) * k / (len(pts) - 1), base - (base - top) * v / pts[-1]) for k, v in enumerate(pts)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in xy)
    b += f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PINK}" stop-opacity=".35"/><stop offset="1" stop-color="{PINK}" stop-opacity="0"/></linearGradient></defs>'
    b += f'<polygon points="{x0},{base} {line} {x1},{base}" fill="url(#g)"/>'
    b += f'<polyline points="{line}" fill="none" stroke="{PINK}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="2000" stroke-dashoffset="2000"><animate attributeName="stroke-dashoffset" to="0" dur="2s" fill="freeze"/></polyline>'
    b += f'<circle cx="{xy[-1][0]:.1f}" cy="{xy[-1][1]:.1f}" r="7" fill="{PINK}" stroke="#fff" stroke-width="3"/>'
    b += f'<text x="{x0}" y="{base+22}" class="m" font-size="11" fill="{SOFT}">Oct</text><text x="{x1}" y="{base+22}" class="m" font-size="11" fill="{SOFT}" text-anchor="end">now</text>'
    sx = 600
    rows = [(f"{best}", "days", "longest streak"), (f"{len(live['github']['repos'])}", "", "public repos"), (f"{busiest}", "", "on the busiest day")]
    for k, (n, unit, cap) in enumerate(rows):
        y = 168 + k * 58
        b += f'<text x="{sx}" y="{y}" class="a" font-size="34" fill="{INK}">{n} <tspan class="i" font-size="18" fill="{SOFT}">{unit}</tspan></text>'
        b += f'<text x="{sx}" y="{y+20}" class="i" font-size="13" fill="{SOFT}">{cap}</text>'
        if k < 2: b += f'<line x1="{sx}" x2="{W-44}" y1="{y+34}" y2="{y+34}" stroke="#dcd8d3"/>'
    return svg(W, 340, b, label=f"{total} contributions since Oct 1, 2026, by week, with longest streak and busiest day")

def block(name, color, fg, kicker, big, line1, line2):
    w, h = 280, 230
    b = f'<rect x="6" y="6" width="{w-12}" height="{h-12}" rx="24" fill="{color}"/>'
    b += f'<text x="30" y="46" class="m" font-size="12" fill="{fg}" letter-spacing="1.5" opacity=".9">{kicker}</text>'
    b += f'<text x="{w-30}" y="46" class="i" font-size="16" fill="{fg}" text-anchor="end">→</text>'
    b += f'<text x="30" y="132" class="a" font-size="46" fill="{fg}">{big}</text>'
    b += f'<text x="30" y="172" class="i" font-size="14" fill="{fg}">{line1}</text>'
    b += f'<text x="30" y="192" class="i" font-size="14" fill="{fg}">{line2}</text>'
    open(f"{OUT}/{name}.svg", "w").write(svg(w, h, b, label=f"{kicker}: {big}"))

def title(text, accent):
    b = f'<text x="10" y="62" class="a" font-size="40" fill="{INK}">{text} <tspan fill="{PINK}">{accent}</tspan></text>'
    return svg(W, 84, b, fams=("Anton",), label=f"{text} {accent}")

def repo(name, color, desc1, desc2, lang):
    w, h = 280, 190
    b = f'<rect x="6" y="6" width="{w-12}" height="{h-12}" rx="22" fill="{TINT}"/>'
    b += f'<rect x="28" y="34" width="10" height="10" rx="2" fill="{color}"/>'
    nm = name if len(name) <= 24 else name[:23] + "…"
    b += f'<text x="46" y="44" class="i" font-size="15" font-weight="700" fill="{INK}">{nm}</text>'
    b += f'<text x="28" y="86" class="i" font-size="14" fill="{SOFT}">{desc1}</text>'
    b += f'<text x="28" y="106" class="i" font-size="14" fill="{SOFT}">{desc2}</text>'
    b += f'<text x="28" y="156" class="m" font-size="11" fill="{INK}">{lang}</text>'
    open(f"{OUT}/repo-{name}.svg", "w").write(svg(w, h, b, label=name))

open(f"{OUT}/hero.svg", "w").write(hero())
open(f"{OUT}/heatmap.svg", "w").write(heatmap())
open(f"{OUT}/activity.svg", "w").write(activity())
block("build", PINK, "#fff", "BUILD", f"{STATS['builds']} BUILDS", "AI agents, tools and sites,", "shipped and live.")
block("write", INK, "#fff", "WRITE", f"{STATS['editions']:02d} EDITIONS", "ai, in my opinion: my weekly", f"AI newsletter. {STATS['subs']}+ subscribers.")
block("agents", LIME, INK, "OPERATE", f"{STATS['agents']} AGENTS", "Built and running real", "workflows every day.")
open(f"{OUT}/title-shipping.svg", "w").write(title("WHAT I'M", "SHIPPING"))
repo("agent-structured-output-validator", PINK, "Checks LLM output against a", "schema, re-prompts on errors.", "Python · Pydantic · tests")
repo("lead-pipeline-orchestrator", INK, "Turns messy inbound leads into", "clean, scored CRM records.", "TypeScript · tests")
repo("aiimo", LIME, "The interactive editions of", "ai, in my opinion.", "HTML · JavaScript")
json.dump(STATS, open(f"{OUT}/stats.json", "w"), indent=1)
print(json.dumps(STATS))
