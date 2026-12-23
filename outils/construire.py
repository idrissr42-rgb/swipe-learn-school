# Site du groupe Swipe Learn School (swipelearn.school) : version vraie de la maquette.
# Entrée : maquette-origine.html (design et structure gardés) et formations-cook.json (catalogue réel de Cook).
# Sortie : public/index.html, public/recrutement/ (outils/recrutement.py), public/sitemap.xml, public/robots.txt, public/404.html.
# Règles : nom public « Swipe Learn School » (jamais « Swipe and … »), les sept écoles sont ouvertes (Build et Drive depuis le 22/12/2026 ; données lues
# par outils/ecoles.py), aucun financement public annoncé avant Qualiopi, aucun témoignage ni chiffre inventé, aucun prix, liens simples vers les écoles.
import json, re, html, os

ICI = os.path.dirname(os.path.abspath(__file__))
RAC = os.path.dirname(ICI)
h = open(os.path.join(ICI, 'source', 'maquette-origine.html'), encoding='utf-8').read()
F = json.load(open(os.path.join(ICI, 'source', 'formations-cook.json'), encoding='utf-8'))
COOK = 'https://cook.swipelearn.school'
SELL = 'https://sell.swipelearn.school'
SITE = 'https://swipelearn.school'
CONTACT = 'contact@swipeandlearn.school'
NB_F, NB_L, NB_X = 50, 651, 100
# Les cinq écoles ouvertes : catalogue, prix, chiffres et métiers lus dans leurs dépôts par outils/ecoles.py (source/ecoles.json)
EC = json.load(open(os.path.join(ICI, 'source', 'ecoles.json'), encoding='utf-8'))
OUV = {e['cle']: e for e in EC['ecoles']}
TOT_F = sum(e['nb_f'] for e in EC['ecoles']); TOT_D = sum(e['nb_dip'] for e in EC['ecoles'])
TOT_L = sum(e['nb_l'] for e in EC['ecoles']); TOT_X = sum(e['nb_x'] for e in EC['ecoles'])
fr = lambda n: f'{n:,}'.replace(',', '\u202f')
EN_LETTRES = {5: 'cinq', 6: 'six', 7: 'sept'}
NB_OUV = EN_LETTRES.get(len(OUV), str(len(OUV)))
TOUTES = len(OUV) == 7
# phrase d'état des écoles, reprise dans l'accueil et en tête de « Choisissez votre école »
ETAT = 'Les sept écoles sont ouvertes.' if TOUTES else (', '.join(e['nom'] for e in EC['ecoles'][:-1]) + ' et ' + EC['ecoles'][-1]['nom'] + ' sont ouvertes.')
# Sell : chiffres et formations lus dans les contenus du site de Sell (dépôt swipe-sell), recopiés dans source/formations-sell.json
FS = json.load(open(os.path.join(ICI, 'source', 'formations-sell.json'), encoding='utf-8'))
SB_F, SB_L, SB_X = FS['nb_formations'], FS['nb_lecons'], FS['nb_examens']
E = lambda s: html.escape(str(s), quote=True)


def rep(a, b, n=1):
    global h
    c = h.count(a)
    assert c == n, (a[:90], c)
    h = h.replace(a, b)


def rep_re(motif, b, n=1, flags=re.S):
    global h
    h, c = re.subn(motif, b, h, flags=flags)
    assert c == n, (motif[:90], c)


def prevenir(ecole):
    return f'mailto:{CONTACT}?subject=' + ('Ouverture de ' + ecole).replace(' ', '%20')


# ------------------------------------------------------------------ en-tête : titre, description, données structurées
TITRE = 'Swipe Learn School : formation et CFA à Saint-Étienne'
IMG_GROUPE = '/images/swipe-learn-school-groupe-sept-ecoles.png'  # outils/image_groupe.py (modèle A, 12/12/2026)
ALT_GROUPE = 'Swipe Learn School, groupe de formation : les sept écoles Cook, Sell, Care, IA, Manage, Build et Drive'
DESC = f'Centre de formation et CFA à Saint-Étienne : {len(OUV)} écoles métiers, CAP, bac pro, BTS et formations courtes, en ligne et en alternance partout en France.'
assert len(TITRE) <= 60 and len(DESC) <= 160
LD = {'@context': 'https://schema.org', '@graph': [
    {'@type': 'WebPage', '@id': SITE + '/#page', 'url': SITE + '/', 'name': TITRE, 'isPartOf': {'@id': SITE + '/#site'}, 'about': {'@id': SITE + '/#organisation'},
     'primaryImageOfPage': {'@type': 'ImageObject', 'url': SITE + IMG_GROUPE, 'width': 1200, 'height': 630, 'caption': ALT_GROUPE}},
    {'@type': 'WebSite', '@id': SITE + '/#site', 'name': 'Swipe Learn School', 'url': SITE + '/', 'inLanguage': 'fr-FR', 'publisher': {'@id': SITE + '/#organisation'}},
    {'@type': 'EducationalOrganization', '@id': SITE + '/#organisation', 'name': 'Swipe Learn School', 'legalName': 'SWIPE LEARN SCHOOL', 'url': SITE + '/',
     'logo': SITE + '/logos/icone-groupe-512.png', 'image': SITE + IMG_GROUPE, 'email': CONTACT,
     'identifier': {'@type': 'PropertyValue', 'propertyID': 'SIRET', 'value': '13129496900012'},
     'address': {'@type': 'PostalAddress', 'streetAddress': '40 rue de la Badouillère', 'postalCode': '42000', 'addressLocality': 'Saint-Étienne', 'addressRegion': 'Auvergne-Rhône-Alpes', 'addressCountry': 'FR'},
     'areaServed': [{'@type': 'AdministrativeArea', 'name': 'Auvergne-Rhône-Alpes'}, {'@type': 'Country', 'name': 'France'}],
     'subOrganization': [{'@type': 'EducationalOrganization', '@id': e['url'] + '#ecole', 'name': 'Swipe Learn School · ' + e['nom'], 'url': e['url']} for e in EC['ecoles']]},
]}
rep_re(r'<title>.*?</title>\s*<meta name="description" content="[^"]*">',
       f'<title>{E(TITRE)}</title>\n<meta name="description" content="{E(DESC)}">\n<link rel="canonical" href="{SITE}/">\n<meta name="robots" content="index,follow,max-image-preview:large">\n'
       f'<meta property="og:site_name" content="Swipe Learn School"><meta property="og:locale" content="fr_FR"><meta property="og:type" content="website"><meta property="og:url" content="{SITE}/"><meta property="og:title" content="{E(TITRE)}"><meta property="og:description" content="{E(DESC)}"><meta property="og:image" content="{SITE}{IMG_GROUPE}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{E(ALT_GROUPE)}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{SITE}{IMG_GROUPE}">\n'
       f'<link rel="icon" type="image/png" sizes="192x192" href="/logos/icone-groupe-192.png"><link rel="icon" type="image/svg+xml" href="/logos/icone-groupe.svg"><link rel="icon" href="/favicon.ico" sizes="48x48">\n<script type="application/ld+json">{json.dumps(LD, ensure_ascii=False)}</script>')
