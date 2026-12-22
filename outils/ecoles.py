# Lit les sept écoles ouvertes dans leurs dépôts (contenus des cours, prix, métiers) et écrit outils/source/ecoles.json,
# que construire.py utilise pour le site du groupe. À relancer après un changement de catalogue ou de prix dans une école.
# Usage : python3 outils/ecoles.py [dossier parent des dépôts, par défaut /home/claude] [--seulement build,drive]
#   --seulement : ne relit que ces écoles ; les autres gardent leurs données déjà écrites dans ecoles.json.
# Build et Drive ouvertes le 22/12/2026 : seules leurs formations publiées (public/js/contenus-cours.js de leur site) sont reprises.
import argparse, json, os, re, subprocess

ICI = os.path.dirname(os.path.abspath(__file__))
_P = argparse.ArgumentParser()
_P.add_argument('base', nargs='?', default='/home/claude')
_P.add_argument('--seulement', default='', help='clés des écoles à relire, séparées par des virgules (ex. build,drive)')
_A = _P.parse_args()
BASE = _A.base
SEULEMENT = set(filter(None, _A.seulement.split(','))) or None
ECOLES = [  # clé interne du site du groupe, dépôt, nom public, domaine, sous-titre
    ('cook', 'swipe-cook', 'Cook', 'cook', 'Cuisine, pâtisserie, bar &amp; hôtellerie'),
    ('sell', 'swipe-sell', 'Sell', 'sell', 'Vente, commerce &amp; e-commerce'),
    ('care', 'swipe-care', 'Care', 'care', 'Aide à la personne &amp; petite enfance'),
    ('code', 'swipe-ia', 'IA', 'ia', 'Intelligence artificielle &amp; numérique'),
    ('manage', 'swipe-manage', 'Manage', 'manage', 'Gestion, secrétariat &amp; paie'),
    # sous-titres d'après les lignes du plan des formations publiées par chaque site (outils/modele/publie.json, lu le 22/12/2026)
    ('build', 'swipe-build', 'Build', 'build', 'Bâtiment : chantier, études &amp; chiffrage'),
    ('drive', 'swipe-drive', 'Drive', 'drive', 'Transport &amp; logistique'),
]
# métiers : pour ces écoles, l'accroche reprend le texte d'introduction publié sur la page métier (« intro »), car leur
# « description » cite des modules qui ne sont pas encore publiés (appels d'offres, rénovation énergétique, Incoterms…)
ACCROCHE_INTRO = {'build', 'drive'}
assert SEULEMENT is None or SEULEMENT <= {e[0] for e in ECOLES}, f'école inconnue : {SEULEMENT}'
NIV = [('cap_domaine', 'Module'), ('cap_', 'CAP'), ('bp_', 'BP'), ('cs_', 'CS'), ('bts_', 'BTS'), ('bac_', 'Bac pro'), ('tp_', 'Titre pro'),
       ('cert_', 'Branche'), ('cqp_', 'Branche'), ('rs_', 'RS'), ('vae_', 'VAE'), ('selection', 'Concours')]
PRIORITE = ['CAP', 'BTS', 'Bac pro', 'BP', 'CS']


def niveau(i):
    return next((n for p, n in NIV if i.startswith(p)), 'Courte')


def prix(n):
    return f'{n:,}'.replace(',', ' ') + ' €' if n else 'Sur demande'


