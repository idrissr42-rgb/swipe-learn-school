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
           f'Des CAP, bacs pro, BTS, titres professionnels et formations courtes, dans {NB_EC} écoles : cuisine et hôtellerie (Cook), vente (Sell), aide à la personne et petite enfance (Care), intelligence artificielle et numérique (IA), gestion et secrétariat (Manage).'),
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
  <p>Swipe Learn School forme aux métiers qui recrutent, depuis Saint-Étienne&nbsp;: CAP, bac pro, BTS et formations courtes en cuisine, vente, aide à la personne, numérique et gestion. La théorie en ligne, la pratique sur le terrain, en apprentissage ou non.</p>
  <div class="lp-cta"><a class="btn" href="/alternance-saint-etienne/">Les formations en alternance</a><a class="btn btn-ghost" href="/recrutement/apprentissage/">Trouver un apprentissage</a></div>
</div></header>
<section class="lp-sec"><div class="wrap">{adresse}</div></section>
<section class="lp-sec"><div class="wrap">
  <h2>{NB_EC} écoles, une par grand métier</h2>
  <p>Chaque école a son site, ses formateurs du métier et ses formations. Toutes sont rattachées au centre de Saint-Étienne.</p>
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
                     'Centre de formation et CFA à Saint-Étienne (Loire) : CAP, bac pro, BTS et formations courtes, en ligne et en apprentissage, dans 5 écoles métiers.',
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
    actives = [v for v in VI if v.get('actif') and v.get('lieu')]
    pres = ('<div class="lp-grille">' + ''.join(f'<a class="lp-carte" href="/formation-{v["slug"]}/"><b>{E(v["ville"])}</b><span>{E(v["region"])}</span></a>' for v in actives) + '</div>') if actives else ''
    bientot = ', '.join(v['ville'] for v in VI if not (v.get('actif') and v.get('lieu')))
    qr3 = [('Peut-on suivre une formation Swipe Learn School depuis n’importe quelle région ?',
            'Oui. Les cours se suivent en ligne depuis toute la France. La pratique se fait sur le terrain, dans une entreprise ou chez un professionnel près de chez vous, que nous cherchons avec vous.'),
           ('Peut-on faire un apprentissage loin de Saint-Étienne ?',
            'Oui. Votre employeur peut se trouver dans n’importe quelle région : vous travaillez chez lui et vous suivez les cours en ligne avec notre CFA.'),
           ('Y a-t-il des formateurs près de chez moi ?',
            f'Nous recrutons des formateurs et des responsables de centre à {E(bientot)}. <a href="/recrutement/">Voir les offres</a>.')]
    regions = '<ul class="lp-regions">' + ''.join(f'<li>{E(r)}</li>' for r in REGIONS) + '</ul>'
    corps = f'''<header class="lp-tete"><div class="wrap">
  <p class="lp-fil"><a href="/">Accueil</a> › Formation à distance</p>
  <h1>Formation à distance, partout en France</h1>
  <p>Des pros pour vous former, où que vous soyez&nbsp;: la théorie en ligne, à votre rythme, la pratique avec un professionnel près de chez vous. CAP, bac pro, BTS et formations courtes, en apprentissage ou non.</p>
  <div class="lp-cta"><a class="btn" href="/#ecoles">Choisir mon école</a><a class="btn btn-ghost" href="/recrutement/apprentissage/">Trouver un apprentissage</a></div>
</div></header>
<section class="lp-sec"><div class="wrap">
  <h2>Dans toutes les régions</h2>
  <p>Nos apprenants suivent les cours en ligne et pratiquent dans leur région. Le siège et le CFA sont à <a href="/formation-saint-etienne/">Saint-Étienne</a>.</p>
  {regions}{pres}
</div></section>
<section class="lp-sec"><div class="wrap"><h2>{NB_EC} écoles, une par grand métier</h2><div class="lp-grille">{ecoles}</div></div></section>
<section class="lp-sec"><div class="wrap"><h2>Questions fréquentes</h2>{faq_html(qr3)}</div></section>
<section class="lp-sec" style="padding-bottom:72px"><div class="wrap">{adresse}</div></section>'''
    urls.append(page('/formation-a-distance/', 'Formation à distance partout en France | Swipe Learn School',
                     'Formation à distance partout en France : CAP, bac pro, BTS et formations courtes en ligne, pratique près de chez vous, en apprentissage ou non.',
                     corps, [faq_ld(qr3), fil(('Accueil', '/'), ('Formation à distance', '/formation-a-distance/'))]))

    # ------------------------------------------------------------------ 4. villes réellement ouvertes (aucune aujourd'hui)
    for v in actives:
        lieu = v['lieu']
        assert lieu.get('streetAddress') and lieu.get('postalCode'), 'ville active sans adresse réelle : ' + v['ville']
        metiers = ', '.join(v.get('formateurs') or []) or 'plusieurs métiers'
        qrv = [(f'Où se former à {v["ville"]} avec Swipe Learn School ?', f'Au {E(lieu["streetAddress"])}, {E(lieu["postalCode"])} {E(v["ville"])}, et en ligne.'),
               (f'Peut-on faire une alternance à {v["ville"]} ?', f'Oui : vous travaillez dans une entreprise de {E(v["departement"])} et vous suivez les cours en ligne avec notre CFA.')]
        corps = f'''<header class="lp-tete"><div class="wrap">
  <p class="lp-fil"><a href="/">Accueil</a> › <a href="/formation-a-distance/">Partout en France</a> › {E(v["ville"])}</p>
  <h1>Formation à {E(v["ville"])}&nbsp;: en ligne et en alternance</h1>
  <p>Swipe Learn School à {E(v["ville"])}&nbsp;: des formateurs du métier ({E(metiers)}), la théorie en ligne, la pratique près de chez vous.</p>
</div></header>
<section class="lp-sec"><div class="wrap"><div class="lp-adresse"><div><b>Swipe Learn School {E(v["ville"])}</b>{E(lieu["streetAddress"])}, {E(lieu["postalCode"])} {E(v["ville"])}</div><div><a href="mailto:{contact}">{contact}</a></div></div></div></section>
<section class="lp-sec"><div class="wrap"><h2>Nos écoles</h2><div class="lp-grille">{ecoles}</div></div></section>
<section class="lp-sec" style="padding-bottom:72px"><div class="wrap"><h2>Questions fréquentes</h2>{faq_html(qrv)}</div></section>'''
        lb = {'@type': ['EducationalOrganization', 'LocalBusiness'], 'name': f'Swipe Learn School {v["ville"]}', 'parentOrganization': org,
              'address': {'@type': 'PostalAddress', 'streetAddress': lieu['streetAddress'], 'postalCode': lieu['postalCode'], 'addressLocality': v['ville'],
                          'addressRegion': v['region'], 'addressCountry': 'FR'}}
        urls.append(page(f'/formation-{v["slug"]}/', f'Formation à {v["ville"]} : en ligne et en alternance | Swipe Learn'[:60],
                         f'Formation à {v["ville"]} avec Swipe Learn School : CAP, bac pro, BTS et formations courtes, en ligne et en alternance, avec des formateurs du métier.',
                         corps, [lb, faq_ld(qrv), fil(('Accueil', '/'), ('Partout en France', '/formation-a-distance/'), (v['ville'], f'/formation-{v["slug"]}/'))]))
    return urls
