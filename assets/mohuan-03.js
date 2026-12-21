
(function(){
  var hero = document.querySelector('.hero');
  if (!hero) return;
  var ctaBar = document.querySelector('.cta-bar');
  var hdr = document.querySelector('.header');
  /* 只设置--cta-h/--hdr-h变量，hero高度由CSS的100dvh自动适配，避免JS与CSS冲突导致手机滑动跳动 */
  function setCtaH() {
    try { document.documentElement.style.setProperty('--cta-h', (ctaBar ? ctaBar.offsetHeight : 66) + 'px'); } catch (e) {}
    try { document.documentElement.style.setProperty('--hdr-h', (hdr ? hdr.offsetHeight : 104) + 'px'); } catch (e) {}
  }
  setCtaH();
  if (document.fonts && document.fonts.ready) { document.fonts.ready.then(setCtaH); }
  var c=document.querySelector('.caro');if(!c)return;
  var sl=c.querySelectorAll('.sld'),dt=document.querySelectorAll('.dot'),i=0,t=null;
  var N=sl.length;
  var fc=sl[0].cloneNode(true);fc.classList.remove('on');c.appendChild(fc);
  var TOTAL=N+1;
  function cur(){var w=c.clientWidth||1;return Math.round(c.scrollLeft/w);}
  var activeDot=-1;
  function syncDots(k){if(k===activeDot)return;for(var j=0;j<dt.length;j++)dt[j].classList.toggle('on',j===k);activeDot=k;}
  function ensure(k){var s=sl[((k%N)+N)%N];if(!s)return;var im=s.querySelector('img[data-src]');if(im&&im.getAttribute('data-src')){im.src=im.getAttribute('data-src');im.removeAttribute('data-src');}}
  function goSlide(n){if(!sl.length)return;i=n%TOTAL;ensure(i);ensure(i+1);c.scrollLeft=i*c.clientWidth;syncDots(i>=N?0:i);}
  var raf=0;
  function onScroll(){
    raf=0;
    var w=c.clientWidth||1;
    var k=cur();
    if(c.scrollLeft>=N*w-2){i=0;syncDots(0);c.scrollLeft=0;return;}
    if(k!==i){i=k;syncDots(k);}
  }
  c.addEventListener('scroll',function(){
    if(raf)return;
    raf=requestAnimationFrame(onScroll);
  },{passive:true});
  /* 右滑回环：第一张往右滑跳转到最后一张 */
  var startX=0;
  c.addEventListener('touchstart',function(e){startX=e.touches[0].clientX;},{passive:true});
  c.addEventListener('touchend',function(e){
    var endX=e.changedTouches[0].clientX;
    if(endX-startX>50 && i===0){goSlide(N-1);}
  });
  if(dt.length){dt.forEach(function(d,k){d.addEventListener('click',function(){goSlide(k);});});}
  function startAuto(){ if(t||!sl.length)return; t=setInterval(function(){goSlide(i+1);},2800); }
  function stopAuto(){ if(t){clearInterval(t);t=null;} }
  function homeActive(){ var h=document.getElementById('home'); return !!h && h.classList.contains('on'); }
  function syncAuto(){ if(document.hidden||!homeActive()){ stopAuto(); } else { startAuto(); } }
  document.addEventListener('visibilitychange',syncAuto);
  var homeEl=document.getElementById('home');
  if(homeEl&&window.MutationObserver){ new MutationObserver(syncAuto).observe(homeEl,{attributes:true,attributeFilter:['class']}); }
  ensure(0);
  ensure(1);
  startAuto();
  /* 轮播图点击跳转：#开头跳 #manual 对应分区，外链直接跳转 */
  sl.forEach(function(s){
    s.addEventListener('click',function(e){
      var href=s.getAttribute('data-href');
      if(!href)return;
      if(href.charAt(0)==='#'){
        e.preventDefault();
        var sec=s.getAttribute('data-section');
        var target=href.slice(1);
        if(typeof go==='function' && document.getElementById(target)) go(target);
        if(sec&&typeof showSection==='function')showSection(sec);
        setTimeout(function(){
          var tgt=document.querySelector(href);
          if(tgt)tgt.scrollIntoView({behavior:'smooth'});
          if(window.__mlLoadLazy)window.__mlLoadLazy();
        },350);
      }else{
        window.location.href=href;
      }
    });
  });
})();



