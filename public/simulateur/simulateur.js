/* swipelearn.school/simulateur/ — simulateur public pour les employeurs (demande de la direction du 20/12/2026) : uniquement des montants.
   Aide à l'embauche : 5 000 € par contrat la 1re année (moins de 250 salariés, diplôme de niveau 3 ou 4).
   Formation : montant annuel OPCO du CAP Production et service en restaurations selon la branche (référentiel France
   compétences du 16/10/2026, app/npec.json), sur 2 ans.
   Brut et net : part du salaire jusqu'à 50 % du SMIC exonérée de cotisations salariales, CSG et CRDS (contrats depuis
   le 01/03/2025) ; taux de retenues en CDI estimé à 21 %. À net égal, le brut ne descend pas sous le minimum de
   l'apprenti selon l'âge (1re année). Aucun envoi de données. */
(function () {
  'use strict';
  var D = document, $ = function (i) { return D.getElementById(i); };
  var AIDE = 5000, ANS = 2, SMIC = 1897.35, SEUIL = SMIC / 2, T = 0.21;
  function eur(x) { return Math.round(x).toLocaleString('fr-FR').replace(/[\u202f\u00a0 ]/g, '\u00a0') + '\u00a0€'; }
  function borne(v, a, b, d) { v = Number(v); return isFinite(v) ? Math.min(b, Math.max(a, v)) : d; }
  function calc() {
    var n = Math.round(borne($('n').value, 1, 50, 1)), sal = borne($('s').value, 500, 6000, 1900), npec = Number($('b').value);
    var pme = $('pme').checked, part = Number($('a').value), jeune = part > 0, pl = n > 1 ? ' salariés' : ' salarié';
    var aide = pme && jeune ? AIDE * n : 0, form = jeune ? npec * ANS * n : 0;
    var gainNet = jeune ? T * Math.min(sal, SEUIL) : 0;                       // net en plus par mois, à brut égal
    var brutMin = Math.min(sal, part * SMIC), brutEgal = sal - gainNet / (1 - T); // brut qui laisse le même net
    var ecoBrut = jeune ? Math.max(0, sal - Math.max(brutEgal, brutMin)) : 0;
    var gain1 = aide / n + ecoBrut * 12;                                      // par salarié, la 1re année
    $('r-total').textContent = eur(aide + ecoBrut * 12 * ANS * n);
    $('r-n').textContent = n + pl;
    $('r-aide').textContent = eur(aide); $('r-brut2').textContent = eur(ecoBrut * 12 * ANS * n); $('r-form').textContent = eur(form);
    $('r-mois').textContent = eur(gain1 / 12);
    $('r-part').textContent = Math.round(gain1 / (sal * 12) * 100) + '\u00a0%';
    $('r-net').textContent = '≈\u00a0+\u00a0' + eur(gainNet);
    $('r-brut').textContent = '≈\u00a0' + eur(ecoBrut);
    $('r-brutnote').textContent = !jeune ? '' : ecoBrut <= 0 ? 'À cet âge, le salaire ne peut pas descendre sous le SMIC : gardez le même brut.' :
      'Brut ramené à environ ' + eur(sal - ecoBrut) + ' par mois, avec l’accord écrit du salarié.';
    $('t-h1').textContent = eur(jeune ? gain1 : 0);
    var a = $('alerte'), m = '';
    if (!jeune) m = 'À partir de 30 ans, l’apprentissage n’est ouvert que dans certains cas. Appelez-nous : il existe d’autres solutions pour ces salariés.';
    else if (!pme) m = 'À partir de 250 salariés, l’aide de 5 000 € ne s’applique pas. La formation reste réglée par votre OPCO.';
    a.hidden = !m; a.textContent = m;
    $('mail').href = 'mailto:contact@swipeandlearn.school?subject=' + encodeURIComponent('Ma simulation apprentissage : ' + n + pl) +
      '&body=' + encodeURIComponent('Bonjour,\n\nJe souhaite une étude pour ' + n + pl + ' (' + $('b').options[$('b').selectedIndex].text + ', ' + $('a').options[$('a').selectedIndex].text + ', salaire brut ' + Math.round(sal) + ' € par mois).\nSimulation : aide de l’État ' + Math.round(aide) + ' €, formation financée ' + Math.round(form) + ' €.\n\nMon nom :\nMon établissement :\nMon téléphone :\n');
  }
  ['n', 'b', 's', 'a', 'pme'].forEach(function (i) { $(i).addEventListener('input', calc); $(i).addEventListener('change', calc); });
  $('moins').addEventListener('click', function () { $('n').value = Math.max(1, (Number($('n').value) || 1) - 1); calc(); });
  $('plus').addEventListener('click', function () { $('n').value = Math.min(50, (Number($('n').value) || 0) + 1); calc(); });
  calc();
})();
