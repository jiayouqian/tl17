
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
  /* 新进入页签，重置分区级返回栈 */
  window.__mlSections = [];
}
