#!/usr/bin/env python3
"""Génère le site statique du Journal Chatisimo dans ./public.

    python3 build.py            -> version en ligne (articles publiés uniquement, URL propres)
    python3 build.py --preview  -> aperçu (brouillons inclus, liens vers index.html)

Contenu :
  content/articles/<slug>.html  en-tête JSON dans un commentaire <!-- {...} -->, puis le corps HTML
  content/races.json            fiches des races (sources obligatoires)
  content/photos.json           photos libres de droits (Wikimedia Commons) par race
  content/outils.json           données sourcées des outils (âge, plantes, langage, adoption, FAQ)
Lien Amazon dans un article :  <div data-amazon="ASIN" data-title="Nom du produit" data-why="Pourquoi on le recommande"></div>
"""
import json, re, shutil, sys, html, datetime
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).parent
OUT = ROOT / "public"
PREVIEW = "--preview" in sys.argv
CFG = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
esc = html.escape

# ---------- Langues ----------
# Le français est à la racine ; les autres langues dans /nl/ et /en/.
# Textes de l'interface : content/i18n/ui.json  {"nl": {"texte FR": "vertaling"}, "en": {...}}
# Contenus traduits : content/i18n/<langue>/races.json, outils.json, articles/<slug>.html
LANGS = {"fr": {"prefix": "", "html": "fr-BE", "label": "FR", "name": "Français"},
         "nl": {"prefix": "nl/", "html": "nl-BE", "label": "NL", "name": "Nederlands"},
         "en": {"prefix": "en/", "html": "en", "label": "EN", "name": "English"}}
UI = json.loads((ROOT / "content/i18n/ui.json").read_text(encoding="utf-8"))
MONTHS = {"fr": ["janvier","février","mars","avril","mai","juin","juillet","août","septembre","octobre","novembre","décembre"],
          "nl": ["januari","februari","maart","april","mei","juni","juli","augustus","september","oktober","november","december"],
          "en": ["January","February","March","April","May","June","July","August","September","October","November","December"]}
LANG, PFX, EXTRA = "fr", "", 0
MISSING = set()

def set_lang(l):
    global LANG, PFX, EXTRA
    LANG, PFX, EXTRA = l, LANGS[l]["prefix"], (0 if l == "fr" else 1)

def _(s):
    if LANG == "fr" or not s: return s
    t = UI.get(LANG, {}).get(s)
    if t is None: MISSING.add((LANG, s)); return s
    return t

def content_path(name):
    if LANG != "fr":
        p = ROOT / "content/i18n" / LANG / name
        if p.exists(): return p
    return ROOT / "content" / name

TOOLS = None
OUTILS_SRC = [
    ("outils/quel-chat/", "🧭", "Quel chat est fait pour moi ?", "7 questions pour trouver les races qui collent à votre quotidien."),
    ("outils/age-du-chat/", "🎂", "Âge du chat en âge humain", "Le calculateur basé sur le tableau d’International Cat Care."),
    ("outils/plantes-toxiques/", "🌿", "Plantes toxiques pour les chats", "Cherchez une plante : dangereuse ou sans risque ?"),
    ("outils/langage-du-chat/", "💬", "Le langage du chat", "Queue, oreilles, yeux, ronronnement : ce qu’il vous dit."),
    ("outils/comparateur/", "⚖️", "Comparateur de races", "Deux ou trois races côte à côte : poids, caractère, entretien."),
    ("outils/checklist-adoption/", "✅", "Checklist adoption", "Tout ce qu’il faut avant l’arrivée de votre chat, à cocher."),
    ("outils/prenoms/", "✍️", "Générateur de prénoms", "Femelle ou mâle, chic, drôle, gourmand ou selon le pelage."),
]
OUTILS = OUTILS_SRC

def fdate(d):
    if not d: return ""
    y, m, j = d.split("-")
    mo = MONTHS[LANG][int(m)-1]
    return f"{mo} {int(j)}, {y}" if LANG == "en" else f"{int(j)} {mo} {y}"

def up(depth): return "../" * (depth + EXTRA)

def link(depth, path, lang=None):
    pre = up(depth) + (LANGS[lang]["prefix"] if lang else PFX)
    if PREVIEW: return pre + path + "index.html"
    return pre + path if (pre + path) else "./"

def img_url(depth, src):
    return src if src.startswith("http") else up(depth) + src

# ---------- Données ----------
def local_image(url, slug):
    if not url.startswith("http"): return url
    dest = ROOT / f"static/img/articles/{slug}.jpg"
    if not dest.exists():
        import urllib.request
        dest.parent.mkdir(parents=True, exist_ok=True)
        sep = "&" if "?" in url else "?"
        try: dest.write_bytes(urllib.request.urlopen(url + sep + "width=1600", timeout=60).read())
        except Exception as e:
            print("image non récupérée :", slug, e); return url
    return f"img/articles/{slug}.jpg"

def read_article(f):
    raw = f.read_text(encoding="utf-8")
    m = re.match(r"\s*<!--(.*?)-->(.*)", raw, re.S)
    meta = json.loads(m.group(1)); meta["body"] = m.group(2).strip()
    return meta

def load_articles():
    # La version française fait foi pour la publication, la date, l'image et la rubrique.
    arts = []
    for f in sorted((ROOT / "content/articles").glob("*.html")):
        meta = read_article(f); meta["slug"] = f.stem
        meta.setdefault("rubrique", "vivre")
        meta["image"] = local_image(meta["image"], f.stem)
        if LANG != "fr":
            tf = ROOT / "content/i18n" / LANG / "articles" / f.name
            if not tf.exists(): continue
            tr = read_article(tf)
            for k in ("title", "summary", "image_alt", "body"):
                if tr.get(k): meta[k] = tr[k]
        if meta.get("published") or PREVIEW: arts.append(meta)
    arts.sort(key=lambda a: (a.get("published", False), a.get("date", "")), reverse=True)
    return arts

def make_cover(slug, n, box):
    """Recadre la photo principale autour du chat entier (cadre défini dans content/photos_choix.json)."""
    from PIL import Image
    src = ROOT / f"static/img/races/{slug}-{n}.jpg"
    dest = ROOT / f"static/img/races/covers/{slug}.jpg"
    key = ROOT / f".cache/covers/{slug}.txt"; key.parent.mkdir(parents=True, exist_ok=True)
    sig = f"{n}:{box}"
    if dest.exists() and key.exists() and key.read_text() == sig: return f"img/races/covers/{slug}.jpg"
    dest.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(src).convert("RGB"); w, h = im.size
    x0, y0, x1, y1 = box
    im = im.crop((round(x0*w), round(y0*h), round(x1*w), round(y1*h)))
    im.thumbnail((1100, 1100)); im.save(dest, quality=86, optimize=True, progressive=True)
    key.write_text(sig)
    return f"img/races/covers/{slug}.jpg"

def load_races():
    data = json.loads(content_path("races.json").read_text(encoding="utf-8"))
    photos = json.loads((ROOT / "content/photos.json").read_text(encoding="utf-8"))
    choix = json.loads((ROOT / "content/photos_choix.json").read_text(encoding="utf-8"))
    for r in data["races"]:
        allp = photos.get(r["slug"], [])
        ch = choix.get(r["slug"], {})
        ordre = ch.get("ordre") or list(range(1, len(allp) + 1))
        lst = []
        for n in ordre:
            h, name, artist, lic = allp[n - 1]
            local = ROOT / f"static/img/races/{r['slug']}-{n}.jpg"
            if not local.exists(): continue   # on ne publie que des photos vérifiées et cadrées
            q = quote(name)
            lst.append({"n": n, "src": f"img/races/{local.name}", "local": True, "artist": artist, "license": lic, "page": f"https://commons.wikimedia.org/wiki/File:{q}"})
        r["photos"] = lst
        r["cover"] = make_cover(r["slug"], lst[0]["n"], ch.get("cadre", [0, 0, 1, 1])) if lst else ""
    return data

