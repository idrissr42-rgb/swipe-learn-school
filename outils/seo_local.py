# Pages de référencement local et national du site du groupe (demande de la direction du 13/12/2026) :
#   /formation-saint-etienne/   centre de formation et CFA, siège réel
#   /alternance-saint-etienne/  toutes les formations en apprentissage du CFA (catalogue apprentissage.json)
#   /formation-a-distance/      une seule page nationale, sans page de ville vide
#   /formation-<ville>/         seulement pour les villes « actif » de source/villes.json (lieu ou formateur réel)
# Sources des faits : adresse, SIRET, NDA (mentions légales du site) ; UAI 0422423F attribué par le rectorat de Lyon le 07/12/2026 ;
# règle des trois mois sans employeur : article L. 6222-12-1 du Code du travail (repris de apprentissage.json, lu le 09/12/2026).
import json, os, re, html

ICI = os.path.dirname(os.path.abspath(__file__))
E = lambda s: html.escape(str(s), quote=True)
MAPS = 'https://maps.google.com/?cid=245042179234230986'   # fiche Google Swipe Learn School
ADRESSE = {'@type': 'PostalAddress', 'streetAddress': '40 rue de la Badouillère', 'postalCode': '42000',
           'addressLocality': 'Saint-Étienne', 'addressRegion': 'Auvergne-Rhône-Alpes', 'addressCountry': 'FR'}
GEO = {'@type': 'GeoCoordinates', 'latitude': 45.4323869, 'longitude': 4.394126}

STYLE = '''<style>/* SL_SEO_LOCAL */
.lp-tete{padding:48px 0 18px}
.lp-fil{font-size:.92rem;font-weight:700;margin-bottom:16px}.lp-fil a{color:var(--moutarde-f)}
.lp-tete h1{font-size:clamp(2.1rem,4.8vw,3.6rem);line-height:1.05;letter-spacing:-.025em;max-width:20ch}
.lp-tete p{max-width:64ch;font-size:18px;line-height:1.55;margin-top:16px}
.lp-cta{display:flex;flex-wrap:wrap;gap:10px;margin-top:22px}
.lp-cta a{display:inline-flex;align-items:center;min-height:48px;padding:12px 22px;border-radius:999px;font-weight:800;text-decoration:none;background:#111!important;color:#fff!important}
.lp-cta a+a{background:var(--blanc)!important;color:#111!important}
.lp-adresse>div{line-height:1.6}
.lp-sec{padding:26px 0}
.lp-sec h2{font-size:clamp(1.5rem,2.6vw,2.1rem);line-height:1.12;letter-spacing:-.015em;max-width:28ch;margin-bottom:10px}
.lp-sec>.wrap>p{max-width:66ch;margin-bottom:12px}
.lp-grille{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,250px),1fr));gap:12px;margin-top:16px}
.lp-carte{display:block;background:var(--blanc);border-radius:18px;padding:18px 20px;text-decoration:none;color:var(--encre)}
.lp-carte b{display:block;font-family:'Baloo 2',cursive;font-weight:700;font-size:1.15rem;line-height:1.2}
.lp-carte span{display:block;font-size:.95rem;color:var(--taupe);margin-top:4px}
a.lp-carte:hover b{color:var(--moutarde-f)}
.lp-etapes{counter-reset:e;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:12px;margin-top:16px;padding:0;list-style:none}
.lp-etapes li{background:var(--blanc);border-radius:18px;padding:18px 20px}
.lp-etapes li b{display:block;font-family:'Baloo 2',cursive;font-size:1.1rem}
.lp-etapes li b::before{counter-increment:e;content:counter(e) ". "}
.lp-dom{margin-top:18px}
.lp-dom h3{font-size:1.25rem;margin:18px 0 8px}
.lp-dom ul{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:6px 22px;padding-left:1.1em}
.lp-dom li small{color:var(--taupe);white-space:nowrap}
.lp-faq details{background:var(--blanc);border-radius:16px;padding:14px 18px;margin-top:10px;max-width:820px}
.lp-faq summary{font-weight:800;cursor:pointer}
.lp-faq details p{margin-top:8px;max-width:70ch}
.lp-adresse{background:var(--fond-sombre);color:#F2EDE2;border-radius:22px;padding:24px 26px;display:grid;grid-template-columns:minmax(0,1fr) auto;gap:14px 30px;align-items:center}
.lp-adresse b{font-family:'Baloo 2',cursive;font-size:1.3rem;display:block}
.lp-adresse a{color:#C3EC5A!important;font-weight:800}
.lp-liste{padding-left:1.2em;margin:6px 0 12px;max-width:66ch}.lp-liste li{margin-bottom:4px}
.lp-source{font-size:.9rem;color:var(--taupe)}
.lp-regions{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px;padding:0;list-style:none}
.lp-regions li{background:var(--blanc);border-radius:999px;padding:8px 14px;font-weight:700}
.lp-sec a:not(.btn):not(.lp-carte),.lp-faq a{color:var(--moutarde-f);font-weight:700}
.lp-sec a:focus-visible,.lp-tete a:focus-visible,.lp-faq summary:focus-visible{outline:3px solid var(--moutarde);outline-offset:3px}
@media(max-width:700px){.lp-adresse{grid-template-columns:1fr}.lp-tete{padding-top:30px}}
</style>'''

