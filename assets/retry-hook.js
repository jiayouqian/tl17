/* 脚本失败重试兜底：监听同域 <script> 加载失败（如托管侧间歇 503/超时），每个源仅重拉一次。
   监听挂在 window 上，document.write 覆盖正文后依然存活；幂等防重复注册。 */
(function () {
  if (window.__retryHook) return;
  window.__retryHook = true;
  var tried = Object.create(null);
  window.addEventListener('error', function (e) {
    var t = e.target;
    if (!t || t.tagName !== 'SCRIPT') return;
    var src = t.src;
    if (!src || src.indexOf(location.origin) !== 0) return; // 仅重试同域 self
    if (/retry-hook\.js/.test(src)) return;                  // hook 自身不重试，避免自循环
    var key = src.split('?')[0];                             // 去查询参数作为去重键，避免 retry 参数导致重复重试
    if (tried[key]) return;                                  // 每个资源仅重试一次
    tried[key] = true;
    var s = document.createElement('script');
    s.src = src + (src.indexOf('?') >= 0 ? '&' : '?') + 'retry=' + Date.now();
    document.head.appendChild(s);
  }, true);
})();