def pic(depth, src, alt, cls="pic", lazy=True):
    """Photo affichée en entier (jamais coupée), sur un fond flou de la même photo."""
    u = img_url(depth, src)
    return (f'<span class="{cls}" style="--bg:url(\'{u}\')"><img src="{u}" alt="{esc(alt)}"'
            + (' loading="lazy"' if lazy else '') + '></span>')

# ---------- Mise en page ----------
def js_i18n():
    if LANG == "fr": return ""
    d = UI.get(LANG, {}).get("__js__", {})
    return f"<script>window.I18N={json.dumps(d, ensure_ascii=False)};</script>"

def page(depth, title, desc, body, current="", canonical="", extra_js="", og_image="", progress=False):
    L = lambda p: link(depth, p)
    nav = [("journal/", _("Le Journal"), "journal"), ("races/", _("Races"), "races"), ("outils/", _("Outils"), "outils"), ("faq/", _("FAQ"), "faq")]
    navhtml = "".join(f'<a href="{L(p)}"{" aria-current=\"page\"" if k == current else ""}>{t}</a>' for p, t, k in nav)
    if PREVIEW:
        can = '<meta name="robots" content="noindex">'
    else:
        can = f'<link rel="canonical" href="{CFG["base_url"]}/{PFX}{canonical}">' + "".join(
            f'<link rel="alternate" hreflang="{v["html"]}" href="{CFG["base_url"]}/{v["prefix"]}{canonical}">' for v in LANGS.values()) + \
            f'<link rel="alternate" hreflang="x-default" href="{CFG["base_url"]}/{canonical}">'
    og = f'<meta property="og:image" content="{esc(og_image)}">' if og_image.startswith("http") else ""
    search_meta = ('<meta name="claude:search" content="Aperçu du blog Le Journal Chatisimo, style Lagon turquoise, corail et jaune, en français, néerlandais et anglais : articles sur les chats, '
                   'guide des races avec galeries et zoom, test pour choisir sa race, calculateur d’âge, plantes toxiques, langage du chat, comparateur, checklist adoption, FAQ et recherche.">') if PREVIEW else ""
    rub = "".join(f'<li><a href="{L("journal/")}#{k}">{esc(_(v["nom"]))}</a></li>' for k, v in CFG["rubriques"].items())
    tools = "".join(f'<li><a href="{L(p)}">{esc(t)}</a></li>' for p, _i, t, _d in OUTILS)
    langs = "".join(f'<a href="{link(depth, canonical, l)}" hreflang="{v["html"]}" lang="{v["html"]}"{" aria-current=\"true\"" if l == LANG else ""} title="{v["name"]}">{v["label"]}</a>' for l, v in LANGS.items())
    act = CFG.get("newsletter_action", "")
    letter = f"""<aside class="slidein" aria-hidden="true" aria-label="{_('Inscription à la lettre du chat')}"><button class="x" type="button" aria-label="{_('Fermer')}">✕</button>
<h3>💌 {_('La lettre du chat')}</h3><p>{_('Une fois par mois : nos nouveaux conseils, les nouvelles races du guide et les nouveautés de la boutique.')}</p>
<form data-letter="{esc(act)}" action="{esc(act) or '#'}" method="post"><input type="hidden" name="lang" value="{LANG}"><label class="sr" for="sl-mail">{_('Votre e-mail')}</label><input id="sl-mail" type="email" name="email" placeholder="{_('votre@email.be')}" required><button class="btn btn-coral" type="submit" style="min-height:46px;padding:8px 18px">OK</button></form></aside>"""
    return f"""<!DOCTYPE html>
<html lang="{LANGS[LANG]['html']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>{search_meta}
<meta name="description" content="{esc(desc)}">
{can}
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:type" content="website"><meta property="og:locale" content="{LANGS[LANG]['html'].replace('-','_')}">{og}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Fraunces:opsz,wght@9..144,700;9..144,800;9..144,900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up(depth)}css/site.css">
<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>🐾</text></svg>">
</head>
<body>
{'<div class="progress" aria-hidden="true"></div>' if progress else ''}
<a class="skip" href="#contenu">{_('Aller au contenu')}</a>
<div class="topbar"><span>🧭 {_('Nouveau :')} <a href="{L('outils/quel-chat/')}">{_('le test « Quel chat est fait pour moi ? »')}</a> <span class="tb-x">— {_('7 questions, 1 minute')}</span></span><nav class="langs" aria-label="{_('Langue')}">{langs}</nav></div>
<header class="site-header"><div class="bar">
  <a class="logo" href="{L('')}"><span class="paw" aria-hidden="true">🐾</span>Chatisimo <em>{_('Journal')}</em></a>
  <nav class="nav" id="nav" aria-label="{_('Navigation principale')}">{navhtml}<a class="shop" href="{CFG['shop_url']}">{_('La boutique ↗')}</a></nav>
  <a class="icon-btn" href="{L('recherche/')}" aria-label="{_('Rechercher dans le site')}" style="margin-left:auto;text-decoration:none">🔍</a>
  <button class="icon-btn menu-btn" type="button" aria-expanded="false" aria-controls="nav" aria-label="{_('Menu')}">☰</button>
</div></header>
<main id="contenu">
{body}
</main>
<footer class="site-footer">
  <div class="cols">
    <div><a class="logo" href="{L('')}"><span class="paw" aria-hidden="true">🐾</span>Chatisimo <em>{_('Journal')}</em></a>
    <p style="margin-top:12px">{esc(_(CFG['tagline']))} {_('Chaque page cite ses sources : associations félines, vétérinaires et fédérations officielles.')}</p>
    <p class="langs foot">{langs}</p></div>
    <div><h4>{_('Rubriques')}</h4><ul>{rub}</ul></div>
    <div><h4>{_('Outils')}</h4><ul>{tools}</ul></div>
    <div><h4>{_('Le site')}</h4><ul>
      <li><a href="{L('races/')}">{_('Guide des races')}</a></li><li><a href="{L('faq/')}">{_('Questions fréquentes')}</a></li>
      <li><a href="{L('recherche/')}">{_('Rechercher')}</a></li><li><a href="{L('a-propos/')}">{_('À propos et méthode')}</a></li>
      <li><a href="{L('mentions-legales/')}">{_('Mentions légales')}</a></li><li><a href="{CFG['shop_url']}">{_('Boutique Chatisimo ↗')}</a></li></ul></div>
  </div>
  <p class="legal">{_('En tant que Partenaire Amazon, je réalise un bénéfice sur les achats remplissant les conditions requises. Les liens vers Amazon sont signalés comme tels.')}
  {_('Les informations de ce site sont générales et ne remplacent pas l’avis de votre vétérinaire.')} © {datetime.date.today().year} Chatisimo.</p>
</footer>
{letter}
{js_i18n()}
<script src="{up(depth)}js/site.js" defer></script>
{extra_js}
</body>
</html>"""

def write(path, content):
    p = OUT / PFX / path; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(content, encoding="utf-8")

