#!/usr/bin/env python3
"""Fit Aur Tech Hindi: validate stories and build the static site + AMP Web Stories.
Images are drawn by this script (own artwork, no external assets)."""
import ast, html, json, math, os, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
BASE_URL = os.environ.get("BASE_URL", "https://ankitchauhan1794.github.io/fit-aur-tech-hindi").rstrip("/")
PUBLISHER = "Fit Aur Tech Hindi"

def safe_eval(expr):
    tree = ast.parse(str(expr), mode="eval")
    def ev(n):
        if isinstance(n, ast.Expression): return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)): return n.value
        if isinstance(n, ast.BinOp):
            a, b = ev(n.left), ev(n.right)
            if isinstance(n.op, ast.Add): return a + b
            if isinstance(n.op, ast.Sub): return a - b
            if isinstance(n.op, ast.Mult): return a * b
            if isinstance(n.op, ast.Div): return a / b
            if isinstance(n.op, ast.Mod): return a % b
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub): return -ev(n.operand)
        raise ValueError(f"unsafe expression: {expr}")
    return ev(tree)

def validate(story, published_ids=(), published_keys=()):
    errs = []
    for f in ("id", "slug", "title", "category", "topic", "example_key", "pages", "source"):
        if not story.get(f): errs.append(f"missing {f}")
    if errs: return errs
    if story["category"] not in ("fitness", "computer-science"): errs.append("bad category")
    if story["id"] in published_ids: errs.append("duplicate id")
    if story["example_key"] in published_keys: errs.append("duplicate topic+example")
    if not (5 <= len(story["pages"]) <= 7): errs.append("pages must be 5-7")
    blob = " ".join(p.get("heading","")+" "+p.get("body","")+" "+p.get("big","") for p in story["pages"])
    for bad in ("गारंटी", "इलाज होगा", "बीमारी ठीक"):
        if bad in blob and story["category"]=="fitness": errs.append(f"fitness claim not allowed: {bad}")
    if len(blob) < 350: errs.append("story too thin")
    return errs

