/*
  Westhills homepage — motion and behaviour.
  Lenis smooth scroll driving GSAP ScrollTrigger; SplitText line reveals.

  ?shot  screenshot mode: no smooth scroll, no reveals, every state settled.
*/
(function () {
  'use strict';

  var root = document.documentElement;
  var ready = function () { root.classList.add('is-ready'); };
  var $ = function (s, el) { return (el || document).querySelector(s); };
  var $$ = function (s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); };

  var params = new URLSearchParams(location.search);
  var shot = params.has('shot');
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var hasGsap = !!(window.gsap && window.ScrollTrigger && window.SplitText);
  var animate = hasGsap && !reduce && !shot;
  var canHover = matchMedia('(hover: hover) and (pointer: fine)').matches;
  var lenis = null;

  if (shot) {
    root.classList.add('is-shot');
    // Full-page captures never scroll, so lazy images would stay blank
    $$('img[loading="lazy"]').forEach(function (im) { im.loading = 'eager'; });
  }
  if (hasGsap) gsap.registerPlugin(ScrollTrigger, SplitText);

  /* ---------- Smooth scroll ---------- */

  function mountScroll() {
    if (!animate || !window.Lenis) return;
    lenis = new Lenis({ autoRaf: false, duration: 1.15 });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add(function (t) { lenis.raf(t * 1000); });
    gsap.ticker.lagSmoothing(0);
  }

  function scrollToTarget(hash) {
    var target = hash === '#home' ? 0 : $(hash);
    if (target === null) return;
    var navH = $('[data-nav]').offsetHeight;
    if (lenis) {
      // Lenis already honours html { scroll-padding-top } (the nav height)
      lenis.scrollTo(target, { duration: 1.4 });
    } else {
      var y = target === 0 ? 0 : target.getBoundingClientRect().top + window.scrollY - navH + 1;
      window.scrollTo({ top: y, behavior: reduce ? 'auto' : 'smooth' });
    }
  }

  /* ---------- Navigation ---------- */

  var nav = $('[data-nav]');
  var burger = $('[data-burger]');
  var menu = $('[data-menu]');
  var menuOpen = false;

  function setMenu(open) {
    menuOpen = open;
    menu.hidden = !open;
    burger.setAttribute('aria-expanded', String(open));
    $('[data-burger-label]').textContent = open ? 'Close menu' : 'Open menu';
    nav.classList.remove('is-hidden');
    if (lenis) open ? lenis.stop() : lenis.start();
    if (open && animate) {
      gsap.fromTo($$('li, .btn', menu), { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.6, stagger: 0.04, ease: 'expo.out' });
    }
  }

  function mountNav() {
    burger.addEventListener('click', function () { setMenu(!menuOpen); });
    addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && menuOpen) {
        setMenu(false);
        burger.focus();
      }
    });
    matchMedia('(min-width: 1024px)').addEventListener('change', function (m) {
      if (m.matches && menuOpen) setMenu(false);
    });

    $$('[data-scroll]').forEach(function (a) {
      a.addEventListener('click', function (e) {
        var hash = a.getAttribute('href');
        if (!hash || hash.charAt(0) !== '#') return;
        e.preventDefault();
        if (menuOpen) setMenu(false);
        scrollToTarget(hash);
      });
    });

    // Hide while scrolling down, come back on the way up
    var lastY = window.scrollY;
    addEventListener('scroll', function () {
      var y = window.scrollY;
      if (!menuOpen && !shot) nav.classList.toggle('is-hidden', y > lastY && y > 300);
      lastY = y;
    }, { passive: true });

    // Current section in the menu
    var links = $$('[data-nav-link]');
    var setCurrent = function (id) {
      links.forEach(function (l) { l.setAttribute('aria-current', String(l.dataset.navLink === id)); });
    };
    setCurrent('home');
    if (!hasGsap) return;
    ['home', 'services', 'about', 'blogs', 'contact'].forEach(function (id) {
      var el = document.getElementById(id);
      ScrollTrigger.create({
        trigger: el,
        start: 'top 45%',
        end: 'bottom 45%',
        onToggle: function (self) { if (self.isActive) setCurrent(id); },
      });
    });
  }

  /* ---------- Services: one photo per service ---------- */

  function mountServices() {
    var imgs = $$('[data-service-img]');
    var triggers = $$('[data-service]');
    var rows = $$('.service-row');
    var active = 0;
    var z = 1;

    function show(i) {
      if (i === active) return;
      var prev = active;
      active = i;
      rows.forEach(function (r) { r.classList.toggle('is-active', +r.dataset.service === i); });
      var img = imgs[i];
      img.classList.add('is-active');
      if (!animate) {
        imgs[prev].classList.remove('is-active');
        return;
      }
      gsap.killTweensOf(img);
      gsap.set(img, { zIndex: ++z });
      gsap.fromTo(img, { clipPath: 'inset(0% 0% 0% 100%)', scale: 1.15 }, {
        clipPath: 'inset(0% 0% 0% 0%)',
        scale: 1,
        duration: 1.1,
        ease: 'expo.out',
        onComplete: function () {
          imgs.forEach(function (o, n) { if (n !== active) o.classList.remove('is-active'); });
        },
      });
    }

    triggers.forEach(function (t) {
      var i = +t.dataset.service;
      t.addEventListener('mouseenter', function () { show(i); });
      t.addEventListener('focusin', function () { show(i); });
    });

    // Touch screens can't hover: cycle the photos while the section is in view
    if (!canHover && animate) {
      var timer = null;
      new IntersectionObserver(function (e) {
        clearInterval(timer);
        if (e[0].isIntersecting) timer = setInterval(function () { show((active + 1) % imgs.length); }, 3200);
      }).observe($('[data-services-media]'));
    }
  }

  /* ---------- Toasts and the newsletter form (demo: nothing is sent) ---------- */

  var toastEl = $('[data-toast-el]');
  var toastTimer;
  function toast(msg) {
    toastEl.textContent = msg;
    toastEl.classList.add('is-on');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastEl.classList.remove('is-on'); }, 3200);
  }

  function mountForms() {
    $$('[data-toast]').forEach(function (b) {
      b.addEventListener('click', function () { toast(b.dataset.toast); });
    });

    var form = $('[data-newsletter]');
    var input = $('input', form);
    var status = $('[data-newsletter-status]');
    input.addEventListener('input', function () { input.removeAttribute('aria-invalid'); });
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!input.value.trim() || !input.checkValidity()) {
        input.setAttribute('aria-invalid', 'true');
        status.textContent = input.value.trim() ? 'That email address looks incomplete.' : 'Please enter your email address.';
        input.focus();
        return;
      }
      status.textContent = 'Thanks! This is a design demo, so you haven\'t been subscribed to anything.';
      form.reset();
    });
  }

  /* ---------- Motion ---------- */

  function splitLines(el) {
    return SplitText.create(el, { type: 'lines', mask: 'lines', linesClass: 'split-line' });
  }

  function intro() {
    var tl = gsap.timeline({ defaults: { ease: 'expo.out' } });
    var titles = $$('.hero [data-split]').map(splitLines);
    var lines = titles.reduce(function (all, s) { return all.concat(s.lines); }, []);

    tl.from(nav, { yPercent: -100, duration: 1.1 }, 0.1)
      .fromTo('[data-hero-photo]', { clipPath: 'inset(100% 0% 0% 0%)' },
        { clipPath: 'inset(0% 0% 0% 0%)', duration: 1.5, ease: 'expo.inOut', clearProps: 'clipPath' }, 0.15)
      .from('[data-hero-photo] img', { scale: 1.3, duration: 2, ease: 'expo.inOut' }, 0.15)
      .from('[data-hero-frame]', { opacity: 0, scale: 0.94, duration: 1.4 }, 0.9)
      .from(lines, { yPercent: 115, duration: 1.3, stagger: 0.12 }, 0.45)
      .from('.hero [data-fade]', { opacity: 0, y: 24, duration: 1.2 }, 0.9)
      .from('.lines--hero', { opacity: 0, duration: 2, ease: 'power2.out' }, 0.2)
      .add(function () { titles.forEach(function (s) { s.revert(); }); });

    // Leaving the hero: the photo drifts inside its frame
    gsap.to('[data-hero-photo] img', {
      yPercent: 12,
      ease: 'none',
      scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true },
    });
  }

  function reveals() {
    var once = function (trigger, start) {
      return { trigger: trigger, start: start || 'top 85%', once: true };
    };

    // Headlines rise line by line
    $$('[data-split]').forEach(function (el) {
      if (el.closest('.hero')) return;
      var s = splitLines(el);
      gsap.from(s.lines, {
        yPercent: 115, duration: 1.2, stagger: 0.1, ease: 'expo.out',
        scrollTrigger: once(el),
        onComplete: function () { s.revert(); },
      });
    });

    $$('[data-fade]').forEach(function (el) {
      if (el.closest('.hero')) return;
      gsap.from(el, { opacity: 0, y: 24, duration: 1.1, ease: 'expo.out', scrollTrigger: once(el) });
    });

    // Groups that arrive one after another
    [['.why__list', '.why-item'], ['.footer__grid', '[data-stagger]']].forEach(function (g) {
      var parent = $(g[0]);
      gsap.from($$(g[1], parent), {
        opacity: 0, y: 30, duration: 1, stagger: 0.1, ease: 'expo.out',
        scrollTrigger: once(parent),
      });
    });

    // Services: gold block grows, photo wipes in, rows and rules draw
    var media = $('[data-services-media]');
    gsap.timeline({ scrollTrigger: once(media, 'top 80%'), defaults: { ease: 'expo.out' } })
      .from('.services__rect', { scaleY: 0, transformOrigin: '50% 100%', duration: 1.3, ease: 'expo.inOut' }, 0)
      .fromTo('.services__stack', { clipPath: 'inset(0% 100% 0% 0%)' },
        { clipPath: 'inset(0% 0% 0% 0%)', duration: 1.4, ease: 'expo.inOut', clearProps: 'clipPath' }, 0.15)
      .from('.services__stack img.is-active', { scale: 1.25, duration: 1.8, ease: 'expo.inOut' }, 0.15)
      .from('.service-row a', { opacity: 0, x: 40, duration: 1, stagger: 0.1 }, 0.4)
      .from('.service-row__line', { scaleX: 0, duration: 1.2, stagger: 0.1 }, 0.45)
      .from('.services__more', { opacity: 0, y: 20, duration: 1 }, 0.8);

    // Why us: block slides up, both photos wipe in
    var vis = $('.why__visual');
    gsap.timeline({ scrollTrigger: once(vis, 'top 80%'), defaults: { ease: 'expo.inOut', duration: 1.4 } })
      .from('.why__rect', { scaleX: 0, transformOrigin: '100% 50%' }, 0)
      .fromTo('.why__img--back', { clipPath: 'inset(0% 0% 100% 0%)' }, { clipPath: 'inset(0% 0% 0% 0%)', clearProps: 'clipPath' }, 0.1)
      .fromTo('.why__img--front', { clipPath: 'inset(100% 0% 0% 0%)' }, { clipPath: 'inset(0% 0% 0% 0%)', clearProps: 'clipPath' }, 0.3)
      .from('.why__img img', { scale: 1.25, duration: 1.8, stagger: 0.2 }, 0.1);

    // Blogs: featured photo opens, the list slides in
    gsap.timeline({ scrollTrigger: once('.blogs__grid', 'top 80%'), defaults: { ease: 'expo.out' } })
      .fromTo('.blog-feature', { clipPath: 'inset(0% 0% 100% 0%)' },
        { clipPath: 'inset(0% 0% 0% 0%)', duration: 1.4, ease: 'expo.inOut', clearProps: 'clipPath' }, 0)
      .from('.blog-feature__img img', { scale: 1.25, duration: 1.8, ease: 'expo.inOut' }, 0)
      .from('.blog-feature__body > *', { opacity: 0, y: 20, duration: 1, stagger: 0.08 }, 0.7)
      .from('.blog-card', { opacity: 0, x: 60, duration: 1.2, stagger: 0.12 }, 0.2);

    // Depth: blocks and photos drift at different speeds (desktop only)
    ScrollTrigger.matchMedia({
      '(min-width: 1024px)': function () {
        $$('[data-parallax]').forEach(function (el) {
          var d = parseFloat(el.dataset.parallax) || 0;
          gsap.fromTo(el, { y: -d }, {
            y: d,
            ease: 'none',
            scrollTrigger: { trigger: el.closest('section'), start: 'top bottom', end: 'bottom top', scrub: true },
          });
        });
      },
    });
  }

  /* ---------- Start ---------- */

  function init() {
    mountScroll();
    mountNav();
    mountServices();
    mountForms();

    if (animate) {
      intro();
      reveals();
    }
    ready();

    if (shot) {
      var id = params.get('shot');
      var el = id && document.getElementById(id);
      if (el) window.scrollTo(0, el.getBoundingClientRect().top + window.scrollY - nav.offsetHeight);
    } else if (location.hash) {
      scrollToTarget(location.hash);
    }
  }

  // Split lines only once the fonts are in (line breaks depend on them)
  Promise.race([
    document.fonts ? document.fonts.ready : Promise.resolve(),
    new Promise(function (r) { setTimeout(r, 1500); }),
  ]).then(init);
})();
