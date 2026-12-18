var v='v20261218000004';
(function(){
  var m=location.search.match(/ver=([^&]+)/);
  if(m && m[1]!==v){
    location.replace('?ver='+v);
    return;
  }
  try{
    var b64=B64A+B64B+B64C;
    var raw=atob(b64);
    var arr=new Uint8Array(raw.length);
    for(var i=0;i<raw.length;i++)arr[i]=raw.charCodeAt(i);
    var html=pako.inflateRaw(arr,{to:'string'});
    var csp="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; connect-src 'self' https://tlbb.hfynxx.top; frame-ancestors 'none'; form-action 'self'; base-uri 'self';";
    html=html.replace(/<head([^>]*)>/i,'<head$1><meta http-equiv="Content-Security-Policy" content="'+csp+'"><meta name="referrer" content="strict-origin-when-cross-origin">');
    setTimeout(function(){
      document.open();document.write(html);document.close();
      var l=document.getElementById('loader');if(l)l.remove();
      var back=document.createElement('a');
      back.href='tianlong.html';
      back.textContent='‹ 返回天龙专区';
      back.style.cssText='position:fixed;top:10px;top:max(10px,env(safe-area-inset-top));left:12px;z-index:120;display:inline-flex;align-items:center;gap:4px;padding:6px 12px;font-size:12px;color:#b6a584;text-decoration:none;border:1px solid #33271a;border-radius:999px;background:rgba(13,31,21,.72);backdrop-filter:blur(6px);letter-spacing:1px;';
      document.body.appendChild(back);
    },0);
    if(location.search.indexOf('ver=')<0){
      history.replaceState(null,'','?ver='+v);
    }
  }catch(e){
    var l2=document.getElementById('loader');
    if(l2) l2.innerHTML='<div style="padding:40px;text-align:center;color:#c9a84c;">加载失败，请刷新重试</div>';
  }
})();
