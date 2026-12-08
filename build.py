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
TOOLS = json.loads((ROOT / "content/outils.json").read_text(encoding="utf-8"))
esc = html.escape
MOIS = ["janvier","février","mars","avril","mai","juin","juillet","août","septembre","octobre","novembre","décembre"]
OUTILS = [
    ("outils/quel-chat/", "🧭", "Quel chat est fait pour moi ?", "7 questions pour trouver les races qui collent à votre quotidien."),
    ("outils/age-du-chat/", "🎂", "Âge du chat en âge humain", "Le calculateur basé sur le tableau d’International Cat Care."),
    ("outils/plantes-toxiques/", "🌿", "Plantes toxiques pour les chats", "Cherchez une plante : dangereuse ou sans risque ?"),
    ("outils/langage-du-chat/", "💬", "Le langage du chat", "Queue, oreilles, yeux, ronronnement : ce qu’il vous dit."),
    ("outils/comparateur/", "⚖️", "Comparateur de races", "Deux ou trois races côte à côte : poids, caractère, entretien."),
    ("outils/checklist-adoption/", "✅", "Checklist adoption", "Tout ce qu’il faut avant l’arrivée de votre chat, à cocher."),
    ("outils/prenoms/", "✍️", "Générateur de prénoms", "Femelle ou mâle, chic, drôle, gourmand ou selon le pelage."),
]

def fdate(d):
    if not d: return ""
    y, m, j = d.split("-"); return f"{int(j)} {MOIS[int(m)-1]} {y}"

def link(depth, path):
    pre = "../" * depth
    if PREVIEW: return pre + path + "index.html"
    return pre + path if path else (pre or "./")

def img_url(depth, src):
    return src if src.startswith("http") else "../" * depth + src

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

def load_articles():
    arts = []
    for f in sorted((ROOT / "content/articles").glob("*.html")):
        raw = f.read_text(encoding="utf-8")
        m = re.match(r"\s*<!--(.*?)-->(.*)", raw, re.S)
        meta = json.loads(m.group(1)); meta["slug"] = f.stem; meta["body"] = m.group(2).strip()
        meta.setdefault("rubrique", "vivre")
        meta["image"] = local_image(meta["image"], f.stem)
        if meta.get("published") or PREVIEW: arts.append(meta)
    arts.sort(key=lambda a: (a.get("published", False), a.get("date", "")), reverse=True)
    return arts

def load_races():
    data = json.loads((ROOT / "content/races.json").read_text(encoding="utf-8"))
    photos = json.loads((ROOT / "content/photos.json").read_text(encoding="utf-8"))
    for r in data["races"]:
        lst = []
        for i, (h, name, artist, lic) in enumerate(photos.get(r["slug"], [])):
            local = ROOT / f"static/img/races/{r['slug']}-{i+1}.jpg"
            q = quote(name)
            src = f"img/races/{local.name}" if local.exists() else f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h}/{q}/1280px-{q}"
            lst.append({"src": src, "local": local.exists(), "artist": artist, "license": lic, "page": f"https://commons.wikimedia.org/wiki/File:{q}"})
        lst = sorted(lst, key=lambda x: not x["local"])
        r["photos"] = [x for x in lst if x["local"]] if PREVIEW else lst
    return data

# ---------- Mise en page ----------
def page(depth, title, desc, body, current="", canonical="", extra_js="", og_image="", progress=False):
    L = lambda p: link(depth, p)
    nav = [("journal/", "Le Journal", "journal"), ("races/", "Races", "races"), ("outils/", "Outils", "outils"), ("faq/", "FAQ", "faq")]
    navhtml = "".join(f'<a href="{L(p)}"{" aria-current=\"page\"" if k == current else ""}>{t}</a>' for p, t, k in nav)
    can = f'<link rel="canonical" href="{CFG["base_url"]}/{canonical}">' if not PREVIEW else '<meta name="robots" content="noindex">'
    og = f'<meta property="og:image" content="{esc(og_image)}">' if og_image.startswith("http") else ""
    search_meta = ('<meta name="claude:search" content="Aperçu du blog Le Journal Chatisimo, style Lagon turquoise, corail et jaune : articles sur les chats, '
                   'guide des races avec galeries et zoom, test pour choisir sa race, calculateur d’âge, plantes toxiques, langage du chat, comparateur, checklist adoption, FAQ et recherche.">') if PREVIEW else ""
    rub = "".join(f'<li><a href="{L("journal/")}#{k}">{esc(v["nom"])}</a></li>' for k, v in CFG["rubriques"].items())
    tools = "".join(f'<li><a href="{L(p)}">{esc(t)}</a></li>' for p, _, t, _ in OUTILS)
    act = CFG.get("newsletter_action", "")
    letter = f"""<aside class="slidein" aria-hidden="true" aria-label="Inscription à la lettre du chat"><button class="x" type="button" aria-label="Fermer">✕</button>
<h3>💌 La lettre du chat</h3><p>Une fois par mois : nos nouveaux conseils, les nouvelles races du guide et les nouveautés de la boutique.</p>
<form data-letter="{esc(act)}" action="{esc(act) or '#'}" method="post"><label class="sr" for="sl-mail">Votre e-mail</label><input id="sl-mail" type="email" name="email" placeholder="votre@email.be" required><button class="btn btn-coral" type="submit" style="min-height:46px;padding:8px 18px">OK</button></form></aside>"""
    return f"""<!DOCTYPE html>
<html lang="fr-BE">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>{search_meta}
<meta name="description" content="{esc(desc)}">
{can}
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:type" content="website">{og}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Fraunces:opsz,wght@9..144,700;9..144,800;9..144,900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{'../'*depth}css/site.css">
<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>🐾</text></svg>">
</head>
<body>
{'<div class="progress" aria-hidden="true"></div>' if progress else ''}
<a class="skip" href="#contenu">Aller au contenu</a>
<div class="topbar">🧭 Nouveau : <a href="{L('outils/quel-chat/')}">le test « Quel chat est fait pour moi ? »</a> — 7 questions, 1 minute</div>
<header class="site-header"><div class="bar">
  <a class="logo" href="{L('')}"><span class="paw" aria-hidden="true">🐾</span>Chatisimo <em>Journal</em></a>
  <nav class="nav" id="nav" aria-label="Navigation principale">{navhtml}<a class="shop" href="{CFG['shop_url']}">La boutique ↗</a></nav>
  <a class="icon-btn" href="{L('recherche/')}" aria-label="Rechercher dans le site" style="margin-left:auto;text-decoration:none">🔍</a>
  <button class="icon-btn menu-btn" type="button" aria-expanded="false" aria-controls="nav" aria-label="Menu">☰</button>
</div></header>
<main id="contenu">
{body}
</main>
<footer class="site-footer">
  <div class="cols">
    <div><a class="logo" href="{L('')}"><span class="paw" aria-hidden="true">🐾</span>Chatisimo <em>Journal</em></a>
    <p style="margin-top:12px">{esc(CFG['tagline'])} Chaque page cite ses sources : associations félines, vétérinaires et fédérations officielles.</p></div>
    <div><h4>Rubriques</h4><ul>{rub}</ul></div>
    <div><h4>Outils</h4><ul>{tools}</ul></div>
    <div><h4>Le site</h4><ul>
      <li><a href="{L('races/')}">Guide des races</a></li><li><a href="{L('faq/')}">Questions fréquentes</a></li>
      <li><a href="{L('recherche/')}">Rechercher</a></li><li><a href="{L('a-propos/')}">À propos et méthode</a></li>
      <li><a href="{L('mentions-legales/')}">Mentions légales</a></li><li><a href="{CFG['shop_url']}">Boutique Chatisimo ↗</a></li></ul></div>
  </div>
  <p class="legal">En tant que Partenaire Amazon, je réalise un bénéfice sur les achats remplissant les conditions requises. Les liens vers Amazon sont signalés comme tels.
  Les informations de ce site sont générales et ne remplacent pas l’avis de votre vétérinaire. © {datetime.date.today().year} Chatisimo.</p>
</footer>
{letter}
<script src="{'../'*depth}js/site.js" defer></script>
{extra_js}
</body>
</html>"""

