/* 门户轮播：按需加载（当前帧 + 下一/二帧离屏预取）+ 图就绪才切换（防切帧黑块）
   + 指示点 + 点击进入 + 可选触摸滑动。
   非首帧图片在 HTML 中以 data-src 声明，由本脚本在需要时赋给 src，首屏不拉全部轮播图。 */
(function () {
  var syncers = [];
  function initCarousel(root) {
    var slides = Array.prototype.slice.call(root.querySelectorAll('.slide'));
    var dots = Array.prototype.slice.call(root.querySelectorAll('.dot'));
    if (!slides.length) return;
    var i = 0, timer = null, justMoved = false;

    function idx(k) { return ((k % slides.length) + slides.length) % slides.length; }
    function mainImg(s) { return s.querySelector('img') || null; }

    function ensure(k) {
      var s = slides[idx(k)];
      if (!s) return;
      var ims = s.querySelectorAll('img[data-src]');
      for (var n = 0; n < ims.length; n++) {
        ims[n].src = ims[n].getAttribute('data-src');
        ims[n].removeAttribute('data-src');
      }
    }

    /* 帧主图是否已解码就绪（complete 且拿到真实像素，避免透明/黑帧） */
    function ready(k) {
      var im = mainImg(slides[idx(k)]);
      if (!im) return true;
      if (!im.complete) return false;
      if (im.naturalWidth === 0) return false;
      return true;
    }

    function swap(n) {
      slides[i].classList.remove('on');
      if (dots[i]) dots[i].classList.remove('on');
      i = idx(n);
      slides[i].classList.add('on');
      if (dots[i]) dots[i].classList.add('on');
    }

    /* 切换到目标帧：已就绪直接切；未就绪先触发加载，挂一次性 load/error，
       就绪后补切，期间保持当前帧，避免新帧未解码就淡入造成黑块；error 兜底补切防卡死。 */
    function go(n) {
      var target = idx(n);
      ensure(target);
      ensure(target + 1);
      if (ready(target)) { swap(target); return; }
      var im = mainImg(slides[target]);
      if (!im) { swap(target); return; }
      var settled = false;
      function settle() {
        if (settled) return; settled = true;
        im.removeEventListener('load', settle);
        im.removeEventListener('error', settle);
        if (idx(i) !== target) swap(target);
      }
      im.addEventListener('load', settle);
      im.addEventListener('error', settle);
    }

    /* 自动推进前先校验当前帧已解码就绪；弱网下当前帧未好则跳过本次 tick，
       既不切到未解码黑帧，也不激活后续帧抢占带宽。 */
    function next() { if (!ready(i)) return; go(i + 1); }
    function start() { clearInterval(timer); timer = setInterval(next, 2800); }

    ensure(i);
    /* 首屏只拉当前帧；首帧就绪后再预取第二帧，收窄首屏并发（切换前仍提前备好，不空白） */
    (function prefetchNext() {
      if (ready(i)) { ensure(i + 1); } else { setTimeout(prefetchNext, 400); }
    })();
    start();

    dots.forEach(function (dot) {
      dot.addEventListener('click', function (e) {
        e.stopPropagation();
        go(parseInt(this.dataset.i, 10)); start();
      });
    });
    root.addEventListener('click', function (e) {
      if (e.target.closest('.dot')) return;
      if (justMoved) { justMoved = false; return; }
      window.location.href = root.dataset.href;
    });

    /* 触摸左右滑动切换（仅在声明 data-swipe 的轮播启用） */
    if (root.hasAttribute('data-swipe')) {
      var touchStartX = 0, touchStartY = 0, touchMoved = false;
      root.addEventListener('touchstart', function (e) {
        touchStartX = e.touches[0].clientX;
        touchStartY = e.touches[0].clientY;
        touchMoved = false; justMoved = false;
      }, { passive: true });
      root.addEventListener('touchmove', function (e) {
        var dx = e.touches[0].clientX - touchStartX;
        var dy = e.touches[0].clientY - touchStartY;
        if (Math.abs(dx) > 30 && Math.abs(dx) > Math.abs(dy)) touchMoved = true;
      }, { passive: true });
      root.addEventListener('touchend', function (e) {
        if (!touchMoved) return;
        var dx = e.changedTouches[0].clientX - touchStartX;
        if (Math.abs(dx) > 50) {
          justMoved = true;
          if (dx < 0) { go(i + 1); } else { go(i - 1); }
          start();
          setTimeout(function () { justMoved = false; }, 300);
        }
      }, { passive: true });
    }

    root.addEventListener('mouseenter', function () { clearInterval(timer); });
    root.addEventListener('mouseleave', start);
    /* 后台标签页暂停轮播，回到前台再续播，减少空转 */
    function syncAuto() { if (document.hidden) { clearInterval(timer); } else { start(); } }
    syncers.push(syncAuto);
  }
  Array.prototype.forEach.call(document.querySelectorAll('.carousel'), initCarousel);
  /* 单次全局监听：遍历所有轮播实例同步暂停/续播，避免每实例重复注册 visibilitychange */
  document.addEventListener('visibilitychange', function () {
    for (var n = 0; n < syncers.length; n++) syncers[n]();
  });
})();
