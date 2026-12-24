/* ===== 门户版本关键词搜索（实时过滤，纯原生，外链注入） ===== */
(function () {
  if (window.__tlSearchInjected) { return; }
  window.__tlSearchInjected = true;

  var box = document.getElementById('tlSearch');
  var list = document.querySelector('.tl-list');
  var empty = document.getElementById('tlEmpty');
  if (!box || !list) { return; }

  var cards = Array.prototype.slice.call(list.querySelectorAll('.tl-card'));

  function norm(s) {
    return (s || '').toLowerCase().replace(/\s+/g, '');
  }

  function cardText(c) {
    var h = c.querySelector('h3');
    var p = c.querySelector('p');
    var b = c.querySelector('.tl-badge');
    return norm((h ? h.innerText : '') + ' ' + (p ? p.innerText : '') + ' ' + (b ? b.innerText : ''));
  }

  function match(c, q) {
    var txt = cardText(c);
    return q.split(/\s+/).every(function (k) { return txt.indexOf(k) >= 0; });
  }

  function render() {
    var q = norm(box.value);
    var vis = 0;
    cards.forEach(function (c) {
      var ok = !q || match(c, q);
      c.style.display = ok ? '' : 'none';
      if (ok) { vis++; }
    });
    if (empty) { empty.hidden = vis > 0; }
  }

  box.addEventListener('input', render);
  render();
})();
