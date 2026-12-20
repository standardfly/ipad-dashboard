/* 바늘시계 크게, 전자시계는 바늘 아래에 함께 표시. 1초마다 갱신. iOS12 Safari 호환 ES5. */
(function(){
  var header=document.querySelector('header');
  var clock=document.getElementById('clock');
  if(!header||!clock) return;
  var wrap=document.createElement('div');
  wrap.className='analog-clock';
  wrap.style.cssText='-webkit-flex:none;flex:none;-webkit-align-self:center;align-self:center;width:124px;margin-right:16px;text-align:center';
  var ticks='';
  for(var i=0;i<12;i++){
    var a=i*30*Math.PI/180;
    var big=(i%3===0);
    var r1=big?38:41;
    ticks+='<line x1="'+(50+r1*Math.sin(a))+'" y1="'+(50-r1*Math.cos(a))+'" x2="'+(50+45*Math.sin(a))+'" y2="'+(50-45*Math.cos(a))+'" stroke="#8b98a9" stroke-width="'+(big?3:1.5)+'" stroke-linecap="round"/>';
  }
  wrap.innerHTML='<svg viewBox="0 0 100 100" width="116" height="116" aria-hidden="true">'
    +'<circle cx="50" cy="50" r="47" fill="#141c26" stroke="#33404f" stroke-width="2"/>'
    +ticks
    +'<line id="ac-hour" x1="50" y1="50" x2="50" y2="27" stroke="#e8edf2" stroke-width="5" stroke-linecap="round"/>'
    +'<line id="ac-min" x1="50" y1="50" x2="50" y2="16" stroke="#e8edf2" stroke-width="3.5" stroke-linecap="round"/>'
    +'<line id="ac-sec" x1="50" y1="57" x2="50" y2="13" stroke="#ff6b6b" stroke-width="1.5" stroke-linecap="round"/>'
    +'<circle cx="50" cy="50" r="3.5" fill="#e8edf2"/></svg>';
  header.insertBefore(wrap,header.firstChild);
  clock.style.cssText='font-size:30px;line-height:1.15;text-align:center;margin-top:2px';
  wrap.appendChild(clock);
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
/* v12: 날짜와 전자시계를 바늘시계 오른쪽에 붙여 한 덩어리로 표시 (ES5) */
(function(){
  var wrap=document.querySelector('.analog-clock');
  var date=document.getElementById('date');
  var clock=document.getElementById('clock');
  if(!wrap||!clock) return;
  var side=document.createElement('div');
  side.className='clock-side';
  side.style.cssText='display:-webkit-flex;display:flex;-webkit-flex-direction:column;flex-direction:column;-webkit-justify-content:center;justify-content:center;text-align:left';
  if(date) side.appendChild(date);
  side.appendChild(clock);
  wrap.style.width='auto';
  wrap.style.display='-webkit-flex';
  wrap.style.display='flex';
  wrap.style.webkitAlignItems='center';
  wrap.style.alignItems='center';
  wrap.style.textAlign='left';
  var svg=wrap.querySelector('svg');
  if(svg){svg.style.webkitFlex='none';svg.style.flex='none';svg.style.marginRight='14px';}
  wrap.appendChild(side);
})();
