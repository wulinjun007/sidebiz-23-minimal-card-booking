/* site.js — 页面交互：滚动入场、目录高亮、进度条、风险筛选、复制。 */
(function () {
  'use strict';
  var reduce = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);

  /* 滚动入场：一次性，只做 opacity + translateY，父容器 [data-stagger] 自动 60ms 阶梯 */
  var reveals = [].slice.call(document.querySelectorAll('[data-reveal]'));
  if (reduce || !('IntersectionObserver' in window)) {
    reveals.forEach(function (el) { el.classList.add('is-in'); });
  } else {
    [].slice.call(document.querySelectorAll('[data-stagger]')).forEach(function (group) {
      var kids = [].slice.call(group.children).filter(function (el) { return el.hasAttribute('data-reveal'); });
      kids.forEach(function (el, i) { el.style.setProperty('--i', Math.min(i, 8)); });
    });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); }
      });
    }, { rootMargin: '0px 0px -6% 0px', threshold: 0.06 });
    reveals.forEach(function (el) { io.observe(el); });
  }

  /* 目录高亮 + 当前项自动滚入视野 */
  var navLinks = [].slice.call(document.querySelectorAll('.nav-links a[data-nav]'));
  var linkById = {};
  navLinks.forEach(function (a) { linkById[a.dataset.nav] = a; });
  var navBox = document.getElementById('navLinks');
  function setActive(id) {
    navLinks.forEach(function (a) {
      var on = a.dataset.nav === id;
      a.classList.toggle('is-active', on);
      if (on) { a.setAttribute('aria-current', 'true'); } else { a.removeAttribute('aria-current'); }
    });
    var active = linkById[id];
    if (active && navBox && navBox.scrollWidth > navBox.clientWidth + 4) {
      var left = active.offsetLeft - (navBox.clientWidth - active.offsetWidth) / 2;
      navBox.scrollTo({ left: Math.max(0, left), behavior: reduce ? 'auto' : 'smooth' });
    }
  }
  var sections = navLinks.map(function (a) { return document.getElementById(a.dataset.nav); }).filter(Boolean);
  if ('IntersectionObserver' in window && sections.length) {
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) setActive(e.target.id); });
    }, { rootMargin: '-42% 0px -52% 0px', threshold: 0 });
    sections.forEach(function (s) { spy.observe(s); });
  }

  /* 顶部阅读进度条（transform only） */
  var bar = document.getElementById('scrollbar');
  var ticking = false;
  function updateBar() {
    ticking = false;
    if (!bar) return;
    var max = document.documentElement.scrollHeight - window.innerHeight;
    var p = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
    bar.style.transform = 'scaleX(' + p + ')';
  }
  if (bar) {
    window.addEventListener('scroll', function () {
      if (!ticking) { ticking = true; requestAnimationFrame(updateBar); }
    }, { passive: true });
    window.addEventListener('resize', updateBar, { passive: true });
    updateBar();
  }

  /* 风险筛选 */
  var filterBtns = [].slice.call(document.querySelectorAll('[data-filter]'));
  var riskCards = [].slice.call(document.querySelectorAll('#riskGrid .risk-card'));
  var riskCount = document.getElementById('riskCount');
  filterBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var f = btn.dataset.filter;
      filterBtns.forEach(function (b) {
        var on = b === btn;
        b.classList.toggle('is-active', on);
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
      var shown = 0;
      riskCards.forEach(function (card) {
        var show = f === 'all' || card.dataset.rel === f;
        card.hidden = !show;
        if (show) shown++;
      });
      if (riskCount) riskCount.textContent = '显示 ' + shown + ' / ' + riskCards.length + ' 项';
    });
  });

  /* 复制按钮 */
  [].slice.call(document.querySelectorAll('[data-copy]')).forEach(function (btn) {
    var labelEl = btn.querySelector('span') || btn;
    var label = labelEl.textContent;
    var timer = null;
    function done() {
      labelEl.textContent = '已复制';
      btn.classList.add('is-done');
      clearTimeout(timer);
      timer = setTimeout(function () { labelEl.textContent = label; btn.classList.remove('is-done'); }, 1600);
    }
    function fallback() {
      try {
        var ta = document.createElement('textarea');
        ta.value = btn.getAttribute('data-copy');
        ta.setAttribute('readonly', '');
        ta.style.position = 'fixed'; ta.style.opacity = '0';
        document.body.appendChild(ta); ta.select();
        document.execCommand('copy'); ta.remove(); done();
      } catch (e) { labelEl.textContent = '复制失败'; }
    }
    btn.addEventListener('click', function () {
      var text = btn.getAttribute('data-copy');
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done, fallback);
      } else { fallback(); }
    });
  });
})();
