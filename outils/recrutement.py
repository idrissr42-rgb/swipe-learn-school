# Pages « Recrutement » du site du groupe (demande de la direction du 09/12/2026) :
#   /recrutement/                 les offres pour travailler avec l'école (filtre par ville)
#   /recrutement/<offre>/         une page par offre, avec le formulaire de candidature
#   /recrutement/apprentissage/   « je cherche un apprentissage » (formulaire)
#   /recrutement/entreprises/     « je recrute un apprenti » (formulaire)
# Les formulaires écrivent dans le pilote (API ci-dessous) : la direction lit les demandes dans l'écran « Candidatures ».
# Données des offres : outils/source/recrutement.json (textes validés dans le pilote, module expansion-region).
# Chaque page d'offre porte un bloc JobPosting (une seule offre par page, texte identique à ce qui est affiché,
# moyen de postuler sur la page), selon la documentation de Google lue le 09/12/2026 :
# https://developers.google.com/search/docs/appearance/structured-data/job-posting (mise à jour du 08/09/2026).
# Aucune offre d'apprentissage n'est affichée tant qu'une entreprise réelle n'en a pas confié une à l'école.
# Durée de conservation des candidatures : 2 ans au plus après le dernier contact, avec l'accord de la personne
# (CNIL, « Recrutement : un employeur peut-il conserver mon dossier ? », lu le 09/12/2026).
import json, os, re, html
from urllib.parse import quote

