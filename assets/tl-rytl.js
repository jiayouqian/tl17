/* 天龙荣耀竖版详情页：Hero 单图 + 双视图导航 + 长图灯箱 + 版本秒更新
   事件绑定全部走 addEventListener / 事件委托，无内联事件属性（配合 CSP script-src 'self'）。
   折叠分组使用原生 details/summary，本脚本不直接处理折叠开合。 */
(function () {
  var __ver = 'v20261223000016';
  var TITLES = { gifts: '福利礼包', strategy: '新手攻略' };

  /* ===== Hero 轮播 ===== */
  (function () {
    var hero = document.getElementById('hero-ry');
    if (!hero) return;

    var ctaBar = document.querySelector('.cta-bar');
    try { document.documentElement.style.setProperty('--cta-h', (ctaBar ? ctaBar.offsetHeight : 66) + 'px'); } catch (e) {}

    var scroller = hero.querySelector('.hero-slides');
    if (!scroller) return;

    /* 首屏只拉首帧，其余轮播图空闲补载，避免长图抢占首屏带宽 */
    (function () {
      function loadRest() {
        var imgs = scroller.querySelectorAll('img[data-src]');
        for (var i = 0; i < imgs.length; i++) {
          imgs[i].src = imgs[i].getAttribute('data-src');
          imgs[i].removeAttribute('data-src');
        }
      }
      if ('requestIdleCallback' in window) { requestIdleCallback(loadRest, { timeout: 2500 }); }
      else { setTimeout(loadRest, 800); }
    })();

    var slides = scroller.querySelectorAll('.hero-slide');
    var N = slides.length;
    if (!N) return;

    /* 单图场景：不克隆副本、不自动轮播，保留框架以便后续加图 */
    var single = N === 1;
    var TOTAL = N;
    if (!single) {
      var fc = slides[0].cloneNode(true);
      fc.classList.remove('on');
      scroller.appendChild(fc);
      TOTAL = N + 1;
    }

    var idx = 0, timer = null, idleTimer = null, interacting = false;

    function cur() { var w = scroller.clientWidth || 1; return Math.round(scroller.scrollLeft / w); }

    function startAuto() { if (single) return; stopAuto(); timer = setInterval(function () { go(idx + 1); }, 2200); }
    function stopAuto() { clearInterval(timer); timer = null; }

    function go(n) {
      idx = n % TOTAL;
      stopAuto();
      scroller.scrollLeft = idx * scroller.clientWidth;
      clearTimeout(idleTimer);
      idleTimer = setTimeout(startAuto, 1200);
    }

    scroller.addEventListener('pointerdown', function () { interacting = true; stopAuto(); clearTimeout(idleTimer); }, { passive: true });
    scroller.addEventListener('pointerup', function () { interacting = false; clearTimeout(idleTimer); idleTimer = setTimeout(startAuto, 1400); });
    scroller.addEventListener('pointercancel', function () { interacting = false; clearTimeout(idleTimer); idleTimer = setTimeout(startAuto, 1400); });
    scroller.addEventListener('wheel', function () { stopAuto(); clearTimeout(idleTimer); idleTimer = setTimeout(startAuto, 1400); }, { passive: true });

    var raf = 0;
    function onScroll() {
      raf = 0;
      var w = scroller.clientWidth || 1;
      var i = cur();
      if (scroller.scrollLeft >= N * w - 2) {
        idx = 0; scroller.scrollLeft = 0;
        return;
      }
      if (i !== idx) { idx = i; }
      if (!interacting) { clearTimeout(idleTimer); idleTimer = setTimeout(startAuto, 1400); }
    }
    scroller.addEventListener('scroll', function () {
      if (raf) return;
      raf = requestAnimationFrame(onScroll);
    }, { passive: true });

    function syncAuto() { if (document.hidden) { stopAuto(); } else { startAuto(); } }
    document.addEventListener('visibilitychange', syncAuto);

    startAuto();
  })();

  /* ===== 长图灯箱 ===== */
  function lbOpen(src) {
    var b = document.getElementById('imgLightbox'), i = document.getElementById('lbImg');
    if (!b || !i) return;
    i.src = src; b.style.display = 'flex';
    document.body.style.overflow = 'hidden';
    try { history.pushState({ ry: 1 }, ''); } catch (e) {}
  }
  function lbClose() {
    var b = document.getElementById('imgLightbox');
    if (!b) return;
    b.style.display = 'none';
    document.body.style.overflow = '';
  }

  /* ===== 代理码复制 ===== */
  function legacyCopy(txt, btn) {
    var ta = document.createElement('textarea');
    ta.value = txt; ta.style.cssText = 'position:fixed;opacity:0;';
    document.body.appendChild(ta); ta.select();
    try { document.execCommand('copy'); flashCopy(btn); } catch (e) {}
    document.body.removeChild(ta);
  }
  function copyText(txt, btn) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(txt).then(function () { flashCopy(btn); }).catch(function () { legacyCopy(txt, btn); });
    } else { legacyCopy(txt, btn); }
  }
  function flashCopy(btn) {
    if (!btn) return;
    var old = btn.innerHTML; btn.innerHTML = '<i>已复制</i>';
    setTimeout(function () { btn.innerHTML = old; }, 1400);
  }

  function curPageName() {
    var cur = document.querySelector('.page.on');
    return cur ? cur.id.replace('page-', '') : 'ry';
  }
  function currentSection() {
    var visible = document.querySelector('#page-manual-ry section[data-section]:not([hidden])');
    return visible ? visible.getAttribute('data-section') : '';
  }
  function showSection(sec) {
    var sections = document.querySelectorAll('#page-manual-ry section[data-section]');
    var navBtns = document.querySelectorAll('.guide-nav button[data-section]');
    var title = document.getElementById('manual-title');
    sections.forEach(function (s) { s.hidden = s.getAttribute('data-section') !== sec; });
    navBtns.forEach(function (b) { b.classList.toggle('on', b.getAttribute('data-section') === sec); });
    if (title) title.textContent = TITLES[sec] || '';
  }

  /* ===== 双视图导航：首页 / 手册页，分区切换 + 历史栈逐级返回 ===== */
  (function () {
    var pages = document.querySelectorAll('.page');
    if (!pages.length) return;

    var cur = 'ry';  /* 当前页层级：ry / manual-ry，返回键逐级回退的唯一依据 */

    function showPage(page) {
      pages.forEach(function (p) { p.classList.remove('on'); });
      var el = document.getElementById(page);
      if (el) el.classList.add('on');
      window.scrollTo(0, 0);
    }

    function enterManual(sec) {
      cur = 'manual-ry';
      showPage('page-manual-ry');
      try { history.pushState({ ry: 1 }, ''); } catch (e) {}
      showSection(sec || 'gifts');
    }

    function backHome() {
      cur = 'ry';
      showPage('page-ry');
      try { history.replaceState({ ry: 1 }, ''); } catch (e) {}
    }

    try { history.replaceState({ ry: 1 }, ''); } catch (e) {}

    window.addEventListener('popstate', function (e) {
      if (e.state && e.state.fk) return;  /* 客服面板占位：只关面板，不退两层 */
      var lbEl = document.getElementById('imgLightbox');
      if (lbEl && getComputedStyle(lbEl).display !== 'none') { lbClose(); try { history.pushState({ ry: 1 }, ''); } catch (e2) {} return; }
      if (cur === 'manual-ry') { cur = 'ry'; showPage('page-ry'); }
    });

    document.addEventListener('click', function (e) {
      var t = e.target;
      if (!t || !t.closest) return;

      var cp = t.closest('[data-copy]');
      if (cp) { e.preventDefault(); copyText(cp.getAttribute('data-copy'), cp); return; }

      var lbc = t.closest('[data-lb-close]');
      if (lbc) { lbClose(); return; }
      var lbImg = t.closest('img[data-lb]');
      if (lbImg) { lbOpen(lbImg.src); return; }
      if (t.id === 'imgLightbox') { lbClose(); return; }

      var navBtn = t.closest('.guide-nav button[data-section]');
      if (navBtn) { showSection(navBtn.getAttribute('data-section')); return; }

      var goEl = t.closest('[data-go]');
      if (goEl) {
        e.preventDefault();
        var page = goEl.getAttribute('data-go');
        var sec = goEl.getAttribute('data-section');
        if (page === 'manual-ry') { enterManual(sec); }
        else { backHome(); }
      }
    });

    /* 键盘可达：role=button 卡片响应回车 / 空格触发 */
    document.addEventListener('keydown', function (e) {
      var t = e.target;
      if (!t || !t.closest) return;

      var cp = t.closest('[data-copy]');
      if (cp && (e.key === 'Enter' || e.key === ' ')) {
        e.preventDefault(); copyText(cp.getAttribute('data-copy'), cp); return;
      }

      var goEl = t.closest('[data-go][role="button"]');
      if (!goEl) return;
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        var page = goEl.getAttribute('data-go');
        var sec = goEl.getAttribute('data-section');
        if (page === 'manual-ry') { enterManual(sec); }
        else { backHome(); }
      }
    });
  })();

  /* ===== 版本秒更新：版本不一致且 URL 未带该版本才跳，避免死循环 ===== */
  (function () {
    function check() {
      if (document.visibilityState !== 'visible') return;
      fetch('version.json?_=' + Date.now(), { cache: 'no-store' })
        .then(function (r) { return r.json(); })
        .then(function (d) {
          if (!d || !d.v) return;
          var inUrl = (location.search.match(/[?&]ver=([^&]+)/) || [])[1];
          if (d.v !== __ver && d.v !== inUrl) {
            try {
              var act = document.querySelector('.page.on');
              var folds = act ? act.querySelectorAll('details.fold') : [];
              var openIdx = [];
              folds.forEach(function (f, i) { if (f.open) openIdx.push(i); });
              sessionStorage.setItem('ry_pos', JSON.stringify({
                y: window.scrollY, p: curPageName(), v: d.v,
                openIdx: openIdx, sec: currentSection()
              }));
            } catch (e) {}
            var q = (location.search ? location.search + '&' : '?') + 'ver=' + d.v;
            location.replace(location.pathname + q);
          }
        })
        .catch(function () {});
    }
    setInterval(check, 300000);
  })();

  /* 版本刷新后原位恢复：所在页 + 分区 + 折叠展开态 + 滚动位置 */
  (function () {
    try {
      var saved = JSON.parse(sessionStorage.getItem('ry_pos') || 'null');
      if (!saved || saved.v !== __ver) return;
      var el = document.getElementById('page-' + saved.p);
      if (el) {
        document.querySelectorAll('.page').forEach(function (x) { x.classList.remove('on'); });
        el.classList.add('on');
        if (saved.sec) showSection(saved.sec);
        var folds = el.querySelectorAll('details.fold');
        (saved.openIdx || []).forEach(function (i) { if (folds[i]) folds[i].open = true; });
      }
      window.scrollTo(0, saved.y || 0);
      try { history.replaceState({ ry: 1 }, ''); } catch (e) {}
      try { history.pushState({ ry: 1 }, ''); } catch (e) {}
      sessionStorage.removeItem('ry_pos');
    } catch (e) {}
  })();
})();
