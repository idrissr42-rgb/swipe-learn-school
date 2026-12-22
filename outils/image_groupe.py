# Image du groupe pour Google et les partages (modèle A choisi par la direction le 12/12/2026) :
# fond noir, logo et nom du groupe, les sept écoles avec leur icône, leur couleur et leur métier.
# Écrit public/images/swipe-learn-school-groupe-sept-ecoles.png (1200 x 630), utilisée par construire.py
# (og:image, twitter:image, données structurées, et en tête de la section « Choisissez votre école »).
# Relancer après un changement d'école ou de logo : python3 outils/image_groupe.py
import base64, os
from playwright.sync_api import sync_playwright

RAC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SORTIE = os.path.join(RAC, 'public/images/swipe-learn-school-groupe-sept-ecoles.png')
lire = lambda *p: open(os.path.join(RAC, *p), 'rb').read()
b64 = lambda *p: base64.b64encode(lire(*p)).decode()
svg = lambda *p: 'data:image/svg+xml;base64,' + b64(*p)
ECOLES = [('cook', 'Cook', 'Cuisine, pâtisserie, bar'), ('sell', 'Sell', 'Vente &amp; commerce'), ('care', 'Care', 'Aide à la personne'),
          ('code', 'IA', 'Intelligence artificielle'), ('manage', 'Manage', 'Gestion &amp; paie'), ('build', 'Build', 'Bâtiment'), ('drive', 'Drive', 'Transport &amp; logistique')]
# icônes Build (#F5B400) et Drive (#00A6C7) : couleurs du 22/12/2026, mêmes fichiers que public/logos/ du pilote
POLICES = ''.join(f"@font-face{{font-family:'{n}';font-weight:{w};src:url(data:font/woff2;base64,{b64('public/polices', f)})}}" for n, w, f in [
    ('Baloo 2', 700, 'baloo-2-latin-700-normal.woff2'), ('Baloo 2', 800, 'baloo-2-latin-800-normal.woff2'),
    ('Nunito', 700, 'nunito-latin-700-normal.woff2'), ('Nunito', 800, 'nunito-latin-800-normal.woff2')])
ICONE = lambda c: svg('outils/source/icones-ecoles', f'icone-{c}.svg')

HTML = f"""<style>{POLICES}*{{box-sizing:border-box;margin:0}}body{{width:1200px;height:630px;overflow:hidden;font-family:Nunito}}h1,.b{{font-family:'Baloo 2'}}</style>
<div style="width:1200px;height:630px;background:#111;color:#fff;padding:64px 70px;display:flex;flex-direction:column;justify-content:space-between">
<div style="display:flex;align-items:center;gap:26px"><img src="{svg('public/logos/icone-groupe.svg')}" style="width:112px;height:112px;border-radius:26px;box-shadow:0 0 0 3px #2a2a2a">
<div><h1 style="font-size:70px;line-height:.95;font-weight:800">Swipe Learn School</h1><div class="b" style="font-size:31px;color:#C3EC5A;font-weight:700;margin-top:8px">Un groupe, sept écoles de formation</div></div></div>
<div style="display:grid;grid-template-columns:repeat(7,1fr);gap:16px">""" + ''.join(
    f"""<div style="text-align:center"><img src="{ICONE(c)}" style="width:112px;height:112px;border-radius:26px"><div class="b" style="font-size:28px;font-weight:800;margin-top:8px">{n}</div><div style="font-size:16px;color:#B9BAB0;line-height:1.15">{s}</div></div>"""
    for c, n, s in ECOLES) + """</div>
<div style="font-size:22px;color:#D6D6CE;font-weight:700">La théorie en ligne, la pratique sur le terrain · swipelearn.school</div></div>"""

if __name__ == '__main__':
    os.makedirs(os.path.dirname(SORTIE), exist_ok=True)
    with sync_playwright() as p:
        nav = p.chromium.launch(); page = nav.new_page(viewport={'width': 1200, 'height': 630})
        page.set_content(HTML); page.wait_for_timeout(300); page.screenshot(path=SORTIE); nav.close()
    print('écrit :', SORTIE)