/* ===== 返回键深联动（折叠+页签统一 undo 栈） + 秒更新 + 位置/折叠态恢复 ===== */
(function(){
  var ds = Array.prototype.slice.call(document.querySelectorAll('details'));
  var curVer = (location.search.match(/[?&]ver=([^&]+)/) || [])[1] || (typeof v !== 'undefined' ? v : '');
  window.__mlFoldOpen = window.__mlFoldOpen || [];
  var mlFoldOpen = window.__mlFoldOpen;
  function foldIndex(d){ return mlFoldOpen.indexOf(d); }
  function foldPush(d){ if(d && d.open && foldIndex(d)<0) mlFoldOpen.push(d); }
  function foldRemove(d){ var i=foldIndex(d); if(i>=0) mlFoldOpen.splice(i,1); }
  /* 折叠是否仍在 DOM 且属于当前可见页签 */
  function foldVisible(d){
    if(!d || !document.body.contains(d)) return false;
    var pg=d.closest('.page');
    if(pg && !pg.classList.contains('on')) return false;
    return true;
  }
  /* 栈内当前有效（用户交互展开 + 仍可见 + 仍打开）的折叠，按入栈顺序 */
  function activeFolds(){
    return mlFoldOpen.filter(function(d){ return d && d.open && foldVisible(d); });
  }
  /* 切分区：非目标分区折叠一律出栈（程序化展开不入交互栈） */
  window.__mlFoldPrune = function(section){
    Array.prototype.slice.call(document.querySelectorAll('#manual details[data-section]')).forEach(function(d){
      if(d.getAttribute('data-section')!==section) foldRemove(d);
    });
  };

  /* 占位记录：只维护一条，popstate弹后立即重推，历史栈长度稳定不膨胀 */
  function pushPlaceholder(){
    try { history.pushState({ml:1}, ''); } catch(e){}
  }
  if (!history.state || history.state.ml !== 0) {
    try { history.replaceState({ml:0}, ''); } catch(e){}
  }
  pushPlaceholder();

  /* 初始分区兜底：导航无高亮时默认对齐 welfare 分区，避免首屏 curSec=null 入栈 */
  (function(){
    var curOn = document.querySelector('.guide-nav button.on');
    if(!curOn){
      var def = document.querySelector('.guide-nav button[data-section="welfare"]');
      if(def) def.classList.add('on');
    }
  })();

  /* 仅用户点击 summary 触发的折叠翻转才入返回栈；程序化 open 赋值不入栈（对齐既有返回栈规则：默认/程序展开不占返回层） */
  document.addEventListener('click', function(e){
    var sum = e.target && e.target.closest ? e.target.closest('summary') : null;
    if(!sum) return;
    var d = sum.parentElement;
    if(d && d.tagName==='DETAILS') d.__mlUser = true;
  }, true);
  document.addEventListener('toggle', function(e){
    var d = e.target;
    if(d.tagName!=='DETAILS') return;
    if(d.__mlUser){ d.__mlUser = false; d.open ? foldPush(d) : foldRemove(d); }
  }, true);

  /* popstate：收折叠(逐层)→回页签(JS栈)→退出；处理后重推占位保持栈稳定 */
  window.addEventListener('popstate', function(e){
    if (window.__fkBackConsumed){ window.__fkBackConsumed = false; return; }
    if (e.state && e.state.fk) return;
    var opens = activeFolds();
    if(opens.length){
      var last = opens[opens.length - 1];
      last.removeAttribute('open');
      foldRemove(last);
      pushPlaceholder();
      return;
    }
    var secs = window.__mlSections || [];
    if(secs.length){
      var prevSec = secs.pop();
      if(prevSec){
        if(typeof showSection === 'function') showSection(prevSec);
        pushPlaceholder();
        return;
      }
      /* 空值层：不落 showSection(null)，继续向下一层栈回退 */
    }
    var pages = window.__mlPages || [];
    if (pages.length) {
      var prev = pages.pop();
      showMlPage(prev);
      pushPlaceholder();
      return;
    }
    /* 无折叠、无上级页签：不重占位，交给浏览器原生后退 */
  });

  /* 状态快照：滚动 + 页签 + 展开的折叠 + hash */
  function snapState(){
    var openIds = [];
    ds.forEach(function(d,i){ if(d.open) openIds.push(i); });
    var curSecBtn = document.querySelector('.guide-nav button.on');
    var curSec = curSecBtn ? curSecBtn.getAttribute('data-section') : null;
    return { y: window.scrollY, page: curMlPage(), open: openIds, hash: location.hash,
             pages: window.__mlPages || [], sections: window.__mlSections || [], sec: curSec };
  }
  function restoreState(sv){
    if(!sv) return;
    ds.forEach(function(d){ d.removeAttribute('open'); });
    mlFoldOpen.length = 0;
    (sv.open||[]).forEach(function(i){ if(ds[i]) { ds[i].open = true; } });
    var pg = sv.page && document.getElementById(sv.page) ? sv.page : 'home';
    showMlPage(pg);
    window.scrollTo(0, sv.y || 0);
    window.__mlPages = sv.pages || [];
    window.__mlSections = sv.sections || [];
    if(sv.sec && typeof showSection === 'function') showSection(sv.sec);
  }

  /* 秒更新：URL ver 比较法 */
  function check(){
    if(document.hidden)return;
    fetch('version.json?_=' + Date.now(), {cache:'no-store'})
      .then(function(r){ return r.json(); })
      .then(function(d){
        if (d.v && d.v !== curVer) {
          try { sessionStorage.setItem('ml_pos', JSON.stringify(snapState())); } catch(e){}
          location.replace(location.pathname + '?ver=' + d.v);
        }
      }).catch(function(){});
  }
  setInterval(check, 300000);
  setTimeout(check, 60000);

  /* 版本刷新后原位恢复（只执行一次） */
  var restored = false;
  function doRestore(){
    if (restored) return;
    restored = true;
    try {
      var sv = JSON.parse(sessionStorage.getItem('ml_pos') || 'null');
      if (sv) { restoreState(sv); sessionStorage.removeItem('ml_pos'); }
    } catch(e){}
  }
  if(document.readyState !== 'loading'){ doRestore(); }
  window.addEventListener('load', doRestore);
})();