def enrichi(rep):
    js = os.path.join(rep, 'public/js/contenus-cours.js')
    out = subprocess.run(['node', '-e', 'const vm=require("vm"),fs=require("fs");const b={window:{}};vm.runInNewContext(fs.readFileSync(process.argv[1],"utf8"),b);'
                          'const E=b.window.SW_ENRICHI;process.stdout.write(JSON.stringify(Object.fromEntries(Object.entries(E).map(([k,v])=>[k,{titre:v.titre,heures:v.heures,l:(v.lecons||[]).length,x:(v.examens||[]).length}]))))', js],
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def tarifs(rep):
    f = os.path.join(rep, 'outils/modele/tarifs.json')
    if os.path.exists(f):
        return json.load(open(f, encoding='utf-8'))
    h = open(os.path.join(rep, 'public/index.html'), encoding='utf-8').read()
    return json.loads(re.search(r'var TARIF=(\{[^}]*\})', h).group(1))


SORTIE = os.path.join(ICI, 'source', 'ecoles.json')
AUJ = subprocess.run(['date', '+%d/%m/%Y'], capture_output=True, text=True).stdout.strip()
AVANT = {e['cle']: e for e in json.load(open(SORTIE, encoding='utf-8'))['ecoles']} if SEULEMENT and os.path.exists(SORTIE) else {}
res = {'maj': json.load(open(SORTIE, encoding='utf-8'))['maj'] if SEULEMENT and os.path.exists(SORTIE) else AUJ, 'ecoles': []}
for cle, depot, nom, dom, sous in ECOLES:
    if SEULEMENT and cle not in SEULEMENT:
        if cle in AVANT:   # école non relue : ses données restent celles déjà écrites
            res['ecoles'].append(AVANT[cle])
        continue
    rep = os.path.join(BASE, depot)
    E, T = enrichi(rep), tarifs(rep)
    if 'INTERNE' in str(T.get('_lisez_moi', '')):   # grille réservée au pilote (Build, Drive) : pas recopiée ici
        T = {}
    site = f'https://{dom}.swipelearn.school'
    forms = []
    for i, c in E.items():
        page = f'/formations/{i.replace("_", "-")}.html'
        url = site + page if os.path.exists(os.path.join(rep, 'public' + page)) else site + '/'
        titre = re.sub(r'\s+—\s+(préparation.*|en ligne)$', '', c['titre']).strip()
        forms.append({'id': i, 'nom': titre, 'niv': niveau(i), 'duree': f'environ {c["heures"]} h' if c.get('heures') else '', 'prix': prix(T.get(i)), 'url': url})
    # vitrine de la carte : deux diplômes puis des formations courtes. Aucun prix n'est publié (consigne du 09/12/2026) :
    # le choix ne dépend plus d'un prix connu (les diplômes en apprentissage de Build et Drive n'en ont pas).
    dip = [f for f in forms if f['niv'] in PRIORITE]
    dip.sort(key=lambda f: PRIORITE.index(f['niv']))
    court = [f for f in forms if f['niv'] == 'Courte']
    vitrine = (dip[:2] + court[:4])[:4]
    met = []
    fm = os.path.join(rep, 'outils/seo/metiers.json')
    if os.path.exists(fm):
        for m in json.load(open(fm, encoding='utf-8')):
            liste = lambda v: v if isinstance(v, list) else ([v] if v else [])
            cand = [x for x in liste(m.get('diplomes')) + liste(m.get('ids')) if isinstance(x, str)]
            ass = next((f['nom'] for x in cand for f in forms if f['id'] == x), m.get('diplomes') if isinstance(m.get('diplomes'), str) else '')
            pitch = (m.get('intro') or m.get('description', '')) if cle in ACCROCHE_INTRO else m.get('description', '')
            met.append({'s': m['s'], 'nom': m['nom'], 'formation': ass, 'pitch': pitch, 'missions': (m.get('missions') or [])[:4],
                        'url': f'{site}/metiers/{m["s"]}.html' if os.path.exists(os.path.join(rep, f'public/metiers/{m["s"]}.html')) else site + '/'})
    res['ecoles'].append({'cle': cle, 'nom': nom, 'url': site + '/', 'sous': sous, 'lu_le': AUJ, 'nb_f': len(forms),
                          'nb_dip': sum(1 for f in forms if f['niv'] not in ('Courte', 'Module')), 'nb_l': sum(c['l'] for c in E.values()),
                          'nb_x': sum(c['x'] for c in E.values()), 'vitrine': vitrine, 'formations': forms, 'metiers': met})
json.dump(res, open(SORTIE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for e in res['ecoles']:
    print(e['nom'], e['nb_f'], 'formations,', e['nb_dip'], 'diplômes/titres,', e['nb_l'], 'leçons,', e['nb_x'], 'examens ; vitrine :', ' / '.join(f"{v['nom']} {v['prix']}" for v in e['vitrine']), '; métiers', len(e['metiers']))
