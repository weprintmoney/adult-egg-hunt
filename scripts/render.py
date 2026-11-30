"""Build site/index.html from data/copy.json (the words) and data/items.json (the baskets and links)."""
import html
import json
import pathlib
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
COPY = json.loads((ROOT / "data" / "copy.json").read_text())
DATA = json.loads((ROOT / "data" / "items.json").read_text())
TAG = DATA["tag"]

E = html.escape


def link(item):
    """Return (href, is_amazon) for an item, or (None, False) when it's something you pick up locally."""
    if item.get("asin"):
        return f"https://www.amazon.com/dp/{item['asin']}?tag={TAG}", True
    if item.get("search"):
        return "https://www.amazon.com/s?" + urllib.parse.urlencode({"k": item["search"], "tag": TAG}), True
    if item.get("url"):
        return item["url"], False
    return None, False


def chip(item):
    href, amazon = link(item)
    label = E(item["label"])
    if not href:
        return f'<span class="chip local">{label}</span>'
    rel = "sponsored noopener" if amazon else "noopener"
    return f'<a class="chip" href="{E(href)}" rel="{rel}" target="_blank">{label}</a>'


def budget(items):
    total = sum(i.get("price") or 0 for i in items)
    if not total:
        return ""
    for top, text in ((50, "Under $50"), (100, "About $50 to $100"), (150, "About $100 to $150"), (250, "About $150 to $250")):
        if total <= top:
            return text
    return "$250 and up"


def basket(n, b):
    c = COPY["baskets"][b["id"]]
    mark = '<span class="mark">I gave this one away last time</span>' if b.get("last_time") else ""
    add = f'<p class="add">{E(c["add"])}</p>' if c.get("add") else ""
    cost = budget(b["items"])
    cost = f'<p class="cost">{cost} to put together</p>' if cost else ""
    chips = "".join(chip(i) for i in b["items"])
    return (
        f'<li class="item"><div class="egg"><small>Basket</small><b>{n}</b></div><div class="txt">'
        f'<h3>{E(c["name"])}</h3>{mark}<p>{E(c["blurb"])}</p><div class="chips">{chips}</div>{add}{cost}</div></li>'
    )


def section(sid, theme, badge, pill, body, style="script"):
    return (
        f'<section id="{sid}" class="page {theme}" aria-label="{E(pill)}"><div class="card">'
        f'<div class="badge {style}"><span>{E(badge)}</span></div><div class="pill">{E(pill)}</div>{body}</div></section>'
    )


