/* swipelearn.school/agence/ — simulateur du responsable d'agence (direction, 20/12/2026) : ce que représentent les apprentis
   placés, selon le diplôme. Part du responsable : 25 % des sommes versées par l'OPCO au centre, au même rythme (40, 30, 20, 10 %
   par an) ; part formateur en plus (25 %) s'il fait la classe de ses apprentis. Montants annuels de référence : référentiel
   France compétences du 16/10/2026 (mêmes valeurs que le simulateur employeur). Objectifs, jamais des revenus garantis.
   Page non référencée (noindex), partagée par lien. Aucun envoi de données. */
(function () {
  'use strict';
  var D = document, $ = function (i) { return D.getElementById(i); }, PART = 0.25, CLASSE = 0.25;
  var DIP = {
    cook: [['CAP Production et service en restaurations', 7278], ['CAP Cuisine', 6413], ['CAP Pâtissier', 6387], ['CAP Service en hôtel-café-restaurant', 6553]],
    sell: [['CAP Équipier polyvalent du commerce', 5393], ['BTS Management commercial opérationnel', 6789], ['BTS Négociation et relation client (NDRC)', 7184]],
    care: [['CAP Accompagnant éducatif petite enfance', 5867], ['Bac pro ASSP', 7489], ['BTS Économie sociale familiale', 8274], ['BTS SP3S', 7532]],
    manage: [['Bac pro AGOrA', 7139], ['BTS Gestion de la PME', 6952], ['BTS Support à l’action managériale', 7324], ['BTS Comptabilité et gestion', 7280]],
    ia: [['BTS Services informatiques aux organisations (SLAM)', 8278]]
  };
  function eur(x) { return Math.round(x).toLocaleString('fr-FR').replace(/[\u202f\u00a0 ]/g, '\u00a0') + '\u00a0€'; }
  function borne(v, a, b, d) { v = Number(v); return isFinite(v) ? Math.min(b, Math.max(a, v)) : d; }
  function diplomes() { var l = DIP[$('e').value] || DIP.cook, h = ''; for (var i = 0; i < l.length; i++) h += '<option value="' + i + '">' + l[i][0] + '</option>'; $('d').innerHTML = h; }
  function calc() {
    var n = Math.round(borne($('n').value, 1, 200, 10)), dip = (DIP[$('e').value] || DIP.cook)[Number($('d').value) || 0], ans = Number($('a').value) || 2, cl = $('cl').checked;
    var taux = PART + (cl ? CLASSE : 0), an = dip[1] * taux * n, total = an * ans, pl = n > 1 ? ' apprentis' : ' apprenti', ent = Math.ceil(n / 5);
    $('r-total').textContent = eur(total); $('t-h1').textContent = eur(total);
    $('r-n').textContent = n + pl; $('r-ent').textContent = ent + (ent > 1 ? ' entreprises' : ' entreprise');
    $('r-1').textContent = eur(an * 0.4); $('r-an').textContent = eur(an); $('r-app').textContent = eur(dip[1] * taux * ans);
    $('l-cl').style.display = cl ? '' : 'none'; $('r-cl').textContent = eur(dip[1] * CLASSE * n * ans);
    [0.4, 0.3, 0.2, 0.1].forEach(function (p, i) { $('e-' + (i + 1)).textContent = eur(an * p); });
    var a = $('alerte'), m = n >= 6 ? 'À partir de 6 apprentis en contrat, un CDI de responsable d’agence peut vous être proposé : parlez-en à la direction.' : '';
    a.hidden = !m; a.textContent = m;
    $('mail').href = 'mailto:contact@swipeandlearn.school?subject=' + encodeURIComponent('Responsable d’agence : ma simulation') +
      '&body=' + encodeURIComponent('Bonjour,\n\nMa simulation : ' + n + pl + ' en ' + dip[0] + ', contrats de ' + ans + (ans > 1 ? ' ans' : ' an') + (cl ? ', classe assurée par moi' : '') + '.\nPart estimée : ' + Math.round(total) + ' € sur la durée des contrats.\n\nMon nom :\nMa ville :\nMon téléphone :\n');
  }
  $('e').addEventListener('change', function () { diplomes(); calc(); });
  ['n', 'd', 'a', 'cl'].forEach(function (i) { $(i).addEventListener('input', calc); $(i).addEventListener('change', calc); });
  $('moins').addEventListener('click', function () { $('n').value = Math.max(1, (Number($('n').value) || 1) - 1); calc(); });
  $('plus').addEventListener('click', function () { $('n').value = Math.min(200, (Number($('n').value) || 0) + 1); calc(); });
  diplomes(); calc();
})();
