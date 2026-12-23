#!/usr/bin/env python3
"""Build the Robbins Loft Fitness static site.

src/content/*.json + *.body.html + shared partials  ->  dist/ (production) and preview/ (artifact only).
"""
import json, os, re, shutil, html, hashlib
from pathlib import Path

def ASSET_V(rel):
    return hashlib.md5((Path(__file__).parent/'src/assets'/rel).read_bytes()).hexdigest()[:8]

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
DIST = ROOT / "dist"
PREVIEW = ROOT / "preview"
SITE = "https://www.robbinsfitnesscenter.com"

NAV = [("About", "#about"), ("Current Rates", "#rates"), ("Gallery", "#gallery"),
       ("3D VR Tour", "#3DVRTour"), ("Contact", "#contact")]

GALLERY = [
    ("robbins-gym-trx-plyometrics-owosso-mi", "TRX and plyometrics area at Robbins Loft gym in Owosso, MI"),
    ("robbins-gym-advanced-fitness-owosso-mi", "Advanced fitness equipment at Robbins Loft gym in Owosso, MI"),
    ("robbins-gym-freeweights-owosso-mi", "Free weights at Robbins Loft gym in Owosso, MI"),
    ("robbins-gym-powerlifting-squat-rack-leg-press-owosso-mi", "Powerlifting squat racks and leg press at Robbins Loft gym"),
    ("robbins-gym-circuit-training-owosso-mi", "Circuit training area at Robbins Loft gym in Owosso, MI"),
    ("robbins-gym-bench-press-equipment-owosso-mi", "Bench press stations at Robbins Loft gym in Owosso, MI"),
    ("robbins-gym-hammer-strength-owosso-mi", "Hammer Strength machines at Robbins Loft gym"),
    ("robbins-gym-floor-owosso-mi", "Main gym floor at Robbins Loft Fitness Center in Owosso, MI"),
    ("robbins-gym-circuit-training-machines-owosso-mi", "Circuit training machines at Robbins Loft gym"),
    ("robbins-gym-cardio-equipment-loft-area-owosso-mi", "Cardio equipment in the loft area at Robbins Loft gym"),
    ("robbins-gym-cardio-in-owosso-mi", "Cardio machines at Robbins Loft gym in Owosso, MI"),
    ("robbins-gym-fitness-facility-owosso-mi", "Inside the Robbins Loft fitness facility in Owosso, MI"),
    ("robbins-gym-cybex-arc-trainer-owosso-mi", "Cybex Arc Trainers at Robbins Loft gym"),
    ("robbins-gym-precor-cardio-owosso-mi", "Precor cardio equipment at Robbins Loft gym"),
    ("robbins-gym-treadmills-owosso-mi", "Row of treadmills at Robbins Loft gym in Owosso, MI"),
    ("robbins-gym-places-to-do-group-fitness-owosso-mi", "Group fitness space at Robbins Loft gym in Owosso, MI"),
    ("robbins-gym-group-fitness-room-owosso-mi", "Group fitness room at Robbins Loft gym"),
    ("robbins-gym-locker-owosso-mi", "Locker room at Robbins Loft gym in Owosso, MI"),
    ("robbins-gym-locker-owosso-mi-48867", "Locker room and sauna entrance at Robbins Loft gym"),
    ("robbins-gym-boxing-in-owosso-mi", "Boxing area with heavy bags at Robbins Loft gym"),
    ("robbins-gym-boxing-fitness-owosso-mi", "Heavy bags in the boxing fitness area at Robbins Loft gym"),
]

MENU_ICON = ('<svg class="i-open" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M3 6h18v2H3zm0 5h18v2H3zm0 5h18v2H3z"/></svg>'
             '<svg class="i-close" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M18.3 5.71 12 12.01l-6.3-6.3-1.41 1.41 6.3 6.3-6.3 6.3 1.41 1.41 6.3-6.3 6.3 6.3 1.41-1.41-6.3-6.3 6.3-6.3z"/></svg>')