CSS = """
:root{--ink:#1d1b26;--muted:#5d5a6b;--pink:#ff4fa3;--mint:#bff0dc;--butter:#fff3b8}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--butter);color:var(--ink);font-family:Montserrat,system-ui,sans-serif;font-size:16px;line-height:1.55;-webkit-font-smoothing:antialiased}
a{color:inherit}
.cover{position:relative;overflow:hidden;min-height:100vh;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:22px;padding:72px 16px;text-align:center;
  background:linear-gradient(165deg,#fff3b8,#ffd9ec 45%,#cdeeff 80%,#d6f7e4)}
.bigegg{position:absolute;width:min(40vw,320px);aspect-ratio:.76;border-radius:50% 50% 50% 50%/62% 62% 38% 38%;filter:drop-shadow(0 10px 16px rgba(60,30,90,.18))}
.bigegg.a{top:-7%;left:-7%;transform:rotate(-18deg);background:repeating-linear-gradient(0deg,#ff8fc4 0 26px,#fff 26px 34px,#ffd24a 34px 60px,#fff 60px 68px)}
.bigegg.b{right:-9%;top:36%;transform:rotate(16deg);background:radial-gradient(circle at 30% 30%,#fff 0 7px,transparent 8px) 0 0/44px 44px,linear-gradient(160deg,#9db4ff,#b58cff)}
.bigegg.c{left:-6%;bottom:-10%;width:min(32vw,250px);transform:rotate(24deg);background:repeating-linear-gradient(135deg,#74dfc4 0 22px,#fff 22px 30px,#59c8ff 30px 52px,#fff 52px 60px)}
.bigegg.d{right:6%;top:-9%;width:min(22vw,170px);transform:rotate(-8deg);background:linear-gradient(145deg,#fff1a8,#f5c542 45%,#d99a1a);box-shadow:inset -10px -14px 24px rgba(150,90,0,.25),inset 10px 12px 20px rgba(255,255,255,.6)}
.label{position:relative;display:inline-block;background:#0d0d10;color:var(--pink);font-weight:800;font-size:clamp(16px,3.6vw,28px);letter-spacing:.24em;padding:.5em .7em .5em .94em;transform:rotate(-6deg);text-transform:uppercase}
.cover h1{position:relative;margin:0;color:#fff;line-height:.95;text-shadow:0 3px 0 rgba(120,60,140,.22),0 0 30px rgba(255,120,190,.45)}
.cover h1 .serif{display:block;font-family:"Playfair Display",serif;font-weight:700;font-size:clamp(48px,11vw,108px);color:#7a4bd6;text-shadow:0 2px 0 #fff}
.cover h1 .caps{display:block;font-weight:800;font-size:clamp(50px,11.5vw,112px);letter-spacing:.04em;color:#ff4fa3;text-shadow:0 3px 0 #fff}
.cover p{position:relative;max-width:32em;margin:0;font-weight:600;color:#3b2a57}
.shop{position:relative;display:inline-block;border:3px solid #0d0d10;padding:.7em 2em;font-weight:800;letter-spacing:.22em;text-decoration:none;color:#0d0d10;transition:background .15s,color .15s}
.shop:hover{background:#0d0d10;color:var(--butter)}
.nav{position:relative;display:flex;flex-wrap:wrap;justify-content:center;gap:8px;max-width:680px}
.nav a{background:#fff;border-radius:999px;padding:.4em 1em;font-size:13px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;text-decoration:none}
.nav a:hover{background:#0d0d10;color:#fff}
.page{padding:132px 16px 72px}
.card{position:relative;max-width:780px;margin:0 auto;background:#fff;padding:118px clamp(18px,5vw,48px) 40px;box-shadow:0 14px 40px rgba(40,20,80,.18);border-radius:6px}
.badge{position:absolute;left:50%;top:0;transform:translate(-50%,-52%);width:min(78%,330px);aspect-ratio:1.55;display:grid;place-items:center;text-align:center}
.badge::before{content:"";position:absolute;inset:0;background:var(--blob);border-radius:50%/58% 58% 42% 42%;box-shadow:0 10px 26px rgba(40,20,80,.22)}
.badge span{position:relative}
.badge.script span{font-family:Yellowtail,cursive;font-size:clamp(36px,9vw,56px);line-height:.9;color:#fff;transform:rotate(-8deg);text-shadow:0 0 5px #fff,0 0 12px var(--glow),0 0 26px var(--glow)}
.badge.block span{font-family:"Bebas Neue",sans-serif;font-size:clamp(44px,10.5vw,64px);line-height:.92;letter-spacing:.04em;color:transparent;-webkit-text-stroke:2px #fff;filter:drop-shadow(0 0 5px var(--glow)) drop-shadow(0 0 14px var(--glow))}
.pill{display:block;width:fit-content;max-width:100%;margin:0 auto 18px;padding:.5em 1.6em;border-radius:999px;background:var(--pillbg);color:#fff;font-weight:800;font-size:clamp(13px,3.2vw,16px);letter-spacing:.14em;text-transform:uppercase;text-align:center}
.lead{margin:0 auto 10px;max-width:36em;text-align:center;color:var(--muted)}
.items{list-style:none;margin:0;padding:0}
.item{display:grid;grid-template-columns:84px 1fr;gap:clamp(14px,4vw,28px);align-items:start;padding:22px 0;border-top:1px solid #eee9f3}
.item:first-child{border-top:0}
.egg{width:84px;height:108px;display:grid;place-items:center;align-content:center;text-align:center;color:#fff;background:var(--blob);border-radius:50% 50% 50% 50%/62% 62% 38% 38%;box-shadow:0 8px 14px rgba(30,20,60,.18);line-height:1;padding-top:10px}
.egg small{font-weight:800;font-size:10px;letter-spacing:.16em;text-transform:uppercase}
.egg b{font-family:"Bebas Neue",sans-serif;font-weight:400;font-size:40px;letter-spacing:.02em}
.egg.word b{font-family:Yellowtail,cursive;font-size:25px;transform:rotate(-8deg)}
.egg.gold{background:linear-gradient(145deg,#fff1a8,#f5c542 45%,#d99a1a);color:#5b3b00}
.txt h3{margin:0 0 .25em;font-family:"Playfair Display",serif;font-weight:700;font-size:clamp(19px,4.4vw,23px);line-height:1.2}
.txt p{margin:0 0 .7em;color:var(--muted);font-size:15px}
.mark{display:inline-block;margin:0 0 .6em;padding:.2em .8em;border-radius:999px;background:linear-gradient(145deg,#fff1a8,#f5c542);color:#5b3b00;font-size:11px;font-weight:800;letter-spacing:.08em;text-transform:uppercase}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 .7em}
.chip{font-size:13px;font-weight:700;text-decoration:none;padding:.35em .9em;border-radius:999px;border:2px solid var(--ink);line-height:1.3}
a.chip::after{content:" \\2192"}
a.chip:hover{background:var(--ink);color:#fff}
.chip.local{border-style:dashed;border-color:#b9b3c9;color:var(--muted)}
.txt p.add{font-style:italic}
.txt p.cost{font-size:12px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:#8a7fa8;margin:0}
.flops{margin:0;padding:0 0 0 1.2em;color:var(--muted)}
.flops li{margin:.5em 0}
.note{max-width:780px;margin:22px auto 0;font-size:13px;color:#3b2a57;text-align:center;font-weight:600}
.t-pink{--blob:linear-gradient(135deg,#ff8fc4,#ff5fa8);--glow:#ff5fc8;--pillbg:linear-gradient(90deg,#ff7ab8,#b98bff);background:linear-gradient(160deg,#ffe3f1,#e6dcff 30%,#d3f1ff 55%,#fff3c9 80%,#ffd9ec)}
.t-mint{--blob:linear-gradient(135deg,#59c8ff,#74dfc4);--glow:#2fd6ff;--pillbg:linear-gradient(90deg,#17c6a3,#7be08a);background:linear-gradient(200deg,#d6ffe9,#c9f3ff 40%,#fffbcf 75%,#ffd0e6)}
.t-lilac{--blob:linear-gradient(135deg,#ffb3e6,#a98bff);--glow:#ff5fc8;--pillbg:linear-gradient(90deg,#5b6dff,#c9b6ff);background:linear-gradient(200deg,#e9d5ff,#ffd6ec 40%,#d6f4ff 75%,#fff2cc)}
.t-butter{--blob:linear-gradient(135deg,#ffb347,#ff7a9c);--glow:#ff8a3d;--pillbg:linear-gradient(90deg,#ff8a3d,#ffd24a);background:linear-gradient(170deg,#fff3b8,#ffd6c2 50%,#ffc9e3)}
.t-sky{--blob:linear-gradient(160deg,#9db4ff,#6f8dff);--glow:#ff5fc8;--pillbg:linear-gradient(90deg,#33c9ff,#8fa2ff);background:linear-gradient(180deg,#cfe0ff,#d9f3ff 45%,#e9ffe9)}
.t-gold{--blob:linear-gradient(145deg,#ffe27a,#f5b942 55%,#e09a1a);--glow:#ffb347;--pillbg:linear-gradient(90deg,#f5b942,#ff9b5f);background:linear-gradient(160deg,#fff6cf,#ffe6a8 50%,#ffd9ec)}
footer{background:#0d0d10;color:#cfcbd9;text-align:center;padding:36px 16px;font-size:13px}
footer b{display:block;color:var(--pink);letter-spacing:.2em;margin-bottom:10px;text-transform:uppercase}
footer p{max-width:40em;margin:.6em auto}
@media (max-width:520px){
  .item{grid-template-columns:1fr;text-align:center;justify-items:center}
  .chips{justify-content:center}
  .bigegg.d{display:none}
}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
"""

