// Journal Chatisimo — interactions communes (menu, défilements, galeries, zoom, apparitions)
(function () {
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Menu mobile
  var btn = document.querySelector('.menu-btn'), nav = document.querySelector('.nav');
  if (btn && nav) btn.addEventListener('click', function () {
    var open = nav.classList.toggle('open');
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  });

  // Apparition au défilement
  var els = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) {
          e.target.classList.add('in');
          e.target.querySelectorAll('.bar-fill').forEach(function (b) { b.style.width = b.dataset.w; });
          io.unobserve(e.target);
        }
      });
    }, { threshold: .12 });
    els.forEach(function (el) { io.observe(el); });
  } else {
    els.forEach(function (el) { el.classList.add('in'); });
  }
  document.querySelectorAll('.bar-fill').forEach(function (b) {
    if (reduce || !('IntersectionObserver' in window)) b.style.width = b.dataset.w;
  });

  // Diaporama en fondu (héros)
  document.querySelectorAll('[data-fader]').forEach(function (box) {
    var imgs = box.querySelectorAll('.fade'), cap = box.querySelector('[data-fader-cap]'), i = 0;
    if (!imgs.length) return;
    imgs[0].classList.add('active');
    function show(n) {
      imgs[i].classList.remove('active'); i = n % imgs.length; imgs[i].classList.add('active');
      if (cap) { cap.textContent = imgs[i].dataset.name || ''; cap.href = imgs[i].dataset.href || '#'; }
    }
    if (!reduce && imgs.length > 1) setInterval(function () { show(i + 1); }, 4500);
  });

  // Bandes défilantes horizontales
  document.querySelectorAll('[data-strip]').forEach(function (wrap) {
    var strip = wrap.querySelector('.strip');
    wrap.querySelectorAll('[data-dir]').forEach(function (b) {
      b.addEventListener('click', function () {
        strip.scrollBy({ left: (b.dataset.dir === 'next' ? 1 : -1) * strip.clientWidth * .8, behavior: 'smooth' });
      });
    });
  });

  // Galeries défilantes
  document.querySelectorAll('.gallery').forEach(function (g) {
    var track = g.querySelector('.track'), figs = g.querySelectorAll('figure'), dots = g.querySelector('.dots');
    if (!track || figs.length < 2) { if (g.querySelector('.g-prev')) { g.querySelector('.g-prev').hidden = true; g.querySelector('.g-next').hidden = true; } return; }
    figs.forEach(function (f, n) {
      var d = document.createElement('button');
      d.type = 'button'; d.setAttribute('aria-label', 'Photo ' + (n + 1));
      d.addEventListener('click', function () { go(n); });
      dots.appendChild(d);
    });
    function cur() { return Math.round(track.scrollLeft / track.clientWidth); }
    function go(n) { n = (n + figs.length) % figs.length; track.scrollTo({ left: n * track.clientWidth, behavior: reduce ? 'auto' : 'smooth' }); }
    function mark() { var c = cur(); dots.querySelectorAll('button').forEach(function (d, n) { d.classList.toggle('on', n === c); }); }
    g.querySelector('.g-prev').addEventListener('click', function () { go(cur() - 1); });
    g.querySelector('.g-next').addEventListener('click', function () { go(cur() + 1); });
    track.addEventListener('scroll', function () { window.requestAnimationFrame(mark); });
    mark();
  });

  // Visionneuse avec zoom
  var zoomables = Array.prototype.slice.call(document.querySelectorAll('[data-zoom]'));
  if (!zoomables.length) return;
  var lb = document.createElement('div');
  lb.className = 'lightbox'; lb.setAttribute('role', 'dialog'); lb.setAttribute('aria-modal', 'true'); lb.setAttribute('aria-label', 'Photo agrandie');
  lb.innerHTML = '<div class="stage"><img alt=""></div>' +
    '<button class="round lb-close" type="button" aria-label="' + ((window.I18N||{}).close || 'Fermer') + '">✕</button>' +
    '<button class="round lb-prev" type="button" aria-label="' + ((window.I18N||{}).prev || 'Photo précédente') + '">←</button>' +
    '<button class="round lb-next" type="button" aria-label="' + ((window.I18N||{}).next || 'Photo suivante') + '">→</button>' +
    '<p class="lb-cap"></p>';
  document.body.appendChild(lb);
  var img = lb.querySelector('img'), stage = lb.querySelector('.stage'), cap = lb.querySelector('.lb-cap');
  var idx = 0, zoomed = false, lastFocus = null;
  function group(el) { var g = el.dataset.zoom || 'x'; return zoomables.filter(function (z) { return (z.dataset.zoom || 'x') === g; }); }
  var list = [];
  function render() {
    var el = list[idx], src = el.dataset.full || (el.querySelector('img') || el).currentSrc || (el.querySelector('img') || el).src;
    img.src = src; img.alt = (el.querySelector('img') || el).alt || '';
    cap.textContent = el.dataset.caption || img.alt;
    unzoom();
    lb.querySelector('.lb-prev').hidden = lb.querySelector('.lb-next').hidden = list.length < 2;
  }
  function open(el) {
    lastFocus = document.activeElement; list = group(el); idx = list.indexOf(el);
    render(); lb.classList.add('open'); document.body.style.overflow = 'hidden';
    lb.querySelector('.lb-close').focus();
  }
  function close() { lb.classList.remove('open'); document.body.style.overflow = ''; if (lastFocus) lastFocus.focus(); }
  function unzoom() { zoomed = false; lb.classList.remove('zoomed'); img.style.transform = ''; }
  stage.addEventListener('click', function (e) {
    if (e.target !== img) { close(); return; }
    if (zoomed) { unzoom(); return; }
    var r = img.getBoundingClientRect();
    img.style.transformOrigin = ((e.clientX - r.left) / r.width * 100) + '% ' + ((e.clientY - r.top) / r.height * 100) + '%';
    img.style.transform = 'scale(2.2)'; zoomed = true; lb.classList.add('zoomed');
  });
  stage.addEventListener('mousemove', function (e) {
    if (!zoomed) return;
    var r = stage.getBoundingClientRect();
    img.style.transformOrigin = ((e.clientX - r.left) / r.width * 100) + '% ' + ((e.clientY - r.top) / r.height * 100) + '%';
  });
  lb.querySelector('.lb-close').addEventListener('click', close);
  lb.querySelector('.lb-prev').addEventListener('click', function () { idx = (idx - 1 + list.length) % list.length; render(); });
  lb.querySelector('.lb-next').addEventListener('click', function () { idx = (idx + 1) % list.length; render(); });
  document.addEventListener('keydown', function (e) {
    if (!lb.classList.contains('open')) return;
    if (e.key === 'Escape') close();
    if (e.key === 'ArrowLeft' && list.length > 1) { idx = (idx - 1 + list.length) % list.length; render(); }
    if (e.key === 'ArrowRight' && list.length > 1) { idx = (idx + 1) % list.length; render(); }
  });
  zoomables.forEach(function (el) {
    el.setAttribute('tabindex', '0'); el.setAttribute('role', 'button');
    if (!el.getAttribute('aria-label')) el.setAttribute('aria-label', 'Agrandir la photo');
    el.addEventListener('click', function () { open(el); });
    el.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(el); } });
  });
})();

