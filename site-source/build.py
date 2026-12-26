"""Build the public Rendset Pages site. Requires only Python 3."""
from html import escape as e
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://hungchihsueh.github.io"
BASE = "/rendset-site/"
DATA = json.loads((ROOT / "site-source/pages.json").read_text(encoding="utf-8"))
IMAGES = {
    "workbench": (1250, 823), "comparison": (650, 582), "web-handoff": (1250, 823),
    "cancelled": (1250, 906), "collision": (1250, 906), "lossless": (1250, 906),
}
TOP = ("features", "docs", "beta")
FOOT = ("privacy", "security", "open-source", "changelog", "support")
GUIDES = ("start", "quick-convert", "recipes", "formats", "examples", "troubleshooting")
COPY = {
    "en": {
        "skip": "Skip to content", "nav": "Main navigation", "footer": "Site information",
        "toc": "On this page", "candidate": "Local candidate · Public download pending",
        "caption": "Actual Rendset for macOS with a synthetic source image. Shown in Traditional Chinese.",
        "label": "Search documentation", "placeholder": "Try “WebP” or “retry”",
        "noresults": "No guide matches this search.", "guides": "Find a guide",
        "missing": "This page is unavailable.", "back": "Back to Rendset",
        "prev": "Previous guide", "next": "Next guide", "guide_nav": "Guide navigation",
    },
    "zh-TW": {
        "skip": "跳到主要內容", "nav": "主要導覽", "footer": "網站資訊",
        "toc": "本頁目錄", "candidate": "本機候選版・尚未開放下載",
        "caption": "Rendset macOS 實機畫面，使用合成圖片。",
        "label": "搜尋使用文件", "placeholder": "例如「WebP」或「重試」",
        "noresults": "沒有符合搜尋的文件。", "guides": "查找使用文件",
        "missing": "找不到這個頁面。", "back": "回到 Rendset 首頁",
        "prev": "上一篇", "next": "下一篇", "guide_nav": "文件導覽",
    },
}


def route(page, lang):
    prefix = "zh-TW/" if lang == "zh-TW" else ""
    section = f"docs/{page}/" if page in GUIDES else "" if page == "home" else f"{page}/"
    return BASE + prefix + section


def link(page, locale, label=None, **attrs):
    label = label or DATA[page][locale]["nav"]
    attributes = "".join(f' {key.replace("_", "-")}="{e(value)}"' for key, value in attrs.items())
    return f'<a href="{route(page, locale)}"{attributes}>{e(label)}</a>'


def figure(image, caption, alt, hero=False):
    width, height = IMAGES[image]
    priority = ' fetchpriority="high"' if hero else ' loading="lazy"'
    return (
        f'<figure class="capture{" hero-capture" if hero else ""}">'
        f'<img src="{BASE}assets/{image}.webp" width="{width}" height="{height}" alt="{e(alt)}"{priority}>'
        f'<figcaption>{e(caption)}</figcaption></figure>'
    )


def body_html(markup, lang):
    def expand(match):
        image, alt, caption = match.groups()
        return figure(image, caption, alt)

    markup = re.sub(r'\[\[image:([a-z-]+)\|([^|]+)\|([^\]]+)\]\]', expand, markup)
    return re.sub(r'\[\[([a-z-]+)\]\]', lambda match: link(match[1], lang), markup)


