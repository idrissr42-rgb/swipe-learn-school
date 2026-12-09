# Palette du site du groupe (choix de la direction du 09/12/2026, d'après un tableau de bord qu'elle a montré) :
# vert lime, noir, blanc sur fond clair uni, et un dégradé orange → jaune → vert pour les cartes des écoles.
# Où vont les couleurs : fond clair uni et cartes blanches ; barre du haut claire, S vert sur carré noir ;
# boutons principaux noirs, secondaires blancs ; élément choisi = pilule verte ; chiffres et test dans des cartes
# noires ; appel du bas dans une carte verte ; cartes des écoles et encadré « sans employeur » en dégradé orange.
# Le brun, le crème et la moutarde d'avant disparaissent : chaque ancienne couleur est remplacée par son rôle
# (tables ci-dessous), puis une couche de règles place les couleurs. S'applique à toute page du site.
# Le vert lime est trop clair pour du texte sur fond clair : il ne sert qu'en aplat (pilule, carte, bouton à texte noir).
import re

LIME, NOIR, FOND = '#C3EC5A', '#111111', '#EFEDE5'
DEGRADE = 'linear-gradient(140deg,#F98D52 0%,#F6B03E 35%,#F4CB3D 62%,#C8E851 100%)'
ROLES = {'D': '#111111', 'D2': '#0A0A0A', 'D3': '#222222', 'encre': '#111111', 'doux': '#55564F', 'doux2': '#8D8E86', 'L': FOND, 'L2': '#E3E3DB', 'bord': '#D2D2C8',
         'surD': '#F5F5EF', 'surD2': '#B9BAB0', 'A': LIME, 'A1': '#D6F683', 'A2': '#A8D53B', 'Ap': '#EEF9D2', 'P': '#111111', 'blanc': '#FFFFFF'}
HEX = {'2B2213': 'D', '221A0C': 'D2', '3A2F1C': 'D3', '4A3F2C': 'D3', '4C4331': 'D3', '2E2415': 'encre', '2A2116': 'encre', '5C513C': 'doux', '5A5143': 'doux', '82755E': 'doux', 'A6997B': 'doux2',
       'F2F1EE': 'L', 'FAF6EE': 'L', 'F8F4EE': 'L', 'E8E6E1': 'L2', 'EFE6D4': 'L2', 'E6E1D7': 'L2', 'D3CEC4': 'bord', 'DFD2B8': 'bord', 'E5DCC7': 'bord', 'FFFDF8': 'blanc',
       'F2EDE2': 'surD', 'E9E1CF': 'surD', 'D9CFB8': 'surD2', 'C9BE9E': 'surD2', '7A5D12': 'P', 'A67E1C': 'P', 'B4613C': 'P',
       'C89B2E': 'A', 'C4952A': 'A', 'B88C22': 'A', 'E0B750': 'A1', 'E6C05C': 'A1', 'B7841D': 'A2', 'F4E9CC': 'Ap', 'FFF1D1': 'Ap'}
_rgb = lambda h: ','.join(str(int(h[i:i + 2], 16)) for i in (1, 3, 5))
RGB = {'43,34,19': _rgb(NOIR), '34,26,14': '10,10,10', '30,23,10': '10,10,10', '30,22,8': '10,10,10', '40,28,8': '10,10,10', '20,14,4': '10,10,10', '42,33,22': _rgb(NOIR), '64,49,25': '34,34,34',
       '74,52,12': _rgb(NOIR), '255,253,248': '255,255,255', '250,246,238': _rgb(FOND), '232,230,225': '227,227,219', '190,178,150': '210,210,200',
       '200,155,46': _rgb(FOND), '52,80,127': _rgb(FOND), '184,92,56': _rgb(FOND), '150,105,15': _rgb(NOIR), '120,84,10': _rgb(NOIR)}