# ---------- own artwork ----------
def font(size, bold=True):
    from PIL import ImageFont
    candidates = [
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for c in candidates:
        if os.path.exists(c):
            try: return ImageFont.truetype(c, size)
            except Exception: pass
    return ImageFont.load_default()

def wrap(draw, text, fnt, max_w):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def hex2rgb(h): h=h.lstrip("#"); return tuple(int(h[i:i+2],16) for i in (0,2,4))

def make_images(story, img_dir):
    from PIL import Image, ImageDraw
    img_dir.mkdir(parents=True, exist_ok=True)
    c1, c2 = hex2rgb(story["colors"][0]), hex2rgb(story["colors"][1])
    # poster 720x1280
    im = Image.new("RGB", (720, 1280), c1); d = ImageDraw.Draw(im)
    for y in range(1280):
        t = y/1280; d.line([(0,y),(720,y)], fill=tuple(int(c1[i]+(c2[i]-c1[i])*t) for i in range(3)))
    d.ellipse([-180,-180,320,320], fill=(255,255,255)); d.ellipse([470,980,900,1410], fill=(255,255,255))
    # price-tag / badge with big symbol
    d.rounded_rectangle([150,150,570,470], radius=48, fill=(255,255,255))
    d.ellipse([320,180,400,260], outline=c1, width=14)
    sym = story.get("symbol","?")
    if sym.isascii():
        from PIL import ImageFont
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 130)
    else:
        f = font(150)
    w = d.textlength(sym, font=f)
    d.text(((720-w)/2, 270), sym, font=f, fill=c1)
    f2 = font(64); y = 560
    for line in wrap(d, story["title"], f2, 600):
        w = d.textlength(line, font=f2); d.text(((720-w)/2, y), line, font=f2, fill=(255,255,255)); y += 92
    f3 = font(40, bold=False); t = "फिटनेस" if story["category"]=="fitness" else "कंप्यूटर साइंस"
    w = d.textlength(t, font=f3); d.text(((720-w)/2, 1140), t, font=f3, fill=(255,255,255))
    im.save(img_dir / "poster.png")
    # illustration 800x560: bars/shapes by visual kind
    im2 = Image.new("RGB", (800, 560), (255,248,235)); d2 = ImageDraw.Draw(im2)
    kind = story.get("visual","bars"); vals = story.get("visual_values",[3,5,8])
    mx = max(vals) or 1
    if kind == "rectangle":
        d2.rectangle([140,110,660,450], fill=c1, outline=c2, width=10)
        d2.line([(140,110),(660,450)], fill=(255,255,255), width=6)
    elif kind == "clock":
        d2.ellipse([200,60,600,460], fill=(255,255,255), outline=c1, width=16)
        d2.line([(400,260),(400,130)], fill=c1, width=16); d2.line([(400,260),(520,320)], fill=c2, width=16)
        d2.ellipse([380,240,420,280], fill=c1)
    elif kind == "tag":
        d2.rounded_rectangle([170,90,630,470], radius=60, fill=c1)
        d2.ellipse([360,120,440,200], fill=(255,248,235))
        f4 = font(120); t = story.get("symbol","₹")
        w = d2.textlength(t, font=f4); d2.text(((800-w)/2,240), t, font=f4, fill=(255,255,255))
    elif kind in ("runway","phone","warmup","cache","log","dns","checklist"):
        labels = story.get("visual_labels", [])
        # simple own diagram: three labelled boxes with arrows
        for i in range(3):
            x = 60 + i*250
            d2.rounded_rectangle([x,170,x+210,390], radius=28, fill=c1 if i%2==0 else c2)
            if i < 2:
                d2.polygon([(x+215,265),(x+245,280),(x+215,295)], fill=(60,60,60))
            if i < len(labels):
                f4 = font(40)
                lines = wrap(d2, labels[i], f4, 190)
                y = 280 - len(lines)*26
                for ln in lines:
                    w = d2.textlength(ln, font=f4); d2.text((x+(210-w)/2,y), ln, font=f4, fill=(255,255,255)); y += 52
        if kind == "runway":
            d2.rectangle([60,440,740,475], fill=(198,120,70))
            d2.rectangle([640,430,680,485], fill=(255,255,255), outline=(60,60,60), width=4)
            d2.ellipse([85,420,125,460], fill=(230,81,0))
    else:  # bars
        bw = 620 // max(len(vals),1)
        for i,v in enumerate(vals):
            h = int(360 * v / mx); x = 90 + i*bw
            d2.rounded_rectangle([x,470-h,x+bw-30,470], radius=18, fill=c1 if i%2==0 else c2)
            f4 = font(44); t = str(v); w = d2.textlength(t, font=f4)
            d2.text((x+(bw-30-w)/2, 478), t, font=f4, fill=(60,60,60))
    im2.save(img_dir / "illustration.png")

def make_logo(img_dir):
    from PIL import Image, ImageDraw
    img_dir.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGB", (512,512), (255,122,26)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([36,36,476,476], radius=90, fill=(255,255,255))
    f = font(190); t = "फि"; w = d.textlength(t, font=f)
    d.text(((512-w)/2,120), t, font=f, fill=(230,81,0))
    im.save(img_dir / "logo.png")

