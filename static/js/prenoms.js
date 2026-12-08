// Générateur de prénoms pour chat
(function () {
  var I = window.I18N || {};
  var N = I.names || {
    doux:     { f: ['Câline','Plume','Douce','Mimi','Perle','Lila','Nina','Iris','Bulle','Lou','Rose','Fleur'],
                m: ['Câlin','Pompon','Doudou','Milo','Nino','Loulou','Tendre','Plume','Coton','Tino','Filou','Mimo'] },
    chic:     { f: ['Duchesse','Céleste','Victoria','Joséphine','Margot','Éléonore','Diva','Bianca','Capucine','Héloïse','Ophélie','Agathe'],
                m: ['Gatsby','Monsieur','Baron','Oscar','Gustave','Léopold','Edmond','Félix','Marquis','Arthur','Hector','Balthazar'] },
    drole:    { f: ['Patate','Cacahuète','Pipelette','Frimousse','Chipie','Zézette','Pétille','Galipette','Tartine','Crevette','Noisette','Biscotte'],
                m: ['Ronron','Patapouf','Gribouille','Moustache','Pacha','Bidule','Zigoto','Pirouette','Grizou','Croquette','Rillette','Bidou'] },
    gourmand: { f: ['Cannelle','Praline','Vanille','Meringue','Guimauve','Cookie','Myrtille','Caramelle','Muscade','Pistache','Réglisse','Madeleine'],
                m: ['Caramel','Nougat','Brioche','Macaron','Biscuit','Cookie','Moka','Crumble','Muffin','Sésame','Paprika','Pop-corn'] },
    nature:   { f: ['Sauge','Bruyère','Lune','Aurore','Brume','Ondine','Nuage','Mousse','Ambre','Luciole','Azur','Hirondelle'],
                m: ['Orage','Pin','Cèdre','Galet','Soleil','Mistral','Sorbier','Tonnerre','Comète','Silex','Flocon','Saule'] },
    mythe:    { f: ['Athéna','Freya','Isis','Bastet','Héra','Artémis','Gaïa','Pandore','Médée','Calypso','Électre','Séléné'],
                m: ['Zeus','Odin','Thor','Apollon','Hermès','Osiris','Achille','Loki','Ulysse','Hercule','Persée','Orion'] }
  };
  var COAT = I.coats || {
    noir:   ['Réglisse','Onyx','Ombre','Corbeau','Minuit','Panthère','Charbon','Velours'],
    blanc:  ['Neige','Flocon','Coton','Nuage','Perle','Ivoire','Givre','Sucre'],
    roux:   ['Caramel','Rouquin','Mandarine','Paprika','Cannelle','Abricot','Citrouille','Safran'],
    gris:   ['Cendre','Brume','Galet','Souris','Smoky','Ardoise','Fumée','Étain'],
    tigre:  ['Tigrou','Zèbre','Rayé','Sherkan','Tigrette','Lynx','Bengale','Tigre'],
    tricolore: ['Arlequin','Patchwork','Calico','Mosaïque','Confetti','Bigarrée','Caméléon','Pixel']
  };
  var LABEL = I.styles || { doux: 'Tout doux', chic: 'Chic', drole: 'Drôle', gourmand: 'Gourmand', nature: 'Nature', mythe: 'Mythologie' };

  var form = document.getElementById('name-form'), out = document.getElementById('names');
  if (!form) return;
  function val(n) { var c = form.querySelector('input[name="' + n + '"]:checked'); return c ? c.value : ''; }
  function shuffle(a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function initial() { return (document.getElementById('initiale').value || '').trim().toUpperCase().charAt(0); }
  function norm(s) { return s.normalize ? s.normalize('NFD').replace(/[̀-ͯ]/g, '').toUpperCase() : s.toUpperCase(); }

  function generate(e) {
    if (e) e.preventDefault();
    var sexe = val('sexe') || 'f', style = val('style') || 'tous', coat = val('pelage');
    var pool = [];
    Object.keys(N).forEach(function (k) {
      if (style !== 'tous' && style !== k) return;
      var src = sexe === 'les2' ? N[k].f.concat(N[k].m) : N[k][sexe];
      src.forEach(function (n) { pool.push({ n: n, t: LABEL[k] }); });
    });
    if (coat && COAT[coat]) COAT[coat].forEach(function (n) { pool.push({ n: n, t: I.byCoat || 'Selon le pelage' }); });
    var ini = initial();
    if (ini) pool = pool.filter(function (p) { return norm(p.n).charAt(0) === norm(ini); });
    var seen = {}, picks = shuffle(pool).filter(function (p) { if (seen[p.n]) return false; seen[p.n] = 1; return true; }).slice(0, 12);
    out.innerHTML = '';
    if (!picks.length) { out.innerHTML = '<p>' + (I.noName || 'Aucun prénom avec ces critères. Essayez une autre initiale ou un autre style.') + '</p>'; return; }
    picks.forEach(function (p, i) {
      var d = document.createElement('div');
      d.className = 'name'; d.style.animationDelay = (i * 45) + 'ms';
      d.innerHTML = p.n + '<small>' + p.t + '</small>';
      out.appendChild(d);
    });
    out.setAttribute('aria-busy', 'false');
  }
  form.addEventListener('submit', generate);
  generate();
})();