def card(depth, a):
    draft = f'<span class="badge-draft">{_("Brouillon")}</span>' if not a.get("published") else ""
    rub = _(CFG["rubriques"].get(a["rubrique"], {}).get("nom", ""))
    return f"""<a class="card reveal" href="{link(depth, 'journal/' + a['slug'] + '/')}" data-rub="{a['rubrique']}">
  <div class="media"><img src="{img_url(depth, a['image'])}" alt="{esc(a.get('image_alt',''))}" loading="lazy"></div>
  <div class="body"><div class="meta"><span class="kicker">{esc(rub)}</span>{draft}</div>
  <h3>{esc(a['title'])}</h3><p>{esc(a['summary'])}</p></div></a>"""

def race_card(depth, r):
    p = pic(depth, r["cover"], r["nom"]) if r["cover"] else '<span class="pic"><span class="noimg" aria-hidden="true">🐈</span></span>'
    return f"""<a class="race-card" href="{link(depth, 'races/' + r['slug'] + '/')}">{p}
  <span class="label"><strong>{esc(r['nom'])}</strong><small>{esc(r['accroche'])}</small></span></a>"""

def sources_box(items, checked=""):
    lis = "".join(f'<li><a href="{s["url"]}" target="_blank" rel="noopener">{esc(s["titre"])}</a></li>' for s in items)
    chk = f'<p class="note" style="margin:8px 0 0">{_("Informations vérifiées le")} {fdate(checked)}.</p>' if checked else ""
    return f'<div class="sources"><h2>{_("Sources")}</h2><ul>{lis}</ul>{chk}</div>'

def tool_head(eyebrow, title, lead):
    return f'<section class="page-head"><span class="sticker teal">{eyebrow}</span><h1 style="margin-top:16px">{title}</h1><p class="lead">{lead}</p></section>'

def radios(name, items, default):
    return "".join(f'<label><input type="radio" name="{name}" value="{v}"{" checked" if v == default else ""}><span>{t}</span></label>' for v, t in items)

# ---------- Articles ----------
def fix_body(depth, body):
    def repl(m):
        href = m.group(1)
        if href.startswith("/blogs/journal/"):
            return f'href="{link(depth, "journal/" + href.rstrip("/").rsplit("/",1)[1] + "/")}"'
        if href.startswith(("/pages/", "/collections/", "/products/")):
            return f'href="{CFG["shop_url"]}{href}"'
        return m.group(0)
    body = re.sub(r'href="([^"]+)"', repl, body)
    body = re.sub(r'<a href="(https?://(?!chatisimo\.com)[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', body)
    has_amz = False
    def amz(m):
        nonlocal has_amz; has_amz = True
        attrs = dict(re.findall(r'data-(\w+)="([^"]*)"', m.group(0)))
        tag = f"?tag={CFG['amazon_tag']}" if CFG["amazon_tag"] else ""
        url = f"https://{CFG['amazon_domain']}/dp/{attrs.get('amazon','')}{tag}"
        return (f'<div class="amazon-pick"><div><strong>{esc(attrs.get("title",""))}</strong><small>{esc(attrs.get("why",""))}</small></div>'
                f'<a class="btn btn-sun" href="{url}" target="_blank" rel="sponsored noopener">{_("Voir sur Amazon ↗")}</a></div>')
    body = re.sub(r'<div data-amazon="[^"]*"[^>]*></div>', amz, body)
    body = re.sub(r'<h2>(Sources[^<]*|Pour aller plus loin)</h2>\s*(<ul>.*?</ul>)', r'<div class="sources"><h2>\1</h2>\2</div>', body, flags=re.S)
    body = re.sub(r'<h2>(Bronnen|Meer lezen|Further reading)</h2>\s*(<ul>.*?</ul>)', r'<div class="sources"><h2>\1</h2>\2</div>', body, flags=re.S) if LANG != "fr" else body
    if has_amz:
        body = '<p class="disclosure">' + _("Cet article contient des liens affiliés Amazon : si vous achetez via ces liens, Chatisimo touche une petite commission, sans surcoût pour vous.") + '</p>' + body
    return body

def strip_tags(s): return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s)).strip()

# ---------- Construction ----------
def build():
    if OUT.exists(): shutil.rmtree(OUT)
    built = {}
    only = [a.split("=",1)[1] for a in sys.argv if a.startswith("--lang=")]
    for l in LANGS:
        if only and l not in only: continue
        set_lang(l)
        built[l] = build_lang(first=(l == "fr"))
    set_lang("fr")
    if not PREVIEW:
        write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">' +
              "".join(f"<url><loc>{CFG['base_url']}/{v['prefix']}{u}</loc>" + "".join(f'<xhtml:link rel="alternate" hreflang="{w["html"]}" href="{CFG["base_url"]}/{w["prefix"]}{u}"/>' for k2, w in LANGS.items() if u in built.get(k2, [])) + "</url>"
                      for k, v in LANGS.items() if k in built for u in built[k]) + "</urlset>\n")
        write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {CFG['base_url']}/sitemap.xml\n")
        write(".htaccess", "Options -Indexes\nErrorDocument 404 /index.html\nRewriteEngine On\nRewriteCond %{HTTPS} off\nRewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]\n"
              "<IfModule mod_expires.c>\nExpiresActive On\nExpiresByType image/jpeg \"access plus 1 month\"\nExpiresByType text/css \"access plus 1 week\"\nExpiresByType application/javascript \"access plus 1 week\"\n</IfModule>\n")
    n = len(list(OUT.rglob("*.html")))
    print(f"OK — {n} pages, {len(LANGS)} langues -> {OUT}{' (aperçu)' if PREVIEW else ''}")
    if MISSING:
        print(f"⚠ {len(MISSING)} textes sans traduction :")
        for l, t in sorted(MISSING)[:60]: print(f"  [{l}] {t}")

