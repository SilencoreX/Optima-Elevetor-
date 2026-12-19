/* Optima Elevator — motion layer: loader, smooth scroll, hero 3D driver, cursor, scroll effects */
(function () {
  'use strict';
  var D = document, H = D.documentElement, W = window;
  var $ = function (s, c) { return (c || D).querySelector(s); };
  var $$ = function (s, c) { return [].slice.call((c || D).querySelectorAll(s)); };
  var clamp = function (v, a, b) { return Math.max(a, Math.min(b, v)); };
  var reduce = W.matchMedia('(prefers-reduced-motion:reduce)').matches;
  var fine = W.matchMedia('(hover:hover) and (pointer:fine)').matches;
  var narrow = W.matchMedia('(max-width:1020px)').matches;
  var lite = narrow || (navigator.deviceMemory && navigator.deviceMemory <= 2);

  H.classList.add('js');
  if (!H.classList.contains('is-loading')) H.classList.add('is-loading');
  if (fine && !reduce) H.classList.add('has-cur');

  function boot() {
    if (!W.gsap || !W.ScrollTrigger) { // libraries missing: show page as plain HTML
      H.classList.remove('js', 'is-loading', 'has-cur');
      var l = $('#loader'); if (l) l.remove();
      return;
    }
    gsap.registerPlugin(ScrollTrigger);
    var lenis = null;

    /* ---------- smooth scroll ---------- */
    if (W.Lenis && !reduce) {
      lenis = new Lenis({ lerp: 0.085, wheelMultiplier: 0.95, smoothWheel: true });
      lenis.on('scroll', ScrollTrigger.update);
      gsap.ticker.add(function (t) { lenis.raf(t * 1000); });
      gsap.ticker.lagSmoothing(0);
      lenis.stop(); // until the loader ends
    }
    function goTo(target, opt) {
      if (lenis) lenis.scrollTo(target, opt || { duration: 1.6, easing: function (t) { return 1 - Math.pow(1 - t, 4); } });
      else if (typeof target === 'number') W.scrollTo(0, target);
      else target.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth' });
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
    function setNum() {
      var n = Math.round(L.v * 100);
      $('.ld-num', loader).textContent = ('00' + n).slice(-3);
      $('.ld-floor', loader).textContent = floors[Math.min(12, Math.floor(L.v * 12.99))];
      gsap.set($('.ld-bar i', loader), { scaleX: L.v, transformOrigin: '0 50%' });
    }
    function endLoader() {
      if (loaderDone) return; loaderDone = true;
      var tl = gsap.timeline({ onComplete: afterLoader });
      tl.to($('.ld-core', loader), { opacity: 0, y: -30, duration: .5, ease: 'power2.in' })
        .to($('.ld-l', loader), { xPercent: -101, duration: 1.15, ease: 'expo.inOut' }, '>-.05')
        .to($('.ld-r', loader), { xPercent: 101, duration: 1.15, ease: 'expo.inOut' }, '<')
        .call(heroIntro, null, '<.25')
        .set(loader, { display: 'none' });
    }
    function afterLoader() {
      H.classList.remove('is-loading');
      if (lenis) lenis.start();
      ScrollTrigger.refresh();
    }
    if (loader && !reduce) {
      gsap.set($$('.ld-door', loader), { xPercent: 0 });
      var cab = $('.ld-cab', loader);
      var intro = gsap.timeline();
      intro.to($$('.ld-w em', loader), { opacity: 1, y: 0, filter: 'blur(0px)', duration: .9, stagger: .09, ease: 'power3.out' }, .15)
           .to($('.ld-brand small', loader), { opacity: 1, duration: .8 }, .9);
      gsap.fromTo(cab, { y: 0 }, { y: -86, duration: 1.7, ease: 'sine.inOut', repeat: -1, yoyo: true });
      // fake-but-honest progress: climbs to 88% on its own, the rest waits for the 3D hero
      gsap.to(L, { v: .88, duration: 2.4, ease: 'power2.out', onUpdate: setNum });
      var minTime = false, t0 = performance.now();
      gsap.delayedCall(2.6, function () { minTime = true; check(); });
      startHero();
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
      tl.to('.hero-txt .split .ln>span', { y: 0, duration: 1.25, stagger: .13 }, 0)
        .from('.hero-txt .k', { opacity: 0, y: 20, duration: .8 }, .1)
        .from('.hero-txt .lead', { opacity: 0, y: 26, duration: .9 }, .45)
        .from('.hero-txt .cta > *', { opacity: 0, y: 26, duration: .8, stagger: .1 }, .6)
        .from('.hero-txt .mini li', { opacity: 0, y: 20, duration: .7, stagger: .08 }, .8)
        .from('header#top', { yPercent: -120, opacity: 0, duration: 1 }, .3)
        .from('.wa', { scale: 0, duration: .7, ease: 'back.out(2)' }, 1.1)
        .from('.hud-fl,.hud-tag,.hud-scroll', { opacity: 0, duration: 1 }, .9);
    }
    // hero lines must not be handled by the generic split reveal
    var hudFloor = $('#hudFloor');
    var heroSec = $('.hero');
    if (heroSec) {
      ScrollTrigger.create({
        trigger: heroSec, start: 'top top', end: 'bottom bottom', scrub: true,
        onUpdate: function (s) {
          var p = s.progress;
          if (hero) hero.progress = p;
          gsap.set('.hero-txt', { opacity: 1 - clamp((p - .1) / .2, 0, 1), y: -70 * clamp(p / .3, 0, 1) });
          gsap.set('.hero-end', { opacity: clamp((p - .78) / .14, 0, 1), y: 30 * (1 - clamp((p - .78) / .14, 0, 1)) });
          gsap.set('.hud-scroll,.hud-tag', { opacity: 1 - clamp(p / .08, 0, 1) });
          if (hudFloor) hudFloor.textContent = String(1 + Math.round(p * 11));
        }
      });
    }

    /* ---------- generic reveals ---------- */
    $$('.split').forEach(function (el) {
      if (el.closest('.hero')) return;
      ScrollTrigger.create({
        trigger: el, start: 'top 86%', once: true,
        onEnter: function () { gsap.to($$('.ln>span', el), { y: 0, duration: 1.1, stagger: .1, ease: 'power4.out' }); }
      });
    });
    var rvs = $$('.rv').filter(function (e) { return !e.closest('.hero'); });
    ScrollTrigger.batch(rvs, {
      start: 'top 90%', once: true,
      onEnter: function (b) { gsap.to(b, { opacity: 1, y: 0, duration: 1, stagger: .09, ease: 'power3.out', overwrite: true }); }
    });
    if (!rvs.length) ScrollTrigger.refresh();

    $$('.par').forEach(function (img) {
      var amp = Math.min(parseFloat(img.getAttribute('data-s') || '.06') * 100, 5);
      gsap.fromTo(img, { yPercent: -amp }, {
        yPercent: amp, ease: 'none',
        scrollTrigger: { trigger: img.parentNode, start: 'top bottom', end: 'bottom top', scrub: true }
      });
    });
    $$('.reveal').forEach(function (el) {
      gsap.fromTo(el, { clipPath: 'inset(14% 8% 14% 8% round 32px)' }, {
        clipPath: 'inset(0% 0% 0% 0% round 32px)', ease: 'none',
        scrollTrigger: { trigger: el, start: 'top 95%', end: 'top 45%', scrub: true }
      });
    });

    $$('[data-c]').forEach(function (el) {
      var end = parseFloat(el.getAttribute('data-c')), suf = el.getAttribute('data-s') || '', o = { v: 0 };
      ScrollTrigger.create({
        trigger: el, start: 'top 92%', once: true,
        onEnter: function () {
          gsap.to(o, { v: end, duration: 1.8, ease: 'power2.out', onUpdate: function () { el.textContent = Math.round(o.v) + suf; } });
        }
      });
    });

    // statement: words light up while scrolling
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
      var last = -1;
      ScrollTrigger.create({
        trigger: st, start: 'top 80%', end: 'bottom 42%', scrub: true,
        onUpdate: function (s) {
          var n = Math.floor(s.progress * words.length);
          if (n === last) return; last = n;
          words.forEach(function (w, i) { w.classList.toggle('on', i < n); });
        }
      });
    }

    /* ---------- marquee ---------- */
    var mq = $('.mq > div'), mqT;
    if (mq && !reduce) {
      mq.innerHTML += mq.innerHTML;
      var loop = gsap.to(mq, { xPercent: -50, duration: 32, ease: 'none', repeat: -1 });
      var skew = gsap.quickTo(mq, 'skewX', { duration: .4, ease: 'power3' });
      ScrollTrigger.create({
        trigger: '.mq', start: 'top bottom', end: 'bottom top',
        onUpdate: function (s) {
          var v = s.getVelocity();
          loop.timeScale(1 + Math.abs(v) / 260 * (v < 0 ? -1 : 1) * 1);
          skew(clamp(-v / 120, -10, 10));
          clearTimeout(mqT); mqT = setTimeout(function () { loop.timeScale(1); skew(0); }, 150);
        }
      });
    }

    /* ---------- nav ---------- */
    var head = $('header#top'), lastY = 0;
    ScrollTrigger.create({
      start: 0, end: 'max',
      onUpdate: function (s) {
        var y = s.scroll(), d = y - lastY;
        if (Math.abs(d) > 6) { head.classList.toggle('hide', d > 0 && y > 240 && !$('#mn').classList.contains('open')); lastY = y; }
        gsap.set('#pg', { scaleX: s.progress });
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
    var mn = $('#mn'), bg = $('#bg');
    function menu(open) {
      mn.classList.toggle('open', open); bg.setAttribute('aria-expanded', open); bg.classList.toggle('is-x', open);
      if (lenis) open ? lenis.stop() : lenis.start();
    }
    bg.addEventListener('click', function () { menu(!mn.classList.contains('open')); });
    $$('.dd > button').forEach(function (b) {
      b.addEventListener('click', function (e) {
        e.stopPropagation();
        var li = b.parentNode, o = !li.classList.contains('open');
        $$('.dd.open').forEach(function (x) { x.classList.remove('open'); $('button', x).setAttribute('aria-expanded', 'false'); });
        li.classList.toggle('open', o); b.setAttribute('aria-expanded', o);
      });
    });
    D.addEventListener('click', function () { $$('.dd.open').forEach(function (x) { x.classList.remove('open'); $('button', x).setAttribute('aria-expanded', 'false'); }); });
    D.addEventListener('keydown', function (e) { if (e.key === 'Escape') { menu(false); $$('.dd.open').forEach(function (x) { x.classList.remove('open'); }); } });
    $$('a[href^="#"]').forEach(function (a) {
      a.addEventListener('click', function (e) {
        var id = a.getAttribute('href'); if (id.length < 2) return;
        var t = id === '#home' ? 0 : $(id); if (t === null) return;
        e.preventDefault(); menu(false);
        goTo(t, id === '#home' ? undefined : { offset: 0, duration: 1.6, easing: function (x) { return 1 - Math.pow(1 - x, 4); } });
      });
    });

    /* ---------- cursor + spotlight + magnetic + tilt (mouse only) ---------- */
    if (fine && !reduce) {
      var cur = $('.cur'), dot = $('.cur-d'), ring = $('.cur-r'), lab = $('.cur-r span'), spot = $('.spot');
      var m = { x: innerWidth / 2, y: innerHeight / 2 }, r = { x: m.x, y: m.y }, sp = { x: m.x, y: m.y };
      gsap.set([dot, ring], { x: m.x, y: m.y });
      D.addEventListener('mousemove', function (e) {
        m.x = e.clientX; m.y = e.clientY;
        cur.classList.remove('is-hide');
        if (hero) { hero.pointer.x = (e.clientX / innerWidth) * 2 - 1; hero.pointer.y = (e.clientY / innerHeight) * 2 - 1; }
      }, { passive: true });
      D.documentElement.addEventListener('mouseleave', function () { cur.classList.add('is-hide'); });
      D.addEventListener('mousedown', function () { gsap.to(ring, { scale: .8, duration: .2 }); });
      D.addEventListener('mouseup', function () { gsap.to(ring, { scale: 1, duration: .4, ease: 'back.out(3)' }); });
      gsap.ticker.add(function () {
        r.x += (m.x - r.x) * .17; r.y += (m.y - r.y) * .17;
        sp.x += (m.x - sp.x) * .07; sp.y += (m.y - sp.y) * .07;
        gsap.set(dot, { x: m.x, y: m.y });
        gsap.set(ring, { x: r.x, y: r.y });
        H.style.setProperty('--mx', sp.x + 'px'); H.style.setProperty('--my', sp.y + 'px');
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
          qx((e.clientX - b.left - b.width / 2) * .32); qy((e.clientY - b.top - b.height / 2) * .32);
        });
        el.addEventListener('mouseleave', function () { qx(0); qy(0); });
      });

      $$('.spot-c').forEach(function (el) {
        var tilt = el.classList.contains('tilt') || el.classList.contains('pc');
        var rx = tilt && gsap.quickTo(el, 'rotationX', { duration: .5, ease: 'power3' }), ry = tilt && gsap.quickTo(el, 'rotationY', { duration: .5, ease: 'power3' });
        if (tilt) gsap.set(el, { transformPerspective: 900 });
        el.addEventListener('mousemove', function (e) {
          var b = el.getBoundingClientRect(), x = (e.clientX - b.left) / b.width, y = (e.clientY - b.top) / b.height;
          el.style.setProperty('--px', (x * 100) + '%'); el.style.setProperty('--py', (y * 100) + '%');
          if (tilt) { ry((x - .5) * 9); rx(-(y - .5) * 9); }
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
    // one sprite sheet per product / film part keeps the repo to a few flat files
    function loadSheet(src, done) {
      var im = new Image(); im.decoding = 'async';
      im.onload = function () { if (done) done(im); }; im.src = src; return im;
    }

    $$('canvas.turn').forEach(function (cv) {
      var n = parseInt(cv.getAttribute('data-n'), 10) || 16, kind = cv.getAttribute('data-kind');
      var ctx = cv.getContext('2d'), sheet = null, a = 0, target = null, vis = false, hov = false, drawn = -1, card = cv.closest('.pc');
      function draw() {
        var i = ((Math.round(a) % n) + n) % n;
        if (!sheet || !sheet.naturalWidth || i === drawn) return;
        var cw = sheet.naturalWidth / 4, ch = sheet.naturalHeight / Math.ceil(n / 4);
        if (cv.width !== cw) { cv.width = cw; cv.height = ch; }
        ctx.drawImage(sheet, (i % 4) * cw, Math.floor(i / 4) * ch, cw, ch, 0, 0, cw, ch); drawn = i;
      }
      new IntersectionObserver(function (es) {
        vis = es[0].isIntersecting;
        if (vis && !sheet) sheet = loadSheet('turn-' + kind + '.webp', function () { drawn = -1; draw(); });
      }, { rootMargin: '300px' }).observe(cv);
      card.addEventListener('mousemove', function (e) {
        var b = card.getBoundingClientRect(); hov = true; target = ((e.clientX - b.left) / b.width) * n * 1.4;
      });
      card.addEventListener('mouseleave', function () { hov = false; target = null; });
      var s0 = Math.random() * n; a = s0;
      gsap.ticker.add(function (t, dt) {
        if (!vis || !sheet) return;
        if (hov && target !== null) {
          var d = ((target - a + n * 1.5) % n) - n / 2; // shortest way round
          a += d * .12;
        } else if (!reduce) a += dt / 1000 * 2.6;
        draw();
      });
    });

    var sc = $('#seqc');
    if (sc) {
      var N = 24, sctx = sc.getContext('2d'), sheets = null, cp = 0, tp = 0, sdrawn = -1;
      var steps = $$('.seq-steps li'), prog = $('.seq-prog i'), cur0 = -1;
      gsap.set(prog, { scaleY: 0, transformOrigin: 'top' });
      function sdraw() {
        var i = clamp(Math.round(cp * (N - 1)), 0, N - 1), im = sheets && sheets[i < 12 ? 0 : 1], j = i % 12;
        if (!im || !im.naturalWidth || i === sdrawn) return;
        var fw = im.naturalWidth / 4, fh = im.naturalHeight / 3;
        var cw = sc.width, ch = sc.height, s = Math.max(cw / fw, ch / fh), w = fw * s, h = fh * s;
        sctx.drawImage(im, (j % 4) * fw, Math.floor(j / 4) * fh, fw, fh, (cw - w) / 2, (ch - h) / 2, w, h); sdrawn = i;
      }
      function sfit() { var d = Math.min(devicePixelRatio || 1, 1.5); sc.width = Math.round(sc.clientWidth * d) || 1280; sc.height = Math.round(sc.clientHeight * d) || 720; sdrawn = -1; sdraw(); }
      function sload() { if (!sheets) { sheets = [loadSheet('seq-a.webp', sfit), loadSheet('seq-b.webp', sfit)]; } }
      new IntersectionObserver(function (es) { if (es[0].isIntersecting) sload(); }, { rootMargin: '1200px' }).observe(sc);
      W.addEventListener('resize', sfit);
      ScrollTrigger.create({
        trigger: '#how', start: 'top top', end: 'bottom bottom', scrub: true,
        onUpdate: function (s) {
          tp = s.progress;
          gsap.set(prog, { scaleY: tp });
          var k = Math.min(3, Math.floor(tp * 4));
          if (k !== cur0) {
            steps.forEach(function (li, i) {
              gsap.to(li, { opacity: i === k ? 1 : 0, y: i === k ? 0 : (i < k ? -24 : 24), duration: .6, ease: 'power3.out', overwrite: true });
            });
            cur0 = k;
          }
        }
      });
      gsap.ticker.add(function () { cp += (tp - cp) * .14; sdraw(); });
    }

    /* ---------- finishing ---------- */
    W.addEventListener('load', function () { ScrollTrigger.refresh(); });
    var rz; W.addEventListener('resize', function () { clearTimeout(rz); rz = setTimeout(ScrollTrigger.refresh, 200); });
    // keep the 3D hero paused while the loader is on top (cheap) is handled inside hero3d via IntersectionObserver
  }

  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', boot); else boot();
})();
