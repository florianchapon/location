# La Cachette Azur

Site de présentation d'un appartement de vacances à Sainte-Maxime : https://cachette-azur.fr

Site statique hébergé sur GitHub Pages. Les pages HTML sont générées à partir d'un gabarit et de fichiers de traduction.

## Modifier un texte ou ajouter une langue

1. Les textes sont dans `_src/langues/` : un fichier par langue (`fr.json`, `en.json`…). On ne change que les valeurs, jamais les clés.
2. Pour ajouter une langue : copier `en.json` sous le nom du code de la langue (par exemple `de.json`), traduire les valeurs, y compris le bloc `_langue` (nom, bouton, `locale` comme `de_DE`).
3. Régénérer les pages :

   ```
   python _src/build.py
   ```

Le script refuse de générer si une traduction manque. Il crée `index.html` (français, à la racine), une page par autre langue (`en/index.html`, `de/index.html`…), `404.html` et `sitemap.xml`. Ces fichiers sont générés : ne pas les modifier à la main.

À la première visite, le site ouvre la langue du navigateur si elle existe, sinon l'anglais. Le choix fait avec le sélecteur de langue est mémorisé.

## Suivi des clics de réservation

Tous les boutons de réservation mènent à `URL_ANNONCE` (dans `_src/build.py`). Google Tag Manager envoie l'événement `click_reservation` à Analytics quand un lien mène à cette adresse exacte : si l'annonce change d'adresse, il faut aussi la changer dans le déclencheur de Tag Manager. Chaque bouton a un identifiant `reserver-…` pour savoir lequel a été cliqué.

Dans les traductions, les crochets de `questions.tarifs_reponse` délimitent le texte du lien vers l'annonce.

## Fichiers

- `_src/page.html` : le gabarit de la page, avec des repères `{{cle}}` remplacés par les traductions
- `_src/404.html`, `_src/cookies.html` : gabarits de la page d'erreur et du bandeau cookies
- `_src/build.py` : le script de génération
- `css/style.css` : les styles
- `js/main.js` : galerie, carte, cookies, année du copyright, mémorisation de la langue
- `img/` : les photos, en deux tailles (640 et 1280 pixels)

Le dossier `_src` n'est pas publié par GitHub Pages.

Pour voir le site en local : `python -m http.server`, puis http://localhost:8000