def write(path, content):
    p = OUT / path; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(content, encoding="utf-8")

def card(depth, a):
    draft = '<span class="badge-draft">Brouillon</span>' if not a.get("published") else ""
    rub = CFG["rubriques"].get(a["rubrique"], {}).get("nom", "")
    return f"""<a class="card reveal" href="{link(depth, 'journal/' + a['slug'] + '/')}" data-rub="{a['rubrique']}">
  <div class="media"><img src="{img_url(depth, a['image'])}" alt="{esc(a.get('image_alt',''))}" loading="lazy"></div>
  <div class="body"><div class="meta"><span class="kicker">{esc(rub)}</span>{draft}</div>
  <h3>{esc(a['title'])}</h3><p>{esc(a['summary'])}</p></div></a>"""

def race_card(depth, r):
    ph = r["photos"][0]["src"] if r["photos"] else ""
    pic = f'<img src="{img_url(depth, ph)}" alt="{esc(r["nom"])}" loading="lazy">' if ph else '<span class="noimg" aria-hidden="true">🐈</span>'
    return f"""<a class="race-card" href="{link(depth, 'races/' + r['slug'] + '/')}">{pic}
  <span class="label"><strong>{esc(r['nom'])}</strong><small>{esc(r['accroche'])}</small></span></a>"""

def sources_box(items, checked=""):
    lis = "".join(f'<li><a href="{s["url"]}" target="_blank" rel="noopener">{esc(s["titre"])}</a></li>' for s in items)
    chk = f'<p class="note" style="margin:8px 0 0">Informations vérifiées le {fdate(checked)}.</p>' if checked else ""
    return f'<div class="sources"><h2>Sources</h2><ul>{lis}</ul>{chk}</div>'

def tool_head(eyebrow, title, lead):
    return f'<section class="page-head"><span class="sticker teal">{eyebrow}</span><h1 style="margin-top:16px">{title}</h1><p class="lead">{lead}</p></section>'

def radios(name, items, default):
    return "".join(f'<label><input type="radio" name="{name}" value="{v}"{" checked" if v == default else ""}><span>{t}</span></label>' for v, t in items)

# ---------- Articles ----------
def fix_body(depth, body):
    def repl(m):
        href = m.group(1)
        if href.startswith("/blogs/journal/"):
            return f'href="{link(depth, "journal/" + href.rsplit("/",1)[1] + "/")}"'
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
                f'<a class="btn btn-sun" href="{url}" target="_blank" rel="sponsored noopener">Voir sur Amazon ↗</a></div>')
    body = re.sub(r'<div data-amazon="[^"]*"[^>]*></div>', amz, body)
    body = re.sub(r'<h2>(Sources[^<]*|Pour aller plus loin)</h2>\s*(<ul>.*?</ul>)', r'<div class="sources"><h2>\1</h2>\2</div>', body, flags=re.S)
    if has_amz:
        body = '<p class="disclosure">Cet article contient des liens affiliés Amazon : si vous achetez via ces liens, Chatisimo touche une petite commission, sans surcoût pour vous.</p>' + body
    return body

def strip_tags(s): return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s)).strip()

