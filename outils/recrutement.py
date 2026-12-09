# Pages « Recrutement » du site du groupe : une page liste (/recrutement/) et une page par offre.
# Données : outils/source/recrutement.json (textes des annonces validés dans le pilote, module expansion-region).
# Chaque page d'offre porte un bloc JobPosting (une seule offre par page, texte identique à ce qui est affiché,
# moyen de postuler sur la page), selon la documentation de Google lue le 09/12/2026 :
# https://developers.google.com/search/docs/appearance/structured-data/job-posting (mise à jour du 08/09/2026).
# La page liste ne porte aucun bloc JobPosting : Google le réserve aux pages d'une seule offre.
import json, os, re, html
from urllib.parse import quote

ICI = os.path.dirname(os.path.abspath(__file__))
E = lambda s: html.escape(str(s), quote=True)
MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']
VILLES = ['Lyon', 'Paris', 'Bordeaux', 'Toulouse', 'Lille']  # Lyon d'abord : le centre le plus proche du siège
RESUME = {
    'responsable': 'Ouvrir le centre, constituer le premier groupe d’apprentis et animer les séances sur place.',
    'developpement': 'Faire connaître l’école auprès des employeurs et suivre chaque dossier jusqu’à la signature.',
}


def typo(s):
    """Échappe puis pose les espaces insécables de la typographie française."""
    s = E(s)
    s = re.sub(r'(\d) (\d{3})', '\\1\u202f\\2', s)
    return re.sub(r' ([;:?!€»])', '\u00a0\\1', s)


def date_fr(iso):
    a, m, j = iso.split('-')
    return f'{int(j)}{"er" if int(j) == 1 else ""} {MOIS[int(m) - 1]} {a}'


STYLE = '''<style>/* SL_RECRUTEMENT */
.rc-fil{font-size:.92rem;font-weight:700;margin-bottom:16px}
.rc-fil a{color:var(--moutarde-f)}
.rc-tete{padding:56px 0 20px}
.rc-tete h1{font-size:clamp(2.2rem,5.2vw,4.2rem);line-height:1.04;letter-spacing:-.025em;word-spacing:0;max-width:16ch}
.rc-tete p{max-width:62ch;font-size:18px;line-height:1.55;margin-top:20px}
.rc-tete p.rc-cond{font-size:1rem;font-weight:700;color:var(--taupe);margin-top:12px}
.rc-villes{padding:12px 0 40px}
.rc-ville{display:grid;grid-template-columns:minmax(210px,.75fr) 2fr;gap:10px 36px;padding:20px 0;align-items:start}
.rc-ville h2{font-size:clamp(2rem,3.6vw,3rem);line-height:1;letter-spacing:-.02em}
.rc-ville h2 small{display:block;font-family:'Nunito',sans-serif;font-size:.95rem;font-weight:700;letter-spacing:0;color:var(--taupe);margin-top:8px}
.rc-liste{display:grid;gap:10px}
.rc-offre{display:block;background:var(--blanc);border-radius:18px;padding:16px 20px;text-decoration:none;color:var(--encre)}
.rc-offre b{display:block;font-family:'Baloo 2',cursive;font-weight:700;font-size:1.14rem;line-height:1.25}
.rc-offre span{display:block;font-size:.94rem;color:var(--taupe);margin-top:2px}
.rc-offre:hover b{color:var(--moutarde-f)}
.rc-offre:focus-visible,.rc-page a:focus-visible,.rc-fil a:focus-visible{outline:3px solid var(--moutarde);outline-offset:3px}
.rc-plus{padding:8px 0 72px}
.rc-plus .wrap{display:grid;grid-template-columns:1fr 1fr;gap:36px}
.rc-plus h2{font-size:1.5rem;line-height:1.15;margin-bottom:10px}
.rc-plus ul{padding-left:1.15em}.rc-plus li{margin-bottom:6px}
.rc-plus p{max-width:56ch;margin-bottom:10px}.rc-plus a:not(.btn){color:var(--moutarde-f);font-weight:700}
.rc-page{padding:34px 0 72px}
.rc-page .wrap{display:grid;grid-template-columns:minmax(0,1.65fr) minmax(280px,1fr);grid-template-areas:"titre fiche" "corps fiche";gap:8px 44px;align-items:start}
.rc-titre{grid-area:titre}.rc-corps{grid-area:corps}.rc-fiche{grid-area:fiche}
.rc-page h1{font-size:clamp(1.9rem,4vw,3.1rem);line-height:1.08;letter-spacing:-.02em;word-spacing:0}
.rc-lieu{font-weight:700;color:var(--taupe);font-size:1.05rem;margin-top:10px}
.rc-corps p{max-width:66ch;margin-top:14px}
.rc-corps h2{font-size:1.35rem;line-height:1.2;margin:28px 0 6px}
.rc-corps ul{padding-left:1.15em;max-width:66ch}.rc-corps li{margin-bottom:6px}
.rc-corps a:not(.btn){color:var(--moutarde-f);font-weight:700}
.rc-postuler{background:var(--blanc);border-radius:var(--r);padding:24px;margin-top:32px}
.rc-postuler h2{margin-top:0}.rc-postuler .btn{margin-top:16px}
.rc-autres{margin-top:32px}.rc-autres ul{list-style:none;padding:0}.rc-autres li{margin-bottom:8px}
.rc-fiche{background:var(--fond-sombre);color:#F2EDE2;border-radius:var(--r);padding:26px;position:sticky;top:100px}
.rc-fiche dt{font-size:.86rem;font-weight:700;color:#D9CFB8;margin-top:14px}
.rc-fiche dt:first-child{margin-top:0}
.rc-fiche dd{margin:2px 0 0;font-weight:700;line-height:1.4}
.rc-fiche .btn{width:100%;justify-content:center;margin-top:22px;min-height:48px}
.rc-fiche small{display:block;margin-top:12px;color:#D9CFB8;font-size:.86rem}
@media(max-width:860px){
 .rc-page .wrap{grid-template-columns:1fr;grid-template-areas:"titre" "fiche" "corps";gap:18px}
 .rc-fiche{position:static}
 .rc-plus .wrap{grid-template-columns:1fr;gap:28px}
}
@media(max-width:700px){
 .rc-tete{padding:30px 0 10px}.rc-tete p{font-size:1rem}
 .rc-ville{grid-template-columns:1fr;padding:16px 0}
 .rc-page{padding:22px 0 48px}
 .rc-postuler .btn{width:100%;justify-content:center;min-height:48px}
}
</style>'''

