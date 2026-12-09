
## Recrutement (09/12/2026)
`outils/recrutement.py` (appelé par `construire.py`) écrit quatre sortes de pages :
- `/recrutement/` : les offres pour travailler avec l’école, avec un filtre par ville ;
- `/recrutement/<offre>/` : une page par offre, avec le bloc JobPosting lu par la recherche d’emploi de Google (une offre par page, texte identique à la page, candidature sur la page ; documentation Google lue le 09/12/2026) ;
- `/recrutement/apprentissage/` et `/recrutement/entreprises/` : les formulaires « je cherche un apprentissage » et « je recrute un apprenti ».

Les formulaires écrivent dans le pilote (`https://pilote.swipelearn.school/api/candidatures`, action `deposer`) : la direction lit les demandes dans l’écran « Candidatures ». Le pilote n’accepte ces envois que depuis `https://swipelearn.school` : il doit être en ligne avant le site.
Données : `outils/source/recrutement.json` (textes validés dans le pilote ; `publie` = date affichée, `valable` = date après laquelle Google retire l’offre). Offre pourvue : la retirer du fichier puis reconstruire.
Aucune offre d’apprentissage inventée : la page n’en affiche que si une entreprise réelle en confie une.
