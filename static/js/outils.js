// Outils interactifs : âge, plantes, comparateur, checklist, recherche. Données : window.DATA
(function () {
  var I = window.I18N || {};
  var D = window.DATA || {};
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function norm(s) { return String(s).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, ''); }

  // Âge chat → humain (tableau International Cat Care)
  var ageForm = document.getElementById('age-form');
  if (ageForm) {
    var out = document.getElementById('age-out');
    function human(months) {
      var pts = D.age.mois.map(function (p) { return [p[0], p[1]]; }).concat(D.age.ans.map(function (p) { return [p[0] * 12, p[1]]; }));
      if (months <= pts[0][0]) return pts[0][1];
      for (var i = 1; i < pts.length; i++) {
        if (months <= pts[i][0]) {
          var a = pts[i - 1], b = pts[i];
          return Math.round(a[1] + (b[1] - a[1]) * (months - a[0]) / (b[0] - a[0]));
        }
      }
      var last = pts[pts.length - 1];
      return Math.round(last[1] + (months - last[0]) / 12 * 4);
    }
    function stage(m) { return D.age.stades.filter(function (s) { return m >= s.de && m <= s.a; })[0] || D.age.stades[D.age.stades.length - 1]; }
    function run(e) {
      if (e) e.preventDefault();
      var y = parseInt(document.getElementById('ans').value || '0', 10), mo = parseInt(document.getElementById('mois').value || '0', 10);
      var m = Math.max(0, y * 12 + mo);
      if (!m) { out.innerHTML = '<p class="note">' + (I.ageNeed || 'Indiquez l’âge de votre chat.') + '</p>'; return; }
      var h = human(m), st = stage(m);
      out.innerHTML = '<div class="big-result"><span class="n">' + h + ' ' + (I.years || 'ans') + '</span><p style="margin:8px 0 0;font-size:1.1rem">' + (I.ageHuman || 'en âge humain, environ. Stade de vie :') + ' <strong>' + esc(st.nom) + '</strong>.</p><p style="margin:6px 0 0">' + esc(st.txt) + '</p></div>';
      document.querySelectorAll('#age-table tr[data-m]').forEach(function (tr) {
        tr.classList.toggle('on', Math.abs(+tr.dataset.m - m) < 1 || (+tr.dataset.m <= m && +tr.dataset.next > m));
      });
    }
    ageForm.addEventListener('submit', run);
    ageForm.addEventListener('input', run);
    run();
  }

  // Plantes toxiques
  var pf = document.getElementById('plant-q');
  if (pf) {
    var list = document.getElementById('plant-list'), filt = 'tous';
    var LBL = I.plantLbl || { danger: '⚠️ Très dangereux', toxique: 'Toxique', ok: 'Non toxique' };
    function draw() {
      var q = norm(pf.value.trim());
      var items = D.plantes.filter(function (p) {
        return (filt === 'tous' || (filt === 'toxique' ? p.statut !== 'ok' : p.statut === 'ok')) && (!q || norm(p.nom + ' ' + p.alias).indexOf(q) > -1);
      });
      list.innerHTML = items.length ? items.map(function (p) {
        return '<div class="plant ' + p.statut + '"><span class="tag">' + LBL[p.statut] + '</span><div><strong>' + esc(p.nom) + '</strong>' + (p.alias ? '<small>' + esc(p.alias) + '</small>' : '') + (p.note ? '<p style="margin:6px 0 0">' + esc(p.note) + '</p>' : '') + '</div></div>';
      }).join('') : '<p class="note">' + (I.plantNone || 'Cette plante n’est pas dans notre liste. Ne prenez pas de risque : vérifiez sur la liste complète de l’ASPCA ou demandez à votre vétérinaire.') + '</p>';
    }
    pf.addEventListener('input', draw);
    document.querySelectorAll('[data-pf]').forEach(function (b) {
      b.addEventListener('click', function () { filt = b.dataset.pf; document.querySelectorAll('[data-pf]').forEach(function (x) { x.classList.toggle('on', x === b); }); draw(); });
    });
    draw();
  }

  // Comparateur de races
  var cmp = document.getElementById('cmp');
  if (cmp) {
    var sels = document.querySelectorAll('.cmp-sel select');
    var ROWS = I.cmpRows || [['Photo', 'img'], ['En bref', 'accroche'], ['Gabarit', 'gabarit'], ['Poids femelle', 'poids_f'], ['Poids mâle', 'poids_m'], ['Espérance de vie', 'esperance'], ['Pelage', 'pelage'], ['Entretien', 'entretien']];
    var SC = I.cmpScores || [['Énergie', 'energie'], ['Câlins', 'calin'], ['Entretien du pelage', 'entretien'], ['Bavardage', 'voix'], ['Avec les enfants', 'enfants'], ['Supporte la solitude', 'seul']];
    function dots(n) { return '<span class="dots5" aria-label="' + n + ' ' + (I.of5 || 'sur 5') + '">' + '●'.repeat(n) + '<span style="opacity:.25">' + '●'.repeat(5 - n) + '</span></span>'; }
    function drawCmp() {
      var chosen = Array.prototype.map.call(sels, function (s) { return D.races.filter(function (r) { return r.slug === s.value; })[0]; }).filter(Boolean);
      var h = '<thead><tr><th></th>' + chosen.map(function (r) { return '<th><a href="' + r.url + '" style="color:#fff">' + esc(r.nom) + '</a></th>'; }).join('') + '</tr></thead><tbody>';
      ROWS.forEach(function (row) {
        h += '<tr><th>' + row[0] + '</th>' + chosen.map(function (r) {
          if (row[1] === 'img') return '<td>' + (r.img ? '<img src="' + r.img + '" alt="' + esc(r.nom) + '" loading="lazy">' : '<span style="font-size:2rem">🐈</span>') + '</td>';
          return '<td>' + esc(r[row[1]]) + '</td>';
        }).join('') + '</tr>';
      });
      SC.forEach(function (row) { h += '<tr><th>' + row[0] + '</th>' + chosen.map(function (r) { return '<td>' + dots(r.scores[row[1]]) + '</td>'; }).join('') + '</tr>'; });
      cmp.innerHTML = h + '</tbody>';
    }
    sels.forEach(function (s) { s.addEventListener('change', drawCmp); });
    drawCmp();
  }

  // Checklist d'adoption (cases mémorisées dans ce navigateur)
  var cl = document.getElementById('checklist');
  if (cl) {
    var boxes = cl.querySelectorAll('input[type=checkbox]'), meter = document.querySelector('.meter div'), cnt = document.getElementById('cl-count');
    var saved = {}; try { saved = JSON.parse(localStorage.getItem('jc-checklist') || '{}'); } catch (e) {}
    function upd() {
      var n = 0; boxes.forEach(function (b) { if (b.checked) n++; });
      meter.style.width = (n / boxes.length * 100) + '%'; cnt.textContent = n + ' / ' + boxes.length;
    }
    boxes.forEach(function (b) {
      b.checked = !!saved[b.id];
      b.addEventListener('change', function () { saved[b.id] = b.checked; try { localStorage.setItem('jc-checklist', JSON.stringify(saved)); } catch (e) {} upd(); });
    });
    var reset = document.getElementById('cl-reset');
    if (reset) reset.addEventListener('click', function () { boxes.forEach(function (b) { b.checked = false; saved[b.id] = false; }); try { localStorage.removeItem('jc-checklist'); } catch (e) {} upd(); });
    upd();
  }

  // Recherche dans le site
  var sq = document.getElementById('search-q');
  if (sq && D.index) {
    var res = document.getElementById('search-res');
    function find() {
      var q = norm(sq.value.trim());
      if (q.length < 2) { res.innerHTML = '<p class="note">' + (I.searchShort || 'Tapez au moins 2 lettres : litière, griffer, Maine Coon, lys…') + '</p>'; return; }
      var words = q.split(/\s+/);
      var hits = D.index.map(function (it) {
        var t = norm(it.t), b = norm(it.b), s = 0;
        words.forEach(function (w) { if (t.indexOf(w) > -1) s += 5; if (b.indexOf(w) > -1) s += 1; });
        return { it: it, s: s };
      }).filter(function (x) { return x.s > 0; }).sort(function (a, b) { return b.s - a.s; }).slice(0, 15);
      res.innerHTML = hits.length ? hits.map(function (x) {
        return '<a href="' + x.it.u + '"><span class="type">' + esc(x.it.k) + '</span><strong>' + esc(x.it.t) + '</strong><small>' + esc(x.it.d) + '</small></a>';
      }).join('') : '<p class="note">' + (I.searchNone || 'Aucun résultat. Essayez un autre mot, ou parcourez') + ' <a href="' + (D.journalUrl || '#') + '">' + (I.theJournal || 'le Journal') + '</a>.</p>';
    }
    sq.addEventListener('input', find);
    var p = new URLSearchParams(location.search).get('q'); if (p) sq.value = p;
    find();
  }
})();
