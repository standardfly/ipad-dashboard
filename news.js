/* 최신 뉴스: Google 뉴스 한국판 RSS를 rss2json으로 읽어 오른쪽 위에 표시. 10분마다 갱신 + 수동 새로고침 버튼. iOS12 Safari 호환 ES5. */
(function(){
  var main=document.querySelector('main');
  var market=document.querySelector('.market');
  if(!main||!market) return;
  var sec=document.createElement('section');
  sec.className='card news';
  var h=document.createElement('h2');
  h.textContent='최신 뉴스';
  var list=document.createElement('ul');
  list.className='news-list';
  list.id='news-list';
  var li0=document.createElement('li');
  li0.className='news-empty';
  li0.textContent='불러오는 중…';
  list.appendChild(li0);
  sec.appendChild(h);
  sec.appendChild(list);
  main.insertBefore(sec,market);
  function pad(n){return (n<10?'0':'')+n;}
  function timeText(s){
    var m=/^(\d{4})-(\d{2})-(\d{2}) (\d{2}):(\d{2})/.exec(s||'');
    if(!m) return '';
    var d=new Date(Date.UTC(+m[1],+m[2]-1,+m[3],+m[4],+m[5]));
    var k=new Date(d.getTime()+9*60*60*1000);
    return pad(k.getUTCHours())+':'+pad(k.getUTCMinutes());
  }
  function render(items){
    list.innerHTML='';
    var n=Math.min(items.length,6);
    for(var i=0;i<n;i++){
      var it=items[i];
      var title=it.title||'';
      var src='';
      var cut=title.lastIndexOf(' - ');
      if(cut>0){src=title.slice(cut+3);title=title.slice(0,cut);}
      var li=document.createElement('li');
      var a=document.createElement('a');
      a.href=it.link||'#';
      a.target='_blank';
      a.rel='noopener';
      a.textContent=title;
      var meta=document.createElement('span');
      meta.className='news-meta';
      meta.textContent=(src?src+' ':'')+timeText(it.pubDate);
      li.appendChild(a);
      li.appendChild(meta);
      list.appendChild(li);
    }
    if(!n){
      var e=document.createElement('li');
      e.className='news-empty';
      e.textContent='뉴스를 불러오지 못했습니다';
      list.appendChild(e);
    }
  }
  function loadNews(){
    var url='https://api.rss2json.com/v1/api.json?count=6&rss_url='+encodeURIComponent('https://news.google.com/rss?hl=ko&gl=KR&ceid=KR:ko');
    var x=new XMLHttpRequest();
    x.open('GET',url,true);
    x.onreadystatechange=function(){
      if(x.readyState!==4) return;
      try{
        var j=JSON.parse(x.responseText);
        if(j&&j.items) render(j.items);
      }catch(e){}
    };
    x.send();
  }
  window.loadNews=loadNews;
  loadNews();
  setInterval(loadNews,3600000);
  var header=document.querySelector('header');
  if(header){
    var btn=document.createElement('button');
    btn.type='button';
    btn.className='refresh-btn';
    btn.textContent='↻ 새로고침';
    btn.onclick=function(){
      btn.disabled=true;
      btn.textContent='갱신 중…';
      if(window.loadWeather) window.loadWeather();
      if(window.loadData) window.loadData();
      loadNews();
      setTimeout(function(){btn.disabled=false;btn.textContent='↻ 새로고침';},1500);
    };
    header.appendChild(btn);
  }
})();