SCRIPT_NAV = '''<script>(function(){var n=document.getElementById('nav'),b=document.getElementById('burger'),m=document.querySelector('nav ul');
addEventListener('scroll',function(){n.classList.toggle('scrolled',scrollY>10)},{passive:true});
if(b&&m)b.addEventListener('click',function(){var o=m.classList.toggle('open');b.classList.toggle('on',o);b.setAttribute('aria-expanded',o)});})();</script>'''


def construire(h, public, site, contact, script_appli):
    """h : page d'accueil finie (on en reprend l'en-tête, la barre du haut et le pied). Renvoie les adresses créées."""
    D = json.load(open(os.path.join(ICI, 'source', 'recrutement.json'), encoding='utf-8'))
    O = D['offres']
    par_ville = {v: [o for o in O if o['ville'] == v] for v in VILLES}
    assert sum(len(x) for x in par_ville.values()) == len(O) == 10

    tete0 = h[:h.index('</head>')]
    nav = re.search(r'<nav id="nav">.*?</nav>', h, flags=re.S).group(0)
    pied = re.search(r'<footer id="contact">.*?</footer>', h, flags=re.S).group(0)
    # sur ces pages, les ancres de l'accueil redeviennent de vrais liens vers l'accueil
    nav = re.sub(r'href="#([a-z]+)"', r'href="/#\1"', nav)
    pied = re.sub(r'href="#([a-z]+)"', r'href="/#\1"', pied)
    assert 'href="/recrutement/"' in pied, 'lien Recrutement absent du pied de page'

    def page(chemin, titre, desc, corps, ld):
        assert len(titre) <= 60, (titre, len(titre))
        assert len(desc) <= 160, (desc, len(desc))
        url = site + chemin
        t = tete0
        t, n = re.subn(r'<title>.*?</title>', lambda m: f'<title>{E(titre)}</title>', t, flags=re.S); assert n == 1
        t, n = re.subn(r'<meta name="description" content="[^"]*">', lambda m: f'<meta name="description" content="{E(desc)}">', t); assert n == 1
        t, n = re.subn(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', t); assert n == 1
        t, n = re.subn(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', t); assert n == 1
        t, n = re.subn(r'<meta property="og:title" content="[^"]*">', lambda m: f'<meta property="og:title" content="{E(titre)}">', t); assert n == 1
        t, n = re.subn(r'<meta property="og:description" content="[^"]*">', lambda m: f'<meta property="og:description" content="{E(desc)}">', t); assert n == 1
        t, n = re.subn(r'<script type="application/ld\+json">.*?</script>',
                       lambda m: '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace('<', '\\u003c') + '</script>', t, flags=re.S); assert n == 1
        doc = t + STYLE + '\n</head>\n<body>\n\n' + nav + '\n\n<main>\n' + corps + '\n</main>\n\n' + pied + '\n\n' + SCRIPT_NAV + '\n' + script_appli + '\n</body>\n</html>\n'
        for interdit in ['Swipe and', 'SWIPE AND', 'candidat libre', 'pris en charge']:
            assert interdit not in doc, 'reste : ' + interdit
        d = os.path.join(public, chemin.strip('/'))
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(doc)
        return url

    fil = lambda *x: {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': site + c} for i, (n, c) in enumerate(x)]}
    urls = []

    # ------------------------------------------------------------------ page liste
    un = O[0]
    villes_html = ''
    for v in VILLES:
        lignes = ''.join(f'<a class="rc-offre" href="/recrutement/{o["slug"]}/"><b>{typo(o["titre"])}</b><span>{typo(RESUME[o["poste"]])}</span></a>' for o in par_ville[v])
        villes_html += f'<div class="rc-ville"><h2>{E(v)}<small>{E(par_ville[v][0]["region"])}</small></h2><div class="rc-liste">{lignes}</div></div>\n'
    apports = next(b for b in un['blocs'] if b['t'] == 'Ce que l’école apporte')
    sujet = quote('Candidature : poste et ville')
    corps = f'''<header class="rc-tete"><div class="wrap">
  <h1>Nous ouvrons à Lyon, Paris, Bordeaux, Toulouse et Lille.</h1>
  <p>Swipe Learn School est un centre de formation d’apprentis créé à Saint-Étienne. Nos apprentis suivent leurs cours en ligne et en classe virtuelle&nbsp;; un peu plus du quart des heures se fait sur place, près de chez eux. Dans chaque ville, nous recrutons deux personnes&nbsp;: celle qui ouvre le centre et celle qui le fait connaître auprès des employeurs.</p>
  <p class="rc-cond">Pour chaque poste&nbsp;: {typo(un["contrat"])} {typo(re.sub(r", plus une prime.*$", ".", un["remuneration"]))} Prise de poste {typo(un["prise"])}.</p>
</div></header>
<section class="rc-villes" aria-label="Les offres par ville"><div class="wrap">
{villes_html}</div></section>
<section class="rc-plus"><div class="wrap">
  <div><h2>Ce que l’école apporte</h2><ul>{''.join(f'<li>{typo(x)}</li>' for x in apports['l'])}</ul></div>
  <div><h2>Pour postuler</h2><p>Envoyez votre CV et quelques lignes sur votre métier et votre ville à <a href="mailto:{contact}?subject={sujet}">{contact}</a>, en indiquant le poste et la ville. {typo(un["frais"])}</p><p>Vous habitez une autre ville&nbsp;? Dites-le dans votre message.</p></div>
</div></section>'''
    urls.append(page('/recrutement/', 'Recrutement en région | Swipe Learn School',
                     'Swipe Learn School ouvre des centres à Lyon, Paris, Bordeaux, Toulouse et Lille et recrute dans chaque ville. Dix postes, CDI ou indépendant.',
                     corps, {'@context': 'https://schema.org', '@graph': [fil(('Accueil', '/'), ('Recrutement', '/recrutement/'))]}))

    # ------------------------------------------------------------------ une page par offre
    S = D['salaire']
    for o in O:
        chemin = f'/recrutement/{o["slug"]}/'
        nom_court = re.sub(r'\s*\(H/F\)', '', o['titre'])
        sujet = quote(f'Candidature : {nom_court} ({o["ville"]})')
        mailto = f'mailto:{contact}?subject={sujet}'
        blocs = ''.join(f'<h2>{typo(b["t"])}</h2><ul>{"".join(f"<li>{typo(x)}</li>" for x in b["l"])}</ul>' for b in o['blocs'])
        memes = [x for x in par_ville[o['ville']] if x is not o]
        ailleurs = [x for x in O if x['poste'] == o['poste'] and x is not o]
        autres = ''.join(f'<li><a href="/recrutement/{x["slug"]}/">{typo(x["titre"])}, {E(x["ville"])}</a></li>' for x in memes + sorted(ailleurs, key=lambda x: VILLES.index(x['ville'])))
        corps = f'''<article class="rc-page"><div class="wrap">
  <div class="rc-titre">
    <p class="rc-fil"><a href="/recrutement/">Toutes les offres</a></p>
    <h1>{typo(o["titre"])}</h1>
    <p class="rc-lieu">{E(o["ville"])}, {E(o["region"])}</p>
  </div>
  <aside class="rc-fiche" aria-label="L’essentiel de l’offre">
    <dl>
      <dt>Contrat</dt><dd>{typo(o["contrat"])}</dd>
      <dt>Rémunération</dt><dd>{typo(o["remuneration"])}</dd>
      <dt>Prise de poste</dt><dd>{typo(o["prise"][0].upper() + o["prise"][1:])}</dd>
      <dt>Lieu de travail</dt><dd>{typo(o["lieu"])}</dd>
    </dl>
    <a class="btn btn-m" href="{mailto}">Postuler par e-mail</a>
    <small>Offre publiée le {date_fr(D["publie"])}.</small>
  </aside>
  <div class="rc-corps">
    <p>{typo(o["intro"])}</p>
    {blocs}
    <p>{typo(o["evolution"])}</p>
    <div class="rc-postuler">
      <h2>Pour postuler</h2>
      <p>Envoyez {typo(o["postuler"])} à <a href="{mailto}">{contact}</a>. {typo(o["frais"])}</p>
      <a class="btn btn-m" href="{mailto}">Postuler par e-mail</a>
    </div>
    <div class="rc-autres"><h2>Les autres offres</h2><ul>{autres}</ul></div>
  </div>
</div></article>'''
        # description du bloc JobPosting : le même texte que la page (Google ne lit que p, ul et li)
        desc_html = (f'<p>{E(o["intro"])}</p>' + ''.join(f'<p>{E(b["t"])}</p><ul>{"".join(f"<li>{E(x)}</li>" for x in b["l"])}</ul>' for b in o['blocs'])
                     + f'<p>{E(o["evolution"])}</p><p>Contrat : {E(o["contrat"])} Rémunération : {E(o["remuneration"])} Prise de poste : {E(o["prise"])}.</p>'
                     + f'<p>Lieu de travail : {E(o["lieu"])}. {E(o["frais"])}</p><p>Pour postuler : {E(o["postuler"])}, à {contact}.</p>')
        ld = {'@context': 'https://schema.org', '@graph': [
            {'@type': 'JobPosting', '@id': site + chemin + '#offre', 'title': o['titre'], 'description': desc_html,
             'datePosted': D['publie'], 'validThrough': D['valable'] + 'T23:59:59+01:00',
             'employmentType': ['FULL_TIME', 'CONTRACTOR'],
             'identifier': {'@type': 'PropertyValue', 'name': 'Swipe Learn School', 'value': 'SLS-' + o['slug']},
             'hiringOrganization': {'@type': 'Organization', 'name': 'Swipe Learn School', 'sameAs': site + '/', 'logo': site + '/logos/icone-groupe-512.png'},
             'jobLocation': {'@type': 'Place', 'address': {'@type': 'PostalAddress', 'addressLocality': o['ville'], 'addressRegion': o['region'], 'addressCountry': 'FR'}},
             'baseSalary': {'@type': 'MonetaryAmount', 'currency': S['devise'], 'value': {'@type': 'QuantitativeValue', 'minValue': S['min'], 'maxValue': S['max'], 'unitText': S['unite']}},
             'url': site + chemin},
            fil(('Accueil', '/'), ('Recrutement', '/recrutement/'), (f'{nom_court}, {o["ville"]}', chemin)),
        ]}
        titre = f'{o["titre"]}, {o["ville"]}'
        article = 'un responsable de centre de formation' if o['poste'] == 'responsable' else 'un chargé de développement apprentissage'
        desc = f'Swipe Learn School recrute {article} (H/F) à {o["ville"]}. CDI ou indépendant, 1 500 à 2 000 € net par mois. À pourvoir au plus tôt.'
        urls.append(page(chemin, titre, desc, corps, ld))
    return urls