STYLE = '''<style>/* SL_PALETTE : où vont les couleurs */
html,body::before{background:#EFEDE5!important}
.parcours,.comparateur,.faq,.metiers,.guide{background:transparent!important}
:focus-visible{outline-color:#111!important}
/* cartes blanches, mates */
.faq-item,.carte,.gcard,.mcard,.btn-ghost,.selecteur button,.mmodal-card,#sl-installer,.rc-offre,.rc-entrees a,.rc-postuler,.rc-acc,.rc-puces button{background:#fff!important;border:1px solid rgba(17,17,17,.05)!important;box-shadow:0 2px 10px rgba(17,17,17,.04)!important;-webkit-backdrop-filter:none!important;backdrop-filter:none!important}
/* barre du haut claire, S vert sur carré noir */
nav#nav{background:rgba(255,255,255,.86)!important;border-bottom:1px solid rgba(17,17,17,.06)!important;box-shadow:none!important}
.brand b{color:#111!important}.brand small{color:#6B6B63!important}.burger span{background:#111!important}
nav ul a{color:#111!important}nav ul a:hover{color:#111!important;text-decoration:underline}
.brand .lg,.f-brand .lg{background:#111!important;box-shadow:none!important}
.lg svg path{stroke:#C3EC5A!important}.lg svg circle{fill:#C3EC5A!important}
/* boutons : noirs pour l'action, blancs pour le reste ; verts sur le noir */
.btn-m,.btn.btn-m,.nav-cta{background:#111!important;color:#fff!important;box-shadow:none!important}
.hero .geste{color:#6B6B63!important}
/* le titre de l'accueil surligné au feutre vert, ligne par ligne */
.hero h1 .fluo{background:linear-gradient(transparent 50%,#C3EC5A 50%);-webkit-box-decoration-break:clone;box-decoration-break:clone;padding:0 .14em;margin-left:-.14em}
.confiance svg{color:#111!important}
.selecteur button.on,.rc-puces button[aria-pressed=true],.rc-entrees a[aria-current]{background:#C3EC5A!important;color:#111!important;border-color:transparent!important;box-shadow:none!important}
.rc-entrees a[aria-current] span{color:#2C3A0C!important}
/* chiffres et test d'orientation : cartes noires */
.chiffres{background:#111!important;margin:34px 16px 0!important;border-radius:26px!important;padding:30px 10px!important}
.chiffres .v{color:#fff!important}.chiffres .l{color:#B9BAB0!important}.chiffres .wrap>div:first-child .v{color:#C3EC5A!important}
.quiz{background:#111!important;margin:0 16px!important;border-radius:26px!important}
.quiz .btn-m{background:#C3EC5A!important;color:#111!important}
/* modalités : cartes blanches, pastille verte */
.mod-lg{background:#fff!important;color:#111!important;border:1px solid rgba(17,17,17,.05)!important;box-shadow:0 2px 10px rgba(17,17,17,.04)!important}
.mod-lg .mod-pastille{background:#C3EC5A!important;color:#111!important}
/* écoles : la carte en dégradé orange, texte et bouton noirs */
.ecole,.rc-regle{background:__DEGRADE__!important;border:0!important;box-shadow:0 12px 30px rgba(150,90,0,.16)!important;-webkit-backdrop-filter:none!important;backdrop-filter:none!important}
.ecole{--c:#111;--cp:rgba(255,255,255,.5)}
.ecole li b,.ecole li span{color:#111!important}
/* haut de la carte : un bloc noir, le nom de l'école surligné en vert (sinon noir sur orange, ton sur ton) */
.ecole-haut{background:#111;border-radius:18px;padding:14px;display:grid;gap:12px}
.ecole-haut .ecole-head{gap:12px}
.ecole h3{color:#fff!important}
.ecole h3 .nom-ecole{display:inline-block;background:#C3EC5A;color:#111;padding:0 10px;border-radius:8px;line-height:1.25}
.ecole h3 small{color:#D2D3CB!important;margin-top:6px}
.ecole li{background:rgba(255,255,255,.42)!important}
.ecole .ecole-ic{background:#222!important;color:#C3EC5A!important;border:0!important;box-shadow:none!important}
.ecole .ecole-meta span{background:rgba(255,255,255,.55)!important;color:#111!important;border:0!important;box-shadow:none!important}
.ecole .tag-etat{background:rgba(255,255,255,.14)!important;color:#fff!important;border:0!important;box-shadow:none!important;justify-self:start}
.ecole .btn{background:#111!important;color:#fff!important}
.rc-regle,.rc-regle b{color:#111!important}.rc-regle small{color:#3A2A10!important}
/* appel du bas : carte verte ; pied de page noir */
.grand-cta{background:#C3EC5A!important;margin:0 16px 24px!important;border-radius:26px!important}
.grand-cta,.grand-cta h2,.grand-cta p{color:#111!important}
.grand-cta .btn-m{background:#111!important;color:#fff!important}
footer#contact{background:#111!important}
/* recrutement : fiche noire à bouton vert, confirmation verte, champs blancs */
.rc-fiche{background:#111!important;border:0!important;box-shadow:none!important;-webkit-backdrop-filter:none!important;backdrop-filter:none!important}
.rc-fiche .btn{background:#C3EC5A!important;color:#111!important}
.rc-merci{background:#C3EC5A!important;color:#111!important;border:0!important;box-shadow:none!important}
.rc-acc li a,.rc-choix{background:#F4F3EE!important;border:0!important}
.rc-form input:not([type=checkbox]):not([type=radio]):not([type=file]),.rc-form select,.rc-form textarea{background:#fff!important;border-color:#D2D2C8!important;box-shadow:none!important}
.rc-form input[type=radio],.rc-form input[type=checkbox]{accent-color:#111!important}
.rc-offre i,.rc-acc li a i,.rc-fil a,.rc-corps a:not(.btn),.rc-duo a:not(.btn){color:#111!important}
</style>'''.replace('__DEGRADE__', DEGRADE)


