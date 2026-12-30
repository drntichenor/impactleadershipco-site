#!/usr/bin/env python3
"""Build the Impact Leadership Co. site from src/ into two outputs.

docs/     the real multi-page site (one folder per page, clean URLs); GitHub Pages serves it
preview/  one page with every site page as a hash-routed view, for the Claude preview

Edit content in src/pages/*.html and styles in src/site.css, then run: python3 build.py
"""
import datetime
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"
SITE_URL = "https://impactleadershipco.com"
YEAR = datetime.date.today().year

# Set to True once the domain's website records point at GitHub Pages. Until then the
# site is served at https://drntichenor.github.io/impactleadershipco-site/ and search
# engines are asked not to list it.
DOMAIN_LIVE = True

# Web3Forms access key for the contact form. It is designed to sit in public page
# code; it only identifies which inbox receives the form. Kept in src/form-key.txt.
KEY_FILE = SRC / "form-key.txt"
FORM_KEY = KEY_FILE.read_text().strip() if KEY_FILE.exists() else ""

PAGES = [
    # slug, nav label, <title>, meta description
    ("home", None, "Impact Leadership Co. | Coaching for technical leaders",
     "Coaching for engineers and technical leaders who are husbands and fathers. Do the work only you can do, without giving your family what is left over."),
    ("about", "About", "About | Impact Leadership Co.",
     "Impact Leadership Co. was founded by Dr. Nathan Tichenor to give engineers the same rigor for leading people that they bring to building systems."),
    ("contact", None, "Contact | Impact Leadership Co.",
     "Get in touch with Dr. Nathan Tichenor about leadership coaching for engineers and technical leaders."),
]

NOINDEX = "" if DOMAIN_LIVE else '<meta name="robots" content="noindex">\n'

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&amp;family=Rajdhani:wght@500;600;700&amp;family=Source+Serif+4:ital,wght@1,400;1,500&amp;display=swap" rel="stylesheet">')


def lockup(mark):
    return (f'<a class="lockup" href="@@home" aria-label="Impact Leadership Co., home">'
            f'<img src="@@a/{mark}" alt="" width="372" height="600"><span><b>IMPACT</b><i>LEADERSHIP CO.</i></span></a>')


def header(current):
    links = []
    for slug, label, _, _ in PAGES:
        if label is None:
            continue
        cur = ' aria-current="page"' if slug == current else ""
        links.append(f'<a href="@@{slug}"{cur}>{label}</a>')
    return ('<header class="site-head">\n  <div class="wrap head-row">\n'
            f'    {lockup("mark.png")}\n'
            f'    <nav aria-label="Main"><a href="@@home#services">Services</a>{"".join(links)}<a class="btn btn-primary btn-small" href="@@contact">Contact</a></nav>\n'
            '  </div>\n</header>')


FOOTER = f'''<footer class="site-foot">
  <div class="wrap">
    {lockup("mark-reversed.png")}
    <div>
      <p class="line">Lead for Impact.</p>
      <p class="fine">&copy; {YEAR} Impact Leadership Co., by Dr. Nathan Tichenor. A private coaching company, not affiliated with any university or government organization. Coaching provides structure and accountability and does not give individual financial, medical or pastoral advice.</p>
    </div>
    <nav aria-label="Footer"><a href="@@home#services">Services</a><a href="@@about">About</a><a href="@@contact">Contact</a><a href="https://www.linkedin.com/in/drntichenor">LinkedIn</a><a href="https://drntichenor.com">drntichenor.com</a></nav>
  </div>
</footer>'''


def page_parts(slug):
    text = (SRC / "pages" / f"{slug}.html").read_text()
    head, body = text.split("<!--body-->")
    return head.strip(), body.strip()


def chrome(slug):
    head, body = page_parts(slug)
    return f'{header(slug)}\n<main>\n{head}\n{body}\n</main>'


def variants(html, mode):
    """Keep the blocks meant for this output and drop the rest. Notes to Nathan
    (Draft tags, To add boxes) show only in the preview, never on the live site."""
    keep, drop = ("live-only", "preview-only") if mode == "dist" else ("preview-only", "live-only")
    html = re.sub(rf"<!--{drop}-->.*?<!--/{drop}-->", "", html, flags=re.S)
    html = html.replace(f"<!--{keep}-->", "").replace(f"<!--/{keep}-->", "")
    if mode == "dist":
        html = re.sub(r'\s*<span class="draft"[^>]*>.*?</span>', "", html, flags=re.S)
    return html


def form_tokens(html, mode):
    """Contact form: live on the real site, display-only in the preview."""
    if mode == "dist":
        if "@@formkey" in html and not FORM_KEY:
            print("WARNING: no form key in src/form-key.txt; the contact form will not deliver.")
        return (html.replace("@@formlive", " data-live").replace("@@formkey", FORM_KEY)
                    .replace("@@formnote", ""))
    return (html.replace("@@formlive", "").replace("@@formkey", "")
                .replace("@@formnote", "Preview only. The form sends on the live site."))