def gallery_html():
    out = []
    for i, (n, alt) in enumerate(GALLERY):
        out.append(f'    <img src="/assets/img/{n}-800.webp" srcset="/assets/img/{n}-800.webp 800w, /assets/img/{n}.webp 1920w" '
                   f'sizes="(max-width: 980px) 94vw, 30vw" width="1024" height="683" alt="{html.escape(alt)}" loading="lazy" decoding="async">')
    return "\n".join(out)


def header(is_home):
    items = "".join(f'<li><a href="{href if is_home else "/" + href}">{label}</a></li>' for label, href in NAV)
    return f'''<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header">
  <div class="container">
    <a class="logo" href="/"><img src="/assets/img/robbins-logo-web-white-492px.webp" width="492" height="214" alt="Robbins Loft Fitness"></a>
    <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="main-nav" aria-label="Menu">{MENU_ICON}</button>
    <nav class="main-nav" id="main-nav" aria-label="Main"><ul>{items}</ul></nav>
  </div>
</header>'''


FOOTER = '<footer class="footer-bottom" role="contentinfo"></footer>'


def head(page):
    e = html.escape
    url = SITE + page["path"]
    meta = [f'<meta charset="utf-8">',
            '<meta name="viewport" content="width=device-width, initial-scale=1">',
            f'<title>{e(page["title"])}</title>']
    if page.get("description"):
        meta.append(f'<meta name="description" content="{e(page["description"])}">')
    meta.append(f'<meta name="robots" content="{e(page.get("robots", "max-image-preview:large"))}">')
    meta.append(f'<link rel="canonical" href="{url}">')
    og = {"og:type": "website", "og:site_name": "Robbins Loft Fitness", "og:title": page["title"],
          "og:url": url, "og:locale": "en_US", "og:image": SITE + "/assets/img/robbins-fitness-center-owosso-mi-hero.webp"}
    if page.get("description"):
        og["og:description"] = page["description"]
    meta += [f'<meta property="{k}" content="{e(v)}">' for k, v in og.items()]
    meta.append('<meta name="twitter:card" content="summary_large_image">')
    meta += ['<link rel="icon" href="/assets/img/favicon-32.png" sizes="32x32">',
             '<link rel="icon" href="/assets/img/favicon-192.png" sizes="192x192">',
             '<link rel="apple-touch-icon" href="/assets/img/favicon-180.png">',
             '<link rel="preload" href="/assets/fonts/lato-400.woff2" as="font" type="font/woff2" crossorigin>',
             '<link rel="preload" href="/assets/fonts/prata-400.woff2" as="font" type="font/woff2" crossorigin>',
             '<link rel="stylesheet" href="/assets/css/site.css?v=' + ASSET_V('css/site.css') + '">',
             '<script>document.documentElement.className+=" js"</script>']
    for ld in page.get("jsonld", []):
        meta.append('<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>')
    return "\n".join(meta)


def render(page):
    body = (SRC / "content" / page["body"]).read_text()
    body = body.replace("{{GALLERY}}", gallery_html())
    is_home = page["path"] == "/"
    extra = "\n".join(page.get("scripts", []))
    return f'''<!doctype html>
<html lang="en">
<head>
{head(page)}
</head>
<body>
{header(is_home)}
<main id="main" class="page">
{body}
</main>
{FOOTER}
<script src="/assets/js/site.js?v={ASSET_V('js/site.js')}" defer></script>
{extra}
</body>
</html>
'''


def to_relative(doc, depth):
    """Rewrite root-relative links for the preview artifact (navigable without a server root)."""
    up = "../" * depth

    def fix(m):
        attr, q, url = m.group(1), m.group(2), m.group(3)
        if url.startswith("//"):
            return m.group(0)
        path, frag = (url.split("#", 1) + [""])[:2]
        frag = "#" + frag if "#" in url else ""
        if path.endswith("/"):
            path = path + "index.html"
        new = up + path.lstrip("/")
        return f'{attr}={q}{new}{frag}{q}'

    doc = re.sub(r'(href|src)=(["\'])(/[^"\']*)\2', fix, doc)
    doc = re.sub(r'srcset="([^"]+)"', lambda m: 'srcset="' + re.sub(r'(^|, )/', lambda n: n.group(1) + up, m.group(1)) + '"', doc)
    return doc


