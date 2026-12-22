/* swipelearn.school/simulateur/ — simulateur public pour les employeurs (demande de la direction du 20/12/2026) : uniquement des montants.
   Aide à l'embauche : 5 000 € par contrat la 1re année (moins de 250 salariés, diplôme de niveau 3 ou 4).
   Formation : montant annuel OPCO de référence du diplôme choisi, fourchette selon la branche (référentiel France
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
  // [libellé, niveau bac ou moins (aide de 5 000 €), montant annuel de référence, minimum, maximum] — null : montant non relevé.
  // Référentiel France compétences du 16/10/2026. Pas d'aide pour un BTS signé à partir du 01/01/2027.
  var DIP = {
    cook: [['CAP Production et service en restaurations', 1, 7278, 5095, 9098], ['CAP Cuisine', 1, 6413, 4490, 8336], ['CAP Pâtissier', 1, 6387, 4471, 8303], ['CAP Service en hôtel-café-restaurant', 1, 6553, 4588, 7143]],
    sell: [['CAP Équipier polyvalent du commerce', 1, 5393, 4000, 7010], ['BTS Management commercial opérationnel', 0, 6789, 4753, 8825], ['BTS Négociation et relation client (NDRC)', 0, 7184, 5029, 9339]],
    care: [['CAP Accompagnant éducatif petite enfance', 1, 5867, 4107, 7627], ['Bac pro ASSP', 1, 7489, 5243, 9225], ['BTS Économie sociale familiale', 0, 8274, 5792, 10756], ['BTS SP3S', 0, 7532, 5273, 9791]],
    manage: [['Bac pro AGOrA', 1, 7139, 4998, 9280], ['BTS Gestion de la PME', 0, 6952, 4867, 9037], ['BTS Support à l’action managériale', 0, 7324, 5127, 9521], ['BTS Comptabilité et gestion', 0, 7280, 5096, 9464]],
    ia: [['BTS Services informatiques aux organisations (SLAM)', 0, 8278, 5795, 10761]],
    // Build et Drive : diplômes publiés par leurs sites au 22/12/2026 (aucun NPEC dans app/npec.json du pilote : montant selon la branche)
    build: [['Bac pro Technicien d’études du bâtiment', 1, null], ['BTS Management économique de la construction', 0, null]],
    drive: [['Bac pro Métiers de la logistique', 1, null], ['Bac pro Organisation de transport de marchandises', 1, null]]
  };
  // Diplômes utiles dans tous les secteurs (vente et accueil, administratif) : ajoutés en fin de liste là où ils manquent.
  var TOUS = [['CAP Équipier polyvalent du commerce (vente, magasin, accueil)', 1, 5393, 4000, 7010], ['Bac pro AGOrA (administratif, gestion)', 1, 7139, 4998, 9280]];
  Object.keys(DIP).forEach(function (k) {
    TOUS.forEach(function (t) {
      var cle = t[0].split(' (')[0];
      if (!DIP[k].some(function (d) { return d[0].indexOf(cle) === 0; })) DIP[k].push(t);
    });
  });
  function diplomes() {
    var l = DIP[$('e').value] || DIP.cook, h = '';
    for (var i = 0; i < l.length; i++) h += '<option value="' + i + '">' + l[i][0] + '</option>';
    $('d').innerHTML = h;
  }
  function calc() {
    var n = Math.round(borne($('n').value, 1, 50, 1)), sal = borne($('s').value, 500, 6000, 1900), dip = (DIP[$('e').value] || DIP.cook)[Number($('d').value) || 0], npec = dip[2], bac = !!dip[1];
    var pme = $('pme').checked, part = Number($('a').value), jeune = part > 0, pl = n > 1 ? ' salariés' : ' salarié';
    var aide = pme && jeune && bac ? AIDE * n : 0, form = jeune && npec ? npec * ANS * n : 0;
    var gainNet = jeune ? T * Math.min(sal, SEUIL) : 0;                       // net en plus par mois, à brut égal
    var brutMin = Math.min(sal, part * SMIC), brutEgal = sal - gainNet / (1 - T); // brut qui laisse le même net
    var ecoBrut = jeune ? Math.max(0, sal - Math.max(brutEgal, brutMin)) : 0;
    var gain1 = aide / n + ecoBrut * 12;                                      // par salarié, la 1re année
    $('r-total').textContent = eur(aide + ecoBrut * 12 * ANS * n);
    $('r-n').textContent = n + pl;
    $('r-aide').textContent = eur(aide); $('r-brut2').textContent = eur(ecoBrut * 12 * ANS * n); $('r-form').textContent = !jeune ? eur(0) : npec ? eur(form) : 'selon la branche';
    $('r-fnote').textContent = !jeune ? '' : npec ? 'Montant de référence. Selon votre branche : de ' + eur(dip[3] * ANS * n) + ' à ' + eur(dip[4] * ANS * n) + '.' : 'Le montant dépend de votre branche professionnelle : nous le chiffrons dans votre étude.';
    $('r-mois').textContent = eur(gain1 / 12);
    $('r-part').textContent = Math.round(gain1 / (sal * 12) * 100) + '\u00a0%';
    $('r-net').textContent = '≈\u00a0+\u00a0' + eur(gainNet);
    $('r-brut').textContent = '≈\u00a0' + eur(ecoBrut);
    $('r-brutnote').textContent = !jeune ? '' : ecoBrut <= 0 ? 'À cet âge, le salaire ne peut pas descendre sous le SMIC : gardez le même brut.' :
      'Brut ramené à environ ' + eur(sal - ecoBrut) + ' par mois, avec l’accord écrit du salarié.';
    $('t-h1').textContent = eur(jeune ? gain1 : 0);
    var a = $('alerte'), m = '';
    if (!jeune) m = 'À partir de 30 ans, l’apprentissage n’est ouvert que dans certains cas. Contactez-nous : il existe d’autres solutions pour ces salariés.';
    else if (!bac) m = 'Pour un BTS, l’aide de 5 000 € ne s’applique plus aux contrats signés à partir du 1er janvier 2027. L’économie de salaire brut et la formation financée restent.';
    else if (!pme) m = 'À partir de 250 salariés, l’aide de 5 000 € ne s’applique pas. La formation reste réglée par votre OPCO.';
    a.hidden = !m; a.textContent = m;
    $('mail').href = 'mailto:contact@swipeandlearn.school?subject=' + encodeURIComponent('Ma simulation apprentissage : ' + n + pl) +
      '&body=' + encodeURIComponent('Bonjour,\n\nJe souhaite une étude pour ' + n + pl + ' (' + $('e').options[$('e').selectedIndex].text + ', ' + dip[0] + ', ' + $('a').options[$('a').selectedIndex].text + ', salaire brut ' + Math.round(sal) + ' € par mois).\nSimulation : aide de l’État ' + Math.round(aide) + ' €, formation financée ' + Math.round(form) + ' €.\n\nMon nom :\nMon établissement :\nMon téléphone :\n');
  }
  $('e').addEventListener('change', function () { diplomes(); calc(); });
  ['n', 'd', 's', 'a', 'pme'].forEach(function (i) { $(i).addEventListener('input', calc); $(i).addEventListener('change', calc); });
  $('moins').addEventListener('click', function () { $('n').value = Math.max(1, (Number($('n').value) || 1) - 1); calc(); });
  $('plus').addEventListener('click', function () { $('n').value = Math.min(50, (Number($('n').value) || 0) + 1); calc(); });
  diplomes(); calc();
})();