# ---------- pages ----------
def story_html(story):
    slug = story["slug"]; url = f"{BASE_URL}/stories/{slug}/"
    pages = []
    for i,p in enumerate(story["pages"]):
        pages.append(f"""
    <amp-story-page id="page-{i+1}">
      <amp-story-grid-layer template="fill">
        <amp-img src="../../assets/{slug}/illustration.png" width="800" height="560" layout="responsive" alt="{html.escape(story['topic'])}"></amp-img>
      </amp-story-grid-layer>
      <amp-story-grid-layer template="vertical" class="content">
        <h1>{html.escape(p['heading'])}</h1>
        <p class="big">{html.escape(p.get('big',''))}</p>
        <p>{html.escape(p['body'])}</p>
        <p class="hint">{'आगे बढ़ने के लिए टैप करो ›' if i < len(story['pages'])-1 else 'बहुत बढ़िया! अभ्यास का उत्तर ऊपर दिया है।'}</p>
      </amp-story-grid-layer>
    </amp-story-page>""")
    return f"""<!doctype html>
<html amp lang="hi">
<head>
<meta charset="utf-8">
<script async src="https://cdn.ampproject.org/v0.js"></script>
<script async custom-element="amp-story" src="https://cdn.ampproject.org/v0/amp-story-1.0.js"></script>
<title>{html.escape(story['title'])} | {PUBLISHER}</title>
<link rel="canonical" href="{url}">
<meta name="viewport" content="width=device-width,minimum-scale=1,initial-scale=1">
<meta name="description" content="{html.escape(story['title'])} — सरल हिंदी में चरण-दर-चरण समझाया गया।">
<style amp-boilerplate>body{{-webkit-animation:-amp-start 8s steps(1,end) 0s 1 normal both;-moz-animation:-amp-start 8s steps(1,end) 0s 1 normal both;-ms-animation:-amp-start 8s steps(1,end) 0s 1 normal both;animation:-amp-start 8s steps(1,end) 0s 1 normal both}}@-webkit-keyframes -amp-start{{from{{visibility:hidden}}to{{visibility:visible}}}}@-moz-keyframes -amp-start{{from{{visibility:hidden}}to{{visibility:visible}}}}@-ms-keyframes -amp-start{{from{{visibility:hidden}}to{{visibility:visible}}}}@-o-keyframes -amp-start{{from{{visibility:hidden}}to{{visibility:visible}}}}@keyframes -amp-start{{from{{visibility:hidden}}to{{visibility:visible}}}}</style>
<noscript><style amp-boilerplate>body{{-webkit-animation:none;-moz-animation:none;-ms-animation:none;animation:none}}</style></noscript>
<style amp-custom>
amp-story{{font-family:'Noto Sans Devanagari',system-ui,sans-serif}}
amp-story-page{{background:{story['colors'][0]}}}
.content{{align-content:end;padding:24px 22px 64px;color:#fff;text-shadow:0 2px 10px rgba(0,0,0,.45)}}
h1{{font-size:34px;line-height:1.35;margin:0 0 10px}}
p{{font-size:23px;line-height:1.55;margin:6px 0}}
.big{{font-size:44px;font-weight:800;line-height:1.3;background:rgba(255,255,255,.94);color:{story['colors'][0]};text-shadow:none;border-radius:18px;padding:12px 16px}}
.hint{{font-size:17px;opacity:.92}}
</style>
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"Article","headline":{json.dumps(story['title'],ensure_ascii=False)},"inLanguage":"hi","image":["{BASE_URL}/assets/{slug}/poster.png"],"publisher":{{"@type":"Organization","name":"{PUBLISHER}","logo":{{"@type":"ImageObject","url":"{BASE_URL}/assets/logo.png"}}}}}}</script>
</head>
<body>
<amp-story standalone title="{html.escape(story['title'])}" publisher="{PUBLISHER}"
  publisher-logo-src="{BASE_URL}/assets/logo.png"
  poster-portrait-src="{BASE_URL}/assets/{slug}/poster.png">
{''.join(pages)}
</amp-story>
</body>
</html>
"""