# ---------- Construction ----------
def build():
    if OUT.exists(): shutil.rmtree(OUT)
    arts = load_articles(); R = load_races(); races = R["races"]
    shutil.copytree(ROOT / "static", OUT)
    rubs = CFG["rubriques"]
    index = []  # pour la recherche

    # ===== Accueil =====
    with_photo = [r for r in races if r["photos"]]
    heroimgs = "".join(f'<img class="fade" src="{img_url(0, r["photos"][0]["src"])}" alt="{esc(r["nom"])}"{" loading=\"lazy\"" if i else ""}>' for i, r in enumerate(with_photo[:6]))
    rubhtml = "".join(f'<a class="rubrique" href="{link(0,"journal/")}#{k}"><span class="ico" aria-hidden="true">{v["ico"]}</span>{esc(v["nom"])}</a>' for k, v in rubs.items())
    rubhtml += f'<a class="rubrique" href="{link(0,"races/")}"><span class="ico" aria-hidden="true">🐈</span>Races de chats</a>'
    feat, rest = arts[0], arts[1:5]
    tools_html = "".join(f'<a class="tool reveal" href="{link(0,p)}"><span class="big" aria-hidden="true">{ico}</span><h3>{esc(t)}</h3><p>{esc(d)}</p><span class="go">Essayer →</span></a>' for p, ico, t, d in OUTILS)
    faq3 = "".join(f'<details><summary>{esc(f["q"])}</summary><div class="a"><p>{esc(f["r"])}</p></div></details>' for f in TOOLS["faq"][:3])
    act = CFG.get("newsletter_action", "")
    body = f"""
<section class="hero">
  <div class="reveal">
    <span class="sticker">✨ Conseils vérifiés dans des sources vétérinaires</span>
    <h1 style="margin-top:18px">Votre chat a <span class="hl">tant de choses</span> à vous dire.</h1>
    <p class="lead">Langage, bien-être, races, aménagement : tout pour comprendre et chouchouter votre chat, sans idées reçues.</p>
    <div class="hero-actions"><a class="btn btn-teal" href="{link(0,'journal/')}">Lire le Journal →</a><a class="btn" href="{link(0,'outils/quel-chat/')}">Quel chat pour moi ?</a></div>
    <div class="stats-row"><div><strong>{len(arts)}</strong>articles sourcés</div><div><strong>{len(races)}</strong>races détaillées</div><div><strong>{len(OUTILS)}</strong>outils gratuits</div></div>
  </div>
  <div class="hero-pic reveal" data-fader><span class="blob" aria-hidden="true"></span><div class="frame">{heroimgs}</div>
    <a class="float f1" href="{link(0,'outils/quel-chat/')}">🧭 Test : quel chat ?</a>
    <a class="float f2" href="{link(0,'outils/prenoms/')}">✍️ Idées de prénoms</a>
    <span class="float f3">💡 <b>Le saviez-vous ?</b> Le Maine Coon miaule peu : il préfère les petits trilles.</span>
  </div>
</section>
<section class="section"><div class="rubriques">{rubhtml}</div></section>
<section class="section"><div class="section-head"><div><h2>À la une</h2><p>Des conseils concrets, avec leurs sources en fin d’article.</p></div><a class="btn" href="{link(0,'journal/')}">Tout le Journal →</a></div>
<a class="feature reveal" href="{link(0,'journal/'+feat['slug']+'/')}"><img src="{img_url(0,feat['image'])}" alt="{esc(feat.get('image_alt',''))}"><div class="txt"><span class="sticker coral" style="align-self:start">{esc(rubs.get(feat['rubrique'],{}).get('nom',''))}</span><h3>{esc(feat['title'])}</h3><p style="margin:0">{esc(feat['summary'])}</p><span class="btn" style="align-self:start;margin-top:6px">Lire l’article →</span></div></a>
<div class="grid" style="margin-top:24px">{''.join(card(0,a) for a in rest)}</div></section>
<section class="section"><div class="fact reveal"><span class="ico" aria-hidden="true">🎂</span><div><p><strong>Le saviez-vous ?</strong> Un chat d’un an a déjà l’équivalent de 15 ans humains, et 24 ans à deux ans.</p><small>Source : International Cat Care</small></div><a class="btn btn-sun" href="{link(0,'outils/age-du-chat/')}">Calculer l’âge de mon chat</a></div></section>
<section class="section" data-strip><div class="section-head"><div><h2>Le guide des <span class="hl">races</span></h2><p>Caractère, poids, entretien : comparez avant de craquer.</p></div>
<div class="strip-nav"><button class="icon-btn" type="button" data-dir="prev" aria-label="Défiler vers la gauche">←</button><button class="icon-btn" type="button" data-dir="next" aria-label="Défiler vers la droite">→</button><a class="btn" href="{link(0,'outils/comparateur/')}">Comparer</a></div></div>
<div class="strip">{''.join(race_card(0,r) for r in races)}</div></section>
<div class="band"><section class="section"><div class="section-head"><div><h2>Nos outils <span style="color:var(--sun)">gratuits</span></h2><p>Pour choisir, accueillir et comprendre votre chat.</p></div></div>
<div class="tools">{tools_html}</div></section></div>
<section class="section"><div class="section-head"><div><h2>Questions fréquentes</h2></div><a class="btn" href="{link(0,'faq/')}">Toutes les questions →</a></div><div class="faq">{faq3}</div></section>
<section class="section"><div class="newsletter panel reveal" style="background:var(--teal-soft)"><div><span class="sticker">💌 Gratuit</span><h2 style="margin-top:14px">La lettre du chat</h2><p style="margin:0">Une fois par mois : nouveaux conseils, nouvelles races et nouveautés de la boutique. Désinscription en un clic.</p></div>
<form data-letter="{esc(act)}" action="{esc(act) or '#'}" method="post"><label class="sr" for="nl-mail">Votre e-mail</label><input id="nl-mail" type="email" name="email" placeholder="votre@email.be" required><button class="btn btn-coral" type="submit">Je m’inscris</button></form></div></section>
<section class="section"><div class="shop-band reveal"><div><h2>Des accessoires design pour chat… et pour votre intérieur.</h2><p>Coussins, couchages, arbres à chat et créations personnalisées de l’Atelier Chatisimo.</p></div><a class="btn btn-sun" href="{CFG['shop_url']}">Découvrir la boutique ↗</a></div></section>"""
    write("index.html", page(0, "Le Journal Chatisimo — comprendre, choisir et chouchouter son chat",
        "Conseils vérifiés sur le comportement, le bien-être et les races de chats, avec des outils gratuits : test de race, âge du chat, plantes toxiques, prénoms.", body))

    # ===== Journal =====
    chips = '<button class="chip on" type="button" data-filter="">Tout</button>' + "".join(f'<button class="chip" id="{k}" type="button" data-filter="{k}">{v["ico"]} {esc(v["nom"])}</button>' for k, v in rubs.items())
    body = f"""{tool_head('📰 Le Journal', 'Comprendre son chat, <span class="hl">sans idées reçues</span>', 'Chaque article s’appuie sur des sources reconnues, citées en fin de page.')}
<section class="section" style="margin-top:28px"><div class="opts" role="toolbar" aria-label="Filtrer par rubrique" style="justify-content:center">{chips}</div>
<div class="grid" id="arts">{''.join(card(1,a) for a in arts)}</div><p id="empty" hidden style="text-align:center;color:var(--muted)">Les premiers articles de cette rubrique arrivent bientôt.</p></section>
<script>(function(){{var cs=document.querySelectorAll('[data-filter]'),cards=document.querySelectorAll('#arts .card'),empty=document.getElementById('empty');
function f(k){{var n=0;cs.forEach(function(c){{c.classList.toggle('on',c.dataset.filter===k)}});cards.forEach(function(c){{var s=!k||c.dataset.rub===k;c.hidden=!s;if(s){{n++;c.classList.add('in')}}}});empty.hidden=n>0}}
cs.forEach(function(c){{c.addEventListener('click',function(){{f(c.dataset.filter);try{{history.replaceState(null,'',c.dataset.filter?'#'+c.dataset.filter:location.pathname)}}catch(e){{}}}})}});
if(location.hash)f(location.hash.slice(1));}})();</script>"""
    write("journal/index.html", page(1, "Le Journal — articles et conseils sur les chats | Chatisimo",
        "Tous les articles du Journal Chatisimo : comportement, bien-être, vie à la maison, adoption et nouveautés.", body, "journal", "journal/"))

    for a in arts:
        rub = rubs.get(a["rubrique"], {})
        related = [x for x in arts if x["slug"] != a["slug"] and x["rubrique"] == a["rubrique"]][:3]
        related += [x for x in arts if x["slug"] != a["slug"] and x not in related][:3 - len(related)]
        checked = f" · Sources vérifiées le {fdate(a['checked'])}" if a.get("checked") else ""
        draft = '<span class="badge-draft">Brouillon — non publié</span> ' if not a.get("published") else ""
        words = len(strip_tags(a["body"]).split())
        body = f"""<article>
<header class="page-head">{draft}<span class="sticker teal">{rub.get('ico','')} {esc(rub.get('nom',''))}</span><h1 style="margin-top:16px">{esc(a['title'])}</h1>
<p class="lead">{esc(a['summary'])}</p><p class="meta">{fdate(a.get('date',''))} · {max(1, round(words/200))} min de lecture{checked}</p></header>
<div class="article-cover" data-zoom="cover" data-caption="{esc(a.get('image_alt',''))}"><img src="{img_url(2,a['image'])}" alt="{esc(a.get('image_alt',''))}"></div>
<div class="prose">{fix_body(2, a['body'])}
<p class="note">Ces conseils sont généraux et ne remplacent pas l’avis de votre vétérinaire.</p></div>
</article>
<section class="section"><div class="section-head"><h2>À lire aussi</h2></div><div class="grid">{''.join(card(2,x) for x in related)}</div></section>"""
        write(f"journal/{a['slug']}/index.html", page(2, f"{a['title']} | Le Journal Chatisimo", a["summary"], body, "journal",
              f"journal/{a['slug']}/", og_image=f"{CFG['base_url']}/{a['image']}", progress=True))
        index.append({"k": "Article", "t": a["title"], "d": a["summary"], "b": strip_tags(a["body"])[:3000], "u": link(1, "journal/" + a["slug"] + "/")})

    # ===== Races =====
    body = f"""{tool_head('🐈 Guide des races', 'Trouvez la race <span class="hl">qui vous ressemble</span>', 'Caractère, gabarit, poids adulte, entretien du pelage : des fiches construites à partir des standards et descriptions officielles de la TICA.')}
<p style="text-align:center"><a class="btn btn-teal" href="{link(1,'outils/quel-chat/')}">Faire le test « Quel chat pour moi ? »</a> <a class="btn" href="{link(1,'outils/comparateur/')}">Comparer des races</a></p>
<section class="section" style="margin-top:30px"><div class="grid">{''.join(f'<div class="reveal">{race_card(1,r)}</div>' for r in races)}</div>
<p class="note" style="text-align:center;margin-top:24px">De nouvelles races sont ajoutées régulièrement.</p></section>"""
    write("races/index.html", page(1, "Guide des races de chats : caractère, poids, entretien | Chatisimo",
        "Comparez les races de chats : caractère, poids adulte, entretien du pelage et conseils, avec sources officielles.", body, "races", "races/"))

    LBL = [("energie","Énergie"),("calin","Besoin de câlins"),("entretien","Entretien du pelage"),("voix","Bavardage"),("enfants","Avec les enfants"),("seul","Supporte la solitude")]
    for r in races:
        figs = "".join(f'<figure data-zoom="{r["slug"]}" data-caption="{esc(r["nom"])} — photo {esc(p["artist"])}, {esc(p["license"])}"><img src="{img_url(2,p["src"])}" alt="{esc(r["nom"])}, photo {i+1}"{" loading=\"lazy\"" if i else ""}></figure>' for i, p in enumerate(r["photos"]))
        gallery = (f'<div class="gallery"><div class="track">{figs}</div><button class="icon-btn g-prev" type="button" aria-label="Photo précédente">←</button><button class="icon-btn g-next" type="button" aria-label="Photo suivante">→</button><div class="dots"></div><span class="zoom-hint">🔍 Touchez pour agrandir</span></div>'
                   if figs else '<div class="gallery" style="aspect-ratio:4/3"><span class="noimg">🐈</span></div><p class="note">Photos en cours d’ajout.</p>')
        cred = " · ".join(f'<a href="{p["page"]}" target="_blank" rel="noopener">Photo {i+1} : {esc(p["artist"])} ({esc(p["license"])})</a>' for i, p in enumerate(r["photos"]))
        bars = "".join(f'<div class="bar-row"><span>{t}</span><div class="bar-track" role="img" aria-label="{t} : {r["scores"][k]} sur 5"><div class="bar-fill" data-w="{r["scores"][k]*20}%"></div></div></div>' for k, t in LBL)
        car = "".join(f"<li>{esc(c)}</li>" for c in r["caractere"])
        others = [x for x in races if x["slug"] != r["slug"]]
        body = f"""<section class="page-head"><span class="sticker teal">🐈 Guide des races</span><h1 style="margin-top:16px">{esc(r['nom'])}</h1><p class="lead">{esc(r['accroche'])}</p></section>
<div class="race-layout">
  <div class="reveal">{gallery}{f'<p class="credits" style="margin-top:12px">Photos Wikimedia Commons — {cred}</p>' if cred else ''}</div>
  <div class="panel reveal">
    <div class="stats">
      <div class="stat"><small>Origine</small><strong>{esc(r['origine'])}</strong></div>
      <div class="stat"><small>Gabarit</small><strong>{esc(r['gabarit'])}</strong></div>
      <div class="stat"><small>Poids femelle</small><strong>{esc(r['poids_f'])}</strong></div>
      <div class="stat"><small>Poids mâle</small><strong>{esc(r['poids_m'])}</strong></div>
      <div class="stat" style="grid-column:1/-1;background:#fff"><small>Espérance de vie</small><strong>{esc(r['esperance'])}</strong></div>
    </div>
    <p class="note">{esc(r['poids_note'])}</p>
    <h3>Profil</h3><div class="bars">{bars}</div>
    <p class="note" style="margin-top:10px">Profil indicatif établi d’après les descriptions officielles de la race.</p>
  </div>
</div>
<div class="prose reveal">
  <h2>Caractère</h2><ul>{car}</ul>
  <h2>Pelage et entretien</h2><p><strong>{esc(r['pelage'])}.</strong> {esc(r['entretien'])}</p>
  <p><strong>À savoir :</strong> {esc(r['maturite'])}.</p>
  <h2>Bon à savoir</h2><p>{esc(r['bon_a_savoir'])}</p>
  <p>Chaque chat a sa personnalité : ces traits sont des tendances, pas des garanties. Pensez aussi aux refuges, où attendent de nombreux chats, de race ou non.</p>
  {sources_box(r['sources'], R['checked'])}
</div>
<section class="section" data-strip><div class="section-head"><h2>Autres races</h2>
<div class="strip-nav"><button class="icon-btn" type="button" data-dir="prev" aria-label="Défiler vers la gauche">←</button><button class="icon-btn" type="button" data-dir="next" aria-label="Défiler vers la droite">→</button></div></div>
<div class="strip">{''.join(race_card(2,x) for x in others)}</div></section>"""
        og = r["photos"][0]["src"] if r["photos"] else ""
        write(f"races/{r['slug']}/index.html", page(2, f"{r['nom']} : caractère, poids, entretien | Guide des races Chatisimo",
              f"Tout savoir sur le {r['nom']} : caractère, poids adulte, entretien du pelage et conseils, avec sources officielles.", body, "races",
              f"races/{r['slug']}/", og_image=og if og.startswith("http") else (f"{CFG['base_url']}/{og}" if og else "")))
        index.append({"k": "Race", "t": r["nom"], "d": r["accroche"], "b": " ".join(r["caractere"]) + " " + r["pelage"], "u": link(1, "races/" + r["slug"] + "/")})

    race_data = [{"slug": r["slug"], "nom": r["nom"], "accroche": r["accroche"], "scores": r["scores"], "gabarit": r["gabarit"],
                  "poids_f": r["poids_f"], "poids_m": r["poids_m"], "esperance": r["esperance"], "pelage": r["pelage"], "entretien": r["entretien"],
                  "url": link(2, "races/" + r["slug"] + "/"), "img": img_url(2, r["photos"][0]["src"]) if r["photos"] else ""} for r in races]

    # ===== Outils : index =====
    body = f"""{tool_head('🧰 Outils', 'Des outils <span class="hl">gratuits</span> pour votre chat', 'Choisir une race, calculer son âge, vérifier une plante, décoder son langage, préparer son arrivée.')}
<section class="section" style="margin-top:30px"><div class="tools">{''.join(f'<a class="tool reveal" href="{link(1,p)}"><span class="big" aria-hidden="true">{ico}</span><h3>{esc(t)}</h3><p>{esc(d)}</p><span class="go">Essayer →</span></a>' for p, ico, t, d in OUTILS)}</div></section>"""
    write("outils/index.html", page(1, "Outils gratuits pour les propriétaires de chats | Chatisimo", "Test de race, âge du chat, plantes toxiques, langage, comparateur, checklist adoption et générateur de prénoms.", body, "outils", "outils/"))
    for p, ico, t, d in OUTILS: index.append({"k": "Outil", "t": t, "d": d, "b": d, "u": link(1, p)})

    # Prénoms
    body = f"""{tool_head('✍️ Outil', 'Générateur de <span class="hl">prénoms</span> pour chat', 'Choisissez quelques critères, puis cliquez sur « Générer » autant de fois que vous voulez.')}
<div class="tool-panel"><form id="name-form">
<fieldset><legend>Votre chat est…</legend><div class="opts">{radios('sexe',[('f','Une femelle'),('m','Un mâle'),('les2','Peu importe')],'f')}</div></fieldset>
<fieldset><legend>Style</legend><div class="opts">{radios('style',[('tous','Tous'),('doux','Tout doux'),('chic','Chic'),('drole','Drôle'),('gourmand','Gourmand'),('nature','Nature'),('mythe','Mythologie')],'tous')}</div></fieldset>
<fieldset><legend>Couleur du pelage (facultatif)</legend><div class="opts">{radios('pelage',[('','Aucune'),('noir','Noir'),('blanc','Blanc'),('roux','Roux'),('gris','Gris'),('tigre','Tigré'),('tricolore','Tricolore')],'')}</div></fieldset>
<p><label for="initiale"><strong>Initiale (facultatif)</strong></label><br><input id="initiale" class="field" maxlength="1" style="width:80px;text-align:center" placeholder="A"></p>
<button class="btn btn-coral" type="submit">✨ Générer des prénoms</button></form>
<div id="names" class="names" aria-live="polite"></div></div>"""
    write("outils/prenoms/index.html", page(2, "Générateur de prénoms pour chat (femelle et mâle) | Chatisimo",
        "Trouvez un prénom pour votre chat ou votre chatte : chic, drôle, gourmand, nature ou selon la couleur du pelage.", body, "outils", "outils/prenoms/", '<script src="../../js/prenoms.js" defer></script>'))

    # Quel chat
    qs = [("logement","Votre logement",[("petit","Petit appartement"),("moyen","Appartement spacieux"),("grand","Maison avec de l’espace")]),
          ("presence","Votre présence à la maison",[("souvent_absent","Souvent absent la journée"),("parfois","Un peu des deux"),("toujours","Presque toujours là")]),
          ("energie","Vous préférez un chat…",[("calme","Calme et posé"),("equilibre","Équilibré"),("sportif","Très joueur et actif")]),
          ("calins","Les câlins…",[("independant","Il peut être indépendant"),("un_peu","De temps en temps"),("beaucoup","Le plus possible !")]),
          ("brossage","Le brossage",[("minimum","Le moins possible"),("hebdo","Une fois par semaine, ça me va"),("aime","J’aime m’en occuper")]),
          ("enfants","Des enfants à la maison ?",[("oui","Oui"),("non","Non")]),
          ("voix","Un chat qui « parle »…",[("silence","Plutôt discret"),("egal","Peu importe"),("bavard","J’adore les bavards")])]
    qhtml = "".join(f'<fieldset class="quiz-q"><legend>{i+1}. {t}</legend><div class="opts">{radios(n,opts,"")}</div></fieldset>' for i, (n, t, opts) in enumerate(qs))
    body = f"""{tool_head('🧭 Outil', 'Quel chat est <span class="hl">fait pour moi</span> ?', 'Répondez à 7 questions sur votre quotidien : nous comparons vos réponses aux profils officiels des races.')}
<div class="tool-panel"><form id="quiz">{qhtml}<button class="btn btn-coral" type="submit">Voir mes résultats →</button></form><div id="quiz-results" aria-live="polite"></div></div>
<script>window.RACES={json.dumps(race_data, ensure_ascii=False)};</script>"""
    write("outils/quel-chat/index.html", page(2, "Quel chat est fait pour moi ? Test pour choisir sa race | Chatisimo",
        "Logement, temps disponible, enfants, entretien : faites le test pour découvrir les races de chats qui vous correspondent.", body, "outils", "outils/quel-chat/", '<script src="../../js/quiz.js" defer></script>'))

    js_tools = '<script src="../../js/outils.js" defer></script>'
    # Âge
    A = TOOLS["age"]
    lab = lambda m: f"{m} mois" if m < 12 or m == 18 else (f"{m//12} an" if m == 12 else f"{m//12} ans")
    rows = [(m, lab(m), h) for m, h in A["mois"]] + [(y*12, f"{y} ans", h) for y, h in A["ans"] if y > 2]
    trs = "".join(f'<tr data-m="{m}" data-next="{rows[i+1][0] if i+1 < len(rows) else 9999}"><td>{lb}</td><td>{h} ans</td></tr>' for i, (m, lb, h) in enumerate(rows))
    body = f"""{tool_head('🎂 Outil', 'Quel âge a mon chat <span class="hl">en âge humain</span> ?', 'Non, un an de chat ne vaut pas sept ans humains. Ce calculateur suit le tableau d’International Cat Care.')}
<div class="tool-panel"><form id="age-form" class="age-row"><label>Années<input class="field" id="ans" type="number" min="0" max="30" value="3" inputmode="numeric"></label>
<label>Mois<select class="field" id="mois">{''.join(f'<option value="{i}">{i}</option>' for i in range(12))}</select></label>
<button class="btn btn-coral" type="submit">Calculer</button></form>
<div id="age-out" aria-live="polite"></div>
<h2 style="margin-top:30px;font-size:1.4rem">Le tableau complet</h2><div class="scroll"><table class="table" id="age-table"><thead><tr><th>Âge du chat</th><th>Équivalent humain</th></tr></thead><tbody>{trs}</tbody></table></div>
<p class="note">Entre deux lignes du tableau, le calculateur fait une estimation proportionnelle. Chaque chat vieillit à son rythme : votre vétérinaire reste la référence.</p>
<div class="prose" style="width:auto;margin:20px 0 0;padding:0;border:0">{sources_box([A['source']])}</div></div>
<script>window.DATA={{age:{json.dumps(A, ensure_ascii=False)}}};</script>"""
    write("outils/age-du-chat/index.html", page(2, "Âge du chat en âge humain : calculateur et tableau | Chatisimo",
        "Calculez l’âge de votre chat en âge humain grâce au tableau d’International Cat Care, et découvrez son stade de vie.", body, "outils", "outils/age-du-chat/", js_tools))

    # Plantes
    P = TOOLS["plantes"]
    body = f"""{tool_head('🌿 Outil', 'Cette plante est-elle <span class="hl">dangereuse</span> pour mon chat ?', 'Tapez le nom d’une plante d’intérieur ou d’une fleur courante. Données : liste de l’ASPCA (centre antipoison animal américain).')}
<div class="tool-panel"><p class="alert">🚨 Votre chat a mangé ou touché une plante toxique ? Appelez <strong>immédiatement</strong> votre vétérinaire ou un service vétérinaire de garde, même s’il semble aller bien.</p>
<div class="search-box" style="margin-top:18px"><label class="sr" for="plant-q">Nom de la plante</label><input id="plant-q" class="field" type="search" placeholder="Ex. : lys, monstera, orchidée…" autocomplete="off"></div>
<div class="opts" style="margin-top:12px"><button class="chip on" type="button" data-pf="tous">Toutes</button><button class="chip" type="button" data-pf="toxique">Toxiques</button><button class="chip" type="button" data-pf="ok">Sans danger</button></div>
<div id="plant-list" class="plant-list" aria-live="polite"></div>
<p class="note" style="margin-top:16px">« Non toxique » ne veut pas dire « à volonté » : selon l’ASPCA, n’importe quelle plante peut causer de légers troubles digestifs si elle est mangée. Notre liste n’est pas exhaustive.</p>
<div class="prose" style="width:auto;margin:20px 0 0;padding:0;border:0">{sources_box(P['sources'], '2026-12-08')}</div></div>
<script>window.DATA={{plantes:{json.dumps(P['liste'], ensure_ascii=False)}}};</script>"""
    write("outils/plantes-toxiques/index.html", page(2, "Plantes toxiques pour les chats : la liste à vérifier | Chatisimo",
        "Lys, monstera, pothos, orchidée… Vérifiez si une plante est toxique pour votre chat, d’après la liste de l’ASPCA.", body, "outils", "outils/plantes-toxiques/", js_tools))

    # Langage
    G = TOOLS["langage"]
    cards_l = "".join(f'<div class="lang {s["humeur"]} reveal"><span class="ico" aria-hidden="true">{s["ico"]}</span><span class="zone">{esc(s["zone"])}</span><h3>{esc(s["signe"])}</h3><p>{esc(s["sens"])}</p></div>' for s in G["signaux"])
    body = f"""{tool_head('💬 Guide', 'Le <span class="hl">langage</span> du chat', 'Queue, oreilles, yeux, posture, voix : ce que votre chat essaie de vous dire.')}
<section class="section" style="margin-top:26px"><div class="opts" style="justify-content:center"><span class="chip" style="border-top:6px solid var(--teal)">Content</span><span class="chip" style="border-top:6px solid var(--sun)">Curieux / joueur</span><span class="chip" style="border-top:6px solid #f7a072">À interpréter</span><span class="chip" style="border-top:6px solid var(--coral)">Inquiet</span></div>
<div class="lang-grid">{cards_l}</div>
<div class="prose" style="margin-top:30px"><h2>La règle d’or</h2><p>Ne vous fiez jamais à un seul signe : regardez l’ensemble du corps (queue, oreilles, yeux, posture) et la situation. Un chat stressé, malade ou qui a mal montre souvent des signes discrets ; en cas de changement de comportement, parlez-en à votre vétérinaire.</p>{sources_box(G['sources'], '2026-12-08')}</div></section>"""
    write("outils/langage-du-chat/index.html", page(2, "Le langage du chat : queue, oreilles, yeux, ronronnement | Chatisimo",
        "Décodez le langage corporel de votre chat : queue dressée, clignement lent, oreilles plaquées, ronronnement… avec des sources reconnues.", body, "outils", "outils/langage-du-chat/"))
    for s in G["signaux"]: index.append({"k": "Langage du chat", "t": s["signe"], "d": s["sens"], "b": s["zone"], "u": link(1, "outils/langage-du-chat/")})

    # Comparateur
    def sel(i, default):
        return f'<label><span class="sr">Race {i}</span><select class="field">' + "".join(f'<option value="{r["slug"]}"{" selected" if r["slug"] == default else ""}>{esc(r["nom"])}</option>' for r in races) + '</select></label>'
    body = f"""{tool_head('⚖️ Outil', 'Comparateur de <span class="hl">races</span>', 'Choisissez deux ou trois races pour les comparer côte à côte.')}
<div class="tool-panel" style="width:min(94%,1100px)"><div class="cmp-sel">{sel(1,'maine-coon')}{sel(2,'ragdoll')}{sel(3,'british-shorthair')}</div>
<div class="scroll"><table class="cmp" id="cmp"></table></div>
<p class="note" style="margin-top:14px">Données issues des fiches officielles de la TICA ; les points (●) sont un profil indicatif.</p></div>
<script>window.DATA={{races:{json.dumps(race_data, ensure_ascii=False)}}};</script>"""
    write("outils/comparateur/index.html", page(2, "Comparateur de races de chats | Chatisimo", "Comparez les races de chats côte à côte : poids, espérance de vie, caractère, entretien.", body, "outils", "outils/comparateur/", js_tools))

    # Checklist adoption
    AD = TOOLS["adoption"]
    groups = ""; n = 0
    for g in AD["groupes"]:
        items = ""
        for it in g["items"]:
            n += 1; items += f'<label class="check"><input type="checkbox" id="c{n}"><span>{esc(it)}</span></label>'
        groups += f'<div class="check-group"><h2><span aria-hidden="true">{g["ico"]}</span>{esc(g["titre"])}</h2>{items}</div>'
    body = f"""{tool_head('✅ Outil', 'Checklist <span class="hl">adoption</span>', 'Tout ce qu’il faut préparer avant l’arrivée de votre chat ou chaton. Vos cases cochées restent enregistrées sur cet appareil.')}
<div class="tool-panel" id="checklist"><p style="margin:0;font-weight:700">Progression : <span id="cl-count">0</span></p><div class="meter" aria-hidden="true"><div></div></div>
{groups}<button class="btn" type="button" id="cl-reset">Tout décocher</button>
<div class="prose" style="width:auto;margin:24px 0 0;padding:0;border:0">{sources_box(AD['sources'], '2026-12-08')}</div></div>"""
    write("outils/checklist-adoption/index.html", page(2, "Checklist adoption d’un chat : tout préparer | Chatisimo",
        "La liste complète pour accueillir un chat ou un chaton : matériel, sécurité de la maison, santé, démarches en Belgique.", body, "outils", "outils/checklist-adoption/", js_tools))

    # FAQ
    fq = "".join(f'<details><summary>{esc(f["q"])}</summary><div class="a"><p>{esc(f["r"])}</p><p class="note">'
                 + (f'<a href="{link(1, f["lien"])}">En savoir plus →</a>' if f["lien"] else "")
                 + (f' · <a href="{f["src"]}" target="_blank" rel="noopener">Source</a>' if f["src"] else "") + '</p></div></details>' for f in TOOLS["faq"])
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["r"]}} for f in TOOLS["faq"]]}
    body = f"""{tool_head('❓ FAQ', 'Questions <span class="hl">fréquentes</span>', 'Des réponses courtes, chacune avec sa source.')}
<div class="tool-panel faq">{fq}</div><script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>"""
    write("faq/index.html", page(1, "Questions fréquentes sur les chats | Le Journal Chatisimo", "Âge du chat, plantes dangereuses, ronronnement, litière, puce obligatoire en Belgique : les réponses sourcées.", body, "faq", "faq/"))
    for f in TOOLS["faq"]: index.append({"k": "FAQ", "t": f["q"], "d": f["r"], "b": "", "u": link(1, "faq/")})
    for p in TOOLS["plantes"]["liste"]: index.append({"k": "Plante", "t": p["nom"], "d": {"danger": "Très dangereuse pour les chats", "toxique": "Toxique pour les chats", "ok": "Non toxique pour les chats"}[p["statut"]], "b": p["alias"], "u": link(1, "outils/plantes-toxiques/")})

    # Recherche
    body = f"""{tool_head('🔍 Recherche', 'Rechercher dans <span class="hl">le Journal</span>', 'Articles, races, plantes, langage du chat, questions fréquentes.')}
<div class="tool-panel"><div class="search-box"><label class="sr" for="search-q">Votre recherche</label><input id="search-q" class="field" type="search" placeholder="Ex. : litière, griffer, Maine Coon, lys…" autocomplete="off" autofocus></div>
<div id="search-res" class="search-res" aria-live="polite"></div></div>
<script>window.DATA={{index:{json.dumps(index, ensure_ascii=False)},journalUrl:{json.dumps(link(1,'journal/'))}}};</script>"""
    write("recherche/index.html", page(1, "Rechercher | Le Journal Chatisimo", "Recherchez dans tout le Journal Chatisimo.", body, "", "recherche/", '<script src="../js/outils.js" defer></script>'))

    # À propos / mentions
    body = f"""{tool_head('ℹ️ À propos', 'Notre <span class="hl">méthode</span>', 'Comment nous vérifions ce que nous publions.')}
<div class="prose"><p>Le Journal Chatisimo aide les propriétaires de chats à mieux comprendre leur compagnon et à aménager un intérieur où chat et humains se sentent bien.</p>
<h2>Des informations vérifiées</h2><p>Chaque article, fiche de race et outil s’appuie sur des sources reconnues : associations de protection féline (Cats Protection, International Cat Care, RSPCA), publications et écoles vétérinaires (AAFP, ISFM, université d’Édimbourg), centre antipoison animal de l’ASPCA, fédérations félines officielles (TICA) et sites officiels belges. Les sources sont citées sur chaque page, avec la date de vérification.</p>
<p>Nos contenus sont préparés avec l’aide d’outils d’intelligence artificielle, puis contrôlés point par point dans ces sources avant publication. Vous repérez une erreur ? Écrivez-nous via la <a href="{CFG['shop_url']}/pages/contact">page contact de la boutique</a>.</p>
<h2>Santé</h2><p>Nous ne donnons ni diagnostic, ni traitement, ni dosage. En cas de doute sur la santé de votre chat, consultez votre vétérinaire.</p>
<h2>Liens et recommandations</h2><p>Certains articles recommandent des produits de la boutique <a href="{CFG['shop_url']}">Chatisimo</a>, que nous éditons, ou des produits vendus sur Amazon via des liens affiliés. En tant que Partenaire Amazon, nous réalisons un bénéfice sur les achats remplissant les conditions requises, sans surcoût pour vous. Ces liens n’influencent pas le contenu des conseils.</p></div>"""
    write("a-propos/index.html", page(1, "À propos et méthode | Le Journal Chatisimo", "Comment le Journal Chatisimo vérifie ses informations sur les chats.", body, "", "a-propos/"))
    body = f"""{tool_head('⚖️ Informations légales', 'Mentions légales', '')}
<div class="prose"><p><strong>Éditeur :</strong> Chatisimo, nom commercial de Concepcion Rodriguez Jorge.</p>
<p><strong>Adresse :</strong> Stationlei 3, 1800 Vilvoorde, Belgique.</p>
<p><strong>Contact :</strong> [à compléter]</p>
<p><strong>Numéro d’entreprise :</strong> en cours d’attribution.</p>
<p><strong>Hébergement :</strong> OVH SAS, 2 rue Kellermann, 59100 Roubaix, France.</p>
<p><strong>Affiliation :</strong> En tant que Partenaire Amazon, l’éditeur réalise un bénéfice sur les achats remplissant les conditions requises.</p>
<p><strong>Photos :</strong> les photos des races proviennent de Wikimedia Commons, sous licences libres ; l’auteur et la licence sont indiqués sous chaque galerie.</p>
<p><strong>Données personnelles :</strong> ce site ne dépose pas de cookie publicitaire. L’adresse e-mail laissée pour « La lettre du chat » sert uniquement à envoyer cette lettre ; vous pouvez vous désinscrire à tout moment. Les cases cochées de la checklist restent sur votre appareil. Les polices sont chargées depuis Google Fonts.</p></div>"""
    write("mentions-legales/index.html", page(1, "Mentions légales | Le Journal Chatisimo", "Mentions légales du Journal Chatisimo.", body, "", "mentions-legales/"))

    if not PREVIEW:
        urls = ["", "journal/", "races/", "outils/", "faq/", "a-propos/"] + [p for p, *_ in OUTILS] + \
               [f"journal/{a['slug']}/" for a in arts] + [f"races/{r['slug']}/" for r in races]
        write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' +
              "".join(f"<url><loc>{CFG['base_url']}/{u}</loc></url>" for u in urls) + "</urlset>\n")
        write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {CFG['base_url']}/sitemap.xml\n")
        write(".htaccess", "Options -Indexes\nErrorDocument 404 /index.html\nRewriteEngine On\nRewriteCond %{HTTPS} off\nRewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]\n"
              "<IfModule mod_expires.c>\nExpiresActive On\nExpiresByType image/jpeg \"access plus 1 month\"\nExpiresByType text/css \"access plus 1 week\"\nExpiresByType application/javascript \"access plus 1 week\"\n</IfModule>\n")
    n = len(list(OUT.rglob("*.html")))
    print(f"OK — {n} pages, {len(arts)} articles, {len(races)} races -> {OUT}{' (aperçu)' if PREVIEW else ''}")

if __name__ == "__main__":
    build()
