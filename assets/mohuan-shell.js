var v='v20261206220000';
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
    /* 注入到框架内容容器，而非 document.write 整页覆盖 */
    var target=document.getElementById('guide-content');
    if(target){
      target.innerHTML=html;
      var l=document.getElementById('loader');if(l)l.remove();
    }else{
      /* 兜底：容器缺失时直接写入，保证内容可见 */
      document.body.innerHTML=html;
    }
    if(location.search.indexOf('ver=')<0){
      history.replaceState(null,'','?ver='+v);
    }
  }catch(e){
    var l2=document.getElementById('loader');
    if(l2) l2.innerHTML='<div style="padding:40px;text-align:center;color:#c9a84c;">加载失败，请刷新重试</div>';
  }
})();