def build():
    registry = json.loads((ROOT/"content/published.json").read_text(encoding="utf-8")) if (ROOT/"content/published.json").exists() else []
    stories = []
    for entry in registry:
        p = ROOT/"content/stories"/f"{entry['id']}.json"
        s = json.loads(p.read_text(encoding="utf-8")); s["_date"] = entry["date"]; stories.append(s)
    if SITE.exists(): shutil.rmtree(SITE)
    (SITE/"assets").mkdir(parents=True)
    make_logo(SITE/"assets")
    cards = []
    for s in reversed(stories):
        make_images(s, SITE/"assets"/s["slug"])
        d = SITE/"stories"/s["slug"]; d.mkdir(parents=True)
        (d/"index.html").write_text(story_html(s), encoding="utf-8")
        cards.append(f"""<a class="card" href="stories/{s['slug']}/"><img src="assets/{s['slug']}/poster.png" alt="{html.escape(s['title'])}" width="720" height="1280"><span>{html.escape(s['title'])}</span></a>""")
    def page(title, heading, sub, card_list, prefix=""):
        return f"""<!doctype html><html lang="hi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | {PUBLISHER}</title>
<meta name="description" content="फिटनेस और कंप्यूटर साइंस पर रोज़ एक सरल हिंदी Web Story।">
<style>body{{font-family:'Noto Sans Devanagari',system-ui,sans-serif;margin:0;background:#fff8f0;color:#263238}}header{{padding:28px 20px 8px;text-align:center}}h1{{margin:0;font-size:32px}}p{{color:#546e7a}}.cats{{display:flex;gap:14px;justify-content:center;padding:16px;flex-wrap:wrap}}.cats a{{background:#e65100;color:#fff;text-decoration:none;font-weight:800;font-size:20px;padding:14px 30px;border-radius:999px}}.cats a.tech{{background:#1565c0}}.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:16px;padding:20px;max-width:900px;margin:auto}}.card{{background:#fff;border-radius:18px;overflow:hidden;text-decoration:none;color:#263238;box-shadow:0 4px 18px rgba(0,0,0,.12)}}.card img{{width:100%;height:auto;display:block}}.card span{{display:block;padding:12px;font-weight:700;line-height:1.45}}footer{{text-align:center;padding:18px;color:#78909c}}</style></head>
<body><header><h1>{heading}</h1><p>{sub}</p></header>
<nav class="cats"><a href="{prefix}fitness/">फिटनेस</a><a class="tech" href="{prefix}computer-science/">कंप्यूटर साइंस</a></nav>
<main class="grid">{''.join(card_list) or '<p>पहली स्टोरी जल्द आ रही है।</p>'}</main>
<footer>{PUBLISHER} • रोज़ शाम 7 बजे नई स्टोरी</footer></body></html>"""
    (SITE/"index.html").write_text(page(PUBLISHER, "Fit Aur Tech Hindi", "फिटनेस और कंप्यूटर साइंस — रोज़ शाम 7 बजे एक नई हिंदी स्टोरी", cards), encoding="utf-8")
    for cat, label in (("fitness","फिटनेस"), ("computer-science","कंप्यूटर साइंस")):
        cat_cards = [f"""<a class="card" href="../stories/{s['slug']}/"><img src="../assets/{s['slug']}/poster.png" alt="{html.escape(s['title'])}" width="720" height="1280"><span>{html.escape(s['title'])}</span></a>""" for s in reversed(stories) if s["category"]==cat]
        d = SITE/cat; d.mkdir(exist_ok=True)
        (d/"index.html").write_text(page(label, label, f"{label} की हिंदी Web Stories", cat_cards, prefix="../"), encoding="utf-8")
    urls = [f"<url><loc>{BASE_URL}/</loc></url>", f"<url><loc>{BASE_URL}/fitness/</loc></url>", f"<url><loc>{BASE_URL}/computer-science/</loc></url>"] + [
        f"<url><loc>{BASE_URL}/stories/{s['slug']}/</loc><lastmod>{s['_date']}</lastmod></url>" for s in stories]
    (SITE/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+"".join(urls)+"</urlset>\n", encoding="utf-8")
    (SITE/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n", encoding="utf-8")
    (SITE/".nojekyll").write_text("", encoding="utf-8")
    print(f"built {len(stories)} stories -> {SITE}")
    return stories

if __name__ == "__main__":
    build()