// Barre de lecture (articles)
(function () {
  var bar = document.querySelector('.progress');
  if (!bar) return;
  window.addEventListener('scroll', function () {
    var h = document.documentElement, max = h.scrollHeight - h.clientHeight;
    bar.style.width = (max > 0 ? h.scrollTop / max * 100 : 0) + '%';
  }, { passive: true });
})();

// Encart « La lettre du chat » : apparaît une fois après lecture, se ferme en un clic
(function () {
  var box = document.querySelector('.slidein');
  function seen() { try { return localStorage.getItem('jc-letter') === '1'; } catch (e) { return false; } }
  function remember() { try { localStorage.setItem('jc-letter', '1'); } catch (e) {} }
  document.querySelectorAll('form[data-letter]').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      var action = f.getAttribute('data-letter');
      if (!action) {
        e.preventDefault();
        f.innerHTML = '<p class="ok">' + ((window.I18N||{}).letterOk || 'Merci ! La lettre du chat arrive très bientôt : votre inscription sera activée au lancement.') + '</p>';
      }
      remember();
    });
  });
  if (!box || seen()) return;
  var shown = false;
  function show() { if (shown) return; shown = true; box.classList.add('show'); box.setAttribute('aria-hidden', 'false'); }
  setTimeout(show, 25000);
  window.addEventListener('scroll', function () {
    var h = document.documentElement;
    if (h.scrollTop / (h.scrollHeight - h.clientHeight) > .55) show();
  }, { passive: true });
  box.querySelector('.x').addEventListener('click', function () { box.classList.remove('show'); box.setAttribute('aria-hidden', 'true'); remember(); });
})();
