/* 바늘시계: 전자시계 옆에 아날로그 시계를 함께 표시. 1초마다 갱신. iOS12 Safari 호환 ES5. */
(function(){
  var header=document.querySelector('header');
  var clock=document.getElementById('clock');
  if(!header||!clock) return;
  var wrap=document.createElement('div');
  wrap.className='analog-clock';
  wrap.setAttribute('aria-hidden','true');
  wrap.style.cssText='-webkit-flex:none;flex:none;-webkit-align-self:center;align-self:center;width:68px;height:68px;margin-right:14px';
  var ticks='';
  for(var i=0;i<12;i++){
    var a=i*30*Math.PI/180;
    var big=(i%3===0);
    var r1=big?38:41;
    ticks+='<line x1="'+(50+r1*Math.sin(a))+'" y1="'+(50-r1*Math.cos(a))+'" x2="'+(50+45*Math.sin(a))+'" y2="'+(50-45*Math.cos(a))+'" stroke="#8b98a9" stroke-width="'+(big?3:1.5)+'" stroke-linecap="round"/>';
  }
  wrap.innerHTML='<svg viewBox="0 0 100 100" width="68" height="68">'
    +'<circle cx="50" cy="50" r="47" fill="#141c26" stroke="#33404f" stroke-width="2"/>'
    +ticks
    +'<line id="ac-hour" x1="50" y1="50" x2="50" y2="27" stroke="#e8edf2" stroke-width="5" stroke-linecap="round"/>'
    +'<line id="ac-min" x1="50" y1="50" x2="50" y2="16" stroke="#e8edf2" stroke-width="3.5" stroke-linecap="round"/>'
    +'<line id="ac-sec" x1="50" y1="57" x2="50" y2="13" stroke="#ff6b6b" stroke-width="1.5" stroke-linecap="round"/>'
    +'<circle cx="50" cy="50" r="3.5" fill="#e8edf2"/></svg>';
  header.insertBefore(wrap,header.firstChild);
  var hour=wrap.querySelector('#ac-hour');
  var min=wrap.querySelector('#ac-min');
  var sec=wrap.querySelector('#ac-sec');
  function tick(){
    var d=new Date();
    var s=d.getSeconds();
    var m=d.getMinutes()+s/60;
    var h=(d.getHours()%12)+m/60;
    hour.setAttribute('transform','rotate('+(h*30)+' 50 50)');
    min.setAttribute('transform','rotate('+(m*6)+' 50 50)');
    sec.setAttribute('transform','rotate('+(s*6)+' 50 50)');
  }
  tick();
  setInterval(tick,1000);
})();
