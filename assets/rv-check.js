/* 版本校验：打开后比对 version.json 最新版本与本脚本内置 PAGE 版本号，
   仅当远程版本更新时才带新版本号强制导航重载一次；同版本首访不再无谓重载。
   sessionStorage 兜底防循环；拉取失败保持现状不白屏。 */
(function () {
  var KEY = 'rv_reloaded_v';
  /* 页面当前版本（与 version.json 保持一致；外部脚本常量，避免内联脚本被 CSP 拦截） */
  var PAGE = 'v20261218000009';

  fetch('version.json?t=' + Date.now(), { cache: 'no-store' })
    .then(function (r) { return r.json(); })
    .then(function (d) {
      if (!d || !d.v) return;
      // 本地版本已是最新，不刷新
      if (d.v === PAGE) return;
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