REGIONS = ['Auvergne-Rhône-Alpes', 'Bourgogne-Franche-Comté', 'Bretagne', 'Centre-Val de Loire', 'Corse', 'Grand Est', 'Hauts-de-France',
           'Île-de-France', 'Normandie', 'Nouvelle-Aquitaine', 'Occitanie', 'Pays de la Loire', 'Provence-Alpes-Côte d’Azur']


def construire(h, public, site, contact, script_appli, script_nav):
    """Écrit les pages ; renvoie leurs adresses (pour le plan du site)."""
    APP = json.load(open(os.path.join(ICI, 'source', 'apprentissage.json'), encoding='utf-8'))
    EC = json.load(open(os.path.join(ICI, 'source', 'ecoles.json'), encoding='utf-8'))['ecoles']
    VI = json.load(open(os.path.join(ICI, 'source', 'villes.json'), encoding='utf-8'))['villes']
    NB_APP = sum(len(d['formations']) for d in APP['domaines'])
    NB_EC = len(EC)
    NB_F = sum(e['nb_f'] for e in EC); NB_DIP = sum(e['nb_dip'] for e in EC)

    tete0 = h[:h.index('</head>')]
    nav = re.sub(r'href="#([a-z]+)"', r'href="/#\1"', re.search(r'<nav id="nav">.*?</nav>', h, flags=re.S).group(0))
    pied = re.sub(r'href="#([a-z]+)"', r'href="/#\1"', re.search(r'<footer id="contact">.*?</footer>', h, flags=re.S).group(0))
    org = {'@id': site + '/#organisation'}
    fil = lambda *x: {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': site + c} for i, (n, c) in enumerate(x)]}
    faq_ld = lambda qr: {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub('<[^>]+>', '', r)}} for q, r in qr]}
    faq_html = lambda qr: '<div class="lp-faq">' + ''.join(f'<details><summary>{E(q)}</summary><p>{r}</p></details>' for q, r in qr) + '</div>'

    def page(chemin, titre, desc, corps, graphe):
        assert len(titre) <= 60, (titre, len(titre))
        assert len(desc) <= 160, (desc, len(desc))
        url = site + chemin
        ld = {'@context': 'https://schema.org', '@graph': [{'@type': 'WebPage', '@id': url + '#page', 'url': url, 'name': titre, 'description': desc,
                                                             'inLanguage': 'fr-FR', 'isPartOf': {'@id': site + '/#site'}, 'about': org}] + graphe}
        t = tete0
        for motif, val in [(r'<title>.*?</title>', f'<title>{E(titre)}</title>'),
                           (r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{E(desc)}">'),
                           (r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">'),
                           (r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">'),
                           (r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{E(titre)}">'),
                           (r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{E(desc)}">')]:
            t, n = re.subn(motif, lambda m: val, t, flags=re.S); assert n == 1, motif
        # une seule donnée structurée par page : celle de la page (l'organisation est déclarée sur l'accueil et reprise par son @id)
        t, n = re.subn(r'<script type="application/ld\+json">.*?</script>',
                       lambda m: '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace('<', '\\u003c') + '</script>', t, flags=re.S)
        assert n >= 1
        doc = t + STYLE + '\n</head>\n<body>\n\n' + nav + '\n\n<main>\n' + corps + '\n</main>\n\n' + pied + '\n\n' + script_nav + '\n' + script_appli + '\n</body>\n</html>\n'
        m = doc[doc.index('<main>'):doc.index('</main>')]
        for interdit in ['Swipe and', 'SWIPE AND', 'candidat libre', 'pris en charge', 'gratuit', '€', 'Qualiopi']:
            assert interdit not in m, 'reste : ' + interdit
        import palette as PAL
        doc = PAL.couleurs(doc)
        d = os.path.join(public, chemin.strip('/'))
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(doc)
        return url

    ecoles = ''.join(f'<a class="lp-carte" href="{e["url"]}"><b>{E(e["nom"])}</b><span>{e["sous"]}</span></a>' for e in EC)
    domaines_court = ''.join(f'<a class="lp-carte" href="/alternance-saint-etienne/#{d["cle"]}"><b>{E(d["nom"])}</b><span>{len(d["formations"])} diplômes et titres : '
                             + E(', '.join(f['titre'] for f in d['formations'][:3])) + '…</span></a>' for d in APP['domaines'])
    adresse = f'''<div class="lp-adresse"><div><b>Swipe Learn School, siège et CFA</b>40 rue de la Badouillère, 42000 Saint-Étienne (Loire)<br>UAI 0422423F · déclaration d’activité 84420524042</div>
<div><a href="{MAPS}">Voir sur Google Maps</a><br><a href="mailto:{contact}">{contact}</a></div></div>'''
    urls = []

    # ------------------------------------------------------------------ 1. Saint-Étienne
    qr = [('Où se trouve Swipe Learn School à Saint-Étienne ?',
           f'Au 40 rue de la Badouillère, 42000 Saint-Étienne, dans la Loire. C’est le siège du groupe et de son CFA (UAI 0422423F). Écrivez à <a href="mailto:{contact}">{contact}</a> pour venir nous rencontrer.'),
          ('Quelles formations peut-on suivre ?',
           f'Des CAP, bacs pro, BTS, titres professionnels et formations courtes, dans {NB_EC} écoles : cuisine et hôtellerie (Cook), vente (Sell), aide à la personne et petite enfance (Care), intelligence artificielle et numérique (IA), gestion et secrétariat (Manage), bâtiment (Build), transport et logistique (Drive).'),
          ('Peut-on faire sa formation en apprentissage à Saint-Étienne ?',
           f'Oui. Swipe Learn School est un CFA : {NB_APP} diplômes et titres se préparent en alternance, les cours en ligne et la pratique chez un employeur de la Loire ou d’ailleurs. <a href="/alternance-saint-etienne/">Voir les formations en alternance</a>.'),
          ('Faut-il déjà avoir un employeur pour commencer ?',
           'Non. Le Code du travail (article L. 6222-12-1) permet de commencer le cycle de formation en apprentissage sans employeur, pendant trois mois au plus. Le CFA vous aide à trouver l’entreprise pendant ce temps.'),
          ('Les cours ont-ils lieu à distance ?',
           'La théorie se suit en ligne, à votre rythme, avec un formateur du métier. La pratique se fait sur le terrain : en entreprise près de chez vous, ou à Saint-Étienne.'),
          ('Quand peut-on commencer ?', 'Les entrées sont permanentes : vous pouvez commencer toute l’année. Le calendrier se fixe avec vous selon la formation choisie.')]
    corps = f'''<header class="lp-tete"><div class="wrap">
  <p class="lp-fil"><a href="/">Accueil</a> › Saint-Étienne</p>
  <h1>Centre de formation et CFA à Saint-Étienne</h1>
  <p>Swipe Learn School forme aux métiers qui recrutent, depuis Saint-Étienne&nbsp;: CAP, bac pro, BTS et formations courtes en cuisine, vente, aide à la personne, numérique, gestion, bâtiment, transport et logistique. La théorie en ligne, la pratique sur le terrain, en apprentissage ou non.</p>
  <div class="lp-cta"><a class="btn" href="/alternance-saint-etienne/">Les formations en alternance</a><a class="btn btn-ghost" href="/recrutement/apprentissage/">Trouver un apprentissage</a></div>
</div></header>
<section class="lp-sec"><div class="wrap">{adresse}</div></section>
<section class="lp-sec"><div class="wrap">
  <h2>{NB_EC} écoles, {NB_F} formations</h2>
  <p>{NB_F} formations, dont {NB_DIP} diplômes et titres. Chaque école a son site, ses formateurs du métier et ses formations. Toutes sont rattachées au centre de Saint-Étienne.</p>
  <div class="lp-grille">{ecoles}</div>
</div></section>
<section class="lp-sec"><div class="wrap">
  <h2>Se former en apprentissage dans la Loire</h2>
  <p>{NB_APP} diplômes et titres se préparent en alternance avec notre CFA. Vous travaillez dans une entreprise de Saint-Étienne, de Saint-Chamond, de Firminy, de Roanne ou d’ailleurs, et vous suivez les cours en ligne.</p>
  <div class="lp-grille">{domaines_court}</div>
</div></section>
<section class="lp-sec"><div class="wrap">
  <h2>Comment ça se passe</h2>
  <ol class="lp-etapes"><li><b>Vous choisissez</b>Une formation dans l’une de nos écoles, seul ou avec nous au téléphone.</li><li><b>On fait le point</b>Votre niveau, votre projet, votre rythme et, en alternance, l’entreprise qui vous accueille.</li><li><b>Vous apprenez</b>Les cours en ligne, la pratique sur le terrain, un formateur du métier qui vous suit jusqu’à l’examen.</li></ol>
</div></section>
<section class="lp-sec"><div class="wrap"><h2>Questions fréquentes</h2>{faq_html(qr)}</div></section>
<section class="lp-sec" style="padding-bottom:72px"><div class="wrap"><p>Vous habitez loin de Saint-Étienne&nbsp;? <a href="/formation-a-distance/">Se former à distance, partout en France</a>.</p></div></section>'''
    loc = {'@type': ['EducationalOrganization', 'LocalBusiness'], '@id': site + '/formation-saint-etienne/#centre', 'name': 'Swipe Learn School, centre de formation et CFA de Saint-Étienne',
           'parentOrganization': org, 'url': site + '/formation-saint-etienne/', 'address': ADRESSE, 'geo': GEO, 'hasMap': MAPS, 'email': contact,
           'image': site + '/images/swipe-learn-school-partout-en-france.webp',
           'identifier': [{'@type': 'PropertyValue', 'propertyID': 'UAI', 'value': '0422423F'}, {'@type': 'PropertyValue', 'propertyID': 'SIRET', 'value': '13129496900012'}],
           'areaServed': [{'@type': 'City', 'name': 'Saint-Étienne'}, {'@type': 'AdministrativeArea', 'name': 'Loire'}, {'@type': 'Country', 'name': 'France'}]}
    urls.append(page('/formation-saint-etienne/', 'Centre de formation et CFA à Saint-Étienne | Swipe Learn',
                     f'Centre de formation et CFA à Saint-Étienne (Loire) : CAP, bac pro, BTS et formations courtes, en ligne et en apprentissage, dans {NB_EC} écoles métiers.',
                     corps, [loc, faq_ld(qr), fil(('Accueil', '/'), ('Saint-Étienne', '/formation-saint-etienne/'))]))

    # ------------------------------------------------------------------ 2. alternance Saint-Étienne
    doms = ''.join(f'<div class="lp-dom" id="{d["cle"]}"><h3>{E(d["nom"])}</h3><ul>' + ''.join(
        f'<li>{E(f["titre"])} <small>{E(f["rncp"])}</small></li>' for f in d['formations']) + '</ul></div>' for d in APP['domaines'])
    qr2 = [('Comment trouver une alternance à Saint-Étienne ?',
            'Inscrivez-vous à la formation et dites-nous votre secteur : le CFA vous aide à trouver l’entreprise, à Saint-Étienne, dans la Loire ou près de chez vous. Vous pouvez commencer avant d’avoir signé, pendant trois mois au plus (article L. 6222-12-1 du Code du travail).'),
           ('Qui peut faire un apprentissage ?',
            'En règle générale, les jeunes de 16 à 29 ans révolus. La limite monte à 35 ans dans certains cas, et il n’y en a pas pour les personnes reconnues travailleurs handicapés, les sportifs de haut niveau ou un projet de création ou de reprise d’entreprise (service-public.gouv.fr, fiche F2918 vérifiée le 1er décembre 2026). Nous vérifions votre situation avec vous.'),
           ('Je suis une entreprise de la Loire, comment recruter un apprenti ?',
            'Déposez votre besoin sur la page <a href="/recrutement/entreprises/">Recruter un apprenti</a> : l’école vous rappelle, vous présente des candidats et s’occupe du dossier avec vous.'),
           ('Les cours ont-ils lieu à Saint-Étienne ?', 'La théorie se suit en ligne. La pratique se fait chez votre employeur. Les rendez-vous de suivi se font à distance ou au centre de Saint-Étienne.')]
    corps = f'''<header class="lp-tete"><div class="wrap">
  <p class="lp-fil"><a href="/">Accueil</a> › <a href="/formation-saint-etienne/">Saint-Étienne</a> › Alternance</p>
  <h1>Alternance à Saint-Étienne&nbsp;: CAP, bac pro et BTS</h1>
  <p>{NB_APP} diplômes et titres en apprentissage avec le CFA Swipe Learn School (UAI 0422423F)&nbsp;: les cours en ligne, la pratique chez votre employeur, dans la Loire ou près de chez vous.</p>
  <div class="lp-cta"><a class="btn" href="/recrutement/apprentissage/">Je cherche un apprentissage</a><a class="btn btn-ghost" href="/recrutement/entreprises/">Je recrute un apprenti</a></div>
</div></header>
<section class="lp-sec"><div class="wrap">
  <h2>Toutes les formations en apprentissage</h2>
  <p>Chaque diplôme ou titre est enregistré au Répertoire national des certifications professionnelles (numéro RNCP à côté du nom). L’école prépare à l’examen, l’État ou le certificateur délivre le diplôme.</p>
  {doms}
</div></section>
<section class="lp-sec"><div class="wrap"><h2>Questions fréquentes sur l’alternance</h2>{faq_html(qr2)}</div></section>
<section class="lp-sec" style="padding-bottom:72px"><div class="wrap">{adresse}</div></section>'''
    cours = {'@type': 'ItemList', 'name': 'Formations en apprentissage du CFA Swipe Learn School', 'numberOfItems': NB_APP,
             'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': f['titre']} for i, f in enumerate(f for d in APP['domaines'] for f in d['formations'])]}
    urls.append(page('/alternance-saint-etienne/', 'Alternance à Saint-Étienne : CAP, bac pro, BTS | Swipe Learn',
                     f'Alternance à Saint-Étienne et dans la Loire : {NB_APP} CAP, bacs pro, BTS et titres en apprentissage avec le CFA Swipe Learn School. Commencez même sans employeur.',
                     corps, [cours, faq_ld(qr2), fil(('Accueil', '/'), ('Saint-Étienne', '/formation-saint-etienne/'), ('Alternance', '/alternance-saint-etienne/'))]))

    # ------------------------------------------------------------------ 3. à distance, partout en France
    actives = [v for v in VI if v.get('publier') or (v.get('actif') and v.get('lieu'))]
    pres = ('<h3 style="margin-top:22px">Pages par ville</h3><div class="lp-grille">' + ''.join(f'<a class="lp-carte" href="/formation-{v["slug"]}/"><b>Formation à {E(v["ville"])}</b><span>{E(v["region"])}</span></a>' for v in actives) + '</div>') if actives else ''
    bientot = ', '.join(v['ville'] for v in VI if not (v.get('actif') and v.get('lieu')))
    qr3 = [('Peut-on suivre une formation Swipe Learn School depuis n’importe quelle région ?',
            'Oui. Les cours se suivent en ligne depuis toute la France. La pratique se fait sur le terrain, dans une entreprise ou chez un professionnel près de chez vous, que nous cherchons avec vous.'),
           ('Peut-on faire un apprentissage loin de Saint-Étienne ?',
            'Oui. Votre employeur peut se trouver dans n’importe quelle région : vous travaillez chez lui et vous suivez les cours en ligne avec notre CFA.'),
           ('Y a-t-il des formateurs près de chez moi ?',
            f'Nous recrutons des formateurs et des responsables de centre à {E(bientot)}. <a href="/recrutement/">Voir les offres</a>.')]
    from carte_france import bloc as _cf, CSS as _cfcss
    CARTE = '<style>' + _cfcss + '</style>' + _cf()
    regions = '<ul class="lp-regions">' + ''.join(f'<li>{E(r)}</li>' for r in REGIONS) + '</ul>'
    corps = f'''<header class="lp-tete"><div class="wrap">
  <p class="lp-fil"><a href="/">Accueil</a> › Formation à distance</p>
  {CARTE}
  <h1>Formation à distance, partout en France</h1>
  <p>Des pros pour vous former, où que vous soyez&nbsp;: la théorie en ligne, à votre rythme, la pratique avec un professionnel près de chez vous. CAP, bac pro, BTS et formations courtes, en apprentissage ou non.</p>
  <div class="lp-cta"><a class="btn" href="/#ecoles">Choisir mon école</a><a class="btn btn-ghost" href="/recrutement/apprentissage/">Trouver un apprentissage</a></div>
</div></header>
<section class="lp-sec"><div class="wrap">
  <h2>Dans toutes les régions</h2>
  <p>Nos apprenants suivent les cours en ligne et pratiquent dans leur région. Le siège et le CFA sont à <a href="/formation-saint-etienne/">Saint-Étienne</a>.</p>
  {regions}{pres}
</div></section>
<section class="lp-sec"><div class="wrap"><h2>{NB_EC} écoles, {NB_F} formations</h2><div class="lp-grille">{ecoles}</div></div></section>
<section class="lp-sec"><div class="wrap"><h2>Questions fréquentes</h2>{faq_html(qr3)}</div></section>
<section class="lp-sec" style="padding-bottom:72px"><div class="wrap">{adresse}</div></section>'''
    urls.append(page('/formation-a-distance/', 'Formation à distance partout en France | Swipe Learn School',
                     'Formation à distance partout en France : CAP, bac pro, BTS et formations courtes en ligne, pratique près de chez vous, en apprentissage ou non.',
                     corps, [faq_ld(qr3), fil(('Accueil', '/'), ('Formation à distance', '/formation-a-distance/'))]))

    # ------------------------------------------------------------------ 4. pages de ville (villes.json : « publier », et « lieu » quand une adresse réelle existe)
    OFF = json.load(open(os.path.join(ICI, 'source', 'recrutement.json'), encoding='utf-8'))['offres']
    ECOLE_DE = [('cuisine', 'Cook', 'https://cook.swipelearn.school/'), ('restauration', 'Cook', 'https://cook.swipelearn.school/'), ('serveur', 'Cook', 'https://cook.swipelearn.school/'),
                ('domicile', 'Care', 'https://care.swipelearn.school/'), ('soignant', 'Care', 'https://care.swipelearn.school/'), ('auxiliaire', 'Care', 'https://care.swipelearn.school/'),
                ('libre-service', 'Sell', 'https://sell.swipelearn.school/'), ('commerce', 'Sell', 'https://sell.swipelearn.school/'), ('vente', 'Sell', 'https://sell.swipelearn.school/')]
    for v in actives:
        V, b, lieu = v['ville'], v['bmo'], v.get('lieu') or None
        if lieu:
            assert lieu.get('streetAddress') and lieu.get('postalCode'), 'ville avec lieu incomplet : ' + V
        def ecole(m):
            for k, n, u in ECOLE_DE:
                if k in m.lower():
                    return f' <a href="{u}">École {n}</a>'
            return ''
        metiers = ''.join(f'<li>{E(m)}{ecole(m)}</li>' for m in b.get('metiers', []))
        diff = f', dont {E(b["difficiles"])} jugés difficiles à pourvoir par les employeurs' if b.get('difficiles') else ''
        marche = (f'<p>En {E(b["zone"])}, les employeurs prévoient {E(b["projets"])} projets de recrutement en 2026{diff}.</p>'
                  + (f'<p>{E(b["secteurs"])}</p>' if b.get('secteurs') else '')
                  + (f'<p>Les métiers les plus recherchés&nbsp;:</p><ul class="lp-liste">{metiers}</ul>' if metiers else '')
                  + f'<p class="lp-source">Source&nbsp;: <a href="{E(b["url"])}" rel="noopener">{E(b["source"])}</a>, enquête Besoins en main-d’œuvre (BMO) 2026.</p>')
        offres = ''.join(f'<a class="lp-carte" href="/recrutement/{o["slug"]}/"><b>{E(o["titre"])}</b><span>{E(V)}, en partie à distance</span></a>' for o in OFF if o['ville'] == V)
        if lieu:
            ou = f'Au {E(lieu["streetAddress"])}, {E(lieu["postalCode"])} {E(V)}, et en ligne.'
            bloc_lieu = f'<section class="lp-sec"><div class="wrap"><div class="lp-adresse"><div><b>Swipe Learn School {E(V)}</b>{E(lieu["streetAddress"])}, {E(lieu["postalCode"])} {E(V)}</div><div><a href="mailto:{contact}">{contact}</a></div></div></div></section>'
        else:
            ou = (f'En ligne, depuis {E(V)} : les cours se suivent à distance, la pratique se fait dans une entreprise de la ville ou chez un professionnel près de chez vous. '
                  'Le siège et le CFA sont à <a href="/formation-saint-etienne/">Saint-Étienne</a>.')
            bloc_lieu = ''
        qrv = [(f'Où se former à {V} avec Swipe Learn School ?', ou),
               (f'Peut-on faire une alternance à {V} ?', f'Oui. Vous signez votre contrat avec une entreprise de {E(v["departement"])} et vous suivez les cours en ligne avec notre CFA (UAI 0422423F). Vous pouvez commencer sans employeur, pendant trois mois au plus (article L. 6222-12-1 du Code du travail).'),
               (f'Quelles formations mènent aux métiers qui recrutent à {V} ?', 'Cuisine et restauration avec l’école Cook, vente et commerce avec Sell, aide à domicile et soin avec Care, gestion et secrétariat avec Manage, numérique et intelligence artificielle avec IA, bâtiment avec Build, logistique et transport avec Drive.'),
               (f'Swipe Learn School recrute-t-il à {V} ?', f'Oui, nous cherchons les personnes qui ouvriront et feront connaître l’école à {E(V)}. <a href="/recrutement/">Voir les offres</a>.')]
        corps = f'''<header class="lp-tete"><div class="wrap">
  <p class="lp-fil"><a href="/">Accueil</a> › <a href="/formation-a-distance/">Partout en France</a> › {E(V)}</p>
  <h1>Formation et alternance à {E(V)}</h1>
  <p>Vous habitez {E(V)} ou {"le " if v["departement"] in ("Rhône", "Nord") else "la " if v["departement"] in ("Gironde", "Haute-Garonne") else ""}{E(v["departement"])}&nbsp;? Préparez un CAP, un bac pro, un BTS ou une formation courte avec Swipe Learn School&nbsp;: la théorie en ligne avec un formateur du métier, la pratique dans une entreprise de votre ville, en apprentissage ou non.</p>
  <div class="lp-cta"><a class="btn" href="/recrutement/apprentissage/">Trouver un apprentissage</a><a class="btn btn-ghost" href="/#ecoles">Choisir mon école</a></div>
</div></header>
{bloc_lieu}
<section class="lp-sec"><div class="wrap"><h2>Ce qui recrute en {E(b["zone"])}</h2>{marche}</div></section>
<section class="lp-sec"><div class="wrap"><h2>{NB_F} formations dans {NB_EC} écoles pour s’y préparer</h2><div class="lp-grille">{ecoles}</div></div></section>
<section class="lp-sec"><div class="wrap"><h2>L’alternance depuis {E(V)}</h2><p>{NB_APP} diplômes et titres se préparent en apprentissage avec notre CFA. Vous travaillez chez votre employeur à {E(V)} et vous suivez les cours en ligne. <a href="/alternance-saint-etienne/">Voir toutes les formations en alternance</a>.</p></div></section>
{f'<section class="lp-sec"><div class="wrap"><h2>Nous recrutons à {E(V)}</h2><div class="lp-grille">{offres}</div></div></section>' if offres else ''}
<section class="lp-sec" style="padding-bottom:72px"><div class="wrap"><h2>Questions fréquentes</h2>{faq_html(qrv)}</div></section>'''
        graphe = [faq_ld(qrv), fil(('Accueil', '/'), ('Partout en France', '/formation-a-distance/'), (V, f'/formation-{v["slug"]}/'))]
        if lieu:
            graphe.insert(0, {'@type': ['EducationalOrganization', 'LocalBusiness'], 'name': f'Swipe Learn School {V}', 'parentOrganization': org,
                              'address': {'@type': 'PostalAddress', 'streetAddress': lieu['streetAddress'], 'postalCode': lieu['postalCode'], 'addressLocality': V, 'addressRegion': v['region'], 'addressCountry': 'FR'}})
        else:
            graphe.insert(0, {'@type': 'Service', 'name': f'Formation en ligne et en alternance à {V}', 'serviceType': 'Formation professionnelle et apprentissage',
                              'provider': org, 'areaServed': {'@type': 'City', 'name': V}})
        titre = f'Formation et alternance à {V} | Swipe Learn School'
        if len(titre) > 60: titre = f'Formation et alternance à {V} | Swipe Learn'
        urls.append(page(f'/formation-{v["slug"]}/', titre,
                         f'Formation et alternance à {V} : CAP, bac pro, BTS et formations courtes en ligne, pratique en entreprise à {V}, avec le CFA Swipe Learn School.'[:160],
                         corps, graphe))
    return urls
