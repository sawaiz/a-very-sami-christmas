'use strict';
// Times inside this component are playback seconds in the selected edition.
const score=(()=>{
  let lines,active,loop,voice,bass,contour,ctx,width,head,scale,lastFrame;
  const ink='#07383a',red='#aa3519',gap=4.5;
  const spoke={
    '01':[[94.7,96],[190.6,192]], '03':[[70.9,83.3]],
    '04':[[18,23.8],[53.2,67.8],[79.3,82.8],[127.2,135],[171.6,186.5]],
    '05':[[0,20.2]], '06':[[0,2.6],[66.3,97.3]]
  };
  function parse(text){
    const map={};
    let section;
    for(const row of text.trim().split(/\r?\n/)){
      if(row.startsWith('#'))section=map[row.slice(1)]=[];
      else if(row){
        const split=row.indexOf(' ');
        section.push({at:Number(row.slice(0,split)),text:row.slice(split+1)});
      }
    }
    return map;
  }
  function lineAt(t){
    let i=0;
    while(i+1<lines.length && lines[i+1].at<=t+.0001)i++;
    return i;
  }
  function resetLoop(){
    loop=null;
    $('phrase').setAttribute('aria-pressed','false');
  }
  function jump(i){
    if(lines[i])go(lines[i].at,true);
  }
  function scrollToLine(){
    const box=$('allLines'),b=box.children[active];
    if(!box.hidden && b)box.scrollTop=b.offsetTop-(box.clientHeight-b.offsetHeight)/2;
  }
  function init(){
    ctx=$('staff').getContext('2d');
    $('scorePlay').disabled=false;
    $('scorePlay').onclick=()=>$('play').click();
    $('scoreSpeed').onclick=()=>$('speed').click();
    $('backLine').onclick=()=>jump(active-1);
    $('nowLine').onclick=()=>jump(active);
    $('upLine').onclick=$('forwardLine').onclick=()=>jump(active+1);
    $('showLines').onclick=()=>{
      const box=$('allLines');
      box.hidden=!box.hidden;
      $('showLines').textContent=box.hidden?'All lyrics +':'Close lyrics −';
      $('showLines').setAttribute('aria-expanded',!box.hidden);
      scrollToLine();
    };
    $('phrase').onclick=()=>{
      if(loop)return resetLoop();
      if(audio.loop)$('repeat').click();
      loop={start:lines[active].at,end:lines[active+1]?.at??version().duration};
      $('phrase').setAttribute('aria-pressed','true');
      seekTo(loop.start);
      start();
    };
    audio.addEventListener('timeupdate',checkLoop);
    $('scoreSeek').oninput=e=>go(+e.target.value);
    $('staff').onclick=e=>{if(e.offsetX>=44)go(cursor()+(e.offsetX-head)/scale)};
  }
  function checkLoop(){
    if(loop&&!audio.paused&&cursor()>=loop.end)seekTo(loop.start);
  }
  function repeatEnd(){
    if(!loop)return false;
    seekTo(loop.start);
    start();
    return true;
  }
  function load(){
    resetLoop();
    active=-1;
    lastFrame=-1;
    const r=track(), d=version().duration;
    const cut=t=>index===7&&edited()&&t>=59.2&&t<70.58;
    lines=r.lines.filter(l=>!cut(l.at)&&timeLocal(l.at)<d).map(l=>({...l,at:timeLocal(l.at)}));
    $('sheetTitle').textContent=r.id+' · '+r.title;
    $('scoreSeek').max=d;
    $('allLines').replaceChildren(...lines.map((l,i)=>{
      const b=document.createElement('button'),time=document.createElement('small');
      time.textContent=fmt(l.at);
      b.append(time,l.text);
      b.onclick=()=>jump(i);
      return b;
    }));
    bass=visibleNotes.map(([t,len,m])=>[timeLocal(t),Math.min(timeLocal(t)+len,d),m+12]);
    // Exclude speech and instrumental cues. Keep humming, scat and wordless singing.
    contour=Array.from({length:Math.ceil(d*50)},(_,i)=>{
      const t=i/50, live=timeLive(t);
      const lyric=lines[lineAt(t)].text;
      if(/^\[(?!Scat|Humming|Wordless)/.test(lyric))return 0;
      if(spoke[r.id]?.some(([a,b])=>live>=a&&live<b))return 0;
      return (r.pitch[Math.round(live*50)]||0)/10;
    });
    // Group sustained pitches, ignoring momentary deviations in vibrato.
    voice=[];
    let p=0,from=0;
    for(let i=0;i<=contour.length;i++){
      const m=contour[i]||0;
      if(Math.abs(m-p)<.78)continue;
      if(p&&i-from>=7){
        const prev=voice.at(-1);
        if(prev&&prev[2]===p&&from/50-prev[1]<.09)prev[1]=i/50;
        else voice.push([from/50,i/50,p]);
      }
      p=Math.round(m);
      from=i;
    }
  }
  function showLine(i){
    if(i===active)return;
    const buttons=$('allLines').children;
    if(active>=0)buttons[active].removeAttribute('aria-current');
    active=i;
    buttons[i].setAttribute('aria-current','true');
    $('nowLine').textContent=lines[i].text;
    $('upLine').textContent=lines[i+1]?.text||'';
    $('backLine').disabled=!i;
    $('forwardLine').disabled=$('upLine').disabled=!lines[i+1];
    scrollToLine();
  }
  function stroke(x,y,x2,y2,c,w=1){
    ctx.strokeStyle=c;ctx.lineWidth=w;ctx.beginPath();
    ctx.moveTo(x,y);ctx.lineTo(x2,y2);ctx.stroke();
  }
  function dot(x,y,r,c){
    ctx.fillStyle=c;ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);ctx.fill();
  }
  function degree(m){
    return 7*Math.floor(m/12)+[0,0,1,2,2,3,3,4,5,5,6,6][m%12];
  }
  const vocalY=m=>76-gap*(degree(m)-degree(64));
  const bassY=m=>188-gap*(degree(m)-degree(43));
  function clefs(){
    ctx.fillStyle=ink;
    ctx.fill(new Path2D('M26 65C9 74 35 88 38 68C40 52 13 56 24 72Q13 68 20 59C27 51 42 57 41 68C40 86 8 81 13 62C15 53 34 46 31 34Q21 39 25 54L33 89C35 102 17 102 19 92C21 86 30 92 23 96Q32 99 31 89L23 51Q19 37 29 28C43 43 20 53 18 64Q16 74 26 77Q17 71 26 65Z'));
    ctx.fill(new Path2D('M12 186C33 178 36 148 21 153Q15 154 15 160C24 154 26 169 17 166C8 163 16 147 28 152C44 159 32 183 12 187Z'));
    dot(39,156.5,2,ink);dot(39,165.5,2,ink);
  }
  function draw(t){
    checkLoop();
    const frame=Math.floor(50*t);
    const el=$('staff'), w=el.clientWidth, h=el.clientHeight;
    if(lastFrame===frame&&width===w)return;
    lastFrame=frame;
    showLine(lineAt(t));
    const m=contour[frame];
    $('vocalPitch').textContent=m?'Voice  '+note(Math.round(m))+' · '+Math.round(440*2**((m-69)/12))+' Hz':'Voice  —';
    $('scoreSeek').value=t;
    $('scoreSeek').setAttribute('aria-valuetext',fmt(t));
    if(width!==w){
      width=w;
      const ratio=window.devicePixelRatio||1;
      el.width=w*ratio;el.height=h*ratio;ctx.scale(ratio,ratio);
      head=Math.max(94,.29*w);
      scale=w<500?109:128;
    }
    const x=s=>head+scale*(s-t);
    ctx.clearRect(0,0,w,h);
    for(const y of [76,188]){
      for(let j=0;j<=4;j++)stroke(9,y-9*j,w,y-9*j,'#53605599');
    }
    stroke(9,40,9,188,ink,1.3);
    clefs();
    ctx.save();ctx.beginPath();ctx.rect(46,0,w-46,h);ctx.clip();
    ctx.font='12px sans-serif';ctx.textAlign='center';
    const start=Math.max(0,t-head/scale),end=Math.min(version().duration,t+(w-head)/scale);
    for(let s=Math.ceil(start);s<=end;s++){
      stroke(x(s),24,x(s),203,'#58390322');
      ctx.fillStyle='#665841';ctx.fillText(fmt(s),x(s),15);
    }
    // Continuous contour is relative to the nearest written note.
    ctx.beginPath();
    let last=0;
    for(let i=Math.floor(start*50);i<=end*50;i++){
      const p=contour[i];
      if(p){
        const nearest=Math.round(p),y=vocalY(nearest)-(p-nearest)*2.65;
        if(!last||Math.abs(last-p)>3)ctx.moveTo(x(i/50),y);
        else ctx.lineTo(x(i/50),y);
      }
      last=p;
    }
    ctx.lineWidth=2.2;ctx.strokeStyle='#e65c32bc';ctx.stroke();
    for(const [events,yAt,bottom] of [[voice,vocalY,76],[bass,bassY,188]]){
      for(const [a,b,p] of events){
        if(a>end+.15)break;
        if(b<start)continue;
        const u=x(a),y=yAt(p),on=t>=a&&t<b;
        const color=on?red:b<=t?'#677568':ink;
        stroke(u,y,x(b),y,on?'#cb421f88':'#30655d47',4);
        for(let l=bottom+9;l<=y;l+=9)stroke(u-9,l,u+9,l,color);
        for(let l=bottom-45;l>=y;l-=9)stroke(u-9,l,u+9,l,color);
        const dir=y>=bottom-18?1:-1;
        stroke(u+dir*5,y,u+dir*5,y-dir*25,color,1.3);
        ctx.beginPath();ctx.ellipse(u,y,5.9,4.1,-.38,0,Math.PI*2);
        ctx.fillStyle=color;ctx.fill();
        if(names[p%12].length>1){
          ctx.font='17px serif';ctx.fillText(names[p%12][1],u-11,y+5);
        }
      }
    }
    stroke(head,23,head,205,red,1.5);
    ctx.fillStyle=red;ctx.beginPath();ctx.moveTo(head-5,21);ctx.lineTo(head+5,21);ctx.lineTo(head,29);ctx.fill();
    if(m)dot(head,vocalY(Math.round(m))-(m-Math.round(m))*2.65,4.6,red);
    ctx.restore();
  }
  return {parse,init,load,draw,resetLoop,repeatEnd};
})();
