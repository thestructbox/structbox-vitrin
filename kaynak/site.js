// Structbox vitrin · ev kurucu (aşama aşama 3B görüntüler), katalog süzgeci, ürün galerisi, mobil menü
(function () {
  var az = matchMedia('(prefers-reduced-motion: reduce)').matches;
  function kurucu(k) {
    var a = JSON.parse(k.dataset.asama), ekran = k.querySelector('.ekran'), r = k.querySelector('input'), ad = k.querySelector('.asama-ad'),
        oy = k.querySelector('.oynat'), son = a.length - 1, kare = [], saat = 0, yuk = false, dokundu = false, istek = son;
    kare[son] = ekran.querySelector('img');
    function goster(i) {
      var j = i;
      while (j < son && !(kare[j] && kare[j].complete && kare[j].naturalWidth)) j++;   // kare henüz inmediyse sonraki hazır kare
      istek = j; var yeni = kare[j], gec = function () { if (istek === j) kare.forEach(function (m, x) { if (m) m.classList.toggle('gorunur', x === j); }); };
      if (yeni.decode) yeni.decode().then(gec, gec); else gec();   // yeni kare çizilmeye hazır olana kadar eskisi görünür
      r.value = i; ad.textContent = a[i].ad; r.setAttribute('aria-valuetext', a[i].ad);
    }
    function yukle(bitti) {
      if (yuk) return; yuk = true; var kalan = son;
      for (var i = 0; i < son; i++) {
        var m = new Image(); m.alt = ''; m.width = 1080; m.height = 720; m.decoding = 'async'; kare[i] = m; ekran.appendChild(m);
        m.onload = m.onerror = function () { if (--kalan === 0 && bitti) bitti(); };
        m.src = '/img/ev/' + k.dataset.ev + '/' + (a[i].no < 10 ? '0' : '') + a[i].no + '.webp';
      }
    }
    function dur() { clearInterval(saat); saat = 0; oy.classList.remove('calisiyor'); oy.setAttribute('aria-label', oy.dataset.oynat); }
    function oynat() {
      yukle(); var i = +r.value >= son ? 0 : +r.value; goster(i); dur();
      oy.classList.add('calisiyor'); oy.setAttribute('aria-label', oy.dataset.dur);
      saat = setInterval(function () { i++; goster(i); if (i >= son) dur(); }, 420);
    }
    r.addEventListener('input', function () { dokundu = true; yukle(); dur(); goster(+r.value); });
    r.addEventListener('pointerdown', function () { yukle(); });
    oy.addEventListener('click', function () { dokundu = true; if (saat) dur(); else oynat(); });
    k.basla = function () { yukle(function () { if (k.dataset.oto && !az && !dokundu && !document.hidden) oynat(); }); };
    if ('IntersectionObserver' in window) {
      var g = new IntersectionObserver(function (l) { if (l[0].isIntersecting) { g.disconnect(); if (document.readyState === 'complete') k.basla(); else addEventListener('load', k.basla); } }, {rootMargin: '100px'});
      g.observe(k);
    }
  }
  document.querySelectorAll('.kurucu').forEach(kurucu);
  document.querySelectorAll('.ev-sec').forEach(function (s) {
    s.addEventListener('click', function (o) {
      var b = o.target.closest('button'); if (!b) return;
      s.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
      s.parentNode.querySelectorAll('.kurucu').forEach(function (k) { k.hidden = k.dataset.ev !== b.dataset.ev; });
    });
  });
  // katalog: zorluğa göre süz, boş kalan başlığı gizle
  var f = document.getElementById('filtre');
  if (f) f.addEventListener('click', function (o) {
    var b = o.target.closest('button'); if (!b) return;
    f.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
    document.querySelectorAll('.kat-bolum').forEach(function (s) {
      var var_ = 0;
      s.querySelectorAll('[data-zor]').forEach(function (c) { var g = b.dataset.f === '*' || c.dataset.zor === b.dataset.f; c.hidden = !g; if (g) var_++; });
      s.hidden = !var_;
    });
  });
  var eski = document.body.dataset.eski && JSON.parse(document.body.dataset.eski)[location.hash.slice(1)];
  if (eski && document.getElementById(eski)) document.getElementById(eski).scrollIntoView();
  // ürün galerisi
  var gb = document.getElementById('gbuyuk'), gk = document.getElementById('gkucuk');
  if (gk) gk.addEventListener('click', function (o) {
    var x = o.target.closest('button'); if (!x) return; gb.src = x.dataset.src;
    gk.querySelectorAll('button').forEach(function (y) { y.classList.toggle('aktif', y === x); });
  });
  var mb = document.querySelector('.ac');
  if (mb) mb.addEventListener('click', function () { mb.setAttribute('aria-expanded', document.getElementById('menu').classList.toggle('acik')); });
  // tanıtım videosu: YouTube yalnız oynatınca yüklenir
  document.querySelectorAll('.video-ac').forEach(function (va) {
    va.addEventListener('click', function (o) {
      if (o.ctrlKey || o.metaKey || o.shiftKey) return;
      o.preventDefault();
      var f = document.createElement('iframe'), ad = 'video-oynat/' + (va.dataset.olay || 'tanitim');
      f.src = 'https://www.youtube-nocookie.com/embed/' + va.dataset.yt + '?autoplay=1&rel=0&playsinline=1';
      f.title = va.dataset.baslik; f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen'; f.allowFullscreen = true;
      f.referrerPolicy = 'strict-origin-when-cross-origin';
      va.replaceWith(f); f.focus();
      if (window.goatcounter && goatcounter.count) goatcounter.count({path: ad, title: ad, event: true});
    });
  });
  // sayaç olayları: satın alma ve 3B düğmeleri (sayaç kapalıysa hiçbir şey yapmaz)
  document.addEventListener('click', function (o) {
    var a = o.target.closest('a[href]'); if (!a || !window.goatcounter || !goatcounter.count) return;
    var h = a.href, sayfa = location.pathname.split('/').pop() || 'ana-sayfa', ad = '', m;
    if (/etsy\.com/.test(h)) ad = 'etsy-tikla/' + sayfa;
    else if ((m = h.match(/\/3b\/(ev\d+)\//))) ad = '3b-ac/' + m[1] + '/' + sayfa;
    if (ad) goatcounter.count({path: ad, title: ad, event: true});
  });
})();
