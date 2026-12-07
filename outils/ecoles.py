# Lit les cinq écoles ouvertes dans leurs dépôts (contenus des cours, prix, métiers) et écrit outils/source/ecoles.json,
# que construire.py utilise pour le site du groupe. À relancer après un changement de catalogue ou de prix dans une école.
# Usage : python3 outils/ecoles.py [dossier parent des dépôts, par défaut /home/claude]
import json, os, re, subprocess, sys

ICI = os.path.dirname(os.path.abspath(__file__))
BASE = sys.argv[1] if len(sys.argv) > 1 else '/home/claude'
ECOLES = [  # clé interne du site du groupe, dépôt, nom public, domaine, sous-titre
    ('cook', 'swipe-cook', 'Cook', 'cook', 'Cuisine, pâtisserie, bar &amp; hôtellerie'),
    ('sell', 'swipe-sell', 'Sell', 'sell', 'Vente, commerce &amp; e-commerce'),
    ('care', 'swipe-care', 'Care', 'care', 'Aide à la personne &amp; petite enfance'),
    ('code', 'swipe-ia', 'IA', 'ia', 'Intelligence artificielle &amp; numérique'),
    ('manage', 'swipe-manage', 'Manage', 'manage', 'Gestion, secrétariat &amp; paie'),
]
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


res = {'maj': subprocess.run(['date', '+%d/%m/%Y'], capture_output=True, text=True).stdout.strip(), 'ecoles': []}
for cle, depot, nom, dom, sous in ECOLES:
    rep = os.path.join(BASE, depot)
    E, T = enrichi(rep), tarifs(rep)
    site = f'https://{dom}.swipelearn.school'
    forms = []
    for i, c in E.items():
        page = f'/formations/{i.replace("_", "-")}.html'
        url = site + page if os.path.exists(os.path.join(rep, 'public' + page)) else site + '/'
        titre = re.sub(r'\s+—\s+(préparation.*|en ligne)$', '', c['titre']).strip()
        forms.append({'id': i, 'nom': titre, 'niv': niveau(i), 'duree': f'environ {c["heures"]} h' if c.get('heures') else '', 'prix': prix(T.get(i)), 'url': url})
    dip = [f for f in forms if f['niv'] in PRIORITE and f['prix'] != 'Sur demande']
    dip.sort(key=lambda f: PRIORITE.index(f['niv']))
    court = [f for f in forms if f['niv'] == 'Courte' and f['prix'] != 'Sur demande']
    vitrine = (dip[:2] + court[:4])[:4]
    met = []
    fm = os.path.join(rep, 'outils/seo/metiers.json')
    if os.path.exists(fm):
        for m in json.load(open(fm, encoding='utf-8')):
            liste = lambda v: v if isinstance(v, list) else ([v] if v else [])
            cand = [x for x in liste(m.get('diplomes')) + liste(m.get('ids')) if isinstance(x, str)]
            ass = next((f['nom'] for x in cand for f in forms if f['id'] == x), m.get('diplomes') if isinstance(m.get('diplomes'), str) else '')
            met.append({'s': m['s'], 'nom': m['nom'], 'formation': ass, 'pitch': m.get('description', ''), 'missions': (m.get('missions') or [])[:4],
                        'url': f'{site}/metiers/{m["s"]}.html' if os.path.exists(os.path.join(rep, f'public/metiers/{m["s"]}.html')) else site + '/'})
    res['ecoles'].append({'cle': cle, 'nom': nom, 'url': site + '/', 'sous': sous, 'nb_f': len(forms),
                          'nb_dip': sum(1 for f in forms if f['niv'] not in ('Courte', 'Module')), 'nb_l': sum(c['l'] for c in E.values()),
                          'nb_x': sum(c['x'] for c in E.values()), 'vitrine': vitrine, 'formations': forms, 'metiers': met})
json.dump(res, open(os.path.join(ICI, 'source', 'ecoles.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for e in res['ecoles']:
    print(e['nom'], e['nb_f'], 'formations,', e['nb_dip'], 'diplômes/titres,', e['nb_l'], 'leçons,', e['nb_x'], 'examens ; vitrine :', ' / '.join(f"{v['nom']} {v['prix']}" for v in e['vitrine']), '; métiers', len(e['metiers']))