/* 懒加载补载：图片祖先曾在 display:none 内时 native lazy 不会触发，可见后强制补载 */
(function () {
  var lazy = document.querySelectorAll('img[loading="lazy"]');
  if (!lazy.length) return;
  function force(img) {
    if (!img.getAttribute('loading')) return;
    if (img.naturalWidth) { img.removeAttribute('loading'); return; }
    img.removeAttribute('loading');
    var s = img.getAttribute('src');
    if (s) img.src = s;
  }
  function forceVisible(root) {
    var arr = (root || document).querySelectorAll('img[loading="lazy"]');
    for (var i = 0; i < arr.length; i++) {
      if (arr[i].getClientRects().length) force(arr[i]);
    }
  }
  window.__mlLoadLazy = forceVisible;
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      for (var i = 0; i < entries.length; i++) {
        if (!entries[i].isIntersecting) continue;
        force(entries[i].target);
        io.unobserve(entries[i].target);
      }
    }, { rootMargin: '300px 0px' });
    for (var j = 0; j < lazy.length; j++) io.observe(lazy[j]);
  } else {
    forceVisible(document);
  }
  /* 兜底：折叠展开/分区切换/页签切换后补扫一次 */
  document.addEventListener('toggle', function (e) {
    if (e.target.tagName === 'DETAILS' && e.target.open) setTimeout(function () { forceVisible(e.target); }, 80);
  }, true);
})();

/* 内联事件属性委托（严格 CSP 下 inline handler 会被拦截） */
document.addEventListener('click', function (e) {
  var t = e.target;
  if (!t || !t.closest) return;
  var el;
  if ((el = t.closest('.guide-nav button[data-section]'))) {
    e.preventDefault();
    var secNav = el.getAttribute('data-section');
    var curOn = document.querySelector('.guide-nav button.on');
    var curSec = curOn ? curOn.getAttribute('data-section') : null;
    if(secNav && secNav!==curSec && curSec){ (window.__mlSections = window.__mlSections || []).push(curSec); }
    if (secNav && typeof showSection === 'function') showSection(secNav);
    if (window.__mlLoadLazy) window.__mlLoadLazy();
    return;
  }
  if ((el = t.closest('[data-go]'))) {
    e.preventDefault();
    if (typeof go === 'function') go(el.getAttribute('data-go'));
    var sec = el.getAttribute('data-section');
    if (sec) setTimeout(function () {
      if (typeof showSection === 'function') showSection(sec);
      if (window.__mlLoadLazy) window.__mlLoadLazy();
    }, 300);
    return;
  }
});

/* ===== 长图灯箱（外部脚本委托绑定，严格 CSP 下不使用内联 script；惰性取元素，兼容脚本先于灯箱 DOM 加载） ===== */
(function () {
  function getLb() { return document.getElementById('figLightbox'); }
  function getClose() { return document.getElementById('figLightboxClose'); }
  function open(src, alt) {
    var lb = getLb(); if (!lb) return;
    var img = lb.querySelector('img'); if (!img) return;
    img.src = src; img.alt = alt || '';
    lb.classList.add('on'); document.body.style.overflow = 'hidden';
  }
  function shut() {
    var lb = getLb(); if (!lb) return;
    var img = lb.querySelector('img');
    lb.classList.remove('on'); if (img) img.src = '';
    document.body.style.overflow = '';
  }
  document.addEventListener('click', function (e) {
    var img = e.target.closest('.fig-long img');
    if (img) { open(img.src, img.alt); return; }
    var lb = getLb(), close = getClose();
    if (e.target === lb || e.target === close) shut();
  });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') shut(); });
})();
