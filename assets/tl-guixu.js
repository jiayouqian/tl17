/* 归墟详情页：Hero 竖版长图轮播（scroll-snap + 无缝循环 + dots + 自动/暂停 + 空闲补载）
   事件绑定全部走 addEventListener，无内联事件属性（配合 CSP script-src 'self'）。
   折叠分组使用原生 details/summary，不在本脚本内处理。 */
(function () {
  var hero = document.getElementById('hero-guixu');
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
  var dots = hero.querySelectorAll('.hero-dots .hd');
  var N = slides.length;
  if (!N) return;

  /* 克隆首图作为无缝循环尾帧 */
  var fc = slides[0].cloneNode(true);
  fc.classList.remove('on');
  scroller.appendChild(fc);
  var TOTAL = N + 1;

  var idx = 0, timer = null, idleTimer = null, interacting = false;

  function cur() { var w = scroller.clientWidth || 1; return Math.round(scroller.scrollLeft / w); }
  function syncDots(k) { for (var j = 0; j < dots.length; j++) dots[j].classList.toggle('on', j === k); }

  function startAuto() { stopAuto(); timer = setInterval(function () { go(idx + 1); }, 2200); }
  function stopAuto() { clearInterval(timer); timer = null; }

  function go(n) {
    idx = n % TOTAL;
    stopAuto();
    scroller.scrollLeft = idx * scroller.clientWidth;  /* 瞬移切页，避免 smooth 与 scroll-snap 拉扯 */
    syncDots(idx === N ? 0 : idx);  /* 克隆尾帧映射到第 1 个指示点 */
    clearTimeout(idleTimer);
    idleTimer = setTimeout(startAuto, 1200);
  }

  dots.forEach(function (d, i) {
    d.addEventListener('click', function () { go(i); });
  });

  scroller.addEventListener('pointerdown', function () { interacting = true; stopAuto(); clearTimeout(idleTimer); }, { passive: true });
  scroller.addEventListener('pointerup', function () { interacting = false; clearTimeout(idleTimer); idleTimer = setTimeout(startAuto, 1400); });
  scroller.addEventListener('pointercancel', function () { interacting = false; clearTimeout(idleTimer); idleTimer = setTimeout(startAuto, 1400); });
  scroller.addEventListener('wheel', function () { stopAuto(); clearTimeout(idleTimer); idleTimer = setTimeout(startAuto, 1400); }, { passive: true });

  scroller.addEventListener('scroll', function () {
    var w = scroller.clientWidth || 1;
    var i = cur();
    if (scroller.scrollLeft >= N * w - 2) {
      /* 到达克隆首图：无声跳回真实第一张，实现无缝循环 */
      idx = 0; syncDots(0);
      scroller.scrollLeft = 0;
      return;
    }
    if (i !== idx) { idx = i; syncDots(i === N ? 0 : i); }
    if (!interacting) { clearTimeout(idleTimer); idleTimer = setTimeout(startAuto, 1400); }
  }, { passive: true });

  startAuto();
})();

/* ===== 双视图导航：首页 / 手册页，分组切换（独立 IIFE，不依赖 hero 节点） ===== */
(function () {
  var TITLES = { welfare: '新人福利', sponsor: '赞助档位', strategy: '玩法攻略', intro: '本服特色' };
  var pages = document.querySelectorAll('.page');
  var sections = document.querySelectorAll('#manual section[data-section]');
  var navBtns = document.querySelectorAll('.guide-nav button[data-section]');
  var title = document.getElementById('manual-title');

  if (!pages.length) return;

  function showSection(sec) {
    sections.forEach(function (s) { s.hidden = s.getAttribute('data-section') !== sec; });
    navBtns.forEach(function (b) { b.classList.toggle('on', b.getAttribute('data-section') === sec); });
    if (title) title.textContent = TITLES[sec] || '';
  }

  function go(page) {
    pages.forEach(function (p) { p.classList.remove('on'); });
    var el = document.getElementById(page);
    if (el) el.classList.add('on');
    window.scrollTo(0, 0);
  }

  document.addEventListener('click', function (e) {
    var t = e.target;
    if (!t || !t.closest) return;

    var goEl = t.closest('[data-go]');
    if (goEl) {
      e.preventDefault();
      var page = goEl.getAttribute('data-go');
      var sec = goEl.getAttribute('data-section');
      go(page);
      if (sec) setTimeout(function () { showSection(sec); }, 60);
      return;
    }

    var navEl = t.closest('.guide-nav button[data-section]');
    if (navEl) {
      e.preventDefault();
      showSection(navEl.getAttribute('data-section'));
    }
  });
})();