def link(html, mode, rel=""):
    """Turn @@slug link tokens and @@a/ asset tokens into real paths. Live links are
    relative, so the site works at impactleadershipco.com and under a test address."""
    def sub(m):
        slug, anchor = m.group(1), m.group(2) or ""
        if mode == "dist":
            return f'href="{rel or "./"}{anchor}"' if slug == "home" else f'href="{rel}{slug}/{anchor}"'
        return f'href="#{slug}"'  # the preview uses the hash for the page itself, so in-page anchors are dropped
    html = html.replace("@@a/", f"{rel}assets/" if mode == "dist" else "assets/")
    return re.sub(r'href="@@([a-z-]+)(#[a-z-]+)?"', sub, html)


def finish(html, mode, rel=""):
    return variants(form_tokens(link(html, mode, rel), mode), mode)


def copy_static(out):
    shutil.rmtree(out, ignore_errors=True)
    (out / "css").mkdir(parents=True)
    (out / "js").mkdir()
    shutil.copy(SRC / "site.css", out / "css" / "site.css")
    shutil.copy(SRC / "site.js", out / "js" / "site.js")
    shutil.copytree(SRC / "assets", out / "assets")


def build_dist():
    out = ROOT / "docs"  # GitHub Pages serves this folder
    copy_static(out)
    shutil.copy(SRC / "assets" / "favicon.png", out / "favicon.png")
    (out / ".nojekyll").write_text("")
    if DOMAIN_LIVE:
        (out / "CNAME").write_text("impactleadershipco.com\n")  # tells GitHub Pages the custom domain
    for slug, _, title, desc in PAGES:
        path = "/" if slug == "home" else f"/{slug}/"
        rel = "" if slug == "home" else "../"
        html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{SITE_URL}{path}">
{NOINDEX}<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{SITE_URL}{path}">
<link rel="icon" href="{rel}favicon.png" type="image/png">
{FONTS}
<link rel="stylesheet" href="{rel}css/site.css">
</head>
<body>
{chrome(slug)}
{FOOTER}
<script src="{rel}js/site.js" defer></script>
</body>
</html>
'''
        target = out / "index.html" if slug == "home" else out / slug / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(finish(html, "dist", rel))
    # not-found page, robots and sitemap
    nf = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page not found | Impact Leadership Co.</title>
<meta name="robots" content="noindex">
<link rel="icon" href="/favicon.png" type="image/png">
{FONTS}
<link rel="stylesheet" href="/css/site.css">
</head>
<body>
{header("")}
<main><section class="hero"><div class="wrap pagehead">
  <p class="eyebrow">Page not found</p>
  <h1>That page is not here.</h1>
  <p class="lead">The link may be old or mistyped.</p>
  <div class="btn-row"><a class="btn btn-primary" href="@@home">Go to the home page</a></div>
</div></section></main>
{FOOTER}
</body>
</html>
'''
    (out / "404.html").write_text(finish(nf, "dist", "/"))
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n")
    urls = "".join(f"  <url><loc>{SITE_URL}{'/' if slug == 'home' else '/' + slug + '/'}</loc></url>\n" for slug, *_ in PAGES)
    (out / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")


HOT = (SRC / "claude-hot.js").read_text().strip() if (SRC / "claude-hot.js").exists() else ""

ROUTER = '''<script>
// Preview only: show the site page named in the address hash, or Home.
(function () {
  var views = Array.prototype.slice.call(document.querySelectorAll('[data-view]'));
  function show() {
    var name = location.hash.slice(1);
    var match = views.filter(function (v) { return v.getAttribute('data-view') === name; })[0] || views[0];
    views.forEach(function (v) { v.hidden = v !== match; });
    window.scrollTo({ top: 0, behavior: 'instant' });
  }
  addEventListener('hashchange', show);
  show();
})();
</script>'''


def build_preview():
    out = ROOT / "preview"
    copy_static(out)
    views = []
    for i, (slug, _, _, _) in enumerate(PAGES):
        hidden = "" if i == 0 else " hidden"
        views.append(f'<div data-view="{slug}"{hidden}>\n{chrome(slug)}\n</div>')
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Impact Leadership Co. website preview</title>
<meta name="claude:search" content="Preview of the public Impact Leadership Co. website, a coaching company for engineers and technical leaders who are husbands and fathers. Home, about and contact pages open from the navigation. White pages with navy type, orange buttons and a fan of rays.">
{FONTS}
<link rel="stylesheet" href="css/site.css">
</head>
<body>
<div class="previewbar"><div class="wrap"><span>Private preview. Not live. Use the navigation to move between pages.</span><span>Draft and To add tags mark copy for you to confirm or supply.</span></div></div>
{chr(10).join(views)}
{FOOTER}
<script src="js/site.js"></script>
{ROUTER}
{HOT}
</body>
</html>
'''
    (out / "index.html").write_text(finish(html, "preview"))


if __name__ == "__main__":
    build_dist()
    build_preview()
    print("built docs/ and preview/")
