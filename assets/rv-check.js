/* 版本校验：工具浏览器缓存旧门户时，打开后比对 version.json 最新版本，
   不一致则带新版本号强制导航重载一次；sessionStorage 兜底防循环；拉取失败保持现状不白屏。 */
(function () {
  var KEY = 'rv_reloaded_v';

  function currentRv() {
    var m = location.search.match(/rv=([^&]+)/);
    return m ? decodeURIComponent(m[1]) : '';
  }

  fetch('version.json?t=' + Date.now(), { cache: 'no-store' })
    .then(function (r) { return r.json(); })
    .then(function (d) {
      if (!d || !d.v) return;
      // 当前页已是最新版本，不刷新
      if (currentRv() === d.v) return;
      // 本会话已为该新版本重载过一次，兜底防循环
      var reloaded = false;
      try { reloaded = sessionStorage.getItem(KEY) === d.v; } catch (e) {}
      if (reloaded) return;
      try { sessionStorage.setItem(KEY, d.v); } catch (e) {}
      // 仅替换 rv 参数，保留其余查询串与 hash
      var rest = location.search.replace(/[?&]rv=[^&]*/, '');
      rest = rest.replace(/^&/, '?');
      var sep = rest ? '&' : '?';
      location.replace(location.pathname + rest + sep + 'rv=' + encodeURIComponent(d.v) + location.hash);
    })
    .catch(function () {});
})();
