"""Génère les pages du site à partir du gabarit et des fichiers de traduction.

    python _src/build.py

Lit   _src/page.html, _src/404.html, _src/cookies.html et _src/langues/*.json
Écrit index.html (langue par défaut), <code>/index.html (autres langues),
      404.html et sitemap.xml

Pour ajouter une langue : copier _src/langues/en.json en de.json, traduire les
valeurs (pas les clés), puis relancer ce script.
"""
import html
import json
import re
from datetime import date
from pathlib import Path

SITE = "https://cachette-azur.fr/"
DEFAUT = "fr"     # langue servie à la racine du site
SECOURS = "en"    # langue proposée quand le navigateur ne parle aucune langue du site

# Adresse exacte attendue par le déclencheur « click_reservation » de Google Tag Manager :
# si elle change, la changer aussi dans Tag Manager.
URL_ANNONCE = "https://www.elocimmo.com/location-vacances/appartement-t2-4-personnes-climatisation-centre-ville-et-plage-a-pied-garage-sainte-maxime/01L0378.htm"

SRC = Path(__file__).resolve().parent
RACINE = SRC.parent
NBSP = "\u00a0"


def charger_langues():
    langues = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in sorted((SRC / "langues").glob("*.json"))}
    if DEFAUT not in langues:
        raise SystemExit(f"Fichier de la langue par défaut absent : _src/langues/{DEFAUT}.json")
    reference = set(cles(langues[DEFAUT]))
    for code, t in langues.items():
        manque = reference - set(cles(t))
        if manque:
            raise SystemExit(f"{code}.json : traductions manquantes : {', '.join(sorted(manque))}")
    ordre = [DEFAUT] + [c for c in langues if c != DEFAUT]
    return {c: typographie(c, langues[c]) for c in ordre}


def cles(d, prefixe=""):
    for k, v in d.items():
        if isinstance(v, dict):
            yield from cles(v, prefixe + k + ".")
        else:
            yield prefixe + k


def typographie(code, d, chemin=""):
    """Espaces insécables et tirets insécables, pour éviter les coupures de ligne malvenues."""
    sortie = {}
    for k, v in d.items():
        if isinstance(v, dict):
            sortie[k] = typographie(code, v, chemin + k + ".")
            continue
        v = re.sub(r"(\d) (m²|m|cm|minutes|personnes)\b", r"\1" + NBSP + r"\2", v)
        if code == "fr":
            v = re.sub(r" ([:;?!»])", NBSP + r"\1", v)
            v = re.sub(r"« ", "«" + NBSP, v)
            v = re.sub(r"\bà (\d)", "à" + NBSP + r"\1", v)
        if k == "titre" and not chemin.startswith("meta."):
            v = re.sub(r"(?<=\w)-(?=\w)", "\u2011", v)
        sortie[k] = v
    return sortie


def chemin(code):
    return "" if code == DEFAUT else code + "/"


def lien(depuis, vers):
    """Lien relatif d'une page de langue vers une autre."""
    remonter = "" if depuis == DEFAUT else "../"
    return (remonter + chemin(vers)) or "./"


def remplir(gabarit, valeurs):
    def valeur(m):
        mode, cle = m.group(1), m.group(2)
        v = valeurs
        for morceau in cle.split("."):
            if not isinstance(v, dict) or morceau not in v:
                raise SystemExit(f"Clé inconnue dans le gabarit : {cle}")
            v = v[morceau]
        if mode == "json:":
            return json.dumps(v, ensure_ascii=False)
        if mode == "brut:":
            return v
        v = html.escape(v, quote=False).replace('"', "&quot;")
        if mode == "lien:":  # [texte] devient un lien vers l'annonce
            v = re.sub(r"\[(.+?)\]", rf'<a id="reserver-questions" target="_blank" rel="noopener" href="{URL_ANNONCE}">\1</a>', v)
        return v
    return re.sub(r"\{\{(json:|brut:|lien:)?([\w.]+)\}\}", valeur, gabarit)


def detection(ici, langues):
    pages = {c: lien(ici, c) for c in langues}
    secours = SECOURS if SECOURS in langues else DEFAUT
    return f"""<script>
/* Langue choisie avec le sélecteur, sinon celle du navigateur */
(function () {{
  var ici = '{ici}', pages = {json.dumps(pages)};
  try {{
    if (/bot|crawl|spider|slurp|lighthouse/i.test(navigator.userAgent)) return;
    var voulue = localStorage.getItem('langue');
    if (!pages[voulue]) {{
      var prefs = navigator.languages || [navigator.language || ''];
      voulue = '{secours}';
      for (var i = 0; i < prefs.length; i++) {{
        var l = prefs[i].slice(0, 2).toLowerCase();
        if (pages[l]) {{ voulue = l; break; }}
      }}
    }}
    if (voulue !== ici) location.replace(pages[voulue] + location.hash);
  }} catch (e) {{}}
}})();
</script>"""