SECTIONS = DATA["sections"]  # [{id, theme, badge, pill, style}]
by_section = {s["id"]: [] for s in SECTIONS}
for b in DATA["baskets"]:
    by_section[b["section"]].append(b)

parts = []

# How it works
rules = "".join(
    f'<li class="item"><div class="egg word{" gold" if i == 0 else ""}"><b>{E(w)}</b></div><div class="txt"><h3>{E(r["name"])}</h3><p>{E(r["text"])}</p></div></li>'
    for i, (r, w) in enumerate(zip(COPY["rules"], DATA["rule_words"]))
)
parts.append(section("rules", "t-gold", "The rules", COPY["rules_heading"], f'<ul class="items">{rules}</ul>'))

# Baskets
n = 0
first = True
for s in SECTIONS:
    rows = []
    for b in by_section[s["id"]]:
        n += 1
        rows.append(basket(n, b))
    lead = f'<p class="lead">{E(COPY["baskets_intro"])}</p>' if first else ""
    first = False
    parts.append(section(s["id"], s["theme"], s["badge"], s["pill"], f'{lead}<ul class="items">{"".join(rows)}</ul>', s.get("style", "script")))
assert n == 30, n

# Eggs
rows = []
for key, word in DATA["egg_words"].items():
    g = COPY["egg_groups"][key]
    chips = "".join(chip(i) for i in DATA["eggs"].get(key, []))
    chips = f'<div class="chips">{chips}</div>' if chips else ""
    gold = " gold" if key == "golden" else ""
    rows.append(f'<li class="item"><div class="egg word{gold}"><b>{E(word)}</b></div><div class="txt"><h3>{E(g["name"])}</h3><p>{E(g["text"])}</p>{chips}</div></li>')