# image du groupe en tête de « Choisissez votre école » : celle que Google et les partages doivent montrer
rep_re(r'(<section id="ecoles">\s*<div class="wrap">\s*<h2 class="sec-titre rv">Choisissez votre école<span class="tiret"></span></h2>\s*<p class="sec-sub rv">.*?</p>)',
       r'\1\n    <figure class="groupe-visuel rv"><img src="' + IMG_GROUPE + '" width="1200" height="630" alt="' + E(ALT_GROUPE) + '" fetchpriority="high" decoding="async"></figure>')
# couleurs de Build et Drive (22/12/2026), reprises des palettes de leurs sites (outils/modele/palette.json de swipe-build et swipe-drive) :
# couleur principale, teinte pâle, teinte « lisible » pour du texte sur fond clair ; sur la couleur principale, le texte est noir #141414
rep('--build:#B8892E; --build-p:#F7EFDD;', '--build:#F5B400; --build-p:#FCF3D9; --build-l:#946D00;')
rep('--drive:#A8524E; --drive-p:#F6EAE9;', '--drive:#00A6C7; --drive-p:#D9F6FC; --drive-l:#00809A;')
# styles ajoutés : écoles à venir, offre intensive, contrastes de Build et Drive
rep('</style>', '''.s-build{--c:var(--build-l)}.s-drive{--c:var(--drive-l)}
.res-ic[style*="--build)"] svg,.res-ic[style*="--drive)"] svg{color:#141414}
.mmodal-head[style*="--build)"],.mmodal-head[style*="--drive)"]{color:#141414}
.ecole.bientot{opacity:.92}.ecole.bientot .tag-etat{background:var(--beige);color:var(--taupe)}.ecole.bientot ul li span{display:none}
.intensif-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:18px;margin-top:26px}
.intensif-grid .carte{background:var(--blanc);border:1px solid var(--beige-f);border-radius:var(--r);padding:22px}
.intensif-grid .carte b{display:block;font-family:'Baloo 2';font-size:1.15rem;margin-bottom:6px;color:var(--cook)}
.intensif-cta{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin-top:24px}.intensif-cta small{color:var(--taupe)}
.groupe-visuel{margin:22px 0 26px}.groupe-visuel img{display:block;width:100%;max-width:880px;height:auto;margin:0 auto;border-radius:18px;box-shadow:0 10px 30px rgba(0,0,0,.12)}
#tension .sec-sub{max-width:64ch}
.tension-haut{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,.85fr);gap:40px;align-items:center}
.tension-carte{margin:0}.tension-carte img{display:block;width:100%;height:auto;border-radius:22px}
@media(max-width:760px){.tension-haut{grid-template-columns:1fr;gap:18px}}
.tension-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:28px;margin-top:30px}
.tension-grid .carte{background:none!important;box-shadow:none!important;border:0!important;border-radius:0!important;border-top:5px solid #C3EC5A!important;padding:16px 0 0!important;font-size:16px;line-height:1.55;color:#111}
.tension-grid .carte b{display:block;font-size:1.12rem;margin-bottom:6px;color:#111}
@media(max-width:760px){.tension-grid{grid-template-columns:1fr;gap:20px;margin-top:22px}}
</style>''', n=1)

# ------------------------------------------------------------------ navigation et marque
rep('<span><b>SWIPE AND LEARN</b><small>Groupe de formation</small></span>', '<span><b>SWIPE LEARN SCHOOL</b><small>Groupe de formation</small></span>')
rep('<a class="brand" href="#">', '<a class="brand" href="/">')
rep_re(r'<li><a href="#quiz">Test d\'orientation</a></li>\s*<li><a href="#ecoles">Nos 7 écoles</a></li>', '<li><a href="#ecoles">Nos écoles</a></li><li><a href="#intensif">CAP intensif</a></li>')

# ------------------------------------------------------------------ accueil (hero)
rep_re(r'\s*<span class="sur"><i></i>Le groupe qui forme aux métiers qui recrutent</span>', '')
rep('<h1>Sept écoles.<br>Un seul geste : <span class="m">apprendre.</span></h1>', '<h1>Un groupe, sept écoles.</h1>\n      <p class="geste">Un seul geste&nbsp;: apprendre.</p>')
rep_re(r'<p>Cuisine, vente, santé, numérique, bâtiment, transport, gestion : Swipe and Learn réunit sept écoles.*?</p>',
       f'<p>Cuisine, vente, aide à la personne, numérique, bâtiment, transport, gestion : Swipe Learn School réunit sept écoles. Que vous cherchiez un emploi, que vous changiez de métier ou que vous travailliez déjà, chaque formation part des bases. La théorie se suit en ligne ; la pratique se fait en entreprise, près de chez vous. {ETAT}</p>')
rep_re(r'<a class="btn btn-ghost" href="#ecoles">Voir les écoles</a>', f'<a class="btn btn-ghost" href="#ecoles">Voir les {NB_OUV} écoles{"" if TOUTES else " ouvertes"}</a>')
rep_re(r'(<span>)(<svg[^>]*>(?:(?!</svg>).)*</svg>)Certifications RNCP(</span>)', r'\1\2Cours en ligne avec un formateur\3')
rep_re(r'(<span>)(<svg[^>]*>(?:(?!</svg>).)*</svg>)Éligible CPF(</span>)', r'\1\2Pratique près de chez vous\3')
rep_re(r'(<span>)(<svg[^>]*>(?:(?!</svg>).)*</svg>)Promos à taille humaine(</span>)', r'\1\2Inscription toute l’année\3')
for k, dom in [('Cook', 'Cuisine'), ('Sell', 'Vente'), ('Care', 'Santé'), ('Code', 'Numérique'), ('Build', 'Bâtiment'), ('Manage', 'Gestion'), ('Drive', 'Transport')]:
    rep(f'<b>{dom}</b><br><small>Swipe and {k}</small>', f'<b>{dom}</b><br><small>{"IA" if k == "Code" else k} · {"ouverte" if k.lower() in OUV else "bientôt"}</small>')
rep('<b>Santé</b><br>', '<b>Aide à la personne</b><br>')

# ------------------------------------------------------------------ chiffres (tous vérifiables sur le site de Cook)
rep_re(r'<div class="chiffres">.*?</div>\s*</div>\s*(?=<section id="ecoles">)',
       f'''<div class="chiffres">
  <div class="wrap">
    <div class="rv"><div class="v">7</div><div class="l">{"écoles ouvertes" if TOUTES else f"écoles, dont {len(OUV)} déjà ouvertes"}</div></div>
    <div class="rv"><div class="v">{TOT_F}</div><div class="l">formations, dont {TOT_D} préparations à un diplôme ou à un titre</div></div>
    <div class="rv"><div class="v">{fr(TOT_L)}</div><div class="l">leçons et {TOT_X} examens blancs en ligne</div></div>
    <div class="rv"><div class="v">15 j</div><div class="l">au plus pour répondre à votre demande d’inscription</div></div>
  </div>
</div>
''')

