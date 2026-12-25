/* 首页门户：标签筛选 + 跨品类总搜。索引见 home-search-index.js。
   纯外链脚本，事件委托，不使用内联 onclick（符合本站 CSP）。 */
(function () {
  var I = window.HOME_INDEX || { tl: [], cq: [] };
  var ALL = I.tl.concat(I.cq).map(function (g, i) {
    return Object.assign({}, g, { __kind: i < I.tl.length ? '天龙' : '传奇' });
  });

  var searchEl = document.getElementById('homeSearch');
  var tabsEl = document.getElementById('homeTabs');
  var bodyEl = document.getElementById('homeBody');
  var state = { tab: 'all', kw: '' };

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function card(item) {
    var thumb = item.thumb
      ? '<img class="thumb-img" src="' + esc(item.thumb) + '" alt="' + esc(item.name) + '" width="46" height="46" decoding="async">'
      : '<span class="thumb-tx">' + esc(item.name.charAt(0)) + '</span>';
    return '<a class="card" href="' + esc(item.url) + '">' +
      '<span class="thumb">' + thumb + '</span>' +
      '<span class="tl-info"><h3>' + esc(item.name) + '</h3>' +
      '<p>' + esc(item.slogan) + '</p>' +
      '<span class="card-meta"><span class="badge">' + esc(item.badge) + '</span></span></span>' +
      '<span class="arrow">›</span></a>';
  }

  function picksTagCls(tag) {
    if (tag === '新游') return 't-new';
    if (tag === '热门') return 't-hot';
    return '';
  }

  function renderPicks() {
    var picks = I.picks || [];
    var box = document.getElementById('homePicks');
    if (!box) return;
    var section = box.closest('.picks');
    if (!picks.length) { if (section) section.style.display = 'none'; return; }

    var multi = picks.length > 1;
    box.classList.toggle('multi', multi);
    box.innerHTML = picks.map(function (p, i) {
      var thumb = p.thumb
        ? '<img class="thumb-img" src="' + esc(p.thumb) + '" alt="' + esc(p.name) + '" width="54" height="54" decoding="async">'
        : '<span class="thumb-tx">' + esc(p.name.charAt(0)) + '</span>';
      return '<a class="picks-slide' + (i === 0 ? ' on' : '') + '" href="' + esc(p.url) + '">' +
        '<span class="thumb">' + thumb + '</span>' +
        '<span class="tl-info"><h3>' + esc(p.name) + '</h3><p>' + esc(p.slogan) + '</p>' +
        '<span class="picks-meta"><span class="badge">' + esc(p.badge) + '</span>' +
        '<span class="picks-tag ' + picksTagCls(p.tag) + '">' + esc(p.tag || '主推') + '</span></span></span></a>';
    }).join('');

    if (!multi) return;

    box.innerHTML += '<div class="picks-dots">' + picks.map(function (_, i) {
      return '<button class="picks-dot' + (i === 0 ? ' on' : '') + '" data-i="' + i + '" type="button" aria-label="第' + (i + 1) + '张"></button>';
    }).join('') + '</div>';

    var cur = 0, timer = null;
    var slides = [].slice.call(box.querySelectorAll('.picks-slide'));
    var dots = [].slice.call(box.querySelectorAll('.picks-dot'));
    function show(i) {
      cur = i;
      slides.forEach(function (s, k) { s.classList.toggle('on', k === i); });
      dots.forEach(function (d, k) { d.classList.toggle('on', k === i); });
    }
    function next() { show((cur + 1) % picks.length); }
    timer = setInterval(next, 5000);
    box.addEventListener('click', function (e) {
      var d = e.target.closest('.picks-dot');
      if (!d) return;
      clearInterval(timer);
      show(+d.getAttribute('data-i'));
      timer = setInterval(next, 5000);
    });
  }

  function group(title, count, items, moreUrl) {
    var html = '<div class="sec-hd"><span class="left"><b>' + esc(title) + '</b></span><em>' + esc(count) + '</em></div>';
    html += '<div class="list">' + items.map(card).join('') + '</div>';
    html += '<a class="more" href="' + esc(moreUrl) + '">查看全部 ›</a>';
    return '<section class="group">' + html + '</section>';
  }

  function renderGroups() {
    var tl = I.tl.slice(0, 3), cq = I.cq.slice(0, 3);
    var html = '';
    if (state.tab !== 'cq') html += group('武侠天龙', I.tl.length + ' 个版本', tl, 'tianlong.html?ver=v20261225000001');
    if (state.tab !== 'tl') html += group('传奇 · 武侠', I.cq.length + ' 款', cq, 'cq.html');
    bodyEl.innerHTML = html || '<p class="empty">该分类暂未上架游戏</p>';
  }

  function matches(item, kw) {
    var hay = (item.name + ' ' + (item.slogan || '') + ' ' + (item.badge || '') + ' ' + (item.__kind || '')).toLowerCase();
    return hay.indexOf(kw) > -1;
  }

  function renderResults() {
    var kw = state.kw;
    var kindMap = { tl: '天龙', cq: '传奇' };
    var list = ALL.filter(function (g) {
      if (state.tab !== 'all' && g.__kind !== kindMap[state.tab]) return false;
      return matches(g, kw);
    });
    if (!list.length) {
      bodyEl.innerHTML = '<p class="empty">没有找到匹配的游戏，换个关键词试试</p>';
      return;
    }
    bodyEl.innerHTML = '<div class="sec-hd"><span class="left"><b>搜索结果</b></span><em>' + list.length + ' 款</em></div>' +
      '<div class="list">' + list.map(card).join('') + '</div>';
  }

  function render() {
    if (state.kw) renderResults(); else renderGroups();
  }

  // 标签筛选（预留品类 data-disabled 不响应）
  if (tabsEl) {
    tabsEl.addEventListener('click', function (e) {
      var t = e.target.closest('[data-tab]');
      if (!t || t.getAttribute('data-disabled')) return;
      state.tab = t.getAttribute('data-tab');
      tabsEl.querySelectorAll('[data-tab]').forEach(function (b) { b.classList.toggle('on', b === t); });
      render();
    });
  }

  // 总搜
  if (searchEl) {
    var timer = null;
    searchEl.addEventListener('input', function () {
      clearTimeout(timer);
      timer = setTimeout(function () {
        state.kw = searchEl.value.trim().toLowerCase();
        render();
      }, 160);
    });
  }

  renderPicks();
  render();
})();