def main():
    pages = [json.loads(p.read_text()) for p in sorted((SRC / "content").glob("*.json"))]
    for out in (DIST, PREVIEW):
        if out.exists():
            shutil.rmtree(out)
        shutil.copytree(SRC / "assets", out / "assets")

    for page in pages:
        doc = render(page)
        rel = page["path"].strip("/")
        for out, transform in ((DIST, None), (PREVIEW, True)):
            d = out / rel
            d.mkdir(parents=True, exist_ok=True)
            text = to_relative(doc, rel.count("/") + 1 if rel else 0) if transform else doc
            (d / "index.html").write_text(text)

    indexable = [p for p in pages if "noindex" not in p.get("robots", "")]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f'  <url><loc>{SITE}{p["path"]}</loc><lastmod>{p.get("lastmod", "")}</lastmod></url>' for p in indexable]
    sm.append('</urlset>')
    (DIST / "sitemap.xml").write_text("\n".join(sm) + "\n")

    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")

    (DIST / "llms.txt").write_text(f"""# Robbins Loft 24hr Fitness Center

> 24-hour key-card gym in Owosso, Michigan, inside the renovated Robbin's Furniture Company Factory. Cardio, free weights, functional fitness, boxing area, group fitness classes, saunas in the locker rooms, and tanning.

- Address: 1231 W Main St, Owosso, MI 48867 (just over the train tracks)
- Phone: 989.720.2348
- Gym access: 24/7/365 with key card
- Staffed hours: Monday–Thursday 9am–7pm, Friday 9am–6pm, Saturday 9am–1pm, Sunday no staff hours
- Holiday promotions (limited time): Holiday $25 Deal: no sign-up fees, $25 down, $25/mo; Holiday Paid in Full: $299 for the year (save $144.80), no sign-up or maintenance fees.
- Rates (as of October 23, 2024): Month to Month $35/mo; Standard Rate $25/mo (12-month memberships). Both include 24/7 key-card access, tanning and sauna.
- Sign up online: https://secure.peakpayment.com/3270/join/?p=580

## Pages

- [Home]({SITE}/): about the gym, current rates, photo gallery, 3D virtual tour, hours and contact
- [Tell a friend]({SITE}/tell-a-friend/): send a friend a free 7-day trial
- [3D virtual tour](https://my.matterport.com/show/?m=oRkv3YwE5Jh)
""")

    redirects = json.loads((SRC / "redirects.json").read_text())
    (DIST / "_redirects").write_text("".join(f"{a} {b} 301\n" for a, b in redirects))
    ht = ["# Apache (GoDaddy cPanel hosting): clean URLs + redirects for retired WordPress URLs",
          "Options -MultiViews", "DirectoryIndex index.html", "RewriteEngine On",
          "RewriteCond %{HTTPS} off", "RewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]",
          "RewriteCond %{HTTP_HOST} ^robbinsfitnesscenter\\.com$ [NC]",
          "RewriteRule ^ https://www.robbinsfitnesscenter.com%{REQUEST_URI} [L,R=301]"]
    for a, b in redirects:
        pat = "^" + re.escape(a.strip("/")).replace("\\-", "-").replace("\\/", "/") + "/?$"
        ht.append(f"RewriteRule {pat} {b} [L,R=301]")
    ht += ["ErrorDocument 404 /404.html",
           "<IfModule mod_expires.c>", "ExpiresActive On",
           'ExpiresByType image/webp "access plus 1 year"', 'ExpiresByType font/woff2 "access plus 1 year"',
           'ExpiresByType text/css "access plus 1 month"', 'ExpiresByType application/javascript "access plus 1 month"',
           "</IfModule>"]
    (DIST / ".htaccess").write_text("\n".join(ht) + "\n")

    nf = render({"path": "/404/", "title": "404 Not Found | Robbins Loft Fitness", "robots": "noindex",
                 "body": "404.body.html"})
    nf = nf.replace('<link rel="canonical" href="https://www.robbinsfitnesscenter.com/404/">\n', "")
    nf = re.sub(r'<meta property="og:url"[^>]*>\n', "", nf)
    (DIST / "404.html").write_text(nf)
    print(f"Built {len(pages)} pages -> {DIST} and {PREVIEW}")


if __name__ == "__main__":
    main()