def faq_donnees(t):
    """Questions fréquentes en données structurées, à partir du bloc « questions » du fichier de langue."""
    q = t["questions"]
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q[k], "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"[\[\]]", "", q[k + "_reponse"])}}
        for k in q if k + "_reponse" in q]}
    return '<script type="application/ld+json">\n' + json.dumps(faq, ensure_ascii=False, indent=2) + "\n</script>"


def page(code, langues, gabarit, bandeau):
    t = langues[code]
    autres = [c for c in langues if c != code]
    v = dict(t)
    v["lang"] = code
    v["url"] = SITE + chemin(code)
    v["url_annonce"] = URL_ANNONCE
    v["racine"] = "" if code == DEFAUT else "../"
    v["alternates"] = "\n".join(
        [f'<link rel="alternate" hreflang="{c}" href="{SITE + chemin(c)}">' for c in langues]
        + [f'<link rel="alternate" hreflang="x-default" href="{SITE}">'])
    v["og_locales"] = "\n".join(f'<meta property="og:locale:alternate" content="{langues[c]["_langue"]["locale"]}">' for c in autres)
    v["selecteur"] = "\n".join(
        f'  <a class="lang" href="{lien(code, c)}" hreflang="{c}" lang="{c}" data-langue="{c}" '
        f'title="{html.escape(langues[c]["_langue"]["titre_bouton"])}">{langues[c]["_langue"]["code_bouton"]}</a>'
        for c in autres)
    v["detection"] = detection(code, langues)
    v["faq_donnees"] = faq_donnees(t)
    v["bandeau_cookies"] = remplir(bandeau, v)
    for cle in ("alternates", "og_locales", "selecteur", "detection", "bandeau_cookies", "faq_donnees"):
        gabarit = gabarit.replace("{{" + cle + "}}", "{{brut:" + cle + "}}")
    return remplir(gabarit, v)


def page_404(langues, gabarit, bandeau):
    v = dict(langues[DEFAUT])
    v["lang"] = DEFAUT
    v["url_annonce"] = URL_ANNONCE
    v["titres_404"] = " / ".join(dict.fromkeys(t["page_404"]["titre"] for t in langues.values()))
    blocs = []
    for i, (c, t) in enumerate(langues.items()):
        balise = "h1" if i == 0 else "h2"
        attr = "" if i == 0 else f' lang="{c}"'
        p = t["page_404"]
        blocs.append(
            f'  <{balise}{attr}>{html.escape(p["titre"], quote=False)}</{balise}>\n'
            f'  <p{attr}>{html.escape(p["texte"], quote=False)}</p>\n'
            f'  <a class="btn" href="/{chemin(c)}"{attr}>{html.escape(p["lien"], quote=False)}</a>')
    v["blocs_404"] = "\n".join(blocs)
    v["bandeau_cookies"] = remplir(bandeau, v)
    for cle in ("blocs_404", "bandeau_cookies"):
        gabarit = gabarit.replace("{{" + cle + "}}", "{{brut:" + cle + "}}")
    return remplir(gabarit, v)


def sitemap(langues):
    jour = date.today().isoformat()
    alternates = "".join(
        f'\n    <xhtml:link rel="alternate" hreflang="{c}" href="{SITE + chemin(c)}"/>' for c in langues
    ) + f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}"/>'
    urls = "".join(
        f"\n  <url>\n    <loc>{SITE + chemin(c)}</loc>\n    <lastmod>{jour}</lastmod>{alternates}\n  </url>" for c in langues)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'
            f"{urls}\n</urlset>\n")


def ecrire(nom, texte):
    f = RACINE / nom
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(texte, encoding="utf-8", newline="\n")
    print("  " + nom)


def main():
    langues = charger_langues()
    gabarit = (SRC / "page.html").read_text(encoding="utf-8")
    bandeau = (SRC / "cookies.html").read_text(encoding="utf-8").rstrip("\n")
    print("Pages générées :")
    for code in langues:
        ecrire(chemin(code) + "index.html", page(code, langues, gabarit, bandeau))
    ecrire("404.html", page_404(langues, (SRC / "404.html").read_text(encoding="utf-8"), bandeau))
    ecrire("sitemap.xml", sitemap(langues))


if __name__ == "__main__":
    main()
