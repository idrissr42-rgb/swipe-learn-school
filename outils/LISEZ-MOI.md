
## Recrutement (09/12/2026)
`outils/recrutement.py` (appelé par `construire.py`) écrit `/recrutement/` (la liste) et une page par offre, avec le bloc JobPosting lu par la recherche d’emploi de Google (une offre par page, texte identique à la page, moyen de postuler sur la page ; documentation Google lue le 09/12/2026). Données : `outils/source/recrutement.json` (textes validés dans le pilote ; `publie` = date affichée, `valable` = date après laquelle Google retire l’offre). Offre pourvue : la retirer du fichier puis reconstruire.