ICI = os.path.dirname(os.path.abspath(__file__))
API = 'https://pilote.swipelearn.school/api/candidatures'
E = lambda s: html.escape(str(s), quote=True)
MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']
VILLES = ['Lyon', 'Paris', 'Bordeaux', 'Toulouse', 'Lille']  # Lyon d'abord : le centre le plus proche du siège
RESUME = {
    'responsable': 'Ouvrir le centre, constituer le premier groupe d’apprentis et animer les séances sur place.',
    'developpement': 'Faire connaître l’école auprès des employeurs et suivre chaque dossier jusqu’à la signature.',
    'formateur': 'Transmettre votre métier en indépendant : vos heures facturées, et une commission sur chaque apprenant que vous amenez.',
}
DOMAINES = [('cuisine', 'Cuisine et restauration'), ('vente', 'Vente et commerce'), ('soin', 'Aide à la personne'),
            ('numerique', 'Numérique et intelligence artificielle'), ('gestion', 'Gestion et secrétariat'), ('indecis', 'Je ne sais pas encore')]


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
.rc-tete{padding:48px 0 14px}
.rc-tete h1{font-size:clamp(2.1rem,4.8vw,3.8rem);line-height:1.05;letter-spacing:-.025em;word-spacing:0;max-width:18ch}
.rc-tete p{max-width:62ch;font-size:18px;line-height:1.55;margin-top:16px}
.rc-entrees{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-top:26px}
.rc-entrees a.rc-centre:not([aria-current]){background:#111!important;color:#fff!important}.rc-entrees a.rc-centre:not([aria-current]) b{color:#fff!important}.rc-entrees a.rc-centre:not([aria-current]) span{color:#C3EC5A!important}
@media(max-width:1100px){.rc-entrees{grid-template-columns:repeat(2,1fr)}}
.rc-entrees a{display:block;background:var(--blanc);border-radius:18px;padding:16px 18px;text-decoration:none;color:var(--encre)}
.rc-entrees a b{display:block;font-family:'Baloo 2',cursive;font-weight:700;font-size:1.12rem;line-height:1.2}
.rc-entrees a span{display:block;font-size:.9rem;color:var(--taupe);margin-top:2px}
.rc-entrees a[aria-current]{background:var(--fond-sombre);color:#F2EDE2}
.rc-entrees a[aria-current] span{color:#D9CFB8}
.rc-villes{padding:26px 0 40px}
.rc-villes>.wrap>h2{font-size:clamp(1.5rem,2.6vw,2.1rem);line-height:1.12;letter-spacing:-.015em;max-width:26ch}
.rc-cond{max-width:62ch;font-weight:700;color:var(--taupe);margin-top:10px}
.rc-puces{display:flex;flex-wrap:wrap;gap:8px;margin:20px 0 6px}
.rc-puces button{font:inherit;font-weight:700;min-height:44px;padding:8px 16px;border:0;border-radius:999px;background:var(--blanc);color:var(--encre);cursor:pointer}
.rc-puces button[aria-pressed=true]{background:var(--moutarde);color:var(--encre)}
.rc-ville{display:grid;grid-template-columns:minmax(210px,.75fr) 2fr;gap:10px 36px;padding:20px 0;align-items:start}
.rc-ville[hidden]{display:none}
.rc-ville h3{font-size:clamp(2rem,3.6vw,3rem);line-height:1;letter-spacing:-.02em}
.rc-ville h3 small{display:block;font-family:'Nunito',sans-serif;font-size:.95rem;font-weight:700;letter-spacing:0;color:var(--taupe);margin-top:8px}
.rc-liste{display:grid;gap:10px}
.rc-offre{display:block;background:var(--blanc);border-radius:18px;padding:16px 20px;text-decoration:none;color:var(--encre)}
.rc-offre b{display:block;font-family:'Baloo 2',cursive;font-weight:700;font-size:1.14rem;line-height:1.25}
.rc-offre span{display:block;font-size:.94rem;color:var(--taupe);margin-top:2px}
.rc-offre i{display:block;font-style:normal;font-weight:700;font-size:.92rem;color:var(--moutarde-f);margin-top:8px}
.rc-offre:hover b{color:var(--moutarde-f)}
.rc-offre:focus-visible,.rc-entrees a:focus-visible,.rc-page a:focus-visible,.rc-fil a:focus-visible,.rc-puces button:focus-visible,.rc-duo a:focus-visible{outline:3px solid var(--moutarde);outline-offset:3px}
.rc-plus{padding:8px 0 72px}
.rc-plus h2{font-size:1.5rem;line-height:1.15;margin-bottom:10px}
.rc-plus ul{padding-left:1.15em;max-width:62ch}.rc-plus li{margin-bottom:6px}
.rc-duo{padding:22px 0 72px}
.rc-duo .wrap{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);gap:44px;align-items:start}
.rc-duo h2{font-size:1.4rem;line-height:1.2;margin:0 0 8px}
.rc-duo p{max-width:56ch;margin-bottom:12px}
.rc-duo ol,.rc-duo ul{padding-left:1.25em;max-width:56ch;margin-bottom:18px}.rc-duo li{margin-bottom:8px}
.rc-duo a:not(.btn){color:var(--moutarde-f);font-weight:700}
.rc-duo .rc-postuler{margin-top:0}
.rc-regle{background:var(--fond-sombre);color:#F2EDE2;border-radius:var(--r);padding:22px 24px;margin:0 0 26px;line-height:1.5}
.rc-regle b{display:block;font-family:'Baloo 2',cursive;font-size:1.3rem;line-height:1.2;margin-bottom:8px}
.rc-regle small{display:block;color:#D9CFB8;margin-top:10px;font-size:.86rem}
.rc-acc{background:var(--blanc);border-radius:18px;margin-bottom:10px}
.rc-acc summary{cursor:pointer;list-style:none;padding:14px 20px;font-family:'Baloo 2',cursive;font-weight:700;font-size:1.14rem;line-height:1.2;display:flex;justify-content:space-between;gap:12px;align-items:center;min-height:56px}
.rc-acc summary::-webkit-details-marker{display:none}
.rc-acc summary span{font-family:'Nunito',sans-serif;font-size:.88rem;font-weight:700;color:var(--taupe);flex:none}
.rc-acc summary:focus-visible,.rc-acc li a:focus-visible{outline:3px solid var(--moutarde);outline-offset:2px}
.rc-acc ul.rc-acc-l,.rc-acc ul{list-style:none;padding:0 12px 12px;margin:0;display:grid;gap:6px;max-width:none}
.rc-acc li{margin:0}
.rc-acc li a{display:flex;justify-content:space-between;gap:12px;align-items:center;padding:10px 12px;border-radius:12px;background:var(--creme);text-decoration:none;color:var(--encre)!important;min-height:48px;font-weight:400!important}
.rc-acc li a b{font-weight:700;line-height:1.3}
.rc-acc li a i{font-style:normal;font-weight:700;color:var(--moutarde-f);font-size:.9rem;flex:none}
.rc-choix{background:var(--creme);border-radius:12px;padding:10px 12px;font-weight:700;margin:0}
.rc-page{padding:34px 0 72px}
.rc-page .wrap{display:grid;grid-template-columns:minmax(0,1.65fr) minmax(280px,1fr);grid-template-areas:"titre fiche" "corps fiche";gap:8px 44px;align-items:start}
.rc-titre{grid-area:titre}.rc-corps{grid-area:corps}.rc-fiche{grid-area:fiche}
.rc-page h1{font-size:clamp(1.9rem,4vw,3.1rem);line-height:1.08;letter-spacing:-.02em;word-spacing:0}
.rc-lieu{font-weight:700;color:var(--taupe);font-size:1.05rem;margin-top:10px}
.rc-corps p{max-width:66ch;margin-top:14px}
.rc-corps h2{font-size:1.35rem;line-height:1.2;margin:28px 0 6px}
.rc-corps ul{padding-left:1.15em;max-width:66ch}.rc-corps li{margin-bottom:6px}
.rc-corps a:not(.btn){color:var(--moutarde-f);font-weight:700}
.rc-postuler{background:var(--blanc);border-radius:var(--r);padding:24px;margin-top:32px;scroll-margin-top:96px}
.rc-postuler h2{margin-top:0}.rc-postuler>p{margin-top:6px}
.rc-autres{margin-top:32px}.rc-autres ul{list-style:none;padding:0}.rc-autres li{margin-bottom:8px}
.rc-fiche{background:var(--fond-sombre);color:#F2EDE2;border-radius:var(--r);padding:26px;position:sticky;top:100px}
.rc-fiche dt{font-size:.86rem;font-weight:700;color:#D9CFB8;margin-top:14px}
.rc-fiche dt:first-child{margin-top:0}
.rc-fiche dd{margin:2px 0 0;font-weight:700;line-height:1.4}
.rc-fiche .btn{width:100%;justify-content:center;margin-top:22px;min-height:48px}
.rc-fiche small{display:block;margin-top:12px;color:#D9CFB8;font-size:.86rem}
/* formulaires */
.rc-form{display:grid;gap:16px;margin-top:18px}
.rc-form[hidden],.rc-merci[hidden],.rc-erreur[hidden]{display:none}
.rc-champs{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.rc-champs label,.rc-champs fieldset{display:grid;gap:6px;font-weight:700;font-size:.95rem;min-width:0;align-content:start}
.rc-champs fieldset{border:0;padding:0;margin:0}.rc-champs legend{padding:0;margin-bottom:6px}
.rc-champs .rc-large{grid-column:1/-1}
.rc-aide{font-weight:400;color:var(--taupe);font-size:.86rem}
.rc-form input:not([type=checkbox]):not([type=radio]):not([type=file]),.rc-form select,.rc-form textarea{font:inherit;font-size:16px;font-weight:400;width:100%;min-height:48px;padding:10px 12px;border:1.5px solid var(--beige-f);border-radius:12px;background:var(--creme);color:var(--encre)}
.rc-form textarea{min-height:112px;resize:vertical}
.rc-form input[type=file]{font:inherit;font-size:.95rem;font-weight:400;max-width:100%}
.rc-form input:focus-visible,.rc-form select:focus-visible,.rc-form textarea:focus-visible{outline:3px solid var(--moutarde);outline-offset:1px}
.rc-radios{display:flex;gap:22px;flex-wrap:wrap;font-weight:400}
.rc-radios label{display:flex;gap:8px;align-items:center;font-weight:400;min-height:44px}
.rc-form input[type=radio],.rc-form input[type=checkbox]{width:22px;height:22px;flex:none;accent-color:var(--moutarde-f)}
.rc-coche{display:flex!important;gap:10px;align-items:flex-start;font-weight:400!important}
.rc-coche input{margin-top:2px}
.rc-piege{position:absolute!important;left:-9999px;width:1px;height:1px;overflow:hidden}
.rc-erreur{background:#FBE9E7;color:#8C1D18;border-radius:12px;padding:12px 14px;font-weight:700}
.rc-form .btn{justify-self:start;min-height:50px}
.rc-form .btn[disabled]{opacity:.6;cursor:default}
.rc-donnees{font-size:.88rem;color:var(--taupe)}
.rc-donnees summary{cursor:pointer;font-weight:700;min-height:32px}
.rc-donnees p{margin-top:8px;max-width:66ch}
.rc-merci{background:var(--fond-sombre);color:#F2EDE2;border-radius:18px;padding:22px;margin-top:18px}
.rc-merci b{display:block;font-family:'Baloo 2',cursive;font-size:1.3rem;line-height:1.2;margin-bottom:6px}
.rc-merci:focus{outline:3px solid var(--moutarde);outline-offset:3px}
@media(max-width:860px){
 .rc-page .wrap{grid-template-columns:1fr;grid-template-areas:"titre" "fiche" "corps";gap:18px}
 .rc-fiche{position:static}
 .rc-duo .wrap{grid-template-columns:1fr;gap:10px}
 .rc-entrees{grid-template-columns:1fr}
}
@media(max-width:700px){
 .rc-tete{padding:26px 0 6px}.rc-tete p{font-size:1rem}
 .rc-entrees{margin-top:18px}.rc-entrees a{padding:12px 16px}
 .rc-ville{grid-template-columns:1fr;padding:16px 0}
 .rc-page{padding:22px 0 48px}.rc-duo{padding:14px 0 48px}
 .rc-postuler{padding:18px}
 .rc-champs{grid-template-columns:1fr}
 .rc-form .btn{width:100%;justify-content:center}
}
</style>'''

SCRIPT_NAV = '''<script>(function(){var n=document.getElementById('nav'),b=document.getElementById('burger'),m=document.querySelector('nav ul');
addEventListener('scroll',function(){n.classList.toggle('scrolled',scrollY>10)},{passive:true});
if(b&&m)b.addEventListener('click',function(){var o=m.classList.toggle('open');b.classList.toggle('on',o);b.setAttribute('aria-expanded',o)});
/* filtre par ville de la page des offres */
var puces=[].slice.call(document.querySelectorAll('.rc-puces button'));
puces.forEach(function(p){p.addEventListener('click',function(){var v=p.getAttribute('data-ville');
 puces.forEach(function(q){q.setAttribute('aria-pressed',q===p?'true':'false')});
 [].forEach.call(document.querySelectorAll('.rc-ville'),function(g){g.hidden=!!v&&g.getAttribute('data-ville')!==v})})});
/* page apprentissage : « Candidater » sur une formation la reporte dans le formulaire */
[].forEach.call(document.querySelectorAll('a[data-formation]'),function(a){a.addEventListener('click',function(){var f=document.querySelector('form[data-genre=apprenti]');if(!f)return;
 f.elements.offre.value=a.getAttribute('data-formation');f.elements.offreTitre.value=a.getAttribute('data-titre');f.elements.domaine.value=a.getAttribute('data-domaine');
 var c=f.querySelector('.rc-choix');c.querySelector('[data-choix]').textContent=a.getAttribute('data-titre');c.hidden=false})});
/* page d'une formation en apprentissage : la formation est déjà choisie dans le formulaire */
var pr=document.querySelector('[data-preset-formation]');if(pr){var fp=document.querySelector('form[data-genre=apprenti]');if(fp){
 fp.elements.offre.value=pr.getAttribute('data-preset-formation');fp.elements.offreTitre.value=pr.getAttribute('data-titre');fp.elements.domaine.value=pr.getAttribute('data-domaine');
 var cp=fp.querySelector('.rc-choix');cp.querySelector('[data-choix]').textContent=pr.getAttribute('data-titre');cp.hidden=false}}
})();</script>'''

# Envoi des formulaires au pilote. Le champ « site » est un piège à robots ; « duree » = temps passé sur la page.
SCRIPT_FORM = '''<script>(function(){var API='__API__',CONTACT='__CONTACT__',t0=Date.now();
[].forEach.call(document.querySelectorAll('form.rc-form'),function(f){
 var err=f.querySelector('.rc-erreur'),btn=f.querySelector('button[type=submit]'),lib=btn.textContent,merci=f.parentNode.querySelector('.rc-merci');
 function dire(m){err.textContent=m;err.hidden=!m;if(m)err.scrollIntoView({block:'nearest'})}
 function fin(){btn.disabled=false;btn.textContent=lib}
 f.addEventListener('submit',function(e){e.preventDefault();dire('');
  var d={action:'deposer',genre:f.getAttribute('data-genre'),duree:Date.now()-t0},manque='';
  if(f.getAttribute('data-offre')){d.offre=f.getAttribute('data-offre');d.offreTitre=f.getAttribute('data-offre-titre')}
  [].forEach.call(f.elements,function(c){if(!c.name||c.type==='file')return;
   if(c.type==='checkbox'){d[c.name]=c.checked;return}
   if(c.type==='radio'){if(c.checked)d[c.name]=c.value;return}
   var v=String(c.value||'').trim();d[c.name]=c.type==='number'?Number(v||1):v;
   if(c.required&&!v&&!manque)manque=c.getAttribute('data-nom')||c.name});
  if(manque)return dire('Il manque : '+manque+'.');
  if(!d.tel&&!d.email)return dire('Indiquez un téléphone ou un e-mail pour que l’école vous rappelle.');
  function envoyer(){btn.disabled=true;btn.textContent='Envoi en cours…';
   fetch(API,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)})
    .then(function(r){return r.json().then(function(j){return{s:r.status,j:j}})})
    .then(function(x){if(x.s===200&&x.j&&x.j.ok){f.hidden=true;merci.querySelector('[data-ref]').textContent=x.j.reference||'';merci.hidden=false;merci.focus();merci.scrollIntoView({block:'center'})}
      else{fin();dire((x.j&&x.j.erreur)||'Envoi refusé. Réessayez dans un instant.')}})
    .catch(function(){fin();dire('Envoi impossible pour le moment. Vérifiez votre connexion, ou écrivez à '+CONTACT+'.')})}
  var c=f.elements.cv,fic=c&&c.files&&c.files[0];
  if(!fic)return envoyer();
  if(fic.size>3000000)return dire('CV trop lourd : 3 Mo au plus.');
  if(fic.type!=='application/pdf'&&!/\\.pdf$/i.test(fic.name))return dire('Le CV doit être un fichier PDF.');
  var lec=new FileReader();lec.onerror=function(){dire('Le CV n’a pas pu être lu. Réessayez, ou envoyez sans le CV.')};
  lec.onload=function(){d.cv={nom:fic.name,base64:String(lec.result).split(',')[1]||''};envoyer()};lec.readAsDataURL(fic)})});
})();</script>'''


def slug_app(f):
    """Adresse de l'annonce d'une formation en apprentissage : « cook:cap_cuisine » -> « cap-cuisine »."""
    return f['cle'].split(':', 1)[1].replace('_', '-')


def champ(nom, libelle, type_='text', requis=False, auto='', aide='', large=False, extra=''):
    classe = ' class="rc-large"' if large else ''
    etoile = ' *' if requis else ''
    aide = f' <span class="rc-aide">{aide}</span>' if aide else ''
    auto = f' autocomplete="{auto}"' if auto else ''
    return (f'<label{classe}><span>{libelle}{etoile}{aide}</span>'
            f'<input name="{nom}" type="{type_}"{" required" if requis else ""}{auto} data-nom="{E(libelle[0].lower() + libelle[1:])}" {extra}></label>')


def formulaire(genre, contact, offre=None):
    """Formulaire de candidature : mêmes champs que ceux lus par /api/candidatures du pilote."""
    domaines = ('<label>Domaine *<select name="domaine" required data-nom="le domaine"><option value="">Choisir</option>'
                + ''.join(f'<option value="{k}">{E(v)}</option>' for k, v in DOMAINES if not (genre == 'entreprise' and k == 'indecis')) + '</select></label>')
    contact_champs = (champ('tel', 'Téléphone', 'tel', auto='tel', extra='inputmode="tel" maxlength="30"')
                      + champ('email', 'E-mail', 'email', auto='email', extra='maxlength="120"'))
    piege = '<label class="rc-piege" aria-hidden="true">Site <input name="site" type="text" tabindex="-1" autocomplete="off"></label>'
    garder = '<label class="rc-coche rc-large"><input type="checkbox" name="garder"><span>J’accepte que l’école garde mon dossier deux ans au plus pour me recontacter si un autre poste s’ouvre.</span></label>'
    cv = '<label class="rc-large"><span>Votre CV <span class="rc-aide">en PDF, 3 Mo au plus{}</span></span><input name="cv" type="file" accept="application/pdf,.pdf"></label>'
    if genre == 'collaborateur':
        champs = (champ('prenom', 'Prénom', requis=True, auto='given-name', extra='maxlength="60"') + champ('nom', 'Nom', requis=True, auto='family-name', extra='maxlength="60"')
                  + contact_champs + champ('ville', 'Votre ville', requis=True, auto='address-level2', large=True, extra='maxlength="80"')
                  + '<label class="rc-large">Quelques lignes sur votre métier<textarea name="message" maxlength="2000"></textarea></label>' + cv.format('') + garder)
        bouton, merci = 'Envoyer ma candidature', 'Candidature envoyée.'
        attrs = f' data-offre="{E(offre["slug"])}" data-offre-titre="{E(offre["titre"])}"'
    elif genre == 'apprenti':
        champs = (champ('prenom', 'Prénom', requis=True, auto='given-name', extra='maxlength="60"') + champ('nom', 'Nom', requis=True, auto='family-name', extra='maxlength="60"')
                  + contact_champs + champ('ville', 'Votre ville', requis=True, auto='address-level2', extra='maxlength="80"') + domaines
                  + '<fieldset class="rc-large"><legend>Avez-vous déjà une entreprise prête à vous prendre en apprentissage ?</legend><span class="rc-radios"><label><input type="radio" name="aEntreprise" value="oui"> Oui</label><label><input type="radio" name="aEntreprise" value="non"> Pas encore</label></span></fieldset>'
                  + '<label class="rc-large">Votre projet en quelques lignes<textarea name="message" maxlength="2000"></textarea></label>' + cv.format(', si vous en avez un') + garder)
        champs = '<p class="rc-choix rc-large" hidden>Formation choisie&nbsp;: <span data-choix></span></p><input type="hidden" name="offre"><input type="hidden" name="offreTitre">' + champs
        bouton, merci, attrs = 'Envoyer ma candidature', 'Candidature envoyée.', ''
    else:
        champs = (champ('entreprise', 'Nom de l’entreprise', requis=True, auto='organization', extra='maxlength="120"') + champ('siret', 'SIRET', aide='facultatif', extra='inputmode="numeric" maxlength="20"')
                  + champ('nom', 'Votre nom', requis=True, auto='name', extra='maxlength="60"') + champ('ville', 'Ville du poste', requis=True, auto='address-level2', extra='maxlength="80"')
                  + contact_champs + champ('poste', 'Poste proposé', requis=True, extra='maxlength="160"') + domaines
                  + champ('nombre', 'Nombre d’apprentis', 'number', extra='min="1" max="20" value="1" inputmode="numeric"')
                  + '<label class="rc-large">Précisions<textarea name="message" maxlength="2000"></textarea></label>')
        bouton, merci, attrs = 'Envoyer ma demande', 'Demande envoyée.', ''
    if genre == 'entreprise':
        donnees = (f'Vos réponses sont envoyées à SWIPE LEARN SCHOOL (40 rue de la Badouillère, 42000 Saint-Étienne) pour vous rappeler et suivre votre demande. Seule la direction de l’école les lit. '
                   f'Vous pouvez demander à les consulter, les corriger ou les faire supprimer en écrivant à {contact}, et saisir la CNIL (cnil.fr) si vous estimez que vos droits ne sont pas respectés.')
    else:
        donnees = (f'Vos réponses sont envoyées à SWIPE LEARN SCHOOL (40 rue de la Badouillère, 42000 Saint-Étienne) pour étudier votre candidature. Seule la direction de l’école les lit. '
                   f'Sans votre accord, elles sont supprimées quand le recrutement est terminé ; si vous cochez la case, elles sont gardées deux ans au plus après notre dernier contact. '
                   f'Vous pouvez demander à les consulter, les corriger ou les faire supprimer en écrivant à {contact}, et saisir la CNIL (cnil.fr) si vous estimez que vos droits ne sont pas respectés.')
    return f'''<form class="rc-form" data-genre="{genre}"{attrs} novalidate>
      <div class="rc-champs">{champs}{piege}</div>
      <p class="rc-aide">Les cases marquées d’un astérisque sont obligatoires. Téléphone ou e-mail&nbsp;: au moins l’un des deux.</p>
      <p class="rc-erreur" role="alert" hidden></p>
      <button class="btn btn-m" type="submit">{bouton}</button>
      <details class="rc-donnees"><summary>Vos données</summary><p>{typo(donnees)}</p></details>
      <noscript><p class="rc-aide">Ce formulaire a besoin de JavaScript. Vous pouvez aussi écrire à <a href="mailto:{contact}">{contact}</a>.</p></noscript>
    </form>
    <div class="rc-merci" role="status" tabindex="-1" hidden><b>{merci}</b>Votre numéro de dossier&nbsp;: <span data-ref></span>. L’école vous recontacte par téléphone ou par e-mail.</div>'''


def construire(h, public, site, contact, script_appli):
    """h : page d'accueil finie (on en reprend l'en-tête, la barre du haut et le pied). Renvoie les adresses créées."""
    D = json.load(open(os.path.join(ICI, 'source', 'recrutement.json'), encoding='utf-8'))
    O = D['offres']
    par_ville = {v: [o for o in O if o['ville'] == v] for v in VILLES}
    assert sum(len(x) for x in par_ville.values()) == len(O)
    assert len([o for o in O if o['poste'] != 'formateur']) == 10
    APP = json.load(open(os.path.join(ICI, 'source', 'apprentissage.json'), encoding='utf-8'))
    NB_APP = sum(len(d['formations']) for d in APP['domaines'])
    EC = json.load(open(os.path.join(ICI, 'source', 'ecoles.json'), encoding='utf-8'))['ecoles']
    NB_F = sum(e['nb_f'] for e in EC); NB_DIP = sum(e['nb_dip'] for e in EC)   # catalogue des écoles (source/ecoles.json)
    # textes des offres (validés dans le pilote) : le compte « N formations dans N écoles » suit le catalogue réel,
    # sur la page comme dans le bloc JobPosting (Build et Drive ouvertes le 22/12/2026)
    compte = lambda x: re.sub(r'\b\d+ formations dans \d+ écoles\b', f'{NB_F} formations dans {len(EC)} écoles', x)
    for o in O:
        for b in o['blocs']:
            b['l'] = [compte(x) for x in b['l']]

    tete0 = h[:h.index('</head>')]
    nav = re.search(r'<nav id="nav">.*?</nav>', h, flags=re.S).group(0)
    pied = re.search(r'<footer id="contact">.*?</footer>', h, flags=re.S).group(0)
    # sur ces pages, les ancres de l'accueil redeviennent de vrais liens vers l'accueil
    nav = re.sub(r'href="#([a-z]+)"', r'href="/#\1"', nav)
    pied = re.sub(r'href="#([a-z]+)"', r'href="/#\1"', pied)
    assert 'href="/recrutement/"' in pied, 'lien Recrutement absent du pied de page'
    script_form = SCRIPT_FORM.replace('__API__', API).replace('__CONTACT__', contact)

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
        doc = (t + STYLE + '\n</head>\n<body>\n\n' + nav + '\n\n<main>\n' + corps + '\n</main>\n\n' + pied + '\n\n' + SCRIPT_NAV + '\n'
               + (script_form + '\n' if 'rc-form' in corps else '') + script_appli + '\n</body>\n</html>\n')
        for interdit in ['Swipe and', 'SWIPE AND', 'candidat libre', 'pris en charge', 'gratuit']:
            assert interdit not in doc[doc.index('<main>'):doc.index('</main>')], 'reste : ' + interdit
        import palette as PAL   # les couleurs écrites dans ce fichier suivent la palette du site
        doc = PAL.couleurs(doc)
        d = os.path.join(public, chemin.strip('/'))
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(doc)
        return url

    fil = lambda *x: {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': site + c} for i, (n, c) in enumerate(x)]}
    urls = []

    def entrees(ici):
        """Les trois portes, en haut des trois pages : de vrais liens, la page en cours marquée."""
        lignes = [('/recrutement/', 'Travailler avec l’école', f'{len(O)} postes ouverts dans {len(VILLES)} villes'),
                  ('/recrutement/apprentissage/', 'Trouver un apprentissage', f'{NB_APP} formations, même sans employeur'),
                  ('/recrutement/entreprises/', 'Recruter un apprenti', 'Déposez votre besoin, l’école vous rappelle'),
                  ('/recrutement/creer-un-centre/', 'Créer votre centre Swipe Learn School', f'Ouvrez l’école dans votre ville, avec ses {NB_F} formations')]
        # un div, pas un nav : la règle « nav » du site (barre du haut, fixe et sombre) s'appliquerait
        return '<div class="rc-entrees" role="navigation" aria-label="Vous êtes">' + ''.join(
            '<a href="{}"{}{}><b>{}</b><span>{}</span></a>'.format(c, ' class="rc-centre"' if 'creer-un-centre' in c else '', ' aria-current="page"' if c == ici else '', a, b) for c, a, b in lignes) + '</div>'

    # ------------------------------------------------------------------ les offres pour travailler avec l'école
    un = next(o for o in O if o['poste'] != 'formateur')
    villes_html = ''
    for v in VILLES:
        lignes = ''.join(f'<a class="rc-offre" href="/recrutement/{o["slug"]}/"><b>{typo(o["titre"])}</b><span>{typo(RESUME[o["poste"]])}</span><i>Voir l’offre et postuler</i></a>' for o in par_ville[v])
        villes_html += f'<div class="rc-ville" data-ville="{E(v)}"><h3>{E(v)}<small>{E(par_ville[v][0]["region"])}</small></h3><div class="rc-liste">{lignes}</div></div>\n'
    puces = '<div class="rc-puces" role="group" aria-label="Filtrer par ville"><button type="button" data-ville="" aria-pressed="true">Toutes les villes</button>' + ''.join(
        f'<button type="button" data-ville="{E(v)}" aria-pressed="false">{E(v)}</button>' for v in VILLES) + '</div>'
    apports = next(b for b in un['blocs'] if b['t'] == 'Ce que l’école apporte')
    sans_prime = re.sub(r", plus une prime.*$", ".", un["remuneration"])
    corps = f'''<header class="rc-tete"><div class="wrap">
  <h1>Offres d’emploi et d’apprentissage</h1>
  <p>Postulez en ligne, sans créer de compte&nbsp;: l’école vous rappelle.</p>
  {entrees('/recrutement/')}
</div></header>
<section class="rc-villes" aria-label="Les offres par ville"><div class="wrap">
  <h2>Nous ouvrons à Lyon, Paris, Bordeaux, Toulouse et Lille.</h2>
  <p class="rc-cond">Dans chaque ville, la personne qui ouvre le centre et celle qui le fait connaître auprès des employeurs ({typo(un["contrat"])} {typo(sans_prime.rstrip("."))}), et des formateurs indépendants du métier, payés à l’heure de formation avec une commission sur les apprenants qu’ils amènent.</p>
  {puces}
{villes_html}</div></section>
<section class="rc-plus"><div class="wrap">
  <h2>Ce que l’école apporte</h2><ul>{''.join(f'<li>{typo(x)}</li>' for x in apports['l'])}</ul>
</div></section>'''
    urls.append(page('/recrutement/', 'Recrutement : offres et candidatures | Swipe Learn School',
                     'Swipe Learn School recrute à Lyon, Paris, Bordeaux, Toulouse et Lille. Dix postes, candidature en ligne. Apprentis et entreprises : déposez votre demande.',
                     corps, {'@context': 'https://schema.org', '@graph': [fil(('Accueil', '/'), ('Recrutement', '/recrutement/'))]}))

    # ------------------------------------------------------------------ je cherche un apprentissage
    accordeon = ''
    for d in APP['domaines']:
        lignes = ''.join(f'<li><a href="/recrutement/apprentissage/{slug_app(f)}/"><b>{typo(f["titre"])}</b><i>Voir l’annonce</i></a></li>' for f in d['formations'])
        accordeon += f'<details class="rc-acc" data-domaine="{d["cle"]}"><summary>{E(d["nom"])}<span>{len(d["formations"])} formations</span></summary><ul>{lignes}</ul></details>\n'
    corps = f'''<header class="rc-tete"><div class="wrap">
  <h1>Trouver un apprentissage</h1>
  <p>{NB_APP} formations se préparent en apprentissage à Swipe Learn School&nbsp;: vous travaillez dans une entreprise et vous suivez les cours de l’école. Choisissez la vôtre et candidatez en ligne.</p>
  {entrees('/recrutement/apprentissage/')}
</div></header>
<section class="rc-duo"><div class="wrap">
  <div>
    <div class="rc-regle"><b>Pas encore d’employeur&nbsp;? Vous pouvez commencer quand même.</b>La loi permet de débuter la formation en apprentissage sans employeur, pendant trois mois au plus. Pendant ce temps, vous êtes stagiaire de la formation professionnelle et l’école vous aide à trouver votre entreprise. Dès que le contrat est signé, sa durée est réduite du temps déjà passé en formation.<small>De 16 à 29 ans, ou dès 15 ans après le collège. Article L.&nbsp;6222-12-1 du Code du travail.</small></div>
    <h2>Les formations en apprentissage</h2>
    {accordeon}
    <h2 style="margin-top:26px">Comment ça se passe</h2>
    <ol>
      <li>Vous choisissez une formation et vous remplissez le formulaire, avec ou sans CV.</li>
      <li>L’école vous rappelle pour faire le point sur votre projet et sur le métier visé.</li>
      <li>Vous commencez les cours. Nous cherchons ensemble une entreprise près de chez vous&nbsp;; si vous en avez déjà une, nous préparons le contrat et la convention de formation avec elle.</li>
    </ol>
    <p>Les cours se suivent en ligne et en classe virtuelle&nbsp;; un peu plus du quart des heures se fait sur place, près de chez vous.</p>
    <p>Vous avez moins de 18 ans&nbsp;? Remplissez le formulaire avec l’un de vos parents.</p>
  </div>
  <div class="rc-postuler" id="postuler"><h2>Candidater</h2>{formulaire('apprenti', contact)}</div>
</div></section>'''
    urls.append(page('/recrutement/apprentissage/', 'Trouver un apprentissage | Swipe Learn School',
                     'CAP, BTS, titres professionnels : formations en apprentissage à Swipe Learn School. Vous pouvez commencer sans employeur, l’école vous aide à le trouver.',
                     corps, {'@context': 'https://schema.org', '@graph': [fil(('Accueil', '/'), ('Recrutement', '/recrutement/'), ('Trouver un apprentissage', '/recrutement/apprentissage/'))]}))

    # ------------------------------------------------------------------ une annonce par formation en apprentissage (demande de la direction du 13/12/2026 :
    # « toutes les annonces sur notre site » ; modèle validé le 13/12 sur le CAP Cuisine ; seules les données de source/apprentissage.json)
    ENT = {'cuisine': 'le restaurant ou l’entreprise', 'vente': 'le commerce ou l’entreprise', 'soin': 'la structure ou l’entreprise'}
    for d in APP['domaines']:
        for f in d['formations']:
            s = slug_app(f)
            chemin = f'/recrutement/apprentissage/{s}/'
            mot = 'ce titre' if f['diplome'] == 'Titre professionnel' else 'ce diplôme'
            voisins = ''.join(f'<li><a href="/recrutement/apprentissage/{slug_app(g)}/">{typo(g["titre"])}</a></li>' for g in d['formations'] if g is not f)
            corps = f'''<article class="rc-page"><div class="wrap">
  <div class="rc-titre">
    <p class="rc-fil"><a href="/recrutement/apprentissage/">Toutes les formations en apprentissage</a></p>
    <h1>Apprenti(e) {typo(f["titre"])}</h1>
    <p class="rc-lieu">{E(d["nom"])} · {E(f["rncp"])}</p>
  </div>
  <aside class="rc-fiche" aria-label="L’essentiel de l’annonce">
    <dl>
      <dt>Formation</dt><dd>{typo(f["titre"])} ({E(f["rncp"])})</dd>
      <dt>Contrat</dt><dd>Contrat d’apprentissage avec l’entreprise qui vous embauche</dd>
      <dt>Cours</dt><dd>En ligne et en classe virtuelle</dd>
      <dt>Lieu</dt><dd>Partout en France, en entreprise près de chez vous</dd>
    </dl>
    <a class="btn btn-m" href="#postuler">Candidater</a>
  </aside>
  <div class="rc-corps" data-preset-formation="{E(f["cle"])}" data-domaine="{d["cle"]}" data-titre="{E(f["titre"])}">
    <p>Vous voulez préparer le {typo(f["titre"])} en apprentissage&nbsp;? Swipe Learn School, centre de formation d’apprentis à Saint-Étienne, prépare {mot} ({E(f["rncp"])}). Les cours se suivent en ligne et en classe virtuelle, la pratique se fait en entreprise près de chez vous.</p>
    <h2>Ce que nous faisons pour vous</h2>
    <ul>
      <li>Nous vous aidons à trouver {ENT.get(d["cle"], "l’entreprise")} qui vous embauchera en apprentissage.</li>
      <li>Vous pouvez commencer la formation avant d’avoir signé, pendant trois mois au plus (article L.&nbsp;6222-12-1 du Code du travail).</li>
      <li>Nous vous suivons jusqu’à l’examen.</li>
    </ul>
    <h2>Qui peut postuler</h2>
    <p>En règle générale, les jeunes de 16 à 29 ans révolus. La limite d’âge est plus haute dans certains cas (travailleurs handicapés, création ou reprise d’entreprise…).</p>
    <p>Aucuns frais ne sont demandés aux candidats.</p>
    <div class="rc-postuler" id="postuler">
      <h2>Candidater</h2>
      <p>Votre CV, si vous en avez un, et quelques lignes sur votre projet.</p>
      {formulaire('apprenti', contact)}
    </div>
    <div class="rc-autres"><h2>Les autres formations en {E(d["nom"].lower())}</h2><ul>{voisins}</ul></div>
  </div>
</div></article>'''
            titre = f'Apprentissage {f["titre"]} | Swipe Learn School'
            if len(titre) > 60:
                titre = f'Apprentissage {f["titre"]}'
            if len(titre) > 60:
                titre = f['titre'] if len(f['titre']) <= 60 else f['titre'][:57].rsplit(' ', 1)[0] + '…'
            desc = f'Apprenti(e) {f["titre"]} : Swipe Learn School vous aide à trouver votre entreprise. Cours en ligne, démarrage possible sans employeur.'
            if len(desc) > 160:
                desc = f'{f["titre"]} en apprentissage : l’école vous aide à trouver votre entreprise. Cours en ligne.'
            if len(desc) > 160:
                desc = desc[:157].rsplit(' ', 1)[0] + '…'
            ld = {'@context': 'https://schema.org', '@graph': [
                {'@type': 'Course', '@id': site + chemin + '#formation', 'name': f['titre'] + ' en apprentissage',
                 'description': f'Préparation du {f["titre"]} ({f["rncp"]}) en apprentissage : cours en ligne et en classe virtuelle, pratique en entreprise.',
                 'provider': {'@type': 'EducationalOrganization', 'name': 'Swipe Learn School', 'sameAs': site + '/'},
                 'educationalCredentialAwarded': f['titre'], 'url': site + chemin},
                fil(('Accueil', '/'), ('Recrutement', '/recrutement/'), ('Trouver un apprentissage', '/recrutement/apprentissage/'), (f['titre'], chemin))]}
            urls.append(page(chemin, titre, desc, corps, ld))

    # ------------------------------------------------------------------ je recrute un apprenti
    corps = f'''<header class="rc-tete"><div class="wrap">
  <h1>Recruter un apprenti</h1>
  <p>Dites-nous le poste et la ville&nbsp;: l’école vous rappelle, vous présente des candidats et prépare avec vous le contrat et la convention de formation.</p>
  {entrees('/recrutement/entreprises/')}
</div></header>
<section class="rc-duo"><div class="wrap">
  <div>
    <h2>Ce que fait l’école</h2>
    <ul>
      <li>Chercher des candidats et vous les présenter.</li>
      <li>Préparer avec vous le contrat d’apprentissage et la convention de formation.</li>
      <li>Former l’apprenti&nbsp;: cours en ligne et en classe virtuelle, séances sur place, travail rendu chaque semaine depuis votre entreprise.</li>
    </ul>
    <p>Restaurants, commerces, structures de soin, entreprises de services&nbsp;: Swipe Learn School est un centre de formation d’apprentis créé à Saint-Étienne.</p>
  </div>
  <div class="rc-postuler" id="postuler"><h2>Déposer mon besoin</h2>{formulaire('entreprise', contact)}</div>
</div></section>'''
    urls.append(page('/recrutement/entreprises/', 'Recruter un apprenti | Swipe Learn School',
                     'Vous cherchez un apprenti ? Déposez votre besoin : Swipe Learn School vous présente des candidats et prépare le contrat avec vous.',
                     corps, {'@context': 'https://schema.org', '@graph': [fil(('Accueil', '/'), ('Recrutement', '/recrutement/'), ('Recruter un apprenti', '/recrutement/entreprises/'))]}))

    # ------------------------------------------------------------------ créer son centre (demande de la direction du 13/12/2026 : notre site, canal du déploiement en région)
    offre_centre = {'slug': 'creer-un-centre', 'titre': 'Créer un centre Swipe Learn School'}
    villes_txt = ', '.join(VILLES[:-1]) + ' et ' + VILLES[-1]
    corps = f'''<header class="rc-tete"><div class="wrap">
  <h1>Créez votre centre Swipe Learn School</h1>
  <p>Vous êtes un professionnel de votre métier, formateur ou entrepreneur, et vous voulez ouvrir une école près de chez vous&nbsp;? Rejoignez le réseau Swipe Learn School&nbsp;: vous accueillez et formez les apprenants de votre ville, l’école vous apporte tout le reste.</p>
  {entrees('/recrutement/creer-un-centre/')}
</div></header>
<section class="rc-duo"><div class="wrap">
  <div>
    <h2>Ce que l’école vous apporte</h2>
    <ul>
      <li>La marque Swipe Learn School et tout son catalogue&nbsp;: <b>{NB_F} formations dans {len(EC)} écoles</b>, dont {NB_DIP} diplômes et titres (CAP, bac pro, BP, BTS, titres professionnels), {NB_APP} d’entre eux en apprentissage, et des formations courtes.</li>
      <li>Les programmes, les supports de cours et l’espace en ligne des apprenants.</li>
      <li>Le CFA (UAI 0422423F)&nbsp;: les contrats d’apprentissage, les dossiers et le suivi administratif.</li>
      <li>L’outil de pilotage de l’école pour suivre vos apprenants, vos entreprises et vos formateurs.</li>
      <li>Une page de votre ville sur notre site, déjà publiée et référencée sur Google, et les candidats qui s’y inscrivent.</li>
      <li>Un accompagnement complet à chaque étape&nbsp;: la direction se déplace dans votre ville et vous forme au fonctionnement de l’école.</li>
    </ul>
    <h2>Ce que vous apportez</h2>
    <ul>
      <li>Votre métier et votre envie de le transmettre.</li>
      <li>Votre présence sur place pour accueillir les apprenants.</li>
      <li>Votre réseau local&nbsp;: entreprises qui recrutent, futurs apprenants, formateurs.</li>
    </ul>
    <h2>Un centre se construit par étapes</h2>
    <p>Un centre ne s’ouvre pas en un claquement de doigts. Nous le construisons avec vous, étape par étape, avec un accompagnement complet. Le parcours vous est présenté lors du premier rendez-vous.</p>
    <h2>Comment ça se passe</h2>
    <ol>
      <li>Vous nous présentez votre projet avec le formulaire.</li>
      <li>Nous vous appelons, puis la direction vient vous rencontrer dans votre ville.</li>
      <li>Nous vous présentons le contrat de partenariat, ses conditions et les documents prévus par la loi, avant tout engagement.</li>
      <li>Nous démarrons ensemble, étape par étape.</li>
    </ol>
    <p>Villes prioritaires&nbsp;: {E(villes_txt)}. Toutes les autres sont étudiées.</p>
  </div>
  <div class="rc-postuler" id="postuler"><h2>Présenter mon projet</h2>
    <p>Quelques lignes suffisent&nbsp;: votre métier, votre ville, votre projet. Aucuns frais ne sont demandés pour nous contacter.</p>
    {formulaire('collaborateur', contact, offre_centre)}
  </div>
</div></section>'''
    urls.append(page('/recrutement/creer-un-centre/', 'Créer un centre de formation Swipe Learn School',
                     'Ouvrez un centre Swipe Learn School dans votre ville : marque, programmes, CFA et apprenants apportés par l’école. Présentez votre projet en ligne.',
                     corps, {'@context': 'https://schema.org', '@graph': [fil(('Accueil', '/'), ('Recrutement', '/recrutement/'), ('Créer un centre', '/recrutement/creer-un-centre/'))]}))

    # ------------------------------------------------------------------ une page par offre
    S = D['salaire']
    for o in O:
        chemin = f'/recrutement/{o["slug"]}/'
        nom_court = re.sub(r'\s*\(H/F\)', '', o['titre'])
        sujet = quote(f'Candidature : {nom_court} ({o["ville"]})')
        ct = o.get('contact', contact)
        mailto = f'mailto:{ct}?subject={sujet}'
        blocs = ''.join(f'<h2>{typo(b["t"])}</h2><ul>{"".join(f"<li>{typo(x)}</li>" for x in b["l"])}</ul>' for b in o['blocs'])
        memes = [x for x in par_ville[o['ville']] if x is not o]
        ailleurs = [x for x in O if x['poste'] == o['poste'] and x is not o and x['ville'] != o['ville'] and x.get('metier') == o.get('metier')]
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
    <a class="btn btn-m" href="#postuler">Postuler</a>
    <small>Offre publiée le {date_fr(D["publie"])}.</small>
  </aside>
  <div class="rc-corps">
    <p>{typo(o["intro"])}</p>
    {blocs}
    <p>{typo(o["evolution"])}</p>
    <div class="rc-postuler" id="postuler">
      <h2>Postuler</h2>
      <p>Quelques lignes et votre CV suffisent. {typo(o["frais"])}</p>
      {formulaire('collaborateur', ct, o)}
      <p class="rc-aide" style="margin-top:14px">Vous préférez écrire&nbsp;? <a href="{mailto}">{ct}</a></p>
    </div>
    <div class="rc-autres"><h2>Les autres offres</h2><ul>{autres}</ul></div>
  </div>
</div></article>'''
        # description du bloc JobPosting : le même texte que la page (Google ne lit que p, ul et li)
        desc_html = (f'<p>{E(o["intro"])}</p>' + ''.join(f'<p>{E(b["t"])}</p><ul>{"".join(f"<li>{E(x)}</li>" for x in b["l"])}</ul>' for b in o['blocs'])
                     + f'<p>{E(o["evolution"])}</p><p>Contrat : {E(o["contrat"])} Rémunération : {E(o["remuneration"])} Prise de poste : {E(o["prise"])}.</p>'
                     + f'<p>Lieu de travail : {E(o["lieu"])}. {E(o["frais"])}</p><p>Pour postuler : le formulaire de cette page, ou {ct}.</p>')
        ld = {'@context': 'https://schema.org', '@graph': [
            {'@type': 'JobPosting', '@id': site + chemin + '#offre', 'title': o['titre'], 'description': desc_html,
             'datePosted': D['publie'], 'validThrough': D['valable'] + 'T23:59:59+01:00',
             'employmentType': ['CONTRACTOR', 'PART_TIME'] if o['poste'] == 'formateur' else ['FULL_TIME', 'CONTRACTOR'], 'directApply': True,
             'identifier': {'@type': 'PropertyValue', 'name': 'Swipe Learn School', 'value': 'SLS-' + o['slug']},
             'hiringOrganization': {'@type': 'Organization', 'name': 'Swipe Learn School', 'sameAs': site + '/', 'logo': site + '/logos/icone-groupe-512.png'},
             'jobLocation': {'@type': 'Place', 'address': {'@type': 'PostalAddress', 'addressLocality': o['ville'], 'addressRegion': o['region'], 'addressCountry': 'FR'}},
             'jobLocationType': 'TELECOMMUTE',
             'applicantLocationRequirements': {'@type': 'AdministrativeArea', 'name': o['region']},
             'url': site + chemin},
            fil(('Accueil', '/'), ('Recrutement', '/recrutement/'), (f'{nom_court}, {o["ville"]}', chemin)),
        ]}
        if o['poste'] != 'formateur':   # salaire seulement pour les postes salariés ; les formateurs facturent au tarif convenu
            ld['@graph'][0]['baseSalary'] = {'@type': 'MonetaryAmount', 'currency': S['devise'], 'value': {'@type': 'QuantitativeValue', 'minValue': S['min'], 'maxValue': S['max'], 'unitText': S['unite']}}
        titre = f'{o["titre"]}, {o["ville"]}'
        if o['poste'] == 'formateur':
            desc = f'Swipe Learn School cherche un {nom_court.lower()} (H/F) à {o["ville"]} : vos heures facturées et une commission sur chaque apprenant apporté.'
        else:
            article = 'un responsable de centre de formation' if o['poste'] == 'responsable' else 'un chargé de développement apprentissage'
            desc = f'Swipe Learn School recrute {article} (H/F) à {o["ville"]}. CDI ou indépendant, 1 500 à 2 000 € net par mois. À pourvoir au plus tôt.'
        urls.append(page(chemin, titre, desc, corps, ld))
    return urls
