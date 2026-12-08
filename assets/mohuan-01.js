
  function showSection(section){
    var titles = {welfare:'福利礼包', strategy:'新手攻略', huanhua:'幻化战力'};
    document.getElementById('section-title').innerText = titles[section] || '游戏攻略';
    var ds = document.querySelectorAll('#manual details[data-section]');
    for(var i=0;i<ds.length;i++){
      if(ds[i].getAttribute('data-section')===section){
        ds[i].style.display='block';
        ds[i].open = true;
      }else{
        ds[i].style.display='none';
        ds[i].open = false;
      }
    }
    /* 分区导航按钮高亮联动 */
    var navBtns = document.querySelectorAll('.guide-nav button[data-section]');
    for(var n=0;n<navBtns.length;n++){
      navBtns[n].classList.toggle('on', navBtns[n].getAttribute('data-section')===section);
    }
    var subDs = document.querySelectorAll('#manual .sub-details');
    for(var j=0;j<subDs.length;j++){ subDs[j].open = false; }
    var first = document.querySelector('#manual details[data-section="'+section+'"]');
    if(first){ first.open=true; }
    setTimeout(function(){
      var ds2 = document.querySelectorAll('#manual details[data-section="'+section+'"]');
      for(var i=0;i<ds2.length;i++){ ds2[i].open=true; }
      var subDs2 = document.querySelectorAll('#manual .sub-details');
      for(var k=0;k<subDs2.length;k++){ subDs2[k].open=false; }
    }, 100);
    /* 切分区：非目标分区折叠退出返回栈（程序化展开不占返回层） */
    if(typeof window.__mlFoldPrune==='function') window.__mlFoldPrune(section);
    window.scrollTo(0,0);
  }
