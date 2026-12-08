// Questionnaire « Quel chat est fait pour moi ? » — compare vos réponses aux profils des races (window.RACES)
(function () {
  var I = window.I18N || {};
  var form = document.getElementById('quiz'), out = document.getElementById('quiz-results');
  if (!form || !window.RACES) return;
  // Chaque réponse donne une valeur idéale (1 à 5) pour un critère, avec un poids.
  var MAP = {
    logement: { petit: { espace: [2, 2] }, moyen: { espace: [3, 1] }, grand: { espace: [5, 1] } },
    presence: { souvent_absent: { seul: [5, 3] }, parfois: { seul: [3, 1] }, toujours: { seul: [1, 2] } },
    energie:  { calme: { energie: [1, 3] }, equilibre: { energie: [3, 2] }, sportif: { energie: [5, 3] } },
    calins:   { independant: { calin: [2, 2] }, un_peu: { calin: [3, 1] }, beaucoup: { calin: [5, 3] } },
    brossage: { minimum: { entretien: [1, 3] }, hebdo: { entretien: [3, 1] }, aime: { entretien: [5, 1] } },
    enfants:  { oui: { enfants: [5, 3] }, non: {} },
    voix:     { silence: { voix: [1, 2] }, egal: {}, bavard: { voix: [4, 2] } }
  };
  function score(race, answers) {
    var tot = 0, max = 0;
    Object.keys(answers).forEach(function (q) {
      var rule = (MAP[q] || {})[answers[q]] || {};
      Object.keys(rule).forEach(function (k) {
        var ideal = rule[k][0], w = rule[k][1], v = race.scores[k];
        if (k === 'enfants') { tot += w * (v >= 4 ? 4 : v - 1); max += w * 4; return; }
        tot += w * (4 - Math.abs(v - ideal)); max += w * 4;
      });
    });
    return max ? Math.round(tot / max * 100) : 0;
  }
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var answers = {}, missing = 0;
    Object.keys(MAP).forEach(function (q) {
      var c = form.querySelector('input[name="' + q + '"]:checked');
      if (c) answers[q] = c.value; else missing++;
    });
    if (missing > 3) { out.innerHTML = '<p>' + (I.quizMore || 'Répondez à quelques questions de plus pour un résultat utile.') + '</p>'; return; }
    var ranked = window.RACES.map(function (r) { return { r: r, s: score(r, answers) }; })
      .sort(function (a, b) { return b.s - a.s; });
    out.innerHTML = '<h2>' + (I.quizTitle || 'Les races qui vous correspondent le mieux') + '</h2>';
    var box = document.createElement('div'); box.className = 'results';
    ranked.forEach(function (x, i) {
      var a = document.createElement('a'); a.className = 'result'; a.href = x.r.url; a.style.animationDelay = (i * 80) + 'ms';
      a.innerHTML = (x.r.img ? '<img src="' + x.r.img + '" alt="' + x.r.nom + '" loading="lazy">' : '<span class="ph" aria-hidden="true">🐈</span>') + '<div><strong>' + x.r.nom + '</strong><br><small>' + x.r.accroche + '</small></div><span class="pct">' + x.s + ' %</span>';
      box.appendChild(a);
    });
    out.appendChild(box);
    var note = document.createElement('p'); note.className = 'note';
    note.textContent = (I.quizNote || 'Résultat indicatif, calculé à partir des descriptions officielles des races. Chaque chat a sa propre personnalité : rencontrez-le avant de vous décider, et pensez aussi aux chats de refuge, de race ou non.');
    out.appendChild(note);
    out.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });
})();
