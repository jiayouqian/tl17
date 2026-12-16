/* 脚本失败重试兜底：监听同域 <script> 加载失败（如托管侧间歇 503/超时），
   按 600/1200/1800ms 退避最多重拉 3 次，覆盖上游间歇抖动；监听挂 window，
   document.write 覆盖正文后依然存活；幂等防重复注册。 */
(function () {
  if (window.__retryHook) return;
  window.__retryHook = true;
  var MAX = 3;
  var delays = [600, 1200, 1800];
  var retries = Object.create(null);
  window.addEventListener('error', function (e) {
    var t = e.target;
    if (!t || t.tagName !== 'SCRIPT') return;
    var src = t.src;
    if (!src || src.indexOf(location.origin) !== 0) return; // 仅重试同域 self
    if (/retry-hook\.js/.test(src)) return;                  // hook 自身不重试，避免自循环
    var key = src.split('?')[0];                             // 去查询参数作为去重键
    var n = retries[key] || 0;
    if (n >= MAX) return;                                    // 超过上限不再重试，避免死循环
    retries[key] = n + 1;
    var delay = delays[n] || delays[delays.length - 1];
    setTimeout(function () {
      var s = document.createElement('script');
      s.src = src + (src.indexOf('?') >= 0 ? '&' : '?') + 'retry=' + Date.now();
      document.head.appendChild(s);
    }, delay);
  }, true);
})();