# ------------------------------------------------------------------ métiers en tension (idée fondatrice, direction 12/12/2026)
rep('<section id="ecoles">', '''<section id="tension">
  <div class="wrap">
    <div class="tension-haut">
      <div>
        <h2 class="sec-titre rv">Former aux métiers qui recrutent<span class="tiret"></span></h2>
        <p class="sec-sub rv">Le travail fait la vie : il donne un revenu, une place et des perspectives. Pourtant, dans la Loire comme partout en France, des entreprises ne trouvent pas les personnes qu’elles cherchent, en cuisine, en salle, dans la vente, l’aide à la personne, la petite enfance ou la gestion.</p>
      </div>
      <figure class="tension-carte rv"><img src="/images/swipe-learn-school-partout-en-france.webp" width="900" height="900" loading="lazy" alt="Carte de France Swipe Learn School : des professionnels pour vous former partout en France, siège à Saint-Étienne"></figure>
    </div>
    <div class="tension-grid">
      <div class="carte rv"><b>Né pour répondre à ce manque</b>Swipe Learn School forme aux métiers en tension, ceux où des postes attendent.</div>
      <div class="carte rv"><b>La pratique près de chez vous</b>La théorie en ligne, les gestes du métier chez un professionnel de votre secteur, que nous cherchons avec vous.</div>
      <div class="carte rv"><b>Un objectif simple</b>Que chaque personne formée trouve un emploi, et que chaque entreprise trouve la personne qu’il lui faut.</div>
    </div>
  </div>
</section>
<section id="ecoles">''')
# ------------------------------------------------------------------ écoles
rep('<p class="sec-sub rv">Chaque école a sa couleur, sa plateforme et ses formateurs métier — toutes partagent la même exigence et la même pédagogie Swipe and Learn.</p>',
    f'<p class="sec-sub rv">Chaque école a sa couleur, sa plateforme et ses formateurs du métier ; toutes partagent la même méthode. {ETAT}</p>')
rep_re(r'<div class="mod-lg presentiel"><span class="mod-pastille">Distance \+ centre</span>.*?</div>',
       '<div class="mod-lg presentiel"><span class="mod-pastille">En ligne + en entreprise</span><b>La théorie en ligne, la pratique sur le terrain.</b> Les gestes du métier se pratiquent chez un professionnel près de chez vous ; l’examen officiel, quand il y en a un, se passe dans un centre d’examen.</div>')
# Build et Drive : plus de liste « prévue » (elle annonçait CACES, capacité de transport, VTC, diagnostic de performance énergétique,
# que ces écoles ne délivrent pas) ; leurs cartes reprennent, comme les autres, les formations publiées par leur site (source/ecoles.json).
NOMS ={'cook': 'Cook', 'sell': 'Sell', 'care': 'Care', 'code': 'IA', 'build': 'Build', 'drive': 'Drive', 'manage': 'Manage'}


def carte(k):
    e = OUV[k]
    # aucun prix sur le site du groupe (consigne de la direction du 09/12/2026) : « Tarifs sur demande »
    lis = ''.join(f'<li><b>{E(v["nom"])}</b></li>' for v in e['vitrine'])
    return f'''<h3>{e['nom'].upper()}<small>{e['sous']}</small></h3></div>
      <span class="tag-etat">École ouverte</span>
      <ul>
        {lis}
        <li><b>+ {e['nb_f'] - len(e['vitrine'])} autres formations</b><span>à découvrir dans l’école</span></li>
      </ul>
      <div class="ecole-meta"><span>{e['nb_f']} formations</span><span>{fr(e['nb_l'])} leçons</span><span>{e['nb_x']} examens blancs</span><span>Tarifs sur demande</span></div>
      <a class="btn" href="{e['url']}">Entrer dans l'école</a>'''
# carte de Cook : le vrai catalogue
rep_re(r'(<div class="ecole e-cook rv">\s*<div class="ecole-head">\s*<span class="ecole-ic">(?:(?!</span>).)*</span>\s*)<h3>SWIPE AND COOK<small>Cuisine &amp; métiers de bouche</small></h3></div>.*?<a class="btn" href="swipe-and-cook-plateforme.html">Entrer dans l\'école</a>',
       r'\1' + carte('cook'))
# carte de Sell : le vrai catalogue
rep_re(r'(<div class="ecole e-sell rv">\s*<div class="ecole-head">\s*<span class="ecole-ic">(?:(?!</span>).)*</span>\s*)<h3>SWIPE AND SELL<small>.*?</small></h3></div>.*?<a class="btn" href="swipe-and-sell-plateforme.html">Entrer dans l\'école</a>',
       r'\1' + carte('sell'))
for k in ('care', 'code', 'build', 'drive', 'manage'):
    assert k in OUV, f'école {k} absente de source/ecoles.json : lancer outils/ecoles.py'
    rep_re(r'<div class="ecole e-' + k + r' rv">(\s*<div class="ecole-head">\s*<span class="ecole-ic">(?:(?!</span>).)*</span>\s*)<h3>SWIPE AND [A-Z]+<small>.*?</small></h3></div>.*?<a class="btn" href="swipe-and-' + k + r'-plateforme.html">Entrer dans l\'école</a>',
           lambda m, k=k: f'<div class="ecole e-{k} rv">' + m.group(1) + carte(k))
assert 'SWIPE AND' not in h[h.find('<section id="ecoles">'):h.find('<section id="quiz"')], 'nom restant dans les écoles'

# ------------------------------------------------------------------ parcours
rep('<p class="sec-sub rv">De la candidature à l\'emploi, vous êtes accompagné à chaque étape — c\'est la même promesse dans nos sept écoles.</p>',
    '<p class="sec-sub rv">De la demande d’inscription à l’examen, vous savez toujours où vous en êtes : c’est la même méthode dans toutes nos écoles.</p>')
rep_re(r'<div class="etape rv"><div class="pt">1</div>.*?</div>\s*<div class="etape rv"><div class="pt">2</div>.*?</div>\s*<div class="etape rv"><div class="pt">3</div>.*?</div>\s*<div class="etape rv"><div class="pt">4</div>.*?</div>',
       '''<div class="etape rv"><div class="pt">1</div><h4>Demande</h4><p>Une demande en ligne, puis un entretien pour choisir la bonne formation. Réponse du centre sous 15 jours, aucun diplôme exigé pour suivre la plupart des formations.</p></div>
      <div class="etape rv"><div class="pt">2</div><h4>Financement</h4><p>Aujourd’hui : financement personnel ou par votre employeur. Le CPF, les OPCO et France Travail viendront après la certification Qualiopi de l’école, en cours de préparation.</p></div>
      <div class="etape rv"><div class="pt">3</div><h4>Formation</h4><p>Les cours en ligne sur la plateforme de votre école, avec un formateur joignable ; la pratique en entreprise près de chez vous, que nous cherchons avec vous.</p></div>
      <div class="etape rv"><div class="pt">4</div><h4>Examen</h4><p>Pour un diplôme, vous passez l’examen officiel ; pour un titre professionnel, une session dans un centre agréé. Nous vous y préparons avec des examens blancs. Les formations courtes délivrent une attestation.</p></div>''')

# ------------------------------------------------------------------ témoignages → l'offre qui distingue Cook : le CAP Cuisine intensif
rep_re(r'<section id="temoignages">.*?</section>', f'''<section id="intensif">
  <div class="wrap">
    <h2 class="sec-titre rv">Nouveau à Cook : le CAP Cuisine intensif<span class="tiret"></span></h2>
    <p class="sec-sub rv">Six mois pour se préparer au CAP Cuisine sans quitter sa région : toute la théorie en ligne, la pratique dans un restaurant près de chez vous, et un objectif clair, l’examen.</p>
    <div class="intensif-grid">
      <div class="carte rv"><b>En ligne, à un rythme soutenu</b>Les deux pôles du CAP Cuisine, les fiches techniques, les quiz et les examens blancs, avec un formateur du métier joignable par la messagerie.</div>
      <div class="carte rv"><b>En restaurant, près de chez vous</b>Depuis la session 2026, le candidat individuel doit justifier d’au moins 4 semaines en restaurant pour le pôle 1 et 10 semaines pour le pôle 2. Nous cherchons avec vous un restaurateur partenaire près de chez vous.</div>
      <div class="carte rv"><b>Jusqu’à l’examen</b>L’inscription à l’examen se fait une fois par an, à l’automne, auprès de votre académie : vous la faites vous-même, nous vous guidons. Le diplôme est délivré par l’Éducation nationale.</div>
    </div>
    <div class="intensif-cta rv"><a class="btn btn-m" href="{COOK}/#inscription">Demander un rendez-vous</a><a class="btn btn-ghost" href="{COOK}/formations/cap-cuisine.html">Voir le programme du CAP Cuisine</a><small>Tarif et calendrier de la prochaine session : lors de l’entretien.</small></div>
  </div>
</section>''')