def layout(page, lang, body, is_missing=False):
    other = "en" if lang == "zh-TW" else "zh-TW"
    cfg = DATA[page][lang] if not is_missing else {"title": COPY[lang]["missing"], "lead": COPY[lang]["back"]}
    title = cfg["title"] if page == "home" else f'{cfg["title"]} | Rendset'
    canonical = ORIGIN + route(page, lang)
    seo = '<meta name="robots" content="noindex">' if is_missing else f'''
  <link rel="canonical" href="{canonical}">
  <link rel="alternate" hreflang="en" href="{ORIGIN + route(page, "en")}">
  <link rel="alternate" hreflang="zh-TW" href="{ORIGIN + route(page, "zh-TW")}">
  <link rel="alternate" hreflang="x-default" href="{ORIGIN + route(page, "en")}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(cfg["lead"])}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{ORIGIN + BASE}assets/orbit-master.webp">'''
    current = "docs" if page in GUIDES else page
    menu = "".join(link(x, lang, **({"aria_current": "page"} if x == current else {})) for x in TOP)
    foot = "".join(link(x, lang) for x in FOOT)
    language = link("home" if is_missing else page, other, "English" if other == "en" else "繁體中文", lang=other, hreflang=other)
    return f'''<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{e(cfg["lead"])}">
  <meta name="color-scheme" content="light dark">
  <title>{e(title)}</title>{seo}
  <link rel="icon" type="image/svg+xml" href="{BASE}icon.svg">
  <link rel="stylesheet" href="{BASE}assets/site.css">
</head>
<body>
<a class="skip" href="#main">{COPY[lang]['skip']}</a>
<header class="mast"><div class="wrap mast-inner">
  <a class="brand" href="{route("home", lang)}"><span class="brand-mark" aria-hidden="true"></span>Rendset</a>
  <nav aria-label="{COPY[lang]['nav']}">{menu}</nav>
  <div class="switch">{language}</div>
</div></header>
<main id="main" tabindex="-1">{body}</main>
<footer class="footer"><div class="wrap footer-inner"><a class="brand" href="{route("home", lang)}">Rendset</a>
<nav aria-label="{COPY[lang]['footer']}">{foot}</nav></div></footer>
</body>
</html>
'''


def studio_figure(image, filename, size, alt, caption, hero=False):
    width, height = size
    if hero:
        priority = f' fetchpriority="high" srcset="{BASE}assets/orbit-560.webp 560w, {BASE}assets/orbit-master.webp 1120w" sizes="(min-width: 928px) 57vw, calc(100vw - 2rem)"'
    else:
        priority = ' loading="lazy"'
    return (f'<figure class="studio-figure {image}">'
            f'<img src="{BASE}assets/{filename}" width="{width}" height="{height}" alt="{e(alt)}"{priority}>'
            f'<figcaption>{e(caption)}</figcaption></figure>')


def home(lang, page):
    copy = COPY[lang]
    title = "\n".join(f'<span class="headline-line">{e(line)}</span>' for line in page["titleLines"]) if "titleLines" in page else e(page["title"])
    cards = "".join(f'<div><h3>{e(name)}</h3><p>{e(desc)}</p></div>'
                    for name, desc in page["handoffs"])
    variants = (("orbit-480.webp", (480, 360)), ("orbit-768.avif", (768, 576)), ("orbit-768.jpg", (768, 576)))
    editions = "".join(studio_figure("edition", file, size, alt, label)
                       for (file, size), alt, label in zip(variants, page["editionAlts"], page["editionLabels"]))
    return f'''<section class="hero hero-studio wrap">
  <div class="hero-text">
    <p class="kicker">{e(page["platform"])}</p>
    <h1>{title}</h1>
    <p class="lead">{e(page["lead"])}</p>
    <div class="actions">{link("start", lang, page["primary"], **{"class": "primary"})}
      {link("features", lang, page["secondary"], **{"class": "secondary"})}</div>
    <p class="availability">{link("beta", lang, page["releaseLine"])}</p>
  </div>
  {studio_figure("studio-cover", "orbit-master.webp", (1120, 840), page["studioAlt"], page["studioCaption"], hero=True)}
</section>
<section class="wrap studio-proof">
  <div class="studio-proof-text"><h2>{e(page["proof"])}</h2><p>{e(page["proofLead"])}</p>
    {link("quick-convert", lang)} · {link("recipes", lang)}</div>
  {studio_figure("app-proof", "orbit-app.webp", (1250, 823), page["proofImage"], page["proofCaption"])}
</section>
<section class="wrap studio-editions">
  <div class="section-head"><h2>{e(page["editionTitle"])}</h2><p>{e(page["editionLead"])}</p></div>
  <div class="edition-grid">{editions}</div>
  {link("examples", lang, page["examples"], **{"class": "secondary"})}
</section>
<section class="wrap workflow" id="platforms"><div class="section-head"><h2>{e(page["workflow"])}</h2>
<p>{e(page["workflowLead"])}</p></div><div class="workflow-grid">{cards}</div></section>
<section class="wrap studio-texture">
  {studio_figure("detail-proof", "orbit-detail.webp", (880, 650), page["textureAlt"], page["textureCaption"])}
  <div><h2>{e(page["textureTitle"])}</h2><p>{e(page["textureCopy"])}</p>{link("formats", lang)}</div>
</section>
<section class="wrap index-panel"><h2>{e(copy["guides"])}</h2>{catalog(lang)}</section>'''

