/* build v4 — Optima Elevator — motion layer: loader, smart scroll, hero 3D driver, cursor, frame players */
(function () {
  'use strict';
  var D = document, H = D.documentElement, W = window;
  var $ = function (s, c) { return (c || D).querySelector(s); };
  var $$ = function (s, c) { return [].slice.call((c || D).querySelectorAll(s)); };
  var clamp = function (v, a, b) { return Math.max(a, Math.min(b, v)); };
  var noop = function () {};
  var reduce = W.matchMedia('(prefers-reduced-motion:reduce)').matches;
  var fine = W.matchMedia('(hover:hover) and (pointer:fine)').matches;
  var narrow = W.matchMedia('(max-width:1020px)').matches;
  var lite = narrow || !fine || (navigator.deviceMemory && navigator.deviceMemory <= 2);

  // Soft section snap. Desktop: sections glide into place when scrolling stops near them.
  // Touch: CSS scroll-snap "proximity" (see style.css). Set to false to turn both off.
  var SNAP = true;

  // every refresh starts at the top, so the loader always hands over to the hero (no jump)
  if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
  W.scrollTo(0, 0);

  H.classList.add('js');
  if (!H.classList.contains('is-loading')) H.classList.add('is-loading');
  if (!fine) H.classList.add('touch');
  if (SNAP && fine) H.classList.add('snap');
  if (fine && !reduce) H.classList.add('has-cur');

  function boot() {
    if (!W.gsap || !W.ScrollTrigger) { // libraries missing: show page as plain HTML
      H.classList.remove('js', 'is-loading', 'has-cur', 'snap');
      var l = $('#loader'); if (l) l.remove();
      return;
    }
    gsap.registerPlugin(ScrollTrigger);
    ScrollTrigger.config({ ignoreMobileResize: true }); // phone address bar must not re-measure the page

    /* ---------- smooth scroll (mouse / trackpad only; phones keep native momentum) ---------- */
    var lenis = null;
    if (W.Lenis && fine && !reduce) {
      lenis = new Lenis({ lerp: 0.09, wheelMultiplier: 1, smoothWheel: true });
      lenis.on('scroll', ScrollTrigger.update);
      gsap.ticker.add(function (t) { lenis.raf(t * 1000); });
      gsap.ticker.lagSmoothing(0);
      lenis.stop(); // until the loader ends
    }
    var easeOut = function (t) { return 1 - Math.pow(1 - t, 4); };
    function goTo(target, opt) {
      if (lenis) lenis.scrollTo(target, opt || { duration: 1.4, easing: easeOut });
      else if (typeof target === 'number') W.scrollTo({ top: target, behavior: reduce ? 'auto' : 'smooth' });
      else target.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
    }

    /* ---------- hero 3D ---------- */
    var hero = W.OptimaHero, heroCanvas = $('#hero3d'), heroReady = false, heroTried = false;
    var wantHero = !!(hero && heroCanvas && !reduce);
    function startHero() {
      if (!wantHero || heroTried) return;
      heroTried = true;
      try {
        hero.init(heroCanvas, { lite: lite, url: 'hero.glb' }).then(function () {
          heroReady = true; H.classList.add('hero-live');
        }, function () { heroReady = true; });
      } catch (e) { heroReady = true; }
    }
    if (!wantHero) heroReady = true;

    /* ---------- LOADER (plays on every load / refresh) ---------- */
    var loader = $('#loader');
    var floors = ['G', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12'];
    var L = { v: 0 }, loaderDone = false;
    var ldNum = loader && $('.ld-num', loader), ldFloor = loader && $('.ld-floor', loader), ldBar = loader && $('.ld-bar i', loader);
    function setNum() {
      var n = Math.round(L.v * 100);
      ldNum.textContent = ('00' + n).slice(-3);
      ldFloor.textContent = floors[Math.min(12, Math.floor(L.v * 12.99))];
      ldBar.style.transform = 'scaleX(' + L.v + ')';
    }
    function endLoader() {
      if (loaderDone) return; loaderDone = true;
      var tl = gsap.timeline({ onComplete: afterLoader });
      tl.to($('.ld-core', loader), { opacity: 0, y: -24, duration: .45, ease: 'power2.in' })
        .to($('.ld-l', loader), { xPercent: -101, duration: 1.1, ease: 'expo.inOut' }, '>-.05')
        .to($('.ld-r', loader), { xPercent: 101, duration: 1.1, ease: 'expo.inOut' }, '<')
        .call(heroIntro, null, '<.25')
        .set(loader, { display: 'none' });
    }
    function afterLoader() {
      H.classList.remove('is-loading');
      if (lenis) lenis.start();
      ScrollTrigger.refresh();
      calcPts();
    }
    if (loader && !reduce) {
      gsap.set($$('.ld-door', loader), { xPercent: 0 });
      var cab = $('.ld-cab', loader);
      var intro = gsap.timeline();
      intro.to($$('.ld-w em', loader), { opacity: 1, y: 0, filter: 'blur(0px)', duration: .9, stagger: .09, ease: 'power3.out' }, .15)
           .to($('.ld-brand small', loader), { opacity: 1, duration: .8 }, .9);
      gsap.fromTo(cab, { y: 0 }, { y: -86, duration: 1.7, ease: 'sine.inOut', repeat: -1, yoyo: true });
      // progress climbs to 88% on its own; the rest waits for the 3D hero
      gsap.to(L, { v: .88, duration: 2.4, ease: 'power2.out', onUpdate: setNum });
      var minTime = false, t0 = performance.now();
      gsap.delayedCall(2.4, function () { minTime = true; check(); });
      gsap.delayedCall(.35, startHero); // let the loader paint its first frames before the heavy 3D setup
      if (hero) hero.onProgress = function (p) { if (!loaderDone) L.v = Math.max(L.v, Math.min(.88, p * .88)); };
      var check = function () {
        if (!minTime) return;
        if (heroReady || performance.now() - t0 > 9000) {
          gsap.to(L, { v: 1, duration: .6, ease: 'power2.inOut', onUpdate: setNum, onComplete: function () { gsap.delayedCall(.25, endLoader); } });
        } else gsap.delayedCall(.2, check);
      };
    } else {
      if (loader) loader.remove();
      startHero();
      H.classList.remove('is-loading');
      if (lenis) lenis.start();
      gsap.delayedCall(0, heroIntro);
    }

    /* ---------- hero intro + scroll driver ---------- */
    function heroIntro() {
      var tl = gsap.timeline({ defaults: { ease: 'power4.out' } });
      tl.to('.hero-txt .split .ln>span', { y: 0, duration: 1.2, stagger: .12 }, 0)
        .from('.hero-txt .k', { opacity: 0, y: 16, duration: .8 }, .1)
        .from('.hero-txt .lead', { opacity: 0, y: 22, duration: .9 }, .4)
        .from('.hero-txt .cta > *', { opacity: 0, y: 22, duration: .8, stagger: .1 }, .55)
        .from('.hero-txt .mini li', { opacity: 0, y: 16, duration: .7, stagger: .08 }, .75)
        .from('header#top', { yPercent: -120, opacity: 0, duration: 1, clearProps: 'transform,opacity' }, .3)
        .from('.hud-scroll', { opacity: 0, duration: 1 }, .9);
    }
    var mob = W.matchMedia('(max-width:1020px)').matches; // phones/tablets: plain scrolling, nothing pinned
    var heroSec = $('.hero');
    if (heroSec) {
      var heroTxt = $('.hero-txt'), heroEnd = $('.hero-end'), hudS = $('.hud-scroll');
      var sTO = gsap.quickSetter(heroTxt, 'opacity'), sTY = gsap.quickSetter(heroTxt, 'y', 'px');
      var sEO = gsap.quickSetter(heroEnd, 'opacity'), sEY = gsap.quickSetter(heroEnd, 'y', 'px');
      var sHO = hudS ? gsap.quickSetter(hudS, 'opacity') : noop;
      var vigEl = $('.hero-vig'), sVO = vigEl ? gsap.quickSetter(vigEl, 'opacity') : noop; // text gone: let the picture fill the screen
      ScrollTrigger.create({
        trigger: heroSec, start: 'top top', end: 'bottom bottom', scrub: true,
        onUpdate: function (s) {
          var p = s.progress, e = clamp((p - .78) / .14, 0, 1);
          if (hero) hero.progress = p;
          sTO(1 - clamp((p - .1) / .2, 0, 1)); sTY(-70 * clamp(p / .3, 0, 1));
          sEO(e); sEY(30 * (1 - e));
          sHO(1 - clamp(p / .08, 0, 1)); sVO(1 - clamp((p - .12) / .22, 0, 1));
        }
      });
    }

    /* ---------- reveals ---------- */
    $$('.split').forEach(function (el) {
      if (el.closest('.hero')) return;
      ScrollTrigger.create({
        trigger: el, start: 'top 92%', once: true,
        onEnter: function () { gsap.to($$('.ln>span', el), { y: 0, duration: 1, stagger: .09, ease: 'power4.out' }); }
      });
    });
    var rvs = $$('.rv').filter(function (e) { return !e.closest('.hero'); });
    ScrollTrigger.batch(rvs, {
      start: 'top 94%', once: true,
      onEnter: function (b) { gsap.to(b, { opacity: 1, y: 0, duration: .85, stagger: .07, ease: 'power3.out', overwrite: true }); }
    });

    if (fine && !reduce) { // parallax + image reveal: mouse devices only (clip-path scrubbing is costly on phones)
      $$('.par').forEach(function (img) {
        var amp = Math.min(parseFloat(img.getAttribute('data-s') || '.06') * 100, 5);
        gsap.fromTo(img, { yPercent: -amp }, {
          yPercent: amp, ease: 'none',
          scrollTrigger: { trigger: img.parentNode, start: 'top bottom', end: 'bottom top', scrub: true }
        });
      });
      $$('.reveal').forEach(function (el) {
        gsap.fromTo(el, { clipPath: 'inset(10% 6% 10% 6% round 28px)' }, {
          clipPath: 'inset(0% 0% 0% 0% round 28px)', ease: 'none',
          scrollTrigger: { trigger: el, start: 'top 95%', end: 'top 50%', scrub: true }
        });
      });
    }

    $$('[data-c]').forEach(function (el) {
      var end = parseFloat(el.getAttribute('data-c')), suf = el.getAttribute('data-s') || '', o = { v: 0 };
      ScrollTrigger.create({
        trigger: el, start: 'top 94%', once: true,
        onEnter: function () {
          gsap.to(o, { v: end, duration: 1.6, ease: 'power2.out', onUpdate: function () { el.textContent = Math.round(o.v) + suf; } });
        }
      });
    });

    // statement: words light up while scrolling (only the changed words are touched)
    var st = $('#st');
    if (st) {
      var words = [];
      (function wrap(node, hl) {
        [].slice.call(node.childNodes).forEach(function (n) {
          if (n.nodeType === 3) {
            var f = D.createDocumentFragment();
            n.textContent.split(/(\s+)/).forEach(function (w) {
              if (!w) return;
              if (/^\s+$/.test(w)) { f.appendChild(D.createTextNode(' ')); return; }
              var s = D.createElement('span'); s.textContent = w; if (hl) s.className = 'hl'; f.appendChild(s); words.push(s);
            });
            node.replaceChild(f, n);
          } else if (n.nodeType === 1) wrap(n, hl || n.classList.contains('hl'));
        });
      })(st, false);
      var last = 0;
      ScrollTrigger.create({
        trigger: st, start: 'top 82%', end: 'bottom 50%', scrub: true,
        onUpdate: function (s) {
          var n = Math.floor(s.progress * words.length);
          if (n === last) return;
          for (var i = Math.min(n, last); i < Math.max(n, last); i++) words[i].classList.toggle('on', i < n);
          last = n;
        }
      });
    }

    /* ---------- marquee (constant, calm) ---------- */
    var mq = $('.mq > div');
    if (mq && !reduce) {
      mq.innerHTML += mq.innerHTML;
      gsap.to(mq, { xPercent: -50, duration: 46, ease: 'none', repeat: -1 });
    }

    /* ---------- nav ---------- */
    var head = $('header#top'), lastY = 0, mn = $('#mn'), bg = $('#bg');
    var pgSet = gsap.quickSetter($('#pg'), 'scaleX');
    ScrollTrigger.create({
      start: 0, end: 'max',
      onUpdate: function (s) {
        var y = s.scroll(), d = y - lastY;
        if (Math.abs(d) > 6) { head.classList.toggle('hide', d > 0 && y > 240 && !mn.classList.contains('open')); lastY = y; }
        pgSet(s.progress);
        H.classList.toggle('past-top', y > 120);
      }
    });
    $$('main section[id]').forEach(function (sec) {
      var a = $('#mn a[data-m][href="#' + sec.id + '"]');
      if (!a) return;
      ScrollTrigger.create({
        trigger: sec, start: 'top 55%', end: 'bottom 55%',
        onToggle: function (s) { if (s.isActive) { $$('#mn a.on').forEach(function (x) { x.classList.remove('on'); }); a.classList.add('on'); } }
      });
    });
    function menu(open) {
      mn.classList.toggle('open', open); bg.setAttribute('aria-expanded', open); bg.classList.toggle('is-x', open);
      H.classList.toggle('menu-open', open);
      if (open) head.classList.remove('hide');
      if (lenis) open ? lenis.stop() : lenis.start();
    }
    bg.addEventListener('click', function () { menu(!mn.classList.contains('open')); });
    function closeDD() { $$('.dd.open').forEach(function (x) { x.classList.remove('open'); $('button', x).setAttribute('aria-expanded', 'false'); }); }
    $$('.dd > button').forEach(function (b) {
      b.addEventListener('click', function (e) {
        e.stopPropagation();
        var li = b.parentNode, o = !li.classList.contains('open');
        closeDD();
        li.classList.toggle('open', o); b.setAttribute('aria-expanded', o);
      });
    });
    D.addEventListener('click', closeDD);
    D.addEventListener('keydown', function (e) { if (e.key === 'Escape') { menu(false); closeDD(); } });
    $$('a[href^="#"]').forEach(function (a) {
      a.addEventListener('click', function (e) {
        var id = a.getAttribute('href'); if (id.length < 2) return;
        var t = id === '#home' ? 0 : $(id); if (t === null) return;
        e.preventDefault(); menu(false);
        goTo(t, id === '#home' ? undefined : (lenis ? { offset: 0, duration: 1.4, easing: easeOut } : undefined));
      });
    });

    /* ---------- smart snap (desktop): after scrolling stops near a section, glide it into place ---------- */
    var pts = [], pinned = [], idle;
    function calcPts() {
      var y = W.scrollY, vh = W.innerHeight;
      pts = $$('section.sec:not(.tight), footer').map(function (e) { return e.getBoundingClientRect().top + y; });
      pinned = [heroSec].filter(Boolean).map(function (e) { var t = e.getBoundingClientRect().top + y; return [t - 2, t + e.offsetHeight - vh]; });
    }
    function snap() {
      if (!lenis || H.classList.contains('is-loading') || H.classList.contains('menu-open') || D.hidden) return;
      var y = lenis.scroll, vh = W.innerHeight, best = null, bd = vh * .2;
      for (var i = 0; i < pinned.length; i++) if (y > pinned[i][0] && y < pinned[i][1]) return; // never fight a pinned scene
      pts.forEach(function (p) { p = Math.min(p, lenis.limit); var d = Math.abs(p - y); if (d < bd && d > 3) { bd = d; best = p; } });
      if (best !== null) lenis.scrollTo(best, { duration: .85, easing: easeOut, lock: false });
    }
    if (lenis && SNAP) {
      lenis.on('scroll', function () { clearTimeout(idle); idle = setTimeout(snap, 170); });
    }

    /* ---------- cursor + spotlight + magnetic + tilt (mouse only) ---------- */
    if (fine && !reduce) {
      var cur = $('.cur'), dot = $('.cur-d'), ring = $('.cur-r'), lab = $('.cur-r span'), spot = $('.spot');
      var m = { x: innerWidth / 2, y: innerHeight / 2 }, r = { x: m.x, y: m.y }, sp = { x: m.x, y: m.y };
      var qdx = gsap.quickSetter(dot, 'x', 'px'), qdy = gsap.quickSetter(dot, 'y', 'px');
      var qrx = gsap.quickSetter(ring, 'x', 'px'), qry = gsap.quickSetter(ring, 'y', 'px');
      var qsx = gsap.quickSetter(spot, 'x', 'px'), qsy = gsap.quickSetter(spot, 'y', 'px');
      qdx(m.x); qdy(m.y); qrx(r.x); qry(r.y); qsx(sp.x); qsy(sp.y);
      D.addEventListener('mousemove', function (e) {
        m.x = e.clientX; m.y = e.clientY;
        cur.classList.remove('is-hide');
        if (hero) { hero.pointer.x = (e.clientX / innerWidth) * 2 - 1; hero.pointer.y = (e.clientY / innerHeight) * 2 - 1; }
      }, { passive: true });
      H.addEventListener('mouseleave', function () { cur.classList.add('is-hide'); });
      D.addEventListener('mousedown', function () { gsap.to(ring, { scale: .8, duration: .2 }); });
      D.addEventListener('mouseup', function () { gsap.to(ring, { scale: 1, duration: .4, ease: 'back.out(3)' }); });
      gsap.ticker.add(function () {
        qdx(m.x); qdy(m.y);
        if (Math.abs(m.x - r.x) + Math.abs(m.y - r.y) + Math.abs(m.x - sp.x) + Math.abs(m.y - sp.y) < .4) return;
        r.x += (m.x - r.x) * .17; r.y += (m.y - r.y) * .17;
        sp.x += (m.x - sp.x) * .08; sp.y += (m.y - sp.y) * .08;
        qrx(r.x); qry(r.y); qsx(sp.x); qsy(sp.y);
      });
      D.addEventListener('mouseover', function (e) {
        var t = e.target.closest ? e.target.closest('[data-cur],a,button,summary,input,textarea') : null;
        cur.classList.remove('is-link', 'is-label');
        if (!t) return;
        var l = t.closest('[data-cur]');
        if (l) { lab.textContent = l.getAttribute('data-cur'); cur.classList.add('is-label'); } else cur.classList.add('is-link');
      });

      $$('.mag').forEach(function (el) {
        var qx = gsap.quickTo(el, 'x', { duration: .6, ease: 'elastic.out(1,.5)' }), qy = gsap.quickTo(el, 'y', { duration: .6, ease: 'elastic.out(1,.5)' });
        el.addEventListener('mousemove', function (e) {
          var b = el.getBoundingClientRect();
          qx((e.clientX - b.left - b.width / 2) * .28); qy((e.clientY - b.top - b.height / 2) * .28);
        });
        el.addEventListener('mouseleave', function () { qx(0); qy(0); });
      });

      $$('.spot-c').forEach(function (el) {
        var tilt = el.classList.contains('tilt');
        var rx = tilt && gsap.quickTo(el, 'rotationX', { duration: .5, ease: 'power3' }), ry = tilt && gsap.quickTo(el, 'rotationY', { duration: .5, ease: 'power3' });
        if (tilt) gsap.set(el, { transformPerspective: 900 });
        el.addEventListener('mousemove', function (e) {
          var b = el.getBoundingClientRect(), x = (e.clientX - b.left) / b.width, y = (e.clientY - b.top) / b.height;
          el.style.setProperty('--px', (x * 100) + '%'); el.style.setProperty('--py', (y * 100) + '%');
          if (tilt) { ry((x - .5) * 5); rx(-(y - .5) * 5); }
        });
        el.addEventListener('mouseleave', function () { if (tilt) { ry(0); rx(0); } });
      });

      // services hover preview following the cursor
      var prev = $('.prev'), rows = $('.rw');
      if (prev && rows) {
        var px = gsap.quickTo(prev, 'x', { duration: .55, ease: 'power3' }), py = gsap.quickTo(prev, 'y', { duration: .55, ease: 'power3' });
        $$('a[data-prev]', rows).forEach(function (a) {
          a.addEventListener('mouseenter', function () {
            $$('img', prev).forEach(function (i) { i.classList.toggle('on', i.getAttribute('data-k') === a.getAttribute('data-prev')); });
            gsap.to(prev, { opacity: 1, scale: 1, duration: .45, ease: 'power3.out' });
          });
        });
        rows.addEventListener('mouseleave', function () { gsap.to(prev, { opacity: 0, scale: .85, duration: .35 }); });
        rows.addEventListener('mousemove', function (e) { px(e.clientX + 28); py(e.clientY - 105); });
      }
    }

    /* ---------- frame players: product turntables + scroll sequence ---------- */
    // one sprite sheet per product / film part keeps the repo to a few flat files.
    // Sheets are decoded off the main thread, loaded when near the screen and released when far away.
    function loadSheet(src, done) {
      var im = new Image(); im.decoding = 'async'; im.src = src;
      if (im.decode) im.decode().then(function () { done(im); }, noop); else im.onload = function () { done(im); };
      return im;
    }

    // Turntables never spin on their own. Mouse: move across the card. Touch: drag sideways (with inertia).
    $$('canvas.turn').forEach(function (cv) {
      var n = parseInt(cv.getAttribute('data-n'), 10) || 16, kind = cv.getAttribute('data-kind');
      var card = cv.closest('.pc'), box = cv.parentNode, ctx = cv.getContext('2d');
      var sheet = null, loading = false, vis = false, key = '';
      var a = parseFloat(cv.getAttribute('data-a')) || 0, goal = a, v = 0, hov = false, x0 = 0, base = 0, drag = null, moved = 0, lastMove = 0;

      function draw() {
        if (!sheet) return;
        var f = ((a % n) + n) % n, i0 = Math.floor(f), fr = f - i0, i1 = (i0 + 1) % n, k = i0 + ':' + Math.round(fr * 24);
        if (k === key) return; key = k;
        var cw = sheet.naturalWidth / 4, ch = sheet.naturalHeight / Math.ceil(n / 4);
        if (cv.width !== cw) { cv.width = cw; cv.height = ch; }
        ctx.globalAlpha = 1; ctx.drawImage(sheet, (i0 % 4) * cw, ((i0 / 4) | 0) * ch, cw, ch, 0, 0, cw, ch);
        if (fr > .04) { ctx.globalAlpha = fr; ctx.drawImage(sheet, (i1 % 4) * cw, ((i1 / 4) | 0) * ch, cw, ch, 0, 0, cw, ch); ctx.globalAlpha = 1; }
        cv.classList.add('rdy');
      }
      function load() {
        if (sheet || loading) return; loading = true;
        loadSheet('turn-' + kind + '.webp', function (im) {
          loading = false; sheet = im; key = ''; draw();
          if (!vis) sheet = null; // finished after it scrolled away: keep the picture, drop the memory
        });
      }
      new IntersectionObserver(function (es) { vis = es[es.length - 1].isIntersecting; if (vis) load(); }, { rootMargin: '500px' }).observe(cv);
      new IntersectionObserver(function (es) { if (!es[es.length - 1].isIntersecting && !loading) { sheet = null; key = ''; } }, { rootMargin: '2200px' }).observe(cv);

      box.addEventListener('pointerenter', function (e) { if (e.pointerType !== 'mouse') return; hov = true; x0 = e.clientX; base = a; goal = a; });
      box.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') hov = false; });
      box.addEventListener('pointerdown', function (e) {
        if (e.pointerType === 'mouse') return;
        drag = { x: e.clientX, a: a, px: e.clientX, t: performance.now() }; v = 0; moved = 0;
        try { box.setPointerCapture(e.pointerId); } catch (x) {}
      });
      box.addEventListener('pointermove', function (e) {
        var w = box.clientWidth || 300;
        if (e.pointerType === 'mouse') { if (hov) { goal = base + ((e.clientX - x0) / w) * n; lastMove = performance.now(); } return; }
        if (!drag) return;
        var now = performance.now(), prevA = a;
        moved = Math.max(moved, Math.abs(e.clientX - drag.x));
        a = drag.a + ((e.clientX - drag.x) / w) * n * 1.1; goal = a;
        var dt = Math.max(1, now - drag.t) / 16.7; v = v * .5 + ((a - prevA) / dt) * .5;
        drag.t = now; lastMove = now;
      });
      function release() { drag = null; }
      box.addEventListener('pointerup', release); box.addEventListener('pointercancel', function () { release(); v = 0; });
      card.addEventListener('click', function (e) { if (moved > 8) { e.preventDefault(); e.stopPropagation(); } moved = 0; }, true);

      gsap.ticker.add(function (t, dt) {
        if (!vis || !sheet) return;
        var k = Math.min(dt / 16.7, 3);
        var idleMs = performance.now() - lastMove;
        if (drag) { /* finger is steering */ }
        else if (Math.abs(v) > .004) { a += v * k; goal = a; v *= Math.pow(.93, k); lastMove = performance.now(); }
        else if (hov && idleMs < 140) a += (goal - a) * (1 - Math.pow(1 - .13, k));
        else { var r = Math.round(a); if (Math.abs(r - a) > .002) a += (r - a) * (1 - Math.pow(1 - .16, k)); } // settle on a sharp frame
        draw();
      });
    });

    var sc = $('#seqc'), seqFit = noop;
    if (sc) {
      var N = 24, sctx = sc.getContext('2d'), sheets = null, sLoading = false, sVis = false, cp = 0, tp = 0, skey = '';
      var steps = $$('.seq-steps li'), cur0 = -1;
      function put(i, alpha) {
        var im = sheets && sheets[i < 12 ? 0 : 1];
        if (!im || !im.naturalWidth) return false;
        var j = i % 12, fw = im.naturalWidth / 4, fh = im.naturalHeight / 3, cw = sc.width, ch = sc.height;
        var s = Math.max(cw / fw, ch / fh), w = fw * s, h = fh * s;
        sctx.globalAlpha = alpha;
        sctx.drawImage(im, (j % 4) * fw, ((j / 4) | 0) * fh, fw, fh, (cw - w) / 2, (ch - h) / 2, w, h);
        return true;
      }
      function sdraw() {
        var f = clamp(cp, 0, 1) * (N - 1), i0 = Math.floor(f), i1 = Math.min(N - 1, i0 + 1), fr = f - i0;
        var k = i0 + ':' + Math.round(fr * 24) + ':' + sc.width;
        if (k === skey) return;
        if (!put(i0, 1)) return;
        if (fr > .04 && i1 !== i0) put(i1, fr); // blend into the next frame: no stepping
        sctx.globalAlpha = 1; skey = k; sc.classList.add('rdy');
      }
      function sfit() {
        var d = Math.min(devicePixelRatio || 1, 1.5), w = Math.round(sc.clientWidth * d) || 1280, h = Math.round(sc.clientHeight * d) || 720;
        if (w === sc.width && h === sc.height) return;
        sc.width = w; sc.height = h; skey = ''; sdraw();
      }
      function sload() {
        if (sheets || sLoading) return; sLoading = true;
        var got = 0, list = [];
        list = ['seq-a.webp', 'seq-b.webp'].map(function (src) {
          return loadSheet(src, function () { if (++got === 2) { sLoading = false; sheets = list; sfit(); skey = ''; sdraw(); } });
        });
      }
      new IntersectionObserver(function (es) { sVis = es[es.length - 1].isIntersecting; if (sVis) sload(); }, { rootMargin: '1400px' }).observe(sc);
      new IntersectionObserver(function (es) { if (!es[es.length - 1].isIntersecting && !sLoading) { sheets = null; skey = ''; } }, { rootMargin: '3600px' }).observe(sc);
      seqFit = sfit; sfit();
      if (steps[0]) steps[0].classList.add('on');
      ScrollTrigger.create(mob ? {
        trigger: sc, start: 'top 88%', end: 'bottom 12%', scrub: true, // plays while the picture crosses the screen
        onUpdate: function (s) { tp = s.progress; }
      } : {
        trigger: '.seq-steps', start: 'top 72%', end: 'bottom 38%', scrub: true,
        onUpdate: function (s) {
          tp = s.progress;
          var k = Math.min(steps.length - 1, Math.floor(tp * steps.length));
          if (k !== cur0) { steps.forEach(function (li, i) { li.classList.toggle('on', i === k); }); cur0 = k; }
        }
      });
      var tpSeen = -1, tpAt = 0;
      gsap.ticker.add(function () {
        if (!sVis || !sheets) return;
        var now = performance.now(), goal = tp;
        if (tp !== tpSeen) { tpSeen = tp; tpAt = now; }
        else if (now - tpAt > 160) goal = Math.round(tp * (N - 1)) / (N - 1); // scrolling stopped: land on a sharp frame
        cp += (goal - cp) * .14; if (Math.abs(goal - cp) < .0004) cp = goal;
        sdraw();
      });
    }

    /* ---------- finishing ---------- */
    calcPts();
    W.addEventListener('load', function () { ScrollTrigger.refresh(); calcPts(); });
    var rz, lastW = W.innerWidth;
    W.addEventListener('resize', function () { // width changes only: ignores the phone address bar
      if (W.innerWidth === lastW) return; lastW = W.innerWidth;
      clearTimeout(rz); rz = setTimeout(function () { ScrollTrigger.refresh(); calcPts(); seqFit(); }, 250);
    });
  }

  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', boot); else boot();
})();