# ------------------------------------------------------------------ méthode (ce qui existe sur la plateforme de Cook)
rep('<h2 class="sec-titre rv">La méthode Swipe and Learn<span class="tiret"></span></h2>', '<h2 class="sec-titre rv">La méthode Swipe Learn School<span class="tiret"></span></h2>')
rep('<p class="sec-sub rv">Une plateforme e-learning identique dans les sept écoles, pensée pour apprendre du bout des doigts et aller jusqu\'à la certification.</p>',
    '<p class="sec-sub rv">La même plateforme dans chaque école, pensée pour apprendre sur téléphone et aller jusqu’à l’examen.</p>')
for a, b in [
    ('<p>Des leçons courtes en cartes à swiper, avec encadrés « repère » de professionnels, à suivre depuis le téléphone entre deux moments de la journée.</p>', '<p>Des leçons courtes qui tiennent en quelques minutes, avec l’essentiel à retenir, le piège à éviter et une mise en pratique, à suivre sur téléphone, tablette ou ordinateur.</p>'),
    ('<p>Chaque pôle se termine par un quiz de dix questions et deux examens blancs (mi-parcours et final) pour s\'entraîner dans les conditions du diplôme.</p>', '<p>Des quiz à chaque étape et des examens blancs pour s’entraîner dans les conditions de l’examen.</p>'),
    ('<h4>Planning de formation</h4>', '<h4>Votre itinéraire</h4>'),
    ('<p>Un rétroplanning se génère automatiquement selon la durée de votre parcours : vous savez semaine par semaine ce qu\'il reste à travailler.</p>', '<p>Vous avancez station par station et vous voyez toujours votre prochain arrêt ; des révisions espacées reviennent sur ce qui doit être retenu.</p>'),
    ('<h4>Émargement DocuSign</h4>', '<h4>Émargement électronique</h4>'),
    ('<p>Les feuilles de présence sont signées électroniquement via DocuSign, avec certificat de preuve : un émargement conforme, sans papier, pour les organismes financeurs.</p>', '<p>Vos présences se signent en ligne, avec une preuve horodatée : sans papier, et prêtes pour les financeurs le jour où l’école sera certifiée Qualiopi.</p>'),
    ('<h4>Classe virtuelle &amp; visio</h4>', '<h4>Un formateur joignable</h4>'),
    ('<p>Des rendez-vous en direct avec les formateurs complètent l\'e-learning : questions, corrections et entraînement à l\'oral avant les épreuves.</p>', '<p>Une messagerie avec le centre pour vos questions et vos travaux ; le formateur suit votre progression.</p>'),
    ('<h4>Un référent dédié</h4>', '<h4>Une équipe qui vous suit</h4>'),
    ('<p>Un accompagnateur suit votre progression du premier jour à l\'emploi : motivation, financement, stages et mise en relation avec les employeurs.</p>', '<p>L’équipe repère quand vous décrochez, vous relance et vous aide à trouver une entreprise pour la pratique.</p>'),
]:
    rep(a, b)

# ------------------------------------------------------------------ métiers et comparateur (données réelles de Cook)
rep('<p class="sec-sub rv">Missions réelles, salaires indicatifs, débouchés et formation associée. Cliquez sur un métier pour voir sa fiche complète.</p>',
    f'<p class="sec-sub rv">Les métiers de nos {NB_OUV} écoles : missions, débouchés et formation associée.' + ('' if TOUTES else ' Les métiers des autres écoles arriveront avec leur ouverture.') + '</p>')
rep('<p class="sec-sub rv">Durée, niveau, rythme et financement : filtrez pour trouver le parcours qui colle à votre situation.</p>',
    f'<p class="sec-sub rv">Les {TOT_F} formations de nos {NB_OUV} écoles : niveau et durée indicative. Tarifs sur demande. Filtrez pour trouver celle qui vous correspond.</p>')

# ------------------------------------------------------------------ financement et reconversion : aujourd'hui, et après Qualiopi
rep_re(r'<div class="guide-fin">.*?</div>\s*(?=<aside class="reconv rv">)', '''<div class="guide-fin">
        <details class="gcard rv" open>
          <summary><span class="gc-ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="6" width="18" height="13" rx="2"/><path d="M3 10h18"/></svg></span><span class="gc-t"><b>Aujourd’hui</b><small>Financement personnel ou employeur</small></span></summary>
          <div class="gc-body"><p>Vous pouvez financer vous-même votre formation, ou la faire payer par votre employeur sur son propre budget de formation. Le tarif vous est communiqué sur demande.</p><p><b class="hl">Entreprises :</b> devis sur demande pour former vos équipes.</p></div>
        </details>
        <details class="gcard rv">
          <summary><span class="gc-ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l8 4v5c0 5-3.5 8-8 9-4.5-1-8-4-8-9V7z"/><path d="M9 12l2 2 4-4"/></svg></span><span class="gc-t"><b>Après Qualiopi</b><small>CPF, OPCO, France Travail</small></span></summary>
          <div class="gc-body"><p>Les financements publics (CPF, OPCO, France Travail) exigent que l’organisme soit certifié Qualiopi. L’école prépare cette certification : tant qu’elle n’est pas obtenue, nous ne vous les proposons pas.</p><p><b class="hl">Bon à savoir :</b> le CPF finance les formations qui mènent à une certification enregistrée, comme un CAP ou un titre professionnel.</p></div>
        </details>
      </div>
      ''')
rep('<li><div><b>Clarifiez votre projet</b><p>Nos conseillers et le quiz d\'orientation vous aident à cibler le métier réaliste et motivant pour vous.</p></div></li>',
    '<li><div><b>Clarifiez votre projet</b><p>Le test d’orientation et un entretien avec l’école vous aident à cibler un métier réaliste et motivant pour vous.</p></div></li>')
rep('<li><div><b>Vérifiez le marché</b><p>Privilégiez un métier qui recrute près de chez vous : nos sept écoles ciblent des secteurs en tension.</p></div></li>',
    '<li><div><b>Vérifiez le marché</b><p>Privilégiez un métier qui recrute près de chez vous : renseignez-vous auprès des employeurs et des offres d’emploi de votre secteur.</p></div></li>')
rep('<li><div><b>Sécurisez le financement</b><p>CPF, alternance, France Travail : on identifie ensemble la solution qui évite l\'avance de frais.</p></div></li>',
    '<li><div><b>Prévoyez le financement</b><p>Aujourd’hui, personnel ou par votre employeur ; les financements publics viendront après la certification Qualiopi de l’école.</p></div></li>')