parts.append(section("eggs", "t-pink", "In the eggs", COPY["eggs_heading"], f'<p class="lead">{E(COPY["eggs_intro"])}</p><ul class="items">{"".join(rows)}</ul>', "block"))

# Flops
flops = "".join(f"<li>{E(f)}</li>" for f in COPY["flops"])
parts.append(section("skip", "t-sky", "Skip it", COPY["flops_heading"], f'<ul class="flops">{flops}</ul>'))

nav = '<a href="#rules">How it works</a>' + "".join(f'<a href="#{s["id"]}">{E(s["pill"])}</a>' for s in SECTIONS) + '<a href="#eggs">In the eggs</a><a href="#skip">Skip it</a>'
t1, t2 = DATA["title_split"]
page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(COPY["title"])}</title>
<meta name="description" content="{E(COPY["intro"])}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Montserrat:wght@400;600;700;800&family=Playfair+Display:wght@700&family=Yellowtail&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<header class="cover"><i class="bigegg a"></i><i class="bigegg b"></i><i class="bigegg c"></i><i class="bigegg d"></i>
<div class="label">{E(COPY["kicker"])}</div>
<h1><span class="serif">{E(t1)}</span><span class="caps">{E(t2)}</span></h1>
<p>{E(COPY["intro"])}</p>
<a class="shop" href="#rules">HOW IT WORKS</a>
<nav class="nav">{nav}</nav></header>
{"".join(parts)}
<footer><b>{E(COPY["title"])}</b><p>{E(COPY["footer"])}</p><p>{E(COPY["disclosure"])}</p><p>{E(DATA["checked_note"])}</p></footer>
</body></html>"""
(ROOT / "site").mkdir(exist_ok=True)
(ROOT / "site" / "index.html").write_text(page)
print("wrote site/index.html", len(page), "bytes,", n, "baskets")