def build_lang(first=False):
    global TOOLS, OUTILS
    TOOLS = json.loads(content_path("outils.json").read_text(encoding="utf-8"))
    OUTILS = [(p, i, _(t), _(d)) for p, i, t, d in OUTILS_SRC]
    arts = load_articles(); R = load_races(); races = R["races"]
    if first: shutil.copytree(ROOT / "static", OUT)
    rubs = {k: {**v, "nom": _(v["nom"]), "desc": _(v.get("desc", ""))} for k, v in CFG["rubriques"].items()}
    index = []  # pour la recherche

    # ===== Accueil =====
    with_photo = [r for r in races if r["photos"]]
    heroimgs = "".join(pic(0, r["cover"], r["nom"], "pic fade", lazy=bool(i)) for i, r in enumerate(with_photo[:6]))
    rubhtml = "".join(f'<a class="rubrique" href="{link(0,"journal/")}#{k}"><span class="ico" aria-hidden="true">{v["ico"]}</span>{esc(v["nom"])}</a>' for k, v in rubs.items())
    rubhtml += f'<a class="rubrique" href="{link(0,"races/")}"><span class="ico" aria-hidden="true">🐈</span>{_('Races de chats')}</a>'
    feat, rest = arts[0], arts[1:5]
    tools_html = "".join(f'<a class="tool reveal" href="{link(0,p)}"><span class="big" aria-hidden="true">{ico}</span><h3>{esc(t)}</h3><p>{esc(d)}</p><span class="go">{_('Essayer →')}</span></a>' for p, ico, t, d in OUTILS)
    faq3 = "".join(f'<details><summary>{esc(f["q"])}</summary><div class="a"><p>{esc(f["r"])}</p></div></details>' for f in TOOLS["faq"][:3])
    act = CFG.get("newsletter_action", "")
    body = f"""
<section class="hero">
  <div class="reveal">
    <span class="sticker">{_('✨ Conseils vérifiés dans des sources vétérinaires')}</span>
    <h1 style="margin-top:18px">{_('Votre chat a <span class="hl">tant de choses</span> à vous dire.')}</h1>
    <p class="lead">{_('Langage, bien-être, races, aménagement : tout pour comprendre et chouchouter votre chat, sans idées reçues.')}</p>
    <div class="hero-actions"><a class="btn btn-teal" href="{link(0,'journal/')}">{_('Lire le Journal →')}</a><a class="btn" href="{link(0,'outils/quel-chat/')}">{_('Quel chat pour moi ?')}</a></div>
    <div class="stats-row"><div><strong>{len(arts)}</strong>{_('articles sourcés')}</div><div><strong>{len(races)}</strong>{_('races détaillées')}</div><div><strong>{len(OUTILS)}</strong>{_('outils gratuits')}</div></div>
  </div>
  <div class="hero-pic reveal" data-fader><span class="blob" aria-hidden="true"></span><div class="frame">{heroimgs}</div>
    <a class="float f1" href="{link(0,'outils/quel-chat/')}">{_('🧭 Test : quel chat ?')}</a>
    <a class="float f2" href="{link(0,'outils/prenoms/')}">{_('✍️ Idées de prénoms')}</a>
    <span class="float f3">💡 {_('<b>Le saviez-vous ?</b> Le Maine Coon miaule peu : il préfère les petits trilles.')}</span>
  </div>
</section>
<section class="section"><div class="rubriques">{rubhtml}</div></section>
<section class="section"><div class="section-head"><div><h2>{_('À la une')}</h2><p>{_('Des conseils concrets, avec leurs sources en fin d’article.')}</p></div><a class="btn" href="{link(0,'journal/')}">{_('Tout le Journal →')}</a></div>
<a class="feature reveal" href="{link(0,'journal/'+feat['slug']+'/')}"><img src="{img_url(0,feat['image'])}" alt="{esc(feat.get('image_alt',''))}"><div class="txt"><span class="sticker coral" style="align-self:start">{esc(rubs.get(feat['rubrique'],{}).get('nom',''))}</span><h3>{esc(feat['title'])}</h3><p style="margin:0">{esc(feat['summary'])}</p><span class="btn" style="align-self:start;margin-top:6px">{_('Lire l’article →')}</span></div></a>
<div class="grid" style="margin-top:24px">{''.join(card(0,a) for a in rest)}</div></section>
<section class="section"><div class="fact reveal"><span class="ico" aria-hidden="true">🎂</span><div><p>{_('<strong>Le saviez-vous ?</strong> Un chat d’un an a déjà l’équivalent de 15 ans humains, et 24 ans à deux ans.')}</p><small>{_('Source : International Cat Care')}</small></div><a class="btn btn-sun" href="{link(0,'outils/age-du-chat/')}">{_('Calculer l’âge de mon chat')}</a></div></section>
<section class="section" data-strip><div class="section-head"><div><h2>{_('Le guide des <span class="hl">races</span>')}</h2><p>{_('Caractère, poids, entretien : comparez avant de craquer.')}</p></div>
<div class="strip-nav"><button class="icon-btn" type="button" data-dir="prev" aria-label="{_('Défiler vers la gauche')}">←</button><button class="icon-btn" type="button" data-dir="next" aria-label="{_('Défiler vers la droite')}">→</button><a class="btn" href="{link(0,'outils/comparateur/')}">{_('Comparer')}</a></div></div>
<div class="strip">{''.join(race_card(0,r) for r in races)}</div></section>
<div class="band"><section class="section"><div class="section-head"><div><h2>{_('Nos outils <span style="color:var(--sun)">gratuits</span>')}</h2><p>{_('Pour choisir, accueillir et comprendre votre chat.')}</p></div></div>
<div class="tools">{tools_html}</div></section></div>
<section class="section"><div class="section-head"><div><h2>{_('Questions fréquentes')}</h2></div><a class="btn" href="{link(0,'faq/')}">{_('Toutes les questions →')}</a></div><div class="faq">{faq3}</div></section>
<section class="section"><div class="newsletter panel reveal" style="background:var(--teal-soft)"><div><span class="sticker">{_('💌 Gratuit')}</span><h2 style="margin-top:14px">{_('La lettre du chat')}</h2><p style="margin:0">{_('Une fois par mois : nouveaux conseils, nouvelles races et nouveautés de la boutique. Désinscription en un clic.')}</p></div>
<form data-letter="{esc(act)}" action="{esc(act) or '#'}" method="post"><label class="sr" for="nl-mail">{_('Votre e-mail')}</label><input type="hidden" name="lang" value="{LANG}"><input id="nl-mail" type="email" name="email" placeholder="{_('votre@email.be')}" required><button class="btn btn-coral" type="submit">{_('Je m’inscris')}</button></form></div></section>
<section class="section"><div class="shop-band reveal"><div><h2>{_('Des accessoires design pour chat… et pour votre intérieur.')}</h2><p>{_('Coussins, couchages, arbres à chat et créations personnalisées de l’Atelier Chatisimo.')}</p></div><a class="btn btn-sun" href="{CFG['shop_url']}">{_('Découvrir la boutique ↗')}</a></div></section>"""
    write("index.html", page(0, _("Le Journal Chatisimo — comprendre, choisir et chouchouter son chat"),
        _("Conseils vérifiés sur le comportement, le bien-être et les races de chats, avec des outils gratuits : test de race, âge du chat, plantes toxiques, prénoms."), body))

    # ===== Journal =====
    chips = f'<button class="chip on" type="button" data-filter="">{_("Tout")}</button>' + "".join(f'<button class="chip" id="{k}" type="button" data-filter="{k}">{v["ico"]} {esc(v["nom"])}</button>' for k, v in rubs.items())
    body = f"""{tool_head(_('📰 Le Journal'), _('Comprendre son chat, <span class="hl">sans idées reçues</span>'), _('Chaque article s’appuie sur des sources reconnues, citées en fin de page.'))}
<section class="section" style="margin-top:28px"><div class="opts" role="toolbar" aria-label="{_('Filtrer par rubrique')}" style="justify-content:center">{chips}</div>
<div class="grid" id="arts">{''.join(card(1,a) for a in arts)}</div><p id="empty" hidden style="text-align:center;color:var(--muted)">{_('Les premiers articles de cette rubrique arrivent bientôt.')}</p></section>
<script>(function(){{var cs=document.querySelectorAll('[data-filter]'),cards=document.querySelectorAll('#arts .card'),empty=document.getElementById('empty');
function f(k){{var n=0;cs.forEach(function(c){{c.classList.toggle('on',c.dataset.filter===k)}});cards.forEach(function(c){{var s=!k||c.dataset.rub===k;c.hidden=!s;if(s){{n++;c.classList.add('in')}}}});empty.hidden=n>0}}
cs.forEach(function(c){{c.addEventListener('click',function(){{f(c.dataset.filter);try{{history.replaceState(null,'',c.dataset.filter?'#'+c.dataset.filter:location.pathname)}}catch(e){{}}}})}});
if(location.hash)f(location.hash.slice(1));}})();</script>"""
    write("journal/index.html", page(1, _("Le Journal — articles et conseils sur les chats | Chatisimo"),
        _("Tous les articles du Journal Chatisimo : comportement, bien-être, vie à la maison, adoption et nouveautés."), body, "journal", "journal/"))

    for a in arts:
        rub = rubs.get(a["rubrique"], {})
        related = [x for x in arts if x["slug"] != a["slug"] and x["rubrique"] == a["rubrique"]][:3]
        related += [x for x in arts if x["slug"] != a["slug"] and x not in related][:3 - len(related)]
        checked = f" · {_('Sources vérifiées le')} {fdate(a['checked'])}" if a.get("checked") else ""
        draft = f'<span class="badge-draft">{_("Brouillon — non publié")}</span> ' if not a.get("published") else ""
        words = len(strip_tags(a["body"]).split())
        body = f"""<article>
<header class="page-head">{draft}<span class="sticker teal">{rub.get('ico','')} {esc(rub.get('nom',''))}</span><h1 style="margin-top:16px">{esc(a['title'])}</h1>
<p class="lead">{esc(a['summary'])}</p><p class="meta">{fdate(a.get('date',''))} · {_('{n} min de lecture').format(n=max(1, round(words/200)))}{checked}</p></header>
<div class="article-cover" data-zoom="cover" data-caption="{esc(a.get('image_alt',''))}"><img src="{img_url(2,a['image'])}" alt="{esc(a.get('image_alt',''))}"></div>
<div class="prose">{fix_body(2, a['body'])}
<p class="note">{_('Ces conseils sont généraux et ne remplacent pas l’avis de votre vétérinaire.')}</p></div>
</article>
<section class="section"><div class="section-head"><h2>{_('À lire aussi')}</h2></div><div class="grid">{''.join(card(2,x) for x in related)}</div></section>"""
        write(f"journal/{a['slug']}/index.html", page(2, f"{a['title']} | Le Journal Chatisimo", a["summary"], body, "journal",
              f"journal/{a['slug']}/", og_image=f"{CFG['base_url']}/{a['image']}", progress=True))
        index.append({"k": _("Article"), "t": a["title"], "d": a["summary"], "b": strip_tags(a["body"])[:3000], "u": link(1, "journal/" + a["slug"] + "/")})

    # ===== Races =====
    body = f"""{tool_head(_('🐈 Guide des races'), _('Trouvez la race <span class="hl">qui vous ressemble</span>'), _('Caractère, gabarit, poids adulte, entretien du pelage : des fiches construites à partir des standards et descriptions officielles de la TICA.'))}
<p style="text-align:center"><a class="btn btn-teal" href="{link(1,'outils/quel-chat/')}">{_('Faire le test « Quel chat pour moi ? »')}</a> <a class="btn" href="{link(1,'outils/comparateur/')}">{_('Comparer des races')}</a></p>
<section class="section" style="margin-top:30px"><div class="grid">{''.join(f'<div class="reveal">{race_card(1,r)}</div>' for r in races)}</div>
<p class="note" style="text-align:center;margin-top:24px">{_('De nouvelles races sont ajoutées régulièrement.')}</p></section>"""
    write("races/index.html", page(1, _("Guide des races de chats : caractère, poids, entretien | Chatisimo"),
        _("Comparez les races de chats : caractère, poids adulte, entretien du pelage et conseils, avec sources officielles."), body, "races", "races/"))

    LBL = [(k, _(t)) for k, t in [("energie","Énergie"),("calin","Besoin de câlins"),("entretien","Entretien du pelage"),("voix","Bavardage"),("enfants","Avec les enfants"),("seul","Supporte la solitude")]]
    for r in races:
        if r["photos"] and r["cover"]: r["photos"][0] = {**r["photos"][0], "src": r["cover"]}
        figs = "".join(f'<figure data-zoom="{r["slug"]}" data-caption="{esc(r["nom"])} — {_("photo")} {esc(p["artist"])}, {esc(_(p["license"]))}" style="--bg:url(\'{img_url(2,p["src"])}\')"><img src="{img_url(2,p["src"])}" alt="{esc(r["nom"])}, {_("photo")} {i+1}"{" loading=\"lazy\"" if i else ""}></figure>' for i, p in enumerate(r["photos"]))
        gallery = (f'<div class="gallery"><div class="track">{figs}</div><button class="icon-btn g-prev" type="button" aria-label="{_('Photo précédente')}">←</button><button class="icon-btn g-next" type="button" aria-label="{_('Photo suivante')}">→</button><div class="dots"></div><span class="zoom-hint">{_('🔍 Touchez pour agrandir')}</span></div>'
                   if figs else '<div class="gallery" style="aspect-ratio:4/3"><span class="noimg">🐈</span></div><p class="note">' + _('Photos en cours d’ajout.') + '</p>')
        cred = " · ".join(f'<a href="{p["page"]}" target="_blank" rel="noopener">{_("Photo")} {i+1}{" :" if LANG == "fr" else ":"} {esc(p["artist"])} ({esc(_(p["license"]))})</a>' for i, p in enumerate(r["photos"]))
        bars = "".join(f'<div class="bar-row"><span>{t}</span><div class="bar-track" role="img" aria-label="{t} : {r["scores"][k]} {_('sur 5')}"><div class="bar-fill" data-w="{r["scores"][k]*20}%"></div></div></div>' for k, t in LBL)
        car = "".join(f"<li>{esc(c)}</li>" for c in r["caractere"])
        others = [x for x in races if x["slug"] != r["slug"]]
        body = f"""<section class="page-head"><span class="sticker teal">{_('🐈 Guide des races')}</span><h1 style="margin-top:16px">{esc(r['nom'])}</h1><p class="lead">{esc(r['accroche'])}</p></section>
<div class="race-layout">
  <div class="reveal">{gallery}{f'<p class="credits" style="margin-top:12px">{_('Photos Wikimedia Commons —')} {cred}</p>' if cred else ''}</div>
  <div class="panel reveal">
    <div class="stats">
      <div class="stat"><small>{_('Origine')}</small><strong>{esc(r['origine'])}</strong></div>
      <div class="stat"><small>{_('Gabarit')}</small><strong>{esc(r['gabarit'])}</strong></div>
      <div class="stat"><small>{_('Poids femelle')}</small><strong>{esc(r['poids_f'])}</strong></div>
      <div class="stat"><small>{_('Poids mâle')}</small><strong>{esc(r['poids_m'])}</strong></div>
      <div class="stat" style="grid-column:1/-1;background:#fff"><small>{_('Espérance de vie')}</small><strong>{esc(r['esperance'])}</strong></div>
    </div>
    <p class="note">{esc(r['poids_note'])}</p>
    <h3>{_('Profil')}</h3><div class="bars">{bars}</div>
    <p class="note" style="margin-top:10px">{_('Profil indicatif établi d’après les descriptions officielles de la race.')}</p>
  </div>
</div>
<div class="prose reveal">
  <h2>{_('Caractère')}</h2><ul>{car}</ul>
  <h2>{_('Pelage et entretien')}</h2><p><strong>{esc(r['pelage'])}.</strong> {esc(r['entretien'])}</p>
  <p><strong>{_('À savoir :')}</strong> {esc(r['maturite'])}.</p>
  <h2>{_('Bon à savoir')}</h2><p>{esc(r['bon_a_savoir'])}</p>
  <p>{_('Chaque chat a sa personnalité : ces traits sont des tendances, pas des garanties. Pensez aussi aux refuges, où attendent de nombreux chats, de race ou non.')}</p>
  {sources_box(r['sources'], R['checked'])}
</div>
<section class="section" data-strip><div class="section-head"><h2>{_('Autres races')}</h2>
<div class="strip-nav"><button class="icon-btn" type="button" data-dir="prev" aria-label="{_('Défiler vers la gauche')}">←</button><button class="icon-btn" type="button" data-dir="next" aria-label="{_('Défiler vers la droite')}">→</button></div></div>
<div class="strip">{''.join(race_card(2,x) for x in others)}</div></section>"""
        og = r["cover"]
        write(f"races/{r['slug']}/index.html", page(2, _("{nom} : caractère, poids, entretien | Guide des races Chatisimo").format(nom=r['nom']),
              _("Tout savoir sur le {nom} : caractère, poids adulte, entretien du pelage et conseils, avec sources officielles.").format(nom=r['nom']), body, "races",
              f"races/{r['slug']}/", og_image=og if og.startswith("http") else (f"{CFG['base_url']}/{og}" if og else "")))
        index.append({"k": _("Race"), "t": r["nom"], "d": r["accroche"], "b": " ".join(r["caractere"]) + " " + r["pelage"], "u": link(1, "races/" + r["slug"] + "/")})

    race_data = [{"slug": r["slug"], "nom": r["nom"], "accroche": r["accroche"], "scores": r["scores"], "gabarit": r["gabarit"],
                  "poids_f": r["poids_f"], "poids_m": r["poids_m"], "esperance": r["esperance"], "pelage": r["pelage"], "entretien": r["entretien"],
                  "url": link(2, "races/" + r["slug"] + "/"), "img": img_url(2, r["cover"]) if r["cover"] else ""} for r in races]

    # ===== Outils : index =====
    body = f"""{tool_head(_('🧰 Outils'), _('Des outils <span class="hl">gratuits</span> pour votre chat'), _('Choisir une race, calculer son âge, vérifier une plante, décoder son langage, préparer son arrivée.'))}
<section class="section" style="margin-top:30px"><div class="tools">{''.join(f'<a class="tool reveal" href="{link(1,p)}"><span class="big" aria-hidden="true">{ico}</span><h3>{esc(t)}</h3><p>{esc(d)}</p><span class="go">{_('Essayer →')}</span></a>' for p, ico, t, d in OUTILS)}</div></section>"""
    write("outils/index.html", page(1, _("Outils gratuits pour les propriétaires de chats | Chatisimo"), _("Test de race, âge du chat, plantes toxiques, langage, comparateur, checklist adoption et générateur de prénoms."), body, "outils", "outils/"))
    for p, ico, t, d in OUTILS: index.append({"k": _("Outil"), "t": t, "d": d, "b": d, "u": link(1, p)})

    # Prénoms
    body = f"""{tool_head(_('✍️ Outil'), _('Générateur de <span class="hl">prénoms</span> pour chat'), _('Choisissez quelques critères, puis cliquez sur « Générer » autant de fois que vous voulez.'))}
<div class="tool-panel"><form id="name-form">
<fieldset><legend>{_('Votre chat est…')}</legend><div class="opts">{radios('sexe',[('f',_('Une femelle')),('m',_('Un mâle')),('les2',_('Peu importe'))],'f')}</div></fieldset>
<fieldset><legend>{_('Style')}</legend><div class="opts">{radios('style',[('tous',_('Tous')),('doux',_('Tout doux')),('chic',_('Chic')),('drole',_('Drôle')),('gourmand',_('Gourmand')),('nature',_('Nature')),('mythe',_('Mythologie'))],'tous')}</div></fieldset>
<fieldset><legend>{_('Couleur du pelage (facultatif)')}</legend><div class="opts">{radios('pelage',[('',_('Aucune')),('noir',_('Noir')),('blanc',_('Blanc')),('roux',_('Roux')),('gris',_('Gris')),('tigre',_('Tigré')),('tricolore',_('Tricolore'))],'')}</div></fieldset>
<p><label for="initiale"><strong>{_('Initiale (facultatif)')}</strong></label><br><input id="initiale" class="field" maxlength="1" style="width:80px;text-align:center" placeholder="A"></p>
<button class="btn btn-coral" type="submit">{_('✨ Générer des prénoms')}</button></form>
<div id="names" class="names" aria-live="polite"></div></div>"""
    write("outils/prenoms/index.html", page(2, _("Générateur de prénoms pour chat (femelle et mâle) | Chatisimo"),
        _("Trouvez un prénom pour votre chat ou votre chatte : chic, drôle, gourmand, nature ou selon la couleur du pelage."), body, "outils", "outils/prenoms/", f'<script src="{up(2)}js/prenoms.js" defer></script>'))

    # Quel chat
    qs = [("logement",_("Votre logement"),[("petit",_("Petit appartement")),("moyen",_("Appartement spacieux")),("grand",_("Maison avec de l’espace"))]),
          ("presence",_("Votre présence à la maison"),[("souvent_absent",_("Souvent absent la journée")),("parfois",_("Un peu des deux")),("toujours",_("Presque toujours là"))]),
          ("energie",_("Vous préférez un chat…"),[("calme",_("Calme et posé")),("equilibre",_("Équilibré")),("sportif",_("Très joueur et actif"))]),
          ("calins",_("Les câlins…"),[("independant",_("Il peut être indépendant")),("un_peu",_("De temps en temps")),("beaucoup",_("Le plus possible !"))]),
          ("brossage",_("Le brossage"),[("minimum",_("Le moins possible")),("hebdo",_("Une fois par semaine, ça me va")),("aime",_("J’aime m’en occuper"))]),
          ("enfants",_("Des enfants à la maison ?"),[("oui",_("Oui")),("non",_("Non"))]),
          ("voix",_("Un chat qui « parle »…"),[("silence",_("Plutôt discret")),("egal",_("Peu importe")),("bavard",_("J’adore les bavards"))])]
    qhtml = "".join(f'<fieldset class="quiz-q"><legend>{i+1}. {t}</legend><div class="opts">{radios(n,opts,"")}</div></fieldset>' for i, (n, t, opts) in enumerate(qs))
    body = f"""{tool_head(_('🧭 Outil'), _('Quel chat est <span class="hl">fait pour moi</span> ?'), _('Répondez à 7 questions sur votre quotidien : nous comparons vos réponses aux profils officiels des races.'))}
<div class="tool-panel"><form id="quiz">{qhtml}<button class="btn btn-coral" type="submit">{_('Voir mes résultats →')}</button></form><div id="quiz-results" aria-live="polite"></div></div>
<script>window.RACES={json.dumps(race_data, ensure_ascii=False)};</script>"""
    write("outils/quel-chat/index.html", page(2, _("Quel chat est fait pour moi ? Test pour choisir sa race | Chatisimo"),
        _("Logement, temps disponible, enfants, entretien : faites le test pour découvrir les races de chats qui vous correspondent."), body, "outils", "outils/quel-chat/", f'<script src="{up(2)}js/quiz.js" defer></script>'))

    js_tools = f'<script src="{up(2)}js/outils.js" defer></script>'
    # Âge
    A = TOOLS["age"]
    lab = lambda m: _("{n} mois").format(n=m) if m < 12 or m == 18 else (_("{n} an").format(n=m//12) if m == 12 else _("{n} ans").format(n=m//12))
    rows = [(m, lab(m), h) for m, h in A["mois"]] + [(y*12, _("{n} ans").format(n=y), h) for y, h in A["ans"] if y > 2]
    trs = "".join(f'<tr data-m="{m}" data-next="{rows[i+1][0] if i+1 < len(rows) else 9999}"><td>{lb}</td><td>{_("{n} ans").format(n=h)}</td></tr>' for i, (m, lb, h) in enumerate(rows))
    body = f"""{tool_head(_('🎂 Outil'), _('Quel âge a mon chat <span class="hl">en âge humain</span> ?'), _('Non, un an de chat ne vaut pas sept ans humains. Ce calculateur suit le tableau d’International Cat Care.'))}
<div class="tool-panel"><form id="age-form" class="age-row"><label>{_('Années')}<input class="field" id="ans" type="number" min="0" max="30" value="3" inputmode="numeric"></label>
<label>{_('Mois')}<select class="field" id="mois">{''.join(f'<option value="{i}">{i}</option>' for i in range(12))}</select></label>
<button class="btn btn-coral" type="submit">{_('Calculer')}</button></form>
<div id="age-out" aria-live="polite"></div>
<h2 style="margin-top:30px;font-size:1.4rem">{_('Le tableau complet')}</h2><div class="scroll"><table class="table" id="age-table"><thead><tr><th>{_('Âge du chat')}</th><th>{_('Équivalent humain')}</th></tr></thead><tbody>{trs}</tbody></table></div>
<p class="note">{_('Entre deux lignes du tableau, le calculateur fait une estimation proportionnelle. Chaque chat vieillit à son rythme : votre vétérinaire reste la référence.')}</p>
<div class="prose" style="width:auto;margin:20px 0 0;padding:0;border:0">{sources_box([A['source']])}</div></div>
<script>window.DATA={{age:{json.dumps(A, ensure_ascii=False)}}};</script>"""
    write("outils/age-du-chat/index.html", page(2, _("Âge du chat en âge humain : calculateur et tableau | Chatisimo"),
        _("Calculez l’âge de votre chat en âge humain grâce au tableau d’International Cat Care, et découvrez son stade de vie."), body, "outils", "outils/age-du-chat/", js_tools))

    # Plantes
    P = TOOLS["plantes"]
    body = f"""{tool_head(_('🌿 Outil'), _('Cette plante est-elle <span class="hl">dangereuse</span> pour mon chat ?'), _('Tapez le nom d’une plante d’intérieur ou d’une fleur courante. Données : liste de l’ASPCA (centre antipoison animal américain).'))}
<div class="tool-panel"><p class="alert">{_('🚨 Votre chat a mangé ou touché une plante toxique ? Appelez <strong>immédiatement</strong> votre vétérinaire ou un service vétérinaire de garde, même s’il semble aller bien.')}</p>
<div class="search-box" style="margin-top:18px"><label class="sr" for="plant-q">{_('Nom de la plante')}</label><input id="plant-q" class="field" type="search" placeholder="{_('Ex. : lys, monstera, orchidée…')}" autocomplete="off"></div>
<div class="opts" style="margin-top:12px"><button class="chip on" type="button" data-pf="tous">{_('Toutes')}</button><button class="chip" type="button" data-pf="toxique">{_('Toxiques')}</button><button class="chip" type="button" data-pf="ok">{_('Sans danger')}</button></div>
<div id="plant-list" class="plant-list" aria-live="polite"></div>
<p class="note" style="margin-top:16px">{_('« Non toxique » ne veut pas dire « à volonté » : selon l’ASPCA, n’importe quelle plante peut causer de légers troubles digestifs si elle est mangée. Notre liste n’est pas exhaustive.')}</p>
<div class="prose" style="width:auto;margin:20px 0 0;padding:0;border:0">{sources_box(P['sources'], '2026-12-08')}</div></div>
<script>window.DATA={{plantes:{json.dumps(P['liste'], ensure_ascii=False)}}};</script>"""
    write("outils/plantes-toxiques/index.html", page(2, _("Plantes toxiques pour les chats : la liste à vérifier | Chatisimo"),
        _("Lys, monstera, pothos, orchidée… Vérifiez si une plante est toxique pour votre chat, d’après la liste de l’ASPCA."), body, "outils", "outils/plantes-toxiques/", js_tools))

    # Langage
    G = TOOLS["langage"]
    cards_l = "".join(f'<div class="lang {s["humeur"]} reveal"><span class="ico" aria-hidden="true">{s["ico"]}</span><span class="zone">{esc(s["zone"])}</span><h3>{esc(s["signe"])}</h3><p>{esc(s["sens"])}</p></div>' for s in G["signaux"])
    body = f"""{tool_head(_('💬 Guide'), _('Le <span class="hl">langage</span> du chat'), _('Queue, oreilles, yeux, posture, voix : ce que votre chat essaie de vous dire.'))}
<section class="section" style="margin-top:26px"><div class="opts" style="justify-content:center"><span class="chip" style="border-top:6px solid var(--teal)">{_('Content')}</span><span class="chip" style="border-top:6px solid var(--sun)">{_('Curieux / joueur')}</span><span class="chip" style="border-top:6px solid #f7a072">{_('À interpréter')}</span><span class="chip" style="border-top:6px solid var(--coral)">{_('Inquiet')}</span></div>
<div class="lang-grid">{cards_l}</div>
<div class="prose" style="margin-top:30px"><h2>{_('La règle d’or')}</h2><p>{_('Ne vous fiez jamais à un seul signe : regardez l’ensemble du corps (queue, oreilles, yeux, posture) et la situation. Un chat stressé, malade ou qui a mal montre souvent des signes discrets ; en cas de changement de comportement, parlez-en à votre vétérinaire.')}</p>{sources_box(G['sources'], '2026-12-08')}</div></section>"""
    write("outils/langage-du-chat/index.html", page(2, _("Le langage du chat : queue, oreilles, yeux, ronronnement | Chatisimo"),
        _("Décodez le langage corporel de votre chat : queue dressée, clignement lent, oreilles plaquées, ronronnement… avec des sources reconnues."), body, "outils", "outils/langage-du-chat/"))
    for s in G["signaux"]: index.append({"k": _("Langage du chat"), "t": s["signe"], "d": s["sens"], "b": s["zone"], "u": link(1, "outils/langage-du-chat/")})

    # Comparateur
    def sel(i, default):
        return f'<label><span class="sr">{_("Race")} {i}</span><select class="field">' + "".join(f'<option value="{r["slug"]}"{" selected" if r["slug"] == default else ""}>{esc(r["nom"])}</option>' for r in races) + '</select></label>'
    body = f"""{tool_head(_('⚖️ Outil'), _('Comparateur de <span class="hl">races</span>'), _('Choisissez deux ou trois races pour les comparer côte à côte.'))}
<div class="tool-panel" style="width:min(94%,1100px)"><div class="cmp-sel">{sel(1,'maine-coon')}{sel(2,'ragdoll')}{sel(3,'british-shorthair')}</div>
<div class="scroll"><table class="cmp" id="cmp"></table></div>
<p class="note" style="margin-top:14px">{_('Données issues des fiches officielles de la TICA ; les points (●) sont un profil indicatif.')}</p></div>
<script>window.DATA={{races:{json.dumps(race_data, ensure_ascii=False)}}};</script>"""
    write("outils/comparateur/index.html", page(2, _("Comparateur de races de chats | Chatisimo"), _("Comparez les races de chats côte à côte : poids, espérance de vie, caractère, entretien."), body, "outils", "outils/comparateur/", js_tools))

    # Checklist adoption
    AD = TOOLS["adoption"]
    groups = ""; n = 0
    for g in AD["groupes"]:
        items = ""
        for it in g["items"]:
            n += 1; items += f'<label class="check"><input type="checkbox" id="c{n}"><span>{esc(it)}</span></label>'
        groups += f'<div class="check-group"><h2><span aria-hidden="true">{g["ico"]}</span>{esc(g["titre"])}</h2>{items}</div>'
    body = f"""{tool_head(_('✅ Outil'), _('Checklist <span class="hl">adoption</span>'), _('Tout ce qu’il faut préparer avant l’arrivée de votre chat ou chaton. Vos cases cochées restent enregistrées sur cet appareil.'))}
<div class="tool-panel" id="checklist"><p style="margin:0;font-weight:700">{_('Progression :')} <span id="cl-count">0</span></p><div class="meter" aria-hidden="true"><div></div></div>
{groups}<button class="btn" type="button" id="cl-reset">{_('Tout décocher')}</button>
<div class="prose" style="width:auto;margin:24px 0 0;padding:0;border:0">{sources_box(AD['sources'], '2026-12-08')}</div></div>"""
    write("outils/checklist-adoption/index.html", page(2, _("Checklist adoption d’un chat : tout préparer | Chatisimo"),
        _("La liste complète pour accueillir un chat ou un chaton : matériel, sécurité de la maison, santé, démarches en Belgique."), body, "outils", "outils/checklist-adoption/", js_tools))

    # FAQ
    fq = "".join(f'<details><summary>{esc(f["q"])}</summary><div class="a"><p>{esc(f["r"])}</p><p class="note">'
                 + (f'<a href="{link(1, f["lien"])}">{_("En savoir plus →")}</a>' if f["lien"] else "")
                 + (f' · <a href="{f["src"]}" target="_blank" rel="noopener">{_("Source")}</a>' if f["src"] else "") + '</p></div></details>' for f in TOOLS["faq"])
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["r"]}} for f in TOOLS["faq"]]}
    body = f"""{tool_head(_('❓ FAQ'), _('Questions <span class="hl">fréquentes</span>'), _('Des réponses courtes, chacune avec sa source.'))}
<div class="tool-panel faq">{fq}</div><script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>"""
    write("faq/index.html", page(1, _("Questions fréquentes sur les chats | Le Journal Chatisimo"), _("Âge du chat, plantes dangereuses, ronronnement, litière, puce obligatoire en Belgique : les réponses sourcées."), body, "faq", "faq/"))
    for f in TOOLS["faq"]: index.append({"k": _("FAQ"), "t": f["q"], "d": f["r"], "b": "", "u": link(1, "faq/")})
    for p in TOOLS["plantes"]["liste"]: index.append({"k": _("Plante"), "t": p["nom"], "d": _({"danger": "Très dangereuse pour les chats", "toxique": "Toxique pour les chats", "ok": "Non toxique pour les chats"}[p["statut"]]), "b": p["alias"], "u": link(1, "outils/plantes-toxiques/")})

    # Recherche
    body = f"""{tool_head(_('🔍 Recherche'), _('Rechercher dans <span class="hl">le Journal</span>'), _('Articles, races, plantes, langage du chat, questions fréquentes.'))}
<div class="tool-panel"><div class="search-box"><label class="sr" for="search-q">{_('Votre recherche')}</label><input id="search-q" class="field" type="search" placeholder="{_('Ex. : litière, griffer, Maine Coon, lys…')}" autocomplete="off" autofocus></div>
<div id="search-res" class="search-res" aria-live="polite"></div></div>
<script>window.DATA={{index:{json.dumps(index, ensure_ascii=False)},journalUrl:{json.dumps(link(1,'journal/'))}}};</script>"""
    write("recherche/index.html", page(1, _("Rechercher | Le Journal Chatisimo"), _("Recherchez dans tout le Journal Chatisimo."), body, "", "recherche/", f'<script src="{up(1)}js/outils.js" defer></script>'))

    # À propos / mentions
    body = f"""{tool_head(_('ℹ️ À propos'), _('Notre <span class="hl">méthode</span>'), _('Comment nous vérifions ce que nous publions.'))}
<div class="prose"><p>{_('Le Journal Chatisimo aide les propriétaires de chats à mieux comprendre leur compagnon et à aménager un intérieur où chat et humains se sentent bien.')}</p>
<h2>{_('Des informations vérifiées')}</h2><p>{_('Chaque article, fiche de race et outil s’appuie sur des sources reconnues : associations de protection féline (Cats Protection, International Cat Care, RSPCA), publications et écoles vétérinaires (AAFP, ISFM, université d’Édimbourg), centre antipoison animal de l’ASPCA, fédérations félines officielles (TICA) et sites officiels belges. Les sources sont citées sur chaque page, avec la date de vérification.')}</p>
<p>{_('Nos contenus sont préparés avec l’aide d’outils d’intelligence artificielle, puis contrôlés point par point dans ces sources avant publication. Vous repérez une erreur ? Écrivez-nous via la <a href="{url}">page contact de la boutique</a>.').format(url=CFG['shop_url'] + '/pages/contact')}</p>
<h2>{_('Santé')}</h2><p>{_('Nous ne donnons ni diagnostic, ni traitement, ni dosage. En cas de doute sur la santé de votre chat, consultez votre vétérinaire.')}</p>
<h2>{_('Liens et recommandations')}</h2><p>{_('Certains articles recommandent des produits de la boutique <a href="{url}">Chatisimo</a>, que nous éditons, ou des produits vendus sur Amazon via des liens affiliés. En tant que Partenaire Amazon, nous réalisons un bénéfice sur les achats remplissant les conditions requises, sans surcoût pour vous. Ces liens n’influencent pas le contenu des conseils.').format(url=CFG['shop_url'])}</p></div>"""
    write("a-propos/index.html", page(1, _("À propos et méthode | Le Journal Chatisimo"), _("Comment le Journal Chatisimo vérifie ses informations sur les chats."), body, "", "a-propos/"))
    body = f"""{tool_head(_('⚖️ Informations légales'), _('Mentions légales'), _(''))}
<div class="prose"><p><strong>{_('Éditeur :')}</strong> {_('Chatisimo, nom commercial de {name}.').format(name='Concepcion Rodriguez Jorge')}</p>
<p><strong>{_('Adresse :')}</strong> Stationlei 3, 1800 Vilvoorde, {_('Belgique')}.</p>
<p><strong>{_('Contact :')}</strong> {_('[à compléter]')}</p>
<p><strong>{_('Numéro d’entreprise :')}</strong> {_('en cours d’attribution.')}</p>
<p><strong>{_('Hébergement :')}</strong> OVH SAS, 2 rue Kellermann, 59100 Roubaix, {_('France')}.</p>
<p><strong>{_('Affiliation :')}</strong> {_('En tant que Partenaire Amazon, l’éditeur réalise un bénéfice sur les achats remplissant les conditions requises.')}</p>
<p><strong>{_('Photos :')}</strong> {_('les photos des races proviennent de Wikimedia Commons, sous licences libres ; l’auteur et la licence sont indiqués sous chaque galerie.')}</p>
<p><strong>{_('Données personnelles :')}</strong> {_('ce site ne dépose pas de cookie publicitaire. L’adresse e-mail laissée pour « La lettre du chat » sert uniquement à envoyer cette lettre ; vous pouvez vous désinscrire à tout moment. Les cases cochées de la checklist restent sur votre appareil. Les polices sont chargées depuis Google Fonts.')}</p></div>"""
    write("mentions-legales/index.html", page(1, _("Mentions légales | Le Journal Chatisimo"), _("Mentions légales du Journal Chatisimo."), body, "", "mentions-legales/"))

    urls = ["", "journal/", "races/", "outils/", "faq/", "a-propos/", "mentions-legales/", "recherche/"] + [p for p, *_x in OUTILS] + \
           [f"journal/{a['slug']}/" for a in arts] + [f"races/{r['slug']}/" for r in races]
    return urls

if __name__ == "__main__":
    build()