rep('<li><div><b>Formez-vous à votre rythme</b><p>E-learning mobile, classes virtuelles et stages : compatible avec une vie active.</p></div></li>',
    '<li><div><b>Formez-vous à votre rythme</b><p>Les leçons en ligne quand vous le pouvez, la pratique en entreprise près de chez vous : compatible avec une vie active.</p></div></li>')
rep('<li><div><b>Décrochez l\'emploi</b><p>Certification, préparation aux entretiens et mise en relation avec notre réseau d\'employeurs.</p></div></li>',
    '<li><div><b>Visez l’examen</b><p>Pour un diplôme, l’examen officiel en candidat individuel, préparé avec nos examens blancs ; pour une formation courte, une attestation.</p></div></li>')
rep('<h2 class="sec-titre rv">Financer &amp; réussir sa reconversion<span class="tiret"></span></h2>', '<h2 class="sec-titre rv">Financer et réussir sa reconversion<span class="tiret"></span></h2>')
rep('<p class="sec-sub rv">Tout ce qu\'il faut savoir pour financer sa formation et réussir son changement de voie, expliqué simplement.</p>',
    '<p class="sec-sub rv">Ce qui est possible aujourd’hui, ce qui viendra après Qualiopi, et les étapes d’un changement de métier.</p>')

# ------------------------------------------------------------------ questions fréquentes
rep_re(r'<div class="faq-list">.*?</div>\s*</div>\s*</section>', '''<div class="faq-list">
      <details class="faq-item rv"><summary>Faut-il un diplôme pour s'inscrire ?</summary><div class="faq-c"><p>Non pour suivre la plupart des formations : il faut lire et écrire le français et disposer d’un ordinateur, d’une tablette ou d’un téléphone connecté. Les conditions d’accès aux examens officiels, quand il y en a, vous sont précisées à l’entretien.</p></div></details>
      <details class="faq-item rv"><summary>Les formations sont-elles finançables par le CPF ?</summary><div class="faq-c"><p>Pas encore : le CPF, les OPCO et France Travail exigent la certification Qualiopi, que l’école prépare. Aujourd’hui, le financement est personnel ou assuré par votre employeur.</p></div></details>
      <details class="faq-item rv"><summary>Comment se déroule concrètement la formation ?</summary><div class="faq-c"><p>Vous suivez les leçons, les quiz et les examens blancs sur la plateforme de votre école, avec un formateur joignable par la messagerie. Quand la formation comporte de la pratique, elle se fait en entreprise, près de chez vous.</p></div></details>
      <details class="faq-item rv"><summary>Où se fait la pratique ?</summary><div class="faq-c"><p>Près de chez vous, chez un professionnel partenaire que nous cherchons avec vous : un restaurant pour Cook, par exemple. Le siège de l’école est à Saint-Étienne.</p></div></details>
      <details class="faq-item rv"><summary>Puis-je me former tout en travaillant ?</summary><div class="faq-c"><p>Oui. Les leçons sont courtes et se suivent quand vous le pouvez, sur téléphone. Pour aller plus vite vers le CAP Cuisine, il existe aussi le CAP Cuisine intensif, en six mois.</p></div></details>
      <details class="faq-item rv"><summary>Les diplômes sont-ils délivrés par l’école ?</summary><div class="faq-c"><p>Non. Les diplômes préparés (CAP, bac pro, BP, BTS, certificats de spécialisation, titres professionnels) sont délivrés par l’État ou leur certificateur après l’examen ; l’école vous y prépare. Les formations courtes délivrent une attestation de fin de formation et un certificat de réalisation.</p></div></details>
      <details class="faq-item rv"><summary>Les formations sont-elles accessibles en situation de handicap ?</summary><div class="faq-c"><p>Contactez-nous dès votre demande : nous étudions avec vous l’adaptation du parcours (rythme, supports, conditions de pratique).</p></div></details>
    </div>
  </div>
</section>''')

# ------------------------------------------------------------------ bloc financement, appel final, pied de page
rep_re(r'<section id="financement" class="financement">.*?</section>', '')
rep('<p>Nos conseillers en formation vous aident à choisir le parcours adapté à votre projet, votre rythme et votre financement — entretien gratuit et sans engagement.</p>',
    '<p>Parlons de votre projet : un entretien pour choisir la formation adaptée à votre métier visé, à votre rythme et à votre budget.</p>')
rep('<a class="btn btn-m" href="#contact">Être rappelé par un conseiller</a>', f'<a class="btn btn-m" href="{COOK}/#inscription">Demander un rendez-vous</a>')
rep('<b class="baloo" style="color:var(--creme);letter-spacing:.05em">SWIPE AND LEARN</b>', '<b class="baloo" style="color:var(--creme);letter-spacing:.05em">SWIPE LEARN SCHOOL</b>')
rep('<p style="font-size:.88rem;max-width:36ch">Le groupe de formation aux métiers qui recrutent. Sept écoles, une méthode, des certifications reconnues.</p>',
    '<p style="font-size:.88rem;max-width:36ch">Organisme de formation aux métiers qui recrutent. Sept écoles, une méthode : la théorie en ligne, la pratique sur le terrain.</p>')
rep('<p style="margin-top:12px;font-size:.88rem">15 rue des Écoles — 69000 Lyon<br>contact@swipeandlearn.com · 04 00 00 00 00</p>',
    f'<p style="margin-top:12px;font-size:.88rem">40 rue de la Badouillère, 42000 Saint-Étienne<br><a href="mailto:{CONTACT}" style="color:inherit">{CONTACT}</a></p>')
rep_re(r'<li><i style="background:var\(--cook\)"></i><a href="swipe-and-cook-plateforme.html">Swipe and Cook — Cuisine</a></li>',
       f'<li><i style="background:var(--cook)"></i><a href="{COOK}/">Cook : cuisine, pâtisserie, bar et hôtellerie</a></li>')
rep(f'<li><i style="background:var(--sell)"></i><a href="swipe-and-sell-plateforme.html">Swipe and Sell — Vente &amp; e-commerce</a></li>',
    f'<li><i style="background:var(--sell)"></i><a href="{SELL}/">Sell : vente, commerce et e-commerce</a></li>')
for k, lib in [('care', 'Santé'), ('code', 'Numérique'), ('build', 'Bâtiment'), ('drive', 'Transport'), ('manage', 'Gestion &amp; secrétariat')]:
    nouveau = {'care': 'Aide à la personne', 'code': 'intelligence artificielle et numérique', 'manage': 'gestion, secrétariat et paie',
               'build': 'bâtiment, chantier et études', 'drive': 'transport et logistique'}.get(k, lib)
    avant = f'<li><i style="background:var(--{k})"></i><a href="swipe-and-{k}-plateforme.html">Swipe and {"Code" if k == "code" else NOMS[k]} — {lib}</a></li>'
    if k in OUV:
        rep(avant, f'<li><i style="background:var(--{k})"></i><a href="{OUV[k]["url"]}">{NOMS[k]} : {nouveau}</a></li>')
    else:
        rep(avant, f'<li><i style="background:var(--{k})"></i><span>{NOMS[k]} : {nouveau}, bientôt</span></li>')
