
(function(){
  // 每次打开强制回源加载最新数据（cache:'no-store' 绕过浏览器缓存，时间戳参数绕过 CDN 缓存）→ 秒更新
  function fetchText(u){
    var ctrl = new AbortController();
    var timer = setTimeout(function(){ ctrl.abort(); }, 9000);
    return fetch(u, {cache:'no-store', signal: ctrl.signal})
      .then(function(r){ clearTimeout(timer); return r.text(); })
      .catch(function(e){ clearTimeout(timer); throw e; });
  }
  function extractVar(txt, name){
    var m = txt.match(new RegExp('var\\s+' + name + '\\s*=\\s*"([^"]+)"'));
    if(!m){ throw new Error('数据段缺失: '+name); }
    return m[1];
  }
  function fail(e){
    document.getElementById('ld').textContent = '加载失败，请刷新重试';
    console.error(e);
  }
  /* 解压兜底：优先原生 DecompressionStream；旧 WebView/国内浏览器不支持时回退 pako.ungzip，避免白屏 */
  function decompress(u8){
    if (typeof DecompressionStream !== 'undefined') {
      var ds = new DecompressionStream('gzip');
      var stream = new Blob([u8]).stream().pipeThrough(ds);
      return new Response(stream).text();
    }
    if (window.pako && pako.ungzip) {
      return Promise.resolve(pako.ungzip(u8, {to:'string'}));
    }
    return Promise.reject(new Error('当前浏览器不支持解压，请更换或升级浏览器'));
  }
  var ts = Date.now();
  Promise.all([
    fetchText('chuangqi_d1.js?ts='+ts),
    fetchText('chuangqi_d2.js?ts='+ts)
  ]).then(function(rs){
    var B64 = extractVar(rs[0], 'B64A') + extractVar(rs[1], 'B64B');
    var bin = atob(B64);
    var u8 = new Uint8Array(bin.length);
    for(var i=0;i<bin.length;i++){ u8[i]=bin.charCodeAt(i); }
    return decompress(u8);
  }).then(function(txt){
    /* document.open() 会清空壳层 <head>，CSP 必须随解码内容一起写回，否则运行时完全失效 */
    var csp="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob: https://yqcdn.fuhua95.com https://oss.cyjxcfkjgame.com https://cyjxcfkjgame2.oss-cn-hangzhou.aliyuncs.com https://file.648wl.com https://dysdk.72yx.com https://media.doubao.com; connect-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'self';";
    txt=txt.replace(/<head([^>]*)>/i,'<head$1><meta http-equiv="Content-Security-Policy" content="'+csp+'"><meta name="referrer" content="strict-origin-when-cross-origin">');
    document.open();
    document.write(txt);
    document.close();
  }).catch(fail);
})();


(function(){
  /* 首载盖章：把当前版本写入 URL ?ver= 一次（replace，不入栈）。
     真实页据此得到 curVer，首访不触发自刷白屏；后续秒更新一律由真实页 URL ver 比较法负责，
     壳层不再做轮询，避免与真实页双重检测、也避免发版忘改 __ver 时每 3 秒死循环 reload。
     注意：__ver 必须与 cq_version.json 的 v 保持一致，否则首访会被真实页判旧、多刷一次。 */
  var __ver='v20261217000006';
  if(!location.search.match(/[?&]ver=/)){
    /* 保留 location.hash：#/game/xxx 深链直达详情页，否则 replaceState 会丢 hash */
    try{ history.replaceState(null,'', location.pathname + '?ver=' + __ver + location.hash); }catch(e){}
  }
})();
