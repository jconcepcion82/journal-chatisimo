# Le Journal Chatisimo

Blog d'information sur les chats — https://journal.chatisimo.com — relié à la boutique https://chatisimo.com.

- `content/` : articles (HTML + en-tête JSON), races, outils, photos (sources obligatoires).
- `static/` : CSS, JavaScript, images.
- `build.py` : génère le site dans `public/` (`python3 build.py`).
- `public/` : **site prêt à publier** — c'est ce dossier que l'hébergement OVH doit servir.

## Langues (FR · NL · EN)

Le français est à la racine du site, le néerlandais dans `/nl/` et l'anglais dans `/en/`.
Chaque page a un sélecteur FR · NL · EN et des balises `hreflang` ; le sitemap liste les trois versions.

- Textes de l'interface : `content/i18n/ui_src.py` (français, néerlandais, anglais) → `python3 content/i18n/ui_src.py`
- Fiches de races : `content/i18n/races_src.py` → `python3 content/i18n/races_src.py`
- Outils, FAQ et checklist : `content/i18n/outils_src.py` → `python3 content/i18n/outils_src.py`
- Articles : `content/i18n/nl/articles/<slug>.html` et `content/i18n/en/articles/<slug>.html`
  (même nom de fichier que la version française ; seuls `title`, `summary`, `image_alt` et le corps sont traduits.
  La date, l'image, la rubrique et le statut publié viennent de la version française.)

Chaque nouvel article doit être publié dans les trois langues. `build.py` affiche la liste des textes sans traduction.