rep('<li><a href="#guide">Financements</a></li>', '<li><a href="#guide">Financement</a></li>')
rep('<li><a href="#">Accessibilité &amp; handicap</a></li>', '<li><a href="#faq">Accessibilité &amp; handicap</a></li>')
rep_re(r'<div class="legal">.*?</div>',
       '<div class="legal">SWIPE LEARN SCHOOL, SAS · SIRET 131 294 969 00012 · 40 rue de la Badouillère, 42000 Saint-Étienne · Directeur de la publication : Idriss ROUGAI · '
       'Déclaration d’activité enregistrée sous le numéro 84420524042 auprès du préfet de la région Auvergne-Rhône-Alpes (cet enregistrement ne vaut pas agrément de l’État) · Démarche de certification Qualiopi en cours · Site hébergé par Netlify.</div>')

# ------------------------------------------------------------------ script : écoles, métiers, comparateur, test d'orientation
ECOLES_JS = "const ECOLES={\n" + ",\n".join(
    f"  {k}:{{nom:'{NOMS[k]}',dom:'{d}',url:'{OUV[k]['url'] if k in OUV else prevenir(NOMS[k])}',ouvert:{'true' if k in OUV else 'false'}}}"
    for k, d in [('cook', 'Cuisine, pâtisserie, bar & hôtellerie'), ('sell', 'Vente, commerce & e-commerce'), ('care', 'Aide à la personne & petite enfance'),
                 ('code', 'Intelligence artificielle & numérique'), ('build', 'Bâtiment : chantier, études & chiffrage'), ('drive', 'Transport & logistique'),
                 ('manage', 'Gestion, secrétariat & paie')]) + "\n};"
rep_re(r'const ECOLES=\{.*?\n\};', ECOLES_JS.replace('\\', '\\\\'))
METIERS = [
    ('Cuisinier', 'CAP Cuisine', 'cuisinier', "Composer, cuisiner et dresser des plats en respectant les règles d’hygiène, du bistrot au restaurant gastronomique.", ['Préparer les entrées, plats et desserts', 'Gérer les cuissons et le dressage', 'Appliquer les règles d’hygiène (HACCP)', 'Gérer les stocks et l’économat'], 'Restaurants, collectivités, hôtels, traiteurs, en France comme à l’étranger.'),
    ('Pâtissier', 'CAP Pâtissier', 'patissier', "Réaliser entremets, viennoiseries et desserts avec la précision d’un métier où tout se pèse.", ['Réaliser crèmes, pâtes et montages', 'Travailler le chocolat et le sucre', 'Assurer la régularité et l’hygiène', 'Créer et dresser des desserts'], 'Pâtisseries, boulangeries, restaurants, hôtels.'),
    ('Boulanger', 'CAP Boulanger', 'boulanger', "Maîtriser la farine, la fermentation et la cuisson pour les pains et les viennoiseries.", ['Pétrir, façonner et cuire', 'Gérer les fermentations', 'Réaliser les viennoiseries', 'Organiser sa production'], 'Boulangeries artisanales, grandes surfaces, restauration.'),
    ('Traiteur', 'Métier de traiteur', 'traiteur', "Préparer et livrer des repas pour les événements : cocktails, buffets, plateaux.", ['Concevoir des menus et des devis', 'Produire en quantité et en sécurité', 'Organiser la livraison et le service', 'Respecter la chaîne du froid'], 'Traiteurs, réceptions, création de sa propre activité.'),
    ('Barman et serveur', 'CS Métiers du bar', 'bar-salle', "Accueillir, conseiller, servir et créer des cocktails : les métiers qui font l’expérience du client.", ['Accueillir et conseiller', 'Réaliser les cocktails et les boissons', 'Servir en salle', 'Encaisser et respecter les obligations'], 'Bars, restaurants, hôtels, événementiel.'),
    ('Réceptionniste', 'Titre pro Réceptionniste', 'hotellerie', "Accueillir les clients d’un hôtel, gérer les réservations et le séjour.", ['Accueillir et informer les clients', 'Gérer les réservations', 'Assurer la facturation', 'Traiter les demandes et réclamations'], 'Hôtels, résidences de tourisme, hôtellerie de plein air.'),
]
metiers_js = "const METIERS=[\n" + ",\n".join(
    ["  {ec:'cook',nom:%s,for:%s,url:%s,pitch:%s,miss:%s,deb:%s}" % tuple(json.dumps(x, ensure_ascii=False) for x in (n, f, f'{COOK}/metiers/{s}.html', p, m, d))
     for n, f, s, p, m, d in METIERS] +
    ["  {ec:'sell',nom:%s,for:%s,url:%s,pitch:%s,miss:%s,deb:%s}" % tuple(json.dumps(x, ensure_ascii=False) for x in (m['nom'], m['formation'], f"{SELL}/metiers/{m['s']}.html", m['pitch'], m['missions'][:4], m['deb']))
     for m in FS['metiers']] +
    ["  {ec:'%s',nom:%s,for:%s,url:%s,pitch:%s,miss:%s,deb:%s}" % ((k,) + tuple(json.dumps(x, ensure_ascii=False) for x in (m['nom'], m['formation'] or 'Formations de l’école', m['url'], re.sub(r'\s*(Formations? )?100 % en ligne\.?', '', m['pitch']).strip(), m['missions'], 'Voir la fiche métier de l’école ' + NOMS[k] + ' : formations et débouchés.')))
     for k in ('care', 'code', 'manage', 'build', 'drive') for m in OUV[k]['metiers']]) + "\n];"
rep_re(r'const METIERS=\[.*?\n\];', metiers_js.replace('\\', '\\\\'))
# métier phare du test d'orientation : Drive ne forme pas à la conduite (ni permis, ni FIMO, ni FCO) ; Build prépare le CAP Électricien
rep("build:'Électricien',drive:'Conducteur routier',", "build:'Électricien',drive:'Agent logistique et magasinier',")
# fiches métiers : plus de salaires ni de niveaux de demande (non sourcés) ; lien vers la page métier de Cook
rep('<div class="mcard-stats"><span><i>●</i> ${m.sal}</span><span><i>●</i> Demande : ${m.dem}</span></div>', '<div class="mcard-stats"><span>${m.for}</span></div>')
# couleur du texte de la fiche : la teinte lisible de l'école quand elle existe (Build, Drive : leur couleur est trop claire pour du texte)
rep('<button class="mcard" style="--c:var(--${m.ec});--cp:var(--${m.ec}-p)"', '<button class="mcard" style="--c:var(--${m.ec}-l,var(--${m.ec}));--cp:var(--${m.ec}-p)"')
rep_re(r'<div class="mmodal-stats">.*?</div>\s*</div>\s*(?=<h5>Le métier</h5>)', '<div class="mmodal-stats"><div><b>${m.for}</b><small>Formation associée</small></div></div>\n      ')
rep('<a class="btn btn-m mmodal-cta" href="${e.url}">Découvrir la formation', '<a class="btn btn-m mmodal-cta" href="${m.url}">Découvrir le métier et ses formations')
rep_re(r'<p style="font-size:\.74rem;color:var\(--taupe\);margin-top:14px">Salaires et niveaux de demande.*?</p>', '')
# comparateur : les formations des sept écoles ; la colonne « Tarif » dit « Sur demande » (aucun prix sur le site du groupe)
form_js = "const FORMATIONS=" + json.dumps([{'ec': e['cle'], **{c: f[c] for c in ('nom', 'niv', 'duree', 'url')}} for e in EC['ecoles'] for f in e['formations'] if f['niv'] != 'Module'], ensure_ascii=False) + ";"
rep_re(r'const FORMATIONS=\[.*?\n\];', form_js.replace('\\', '\\\\'))
rep_re(r'const FILTRES=\[.*?\n\];', '''const FILTRES=[
  {id:'tous',lab:'Toutes'},
  {id:'diplo',lab:'Diplômes et titres',test:f=>['CAP','BP','CS','Titre pro','Bac pro','BTS','Branche','RS','VAE','Concours'].includes(f.niv)},
  {id:'module',lab:'Modules de diplôme',test:f=>f.niv==='Module'},
  {id:'court',lab:'Formations courtes',test:f=>f.niv==='Courte'}
];''')
rep('<span>Formation</span><span>Niveau</span><span>Durée</span><span>Rythme</span><span></span>', '<span>Formation</span><span>Niveau</span><span>Durée</span><span>Tarif</span><span></span>')
rep('<span class="comp-cell mut" data-l="Rythme">${f.rythme}</span>', '<span class="comp-cell mut" data-l="Tarif">Sur demande</span>')
rep('<a class="btn-mini" href="${ECOLES[f.ec].url}">Voir</a>', '<a class="btn-mini" href="${f.url}">Voir</a>')
# test d'orientation : une école encore fermée propose d'être prévenu
rep("  const forms=FORMATIONS.filter(f=>f.ec===top).slice(0,3).map(f=>f.nom);", "  const forms=e.ouvert?FORMATIONS.filter(f=>f.ec===top).slice(0,3).map(f=>f.nom):[];")
rep('<p class="res-desc">D’après vos réponses, c’est vers ce métier et cette école que votre profil penche le plus. Explorez les formations pour vous faire une idée concrète.</p>',
    '<p class="res-desc">${e.ouvert?"D’après vos réponses, c’est vers ce métier et cette école que votre profil penche le plus. Explorez les formations pour vous faire une idée concrète.":"D’après vos réponses, c’est vers ce métier que votre profil penche le plus. Cette école ouvre bientôt : écrivez-nous pour être prévenu de son ouverture."}</p>')
