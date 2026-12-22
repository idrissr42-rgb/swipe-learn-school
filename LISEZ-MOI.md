# Site du groupe Swipe Learn School (swipelearn.school)

Page d'accueil du groupe : les sept écoles, le test d'orientation, les métiers et le comparateur des formations de Cook.
Les sept écoles sont ouvertes (Build et Drive depuis le 22/12/2026).

Mise en ligne : un site Netlify relié à ce dossier (publish = public), puis le domaine swipelearn.school pointé dessus.

Reconstruire la page après une modification : `python3 outils/construire.py`
(source : outils/source/maquette-origine.html pour le design, outils/source/formations-cook.json pour le catalogue de Cook).

À rendre vrai avant de l'écrire sur la page : déclaration d'activité enregistrée, certification Qualiopi,
formations éligibles au CPF, vrais avis d'élèves (avec leur accord), réseau de restaurants partenaires.

## Téléphone et application installable

- `outils/mobile_appli.py` (appelé par `construire.py`) : styles pour téléphone, carrousels à faire glisser
  (écoles, CAP intensif, méthode, métiers), bandeau « Installer l’application » (Android et ordinateur : bouton ;
  iPhone : « Partager, puis Sur l’écran d’accueil »), lien « Installer l’application » dans le pied de page.
- Fichiers écrits : `manifest.webmanifest`, `sw.js` (réseau d’abord, dernière version vue hors connexion),
  `hors-ligne.html`, `_headers`, icônes `logos/icone-groupe-masquable-512.png` et `logos/apple-touch-icon.png`.
- Captures montrées par Android dans la fenêtre d’installation : `node outils/captures.js && python3 outils/construire.py`.
- Après un changement du service worker, augmenter `VERSION_CACHE` dans `mobile_appli.py`.

## Site rouvert (07/12/2026)
La page d’attente du 30/10 est remplacée par le vrai site. Les cinq écoles ouvertes (Cook, Sell, Care, IA, Manage) sont lues dans leurs dépôts : `python3 outils/ecoles.py` (écrit `outils/source/ecoles.json`), puis `python3 outils/construire.py`. Build et Drive restent « ouverture prochaine » (jusqu’au 22/12/2026). `outils/attente.py` reste disponible pour remettre une page d’attente.

## Build et Drive ouvertes (22/12/2026)
- Données : `python3 outils/ecoles.py --seulement build,drive` relit seulement ces deux écoles (formations publiées : `public/js/contenus-cours.js` de leur site ; métiers : `outils/seo/metiers.json`) et garde les autres telles quelles. Sans `--seulement`, les sept écoles sont relues.
- La vitrine de chaque carte ne dépend plus des prix (aucun prix publié). Les grilles marquées « INTERNE » (Build, Drive) ne sont pas recopiées.
- Couleurs : Build `#F5B400` (texte `#141414` dessus, `#946D00` pour du texte sur fond clair), Drive `#00A6C7` (texte `#141414` dessus, `#00809A` pour du texte), d’après `outils/modele/palette.json` de leurs sites. Icônes : `outils/source/icones-ecoles/`, identiques à `public/logos/` du pilote ; image du groupe : `python3 outils/image_groupe.py`.
- Apprentissage (`outils/source/apprentissage.json`) : une formation n’y entre que si son NPEC est dans `public/app/npec.json` du pilote. Aucun diplôme de Build ni de Drive n’y est encore : à ajouter quand le pilote aura leurs NPEC.
- Formulaires de candidature : l’API du pilote n’accepte que les domaines cuisine, vente, soin, numerique, gestion, indecis.
