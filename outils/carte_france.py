# Carte « partout en France » en vecteur (demande de la direction du 13/12/2026) : nette à toutes les tailles,
# sans fond noir autour. Tracé de la France métropolitaine : Natural Earth 1:50m via world-atlas 2.0.2,
# projection conique conforme (d3-geo), calculé une fois dans outils/source/carte-france.json.
import json, os
ICI = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(ICI, 'source', 'carte-france.json')))
COULEURS = ['#3257cf', '#e7691d', '#3a9c7f', '#7a6ca5', '#9c5080', '#b88c2d', '#a7514c']
VILLES = ['Lille', 'Amiens', 'Rouen', 'Caen', 'Brest', 'Rennes', 'Paris', 'Reims', 'Metz', 'Strasbourg', 'Nantes',
          'Le Mans', 'Orléans', 'Dijon', 'La Rochelle', 'Poitiers', 'Limoges', 'Clermont-Ferrand',
          'Bordeaux', 'Pau', 'Toulouse', 'Perpignan', 'Montpellier', 'Marseille', 'Nice', 'Ajaccio']
CSS = '''
.cf{max-width:620px;margin:0 auto 30px}
.lp-tete .cf-tete{display:flex;align-items:center;gap:12px;margin:0 0 6px}
.cf-tete img{width:44px;height:44px;border-radius:12px}
.cf-tete b{display:block;font-family:'Baloo 2',cursive;font-size:1.35rem;line-height:1.05;color:#111}
.cf-tete span{display:block;font-size:.72rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#4a6e00}
.cf svg{display:block;width:100%;height:auto}
.lp-tete .cf-slogan{font-family:'Baloo 2',cursive;font-weight:800;font-size:clamp(1.7rem,6.4vw,2.6rem);line-height:1.08;letter-spacing:-.02em;color:#111;margin:4px 0 0;max-width:none}
.lp-tete .cf-slogan em{font-style:normal;color:#4a6e00;display:block}
.lp-tete .cf-sous{margin:10px 0 0;font-size:1rem;line-height:1.5;color:#222;max-width:none}
.cf-pied{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-top:16px}
.cf-url{display:inline-block;background:#c4ec5a;color:#111;font-family:'Baloo 2',cursive;font-weight:700;font-size:1.1rem;padding:8px 18px;border-radius:12px;text-decoration:none}
.cf-points{display:flex;gap:6px}.cf-points i{width:13px;height:13px;border-radius:3px;display:block}
'''

def icone(x, y, c):
    s = 30
    return (f'<g transform="translate({x - s/2:.1f} {y - s/2:.1f})">'
            f'<rect width="{s}" height="{s}" rx="8" fill="{c}"/>'
            f'<rect x="7" y="6" width="14" height="18" rx="3" fill="#fff" opacity=".55" transform="rotate(-10 14 15)"/>'
            f'<rect x="9.5" y="6.5" width="14" height="18" rx="3" fill="#fff"/>'
            f'<text x="16.5" y="20.6" text-anchor="middle" font-family="Baloo 2,Arial,sans-serif" font-weight="800" font-size="14" fill="{c}">S</text></g>')

def svg():
    W, H, P = G['W'], G['H'], G['pts']
    sx, sy = P['Saint-Étienne']
    rayons = ''.join(f'<line x1="{sx}" y1="{sy}" x2="{P[v][0]}" y2="{P[v][1]}"/>' for v in VILLES[::3])
    icones = ''.join(icone(*P[v], COULEURS[i % len(COULEURS)]) for i, v in enumerate(VILLES))
    return f'''<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="cf-t"><title id="cf-t">Carte de France Swipe Learn School : des professionnels pour vous former partout en France, siège à Saint-Étienne</title>
<defs><pattern id="cf-p" width="11" height="11" patternUnits="userSpaceOnUse"><circle cx="5.5" cy="5.5" r="1.1" fill="#c4ec5a" opacity=".28"/></pattern></defs>
<path d="{G['d']}" fill="#1d2417" stroke="#a9cf45" stroke-width="2" stroke-linejoin="round"/>
<path d="{G['d']}" fill="url(#cf-p)"/>
<g stroke="#c4ec5a" stroke-width="1" stroke-dasharray="2 5" opacity=".35">{rayons}</g>
{icones}
<circle cx="{sx}" cy="{sy}" r="17" fill="none" stroke="#c4ec5a" stroke-width="2.5"/>
<circle cx="{sx}" cy="{sy}" r="7" fill="#c4ec5a"/>
<g transform="translate({sx + 26} {sy - 15})"><rect width="150" height="30" rx="8" fill="#c4ec5a"/>
<text x="75" y="20" text-anchor="middle" font-family="Baloo 2,Arial,sans-serif" font-weight="700" font-size="14" fill="#111">Siège : Saint-Étienne</text></g>
</svg>'''

def bloc():
    points = ''.join(f'<i style="background:{c}"></i>' for c in COULEURS)
    return f'''<figure class="cf">
  <div class="cf-tete"><img src="/logos/icone-groupe.svg" width="44" height="44" alt=""><div><b>Swipe Learn School</b><span>Centre de formation et CFA</span></div></div>
  {svg()}
  <p class="cf-slogan">Des pros pour vous former, <em>partout en France.</em></p>
  <p class="cf-sous">Cours en ligne, pratique avec un professionnel près de chez vous. Se former devient un jeu d’enfant.</p>
  <div class="cf-pied"><a class="cf-url" href="/">swipelearn.school</a><span class="cf-points" aria-hidden="true">{points}</span></div>
</figure>'''
