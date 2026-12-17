
function curMlPage(){ var on=document.querySelector('.page.on'); return on?on.id:'home'; }
function showMlPage(n){
  document.querySelectorAll('.page').forEach(p=>p.classList.remove('on'));
  document.getElementById(n).classList.add('on');
  window.scrollTo(0,0);
}
/* 页签切换入栈，手机返回键逐级退回上一个页签（不直接退出文档） */
function go(n){
  var cur = curMlPage();
  if(n===cur || !document.getElementById(n)) return;
  showMlPage(n);
  /* 页签层级入 JS 栈（不 pushState，历史栈只放占位记录） */
  (window.__mlPages = window.__mlPages || []).push(cur);
}
function scrollToSec(i,e){
  e.preventDefault();
  var secs=document.querySelectorAll('#manual>details');
  if(secs[i]){secs[i].scrollIntoView({behavior:'smooth',block:'start'});secs[i].open=true;}
}
function copyText(txt, btn) {
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(txt).then(function () { flash(btn); }).catch(function () { legacyCopy(txt, btn); });
  } else { legacyCopy(txt, btn); }
}
function legacyCopy(txt, btn) {
  var ta = document.createElement('textarea');
  ta.value = txt; ta.style.cssText = 'position:fixed;opacity:0;';
  document.body.appendChild(ta); ta.select();
  try { document.execCommand('copy'); flash(btn); } catch (e) {}
  document.body.removeChild(ta);
}
function flash(btn) {
  var old = btn.textContent; btn.textContent = '已复制';
  setTimeout(function () { btn.textContent = old; }, 1400);
}