rep('<a class="btn btn-m" href="${e.url}">Découvrir ${e.nom}', '<a class="btn btn-m" href="${e.url}">${e.ouvert?"Découvrir "+e.nom:"Être prévenu de l’ouverture"}')
rep('<p style="font-size:.74rem;color:#C9BE9E;margin-top:18px">Ce test est indicatif et ne remplace pas un entretien d’orientation. Nos conseillers affinent votre projet avec vous.</p>',
    '<p style="font-size:.74rem;color:#C9BE9E;margin-top:18px">Ce test est indicatif et ne remplace pas un entretien d’orientation.</p>')
# plus de renvoi par script vers des adresses de maquette : les liens sont de vrais liens
rep_re(r'<script>\s*\(function\(\)\{\s*var ADRESSES=.*?\}\)\(\);\s*</script>', '')

# ------------------------------------------------------------------ passage de design (outils/style_gout.py)
import sys
sys.path.insert(0, ICI)
import style_gout as SG
rep_re(r'<link[^>]*fonts\.googleapis\.com/css2[^>]*>', SG.precharger() + '<style>' + SG.faces() + '</style>')
rep_re(r'<link rel="preconnect"[^>]*>\s*', '', n=h.count('<link rel="preconnect"'))
h = re.sub(r'<style>(.*?)</style>', lambda m: '<style>' + (m.group(1) if '@font-face' in m.group(1) or 'SL_' in m.group(1) else SG.nettoyer(m.group(1))) + '</style>', h, flags=re.S)
rep('</head>', SG.STYLE + '\n</head>')
# méthode : les six points sans icônes, à côté de vrais écrans de la plateforme de Cook
def _methode(m):
    items = re.sub(r'\s*<span class="meth-ic">.*?</span>', '', m.group(1), flags=re.S)
    return '<div class="meth-split">\n      ' + SG.ECRANS + '\n      <div class="meth-liste">' + items + '</div>\n    </div>\n  </div>\n</section>'
rep_re(r'<div class="meth-grid">(.*?)</div>\s*</div>\s*</section>', _methode)
rep_re(r'(<div class="intensif-grid">.*?</div>\s*</div>)(\s*<div class="intensif-cta)', lambda m: '<div class="intensif-split">' + m.group(1) + SG.EXAMEN + '</div>' + m.group(2))
# métiers : plus de pastille d'icône
rep('<span class="mcard-ic">${svg(m.ec)}</span>', '')
rep_re(r'(<span class="mcard-more">Voir la fiche métier)\s*<svg.*?</svg>', r'\1')
# pied de page : le nom revient en grand
rep('<div class="legal">', '<p class="f-nom">Swipe Learn School</p>\n    <div class="legal">')

# ------------------------------------------------------------------ téléphone et application installable (outils/mobile_appli.py)
import mobile_appli as MA
rep('</head>', MA.tete() + '\n' + MA.STYLE + '\n</head>')
rep('<li><a href="#faq">Accessibilité &amp; handicap</a></li>',
    '<li><a href="#faq">Accessibilité &amp; handicap</a></li>\n        <li><a href="#" id="sl-installer-lien">Installer l’application</a></li>')
rep('</body>', MA.SCRIPT + '\n</body>')
# pied de page : lien vers les offres d'emploi de l'école (pages écrites par outils/recrutement.py)
rep('<li><a href="#faq">Questions fréquentes</a></li>', '<li><a href="#faq">Questions fréquentes</a></li>\n        <li><a href="/recrutement/">Recrutement</a></li>')
# pages de référencement local (outils/seo_local.py)
# menu du haut : « Partout en France » et « On recrute » (demande de la direction du 13/12/2026)
rep('</head>', '<style>/* SL_MENU */nav ul a,nav .brand b{white-space:nowrap}nav ul{gap:clamp(8px,1.3vw,20px)!important}nav ul a{padding-left:clamp(4px,.6vw,10px)!important;padding-right:clamp(4px,.6vw,10px)!important}@media(max-width:1180px){nav ul{display:none!important}.burger{display:block!important}nav ul.open{display:flex!important;position:absolute;top:80px;left:16px;right:16px;flex-direction:column;gap:4px!important;background:var(--blanc);border-radius:20px;padding:14px}}</style>\n</head>')
rep('<li><a href="#faq">FAQ</a></li>', '<li><a href="/formation-a-distance/">Partout en France</a></li>\n      <li><a href="/recrutement/">On recrute</a></li>\n      <li><a href="#faq">FAQ</a></li>')
rep('<li><a href="/recrutement/">Recrutement</a></li>', '<li><a href="/recrutement/">Recrutement</a></li>\n        <li><a href="/formation-saint-etienne/">Formation à Saint-Étienne</a></li>\n        <li><a href="/alternance-saint-etienne/">Alternance à Saint-Étienne</a></li>\n        <li><a href="/formation-a-distance/">Formation à distance</a></li>')
rep('setInterval(()=>allerA((cIdx+1)%slides.length),2600)', 'setInterval(()=>allerA((cIdx+1)%slides.length),1700)')
rep('const COMP_MAX=12;', "const COMP_MAX=window.matchMedia('(max-width:700px)').matches?6:12;")
# typographie : pas de « ? » seul en début de ligne dans les questions
h = re.sub(r'(<summary>[^<]*?) \?</summary>', lambda m: m.group(1) + '&nbsp;?</summary>', h)