def catalog(lang, searchable=False):
    items = []
    for key in GUIDES:
        guide = DATA[key][lang]
        index = " ".join(title + " " + re.sub(r"<[^>]*>|\[\[[^]]+\]\]", " ", copy)
                         for _, title, copy in guide["sections"])
        attribute = f' data-guide="{e(index)}"' if searchable else ""
        items.append(f'<li{attribute}>{link(key, lang)}<p>{e(guide["lead"])}</p></li>')
    return '<ul class="catalog">' + "".join(items) + "</ul>"


def article(page, lang, cfg):
    copy = COPY[lang]
    sections = cfg.get("sections", [])
    headings = "".join(f'<li><a href="#{e(key)}">{e(title)}</a></li>' for key, title, _ in sections)
    content = "".join(
        f'<section id="{e(key)}"><h2>{e(title)}</h2>{body_html(markup, lang)}</section>'
        for key, title, markup in sections
    )
    if page == "docs":
        content = f'''<section class="doc-index" aria-label="{copy['guides']}">
<div class="search" hidden><label for="search-docs">{copy['label']}</label>
<input type="search" id="search-docs" placeholder="{copy['placeholder']}" autocomplete="off">
<p id="search-empty" role="status" hidden>{copy['noresults']}</p></div>
{catalog(lang, searchable=True)}<script defer src="{BASE}assets/docs.js"></script></section>''' + content
    parent = link("docs", lang) if page in GUIDES else link("home", lang)
    if page in GUIDES:
        position = GUIDES.index(page)
        adjacent = []
        for step, direction in ((-1, "prev"), (1, "next")):
            index = position + step
            if 0 <= index < len(GUIDES):
                destination = GUIDES[index]
                adjacent.append(f'<div class="{direction}"><span>{copy[direction]}</span>'
                                f'{link(destination, lang, rel=direction)}</div>')
        content += f'<nav class="guide-nav" aria-label="{copy["guide_nav"]}">{"".join(adjacent)}</nav>'
    toc = f'<nav class="toc" aria-label="{copy["toc"]}"><p>{copy["toc"]}</p><ul>{headings}</ul></nav>' if len(sections) > 1 else ""
    return f'''<header class="page-intro wrap"><p class="crumb">{parent}</p><h1>{e(cfg['title'])}</h1>
<p class="lead">{e(cfg['lead'])}</p></header>
<div class="wrap article-layout{' with-toc' if toc else ''}">{toc}<div class="article">{content}</div></div>'''


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


for page, locales in DATA.items():
    for lang, cfg in locales.items():
        relative = route(page, lang).removeprefix(BASE)
        body = home(lang, cfg) if page == "home" else article(page, lang, cfg)
        write(ROOT / relative / "index.html", layout(page, lang, body))

entries = []
for p in DATA:
    for lng in COPY:
        alternates = "".join(
            f'<xhtml:link rel="alternate" hreflang="{x}" href="{ORIGIN + route(p, x)}"/>'
            for x in COPY
        )
        alternates += f'<xhtml:link rel="alternate" hreflang="x-default" href="{ORIGIN + route(p, "en")}"/>'
        entries.append(f"<url><loc>{ORIGIN + route(p, lng)}</loc>{alternates}</url>")
write(ROOT / "sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
      + "\n".join(entries) + "\n</urlset>\n")
write(ROOT / "robots.txt", f"User-agent: *\nAllow: /\nSitemap: {ORIGIN + BASE}sitemap.xml\n")
missing = '<div class="page-intro wrap"><h1>Page not found / 找不到頁面</h1><p>Use the site navigation to return. 請由網站導覽返回。</p><div class="actions">' + link("home", "en", "English home", **{"class": "primary"}) + link("home", "zh-TW", "繁中首頁", **{"class": "secondary"}) + "</div></div>"
error_page = layout("404", "en", missing, is_missing=True)
for relative in ("404.html", "404/index.html", "_not-found/index.html"):
    write(ROOT / relative, error_page)