def couleurs(doc):
    """Remplace chaque ancienne couleur (brun, crème, moutarde) par son rôle dans la nouvelle palette."""
    doc = re.sub(r'#([0-9a-fA-F]{6})\b', lambda m: ROLES[HEX[m.group(1).upper()]] if m.group(1).upper() in HEX else m.group(0), doc)
    return re.sub(r'(rgba?\()\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)', lambda m: m.group(1) + RGB.get(f'{m.group(2)},{m.group(3)},{m.group(4)}', f'{m.group(2)},{m.group(3)},{m.group(4)}'), doc)


def appliquer(h):
    """Page d'accueil : couleurs remplacées, couche de placement posée en dernier, couleur de la barre du téléphone."""
    h = couleurs(h)
    # cartes des écoles : le haut (icône, nom, domaine, état) dans un bloc à part, le nom dans une étiquette à surligner
    h, n = re.subn(r'(<div class="ecole-head">.*?</div>\s*<span class="tag-etat">.*?</span>)', r'<div class="ecole-haut">\1</div>', h, flags=re.S)
    assert n == 7, f'{n} cartes d’école au lieu de 7'
    h, n = re.subn(r'(<div class="ecole-head">.*?<h3>)([^<]+)(<small>)', r'\1<span class="nom-ecole">\2</span>\3', h, flags=re.S)
    assert n == 7, f'{n} noms d’école au lieu de 7'
    h, n = re.subn(r'(<h1[^>]*>)(.*?)(</h1>)', r'\1<span class="fluo">\2</span>\3', h, flags=re.S)
    assert n == 1, f'{n} titre principal au lieu de 1'
    h, n = re.subn(r'<meta name="theme-color" content="[^"]*">', f'<meta name="theme-color" content="{FOND}">', h)
    assert n == 1 and h.count('</head>') == 1
    return h.replace('</head>', STYLE + '\n</head>')