# ------------------------------------------------------------------ accueil : le carrousel remonte sous le titre (proposition A, 30/10)
rep('<header class="hero">\n  <div class="wrap">\n    <div class="rv on">', '<header class="hero va">\n  <div class="wrap">\n    <div class="rv on g">')
rep(f'<p>Cuisine, vente, aide à la personne, numérique, bâtiment, transport, gestion : Swipe Learn School réunit sept écoles. Que vous cherchiez un emploi, que vous changiez de métier ou que vous travailliez déjà, chaque formation part des bases. La théorie se suit en ligne ; la pratique se fait en entreprise, près de chez vous. {ETAT}</p>',
    f'<p class="intro">Cuisine, vente, aide à la personne, numérique, bâtiment, transport, gestion. La théorie en ligne, la pratique en entreprise près de chez vous. {ETAT}</p>')
rep('</head>', """<style>/* accueil : carrousel remonté */
.va{padding:40px 0 56px!important}
.va .wrap{grid-template-columns:1.05fr .95fr!important;align-items:center}
.va .scene{width:500px;height:430px}
.va .scene .halo{display:block!important;width:400px;height:400px;filter:blur(10px);opacity:1}
.va .slide svg{width:260px;height:260px}
@media(max-width:940px){
 .va .wrap{display:flex!important;flex-direction:column;align-items:stretch!important;gap:0!important}
 .va .g{display:contents}
 .va h1{order:1}.va .geste{order:2}.va .carrousel{order:3;margin:6px 0 4px}
 .va .intro{order:4}.va .hero-actions{order:5}.va .confiance{order:6}
}
@media(max-width:600px){
 .va{padding:18px 0 28px!important}
 .va .scene{width:100%;height:250px}.va .scene .halo{width:210px;height:210px}
 .va .slide svg{width:132px;height:132px}.va .slide b{font-size:1.3rem}
 .va .intro{margin:8px 0 16px!important}.va .hero-actions .btn{width:100%}
}</style>
</head>""")

# ------------------------------------------------------------------ contrôles
for interdit in ['Swipe and', 'SWIPE AND', 'swipeandlearn.com', '04 00 00 00 00', 'maquette', 'DocuSign', 'plateforme.html', 'Éligible CPF', '100 %', 'témoign', 'sans avance de frais', 'Lyon<br>']:
    assert interdit not in h, 'reste : ' + interdit
# Build et Drive ouvertes (22/12/2026) : plus d'école « à venir », et aucune promesse que ces écoles ne tiennent pas (23/12 : CAP Conducteur routier publié par Drive, retiré de la liste)
if TOUTES:
    for interdit in ['Ouverture prochaine', 'arrivent', 'bientôt</span>', 'ouvert:false', 'formations prévues', 'Programme en préparation']:
        assert interdit not in h, 'reste : ' + interdit
for interdit in ['CACES', 'VTC', 'Capacité de transport', 'capacité de transport', 'rénovation énergétique', 'Professions immobilières']:
    assert interdit not in h, 'promesse non tenue : ' + interdit
# couche « verre » (outils/style_verre.py) : après tous les autres styles ; les pages Recrutement en héritent
import style_verre as SV
h = SV.appliquer(h)
# palette (outils/palette.py) : vert lime, noir, blanc et dégradé orange, placés comme la direction l'a choisi
import palette as PAL
h = PAL.appliquer(h)
# logo du haut et du pied de page = l'icône officielle du groupe (deux cartes, S noir sur carte vert lime, fond noir),
# la même que logos/icone-groupe.svg, l'icône de l'application et l'image Google (demande de la direction du 12/12/2026)
LOGO_G = '<span class="lg lg-groupe"><img src="/logos/icone-groupe.svg" width="48" height="48" alt=""></span>'
h, n_logo = re.subn(r'<span class="lg"><svg viewBox="0 0 24 24"[^>]*>.*?</svg></span>', LOGO_G, h, flags=re.S)
assert n_logo == 2, f'logo du groupe : {n_logo} emplacement(s) au lieu de 2'
h = h.replace('</head>', '<style>.brand .lg.lg-groupe,.f-brand .lg.lg-groupe{background:none!important;box-shadow:none!important;padding:0!important;overflow:hidden}'
              '.lg.lg-groupe img{display:block;width:100%;height:100%}.f-brand .lg.lg-groupe{width:44px;height:44px}</style>\n</head>', 1)
assert '€' not in h, 'un prix reste sur la page d’accueil du groupe'
os.makedirs(os.path.join(RAC, 'public'), exist_ok=True)
open(os.path.join(RAC, 'public/index.html'), 'w', encoding='utf-8').write(h)
open(os.path.join(RAC, 'public/robots.txt'), 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
# pages « Recrutement » : la liste et une page par offre (outils/recrutement.py)
import recrutement as RC
PAGES_RC = RC.construire(h, os.path.join(RAC, 'public'), SITE, CONTACT, MA.SCRIPT)
import seo_local as SL
PAGES_SL = SL.construire(h, os.path.join(RAC, 'public'), SITE, CONTACT, MA.SCRIPT, RC.SCRIPT_NAV)
open(os.path.join(RAC, 'public/sitemap.xml'), 'w').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n<url><loc>{SITE}/</loc><priority>1.0</priority></url>\n'
                                                         + ''.join(f'<url><loc>{u}</loc><priority>0.9</priority></url>\n' for u in PAGES_SL)
                                                         + ''.join(f'<url><loc>{u}</loc><priority>{"0.8" if u.endswith("/recrutement/") else "0.7"}</priority></url>\n' for u in PAGES_RC) + '</urlset>\n')
open(os.path.join(RAC, 'public/404.html'), 'w', encoding='utf-8').write(f'<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page introuvable · Swipe Learn School</title><meta name="robots" content="noindex"></head><body style="font-family:Nunito,Arial,sans-serif;padding:40px;color:#2E2415;background:#FAF6EE"><h1>Cette page n’existe pas</h1><p><a href="/">Retour à l’accueil de Swipe Learn School</a> · <a href="{COOK}/">Cook, l’école de cuisine</a></p></body></html>')
# icônes du groupe : l'or du groupe (même dessin que dans le pilote)
import shutil
shutil.copy(os.path.join(ICI, 'source', 'favicon-groupe.ico'), os.path.join(RAC, 'public', 'favicon.ico'))
shutil.copy(os.path.join(ICI, 'source', 'icone-groupe.svg'), os.path.join(RAC, 'public', 'logos', 'icone-groupe.svg'))
SG.copier_polices(os.path.join(ICI, 'source', 'polices'), os.path.join(RAC, 'public'))
MA.fichiers(os.path.join(RAC, 'public'), DESC, [('Nos écoles', '/#ecoles'), ('Test d’orientation', '/#quiz'), ('Comparer les formations', '/#comparateur')])
open(os.path.join(RAC, 'netlify.toml'), 'w').write('[build]\n  publish = "public"\n\n[[headers]]\n  for = "/*"\n  [headers.values]\n    X-Content-Type-Options = "nosniff"\n    Referrer-Policy = "strict-origin-when-cross-origin"\n'
                                                   '\n[[headers]]\n  for = "/sw.js"\n  [headers.values]\n    Cache-Control = "no-cache"\n')
print('ok', len(h))

# pages de secours (hors connexion, 404) : mêmes couleurs que le reste du site
for _f in ('hors-ligne.html', '404.html'):
    _p = os.path.join(RAC, 'public', _f)
    if os.path.exists(_p):
        open(_p, 'w', encoding='utf-8').write(PAL.couleurs(open(_p, encoding='utf-8').read()))

