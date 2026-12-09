# Passage « verre » du site du groupe (demande de la direction du 09/12/2026) : comme le pilote, mais dans la
# palette du groupe (or, brun, os). Fond lumineux, plaques translucides, icônes en pastilles arrondies,
# boutons avec un reflet. La base ne change pas : mêmes couleurs, mêmes polices, même mise en page.
# Le flou d'arrière-plan est réservé aux surfaces qui flottent (barre du haut, fiches, formulaires) : sur les
# longues listes, un dégradé translucide suffit et ne ralentit pas les téléphones.
# Appareils qui demandent moins de transparence : surfaces pleines.

REGLE_SANS_OMBRE = 'body *:not(nav):not(.mmodal-card):not(#sl-installer):not(.ui){box-shadow:none!important;text-shadow:none!important}'

STYLE = r'''<style>/* SL_VERRE : plaques de verre, fond lumineux, pastilles (même palette) */
:root{--v-verre:rgba(255,255,255,.56);--v-verre-fort:rgba(255,255,255,.82);--v-bord:rgba(255,255,255,.9);--v-reflet:rgba(255,255,255,.95);
 --v-ombre:0 10px 34px rgba(74,52,12,.10),0 2px 6px rgba(74,52,12,.05);--v-flou:blur(18px) saturate(170%);
 --v-plaque:linear-gradient(140deg,var(--v-verre-fort),var(--v-verre));
 --v-nuit:linear-gradient(150deg,rgba(64,49,25,.93),rgba(34,26,14,.95));--v-nuit-bord:rgba(255,255,255,.12)}
/* fond lumineux : trois halos aux couleurs du groupe, fixes derrière la page */
html{background:#F2F1EE}
body{background:transparent!important}
body::before{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;
 background:radial-gradient(90vmax 60vmax at 8% 0%,rgba(200,155,46,.30),transparent 62%),radial-gradient(80vmax 60vmax at 100% 28%,rgba(52,80,127,.15),transparent 60%),radial-gradient(90vmax 70vmax at 60% 100%,rgba(184,92,56,.15),transparent 62%),#F2F1EE}
/* barre du haut : verre fumé */
nav#nav{background:rgba(43,34,19,.76)!important;-webkit-backdrop-filter:blur(18px) saturate(160%);backdrop-filter:blur(18px) saturate(160%);border-bottom:1px solid rgba(255,255,255,.08)!important}
nav#nav.scrolled{box-shadow:0 10px 30px rgba(30,22,8,.22)!important}
/* pastilles : le logo et les icônes */
.brand .lg,.f-brand .lg,.mod-lg{background:linear-gradient(145deg,#E6C05C,#B7841D)!important;border-radius:14px!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.6),inset 0 -6px 12px rgba(120,84,10,.25),0 6px 16px rgba(120,84,10,.32)!important}
.ecole-ic,.gc-ic{border-radius:16px!important;background:linear-gradient(145deg,rgba(255,255,255,.98),rgba(255,255,255,.5))!important;border:1px solid var(--v-bord)!important;box-shadow:inset 0 1px 0 #fff,0 8px 18px rgba(74,52,12,.12)!important}
/* bandes claires : translucides, le fond lumineux passe dessous */
.parcours,.comparateur,.faq{background:rgba(232,230,225,.40)!important}
.metiers,.guide{background:transparent!important}
/* sélecteur des écoles : une pastille de verre par école, celle choisie cerclée d'or */
.selecteur{gap:8px!important}
.selecteur button{width:44px;height:44px;border-radius:14px;display:grid;place-items:center;background:var(--v-plaque);border:1px solid var(--v-bord);box-shadow:var(--v-ombre),inset 0 1px 0 var(--v-reflet)!important}
.selecteur button svg{width:24px;height:24px}
.selecteur button.on{background:linear-gradient(145deg,#fff,rgba(255,255,255,.72));box-shadow:0 0 0 2px var(--moutarde),0 8px 18px rgba(150,105,15,.22)!important}
.selecteur button::after,.selecteur button::before{display:none!important}
/* plaques claires */
.ecole,.faq-item,.carte,.gcard,.mcard,.rc-offre,.rc-entrees a,.rc-postuler,.rc-acc,.rc-puces button,.btn-ghost,.tag-etat,.ecole-meta span{
 background:var(--v-plaque)!important;border:1px solid var(--v-bord)!important;box-shadow:var(--v-ombre),inset 0 1px 0 var(--v-reflet)!important}
.rc-postuler,.gcard,.scene{-webkit-backdrop-filter:var(--v-flou);backdrop-filter:var(--v-flou)}
.rc-acc li a,.rc-choix{background:rgba(255,255,255,.6)!important;border:1px solid rgba(255,255,255,.8)}
.rc-puces button[aria-pressed=true]{background:linear-gradient(180deg,#E0B750,#C4952A)!important;border-color:rgba(255,255,255,.55)!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.55),0 8px 18px rgba(150,105,15,.26)!important}
@media(hover:hover){.ecole,.rc-offre,.rc-entrees a,.gcard{transition:transform .3s cubic-bezier(.2,.8,.2,1),box-shadow .3s}
 .ecole:hover,.rc-offre:hover,.rc-entrees a:hover,.gcard:hover{transform:translateY(-3px);box-shadow:0 18px 44px rgba(74,52,12,.16),inset 0 1px 0 var(--v-reflet)!important}}
/* plaques sombres */
.rc-fiche,.rc-regle,.rc-merci,.rc-entrees a[aria-current]{background:var(--v-nuit)!important;border:1px solid var(--v-nuit-bord)!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.16),0 16px 38px rgba(40,28,8,.28)!important}
.rc-fiche,.rc-regle{-webkit-backdrop-filter:var(--v-flou);backdrop-filter:var(--v-flou)}
/* bandes sombres : une lueur dans les angles */
.quiz,.grand-cta,.chiffres,footer#contact{background:radial-gradient(70vmax 44vmax at 90% 0%,rgba(200,155,46,.24),transparent 60%),radial-gradient(60vmax 40vmax at 0% 100%,rgba(52,80,127,.22),transparent 60%),var(--fond-sombre)!important}
/* boutons : un reflet, une ombre douce */
.btn-m,.nav-cta,.btn.btn-m{background:linear-gradient(180deg,#E0B750,#C4952A)!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.55),0 10px 22px rgba(150,105,15,.28)!important}
.btn{transition:transform .2s,box-shadow .2s}
.btn:active{transform:scale(.98)}
/* champs de formulaire posés sur le verre */
.rc-form input:not([type=checkbox]):not([type=radio]):not([type=file]),.rc-form select,.rc-form textarea{background:rgba(255,255,255,.72)!important;border-color:rgba(190,178,150,.9)!important;box-shadow:inset 0 1px 2px rgba(74,52,12,.06)!important}
.rc-erreur{box-shadow:inset 0 0 0 1px rgba(140,29,24,.18)!important}
/* bandeau d'installation et fenêtre métier */
#sl-installer,.mmodal-card{background:var(--v-plaque)!important;-webkit-backdrop-filter:var(--v-flou);backdrop-filter:var(--v-flou);border:1px solid var(--v-bord)!important}
@media(prefers-reduced-transparency:reduce){
 :root{--v-plaque:#FFFFFF;--v-nuit:#2B2213}
 nav#nav{background:#2B2213!important;-webkit-backdrop-filter:none;backdrop-filter:none}
 .rc-postuler,.gcard,.scene,.rc-fiche,.rc-regle,#sl-installer,.mmodal-card{-webkit-backdrop-filter:none;backdrop-filter:none}
}
@media(prefers-reduced-motion:reduce){.ecole,.rc-offre,.rc-entrees a,.gcard,.btn{transition:none}}
</style>'''


def appliquer(h):
    """Pose la couche « verre » après les autres styles, et lève la règle « aucune ombre » du passage précédent."""
    assert h.count(REGLE_SANS_OMBRE) == 1, 'règle « sans ombre » introuvable'
    h = h.replace(REGLE_SANS_OMBRE, 'body *:not(nav):not(.mmodal-card):not(#sl-installer):not(.ui){text-shadow:none!important}')
    assert h.count('</head>') == 1
    return h.replace('</head>', STYLE + '\n</head>')
