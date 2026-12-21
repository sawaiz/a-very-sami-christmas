'use strict';
const $=id=>document.getElementById(id);
const audio=$('audio'), seek=$('seek'), canvas=$('waveform'), ctx=canvas.getContext('2d');
const labels=['E','A','D','G'], names=['C','C♯','D','E♭','E','F','F♯','G','A♭','A','B♭','B'];
const cues=[
 [31,'Hear the voice enter','The upright sets the pulse on its own. Listen for the change in room sound as Samantha starts to sing.'],
 [73,'Compare the big vocal','The bass and voice both hit the recorder ceiling during the refrain. The two microphones give different perspectives on the same strong notes.'],
 [74,'Play the punchline','The bass leaves room for a spoken joke, then leads straight back into the verse.'],
 [65,'Play the first switch','The reindeer roll call gives way to Rockin’ Around the Christmas Tree. Follow the bass as the melody changes above it.'],
 [19,'Hear the first verse','The first low vocal phrase comes out of a spoken dedication. Switch between the strap and bridge mics to hear how much each picks up.'],
 [66,'Hear Anna’s banjo solo','Anna takes the melody over a walking bass. The studio mix lets more treble through the bridge mic during the solo.'],
 [8,'Hear the quiet entrance','The nearly exposed vocal makes the contrast between the live room and the stronger studio filtering particularly clear.'],
 [54,'Compare the edited break','The studio edition crossfades past an 11.38-second cough break. Switching sources keeps you on the same musical passage wherever the recordings overlap.'],
 [3,'Play the opening line','Samantha’s closing parody revisits the melody of track five with new lyrics. The bass leaves long spaces between the vocal phrases.']
];
let album=[],index=0,mode='live',speed=1,selected=-1,previousState='',lastDraw=-1;
const track=()=>album[index], version=()=>track()[mode];
const fmt=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
const note=m=>names[m%12]+(Math.floor(m/12)-1);
const edited=()=>mode==='studio'||mode==='remix';
const timeLive=t=>index===7 && edited() && t>=59.2?t+11.38:t;
const timeLocal=t=>index===7 && edited() && t>=59.2?Math.max(59.2,t-11.38):t;
let pending=null, visibleNotes=[];
const cursor=()=>pending??audio.currentTime;
function seekTo(t){
  if(audio.readyState===0){
    pending=t;
    audio.onloadedmetadata=()=>{
      const target=pending;
      pending=null;
      audio.onloadedmetadata=null;
      if(target!==null)audio.currentTime=target;
      update();
    };
  }else{
    pending=null;
    audio.currentTime=t;
  }
}
function start(){
  if(audio.error){
    const t=cursor();
    audio.load();
    seekTo(t);
  }
  $('status').textContent='';
  audio.play().catch(e=>{if(e.name!=='AbortError')$('status').textContent='Playback unavailable. Press play to retry.'});
}
function go(t,play=false){
  score.resetLoop();
  seekTo(Math.max(0,Math.min(t,version().duration-.03)));
  if(play) start();
  update();
}
function load(i,k,t,playing){
  index=(i+album.length)%album.length;
  mode=k;
  const r=track(), d=version().duration;
  let p=timeLocal(t);
  if(p>=d) p=Math.max(0,d-1.6);
  selected=-1;previousState='';lastDraw=-1;
  $('title').textContent=r.title;
  $('title').classList.toggle('long',r.title.length>20);
  $('counter').textContent='Track '+r.id+' of 09';
  $('duration').textContent=fmt(d);
  $('status').textContent='';
  seek.max=d;
  document.querySelectorAll('[data-key]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.key===k));
  $('editionNote').textContent=({
    live:'Live performance with the room and applause',
    studio:'Studio · Less room sound and shorter endings',
    remix:'Studio II · Separated voice and bass, gently remastered',
    voice:'Strap microphone · Voice with bass and room spill',
    bass:'Bridge microphone · Upright bass with voice and room spill'
  })[mode];
  pending=null;audio.onloadedmetadata=null;
  audio.src='album/'+r.id+'-'+mode+'.mp3?v=3';
  if('mediaSession' in navigator && 'MediaMetadata' in window){
    const edition=document.querySelector('[data-key="'+mode+'"]').textContent;
    navigator.mediaSession.metadata=new MediaMetadata({
      title:r.title,artist:'Samantha Bank',album:'A Very Sami Christmas ('+edition+')',
      artwork:[{src:document.querySelector('.art img').src,sizes:'1500x1500',type:'image/jpeg'}]
    });
  }
  audio.defaultPlaybackRate=speed;
  audio.playbackRate=speed;
  visibleNotes=r.notes.filter(n=>n[0]<timeLive(d) && !(index===7 && edited() && n[0]>=59.2 && n[0]<70.58));
  score.load();
  seekTo(p);
  if(playing) start();
  drawList(); analysis(); update();
}
function switchMode(k){
  if(mode!==k)load(index,k,timeLive(cursor()),!audio.paused);
}
function drawList(){
  $('tracklist').replaceChildren(...album.map((r,i)=>{
    const b=document.createElement('button');
    b.className=i===index?'selected':'';
    if(i===index)b.setAttribute('aria-current','true');
    b.innerHTML='<small>'+r.id+'</small><span>'+r.title+'</span><small>'+fmt(r[mode].duration)+'</small>';
    b.onclick=()=>{load(i,mode,0,true);$('album').scrollIntoView()};
    return b;
  }));
}
function analysis(){
  const r=track(), c=cues[index];
  $('mixTitle').textContent=r.title;
  $('story').textContent=c[2];
  $('cue').textContent=c[1]+' · '+fmt(c[0]);
  $('cue').onclick=()=>{go(c[0],true);$('album').scrollIntoView()};
  const comparison=mode==='remix'?r.remix:r.studio;
  const edition=mode==='remix'?'Studio II':'Studio';
  $('legendEdition').textContent=$('tableEdition').textContent=edition;
  const bands=['35','90','180','350','700','1.4k','2.8k','5.6k','11.2k'];
  const desc=[];
  $('spectrum').replaceChildren(...r.live.bands.map((v,i)=>{
    const bin=document.createElement('div'), s=comparison.bands[i];
    bin.title=bands[i]+'–'+bands[i+1]+' Hz · Live '+v+' dBFS · '+edition+' '+s+' dBFS';
    desc.push(bin.title);
    for(const n of [v,s]){
      const bar=document.createElement('i');
      bar.style.height=Math.max(1,Math.min(100,(n+62)*1.9))+'%';bin.append(bar);
    }
    const label=document.createElement('span');label.textContent=bands[i];bin.append(label);return bin;
  }));
  $('spectrum').setAttribute('aria-label',desc.join('. '));
  $('metrics').innerHTML=[['Duration','duration',''],['Loudness','lufs',' LUFS'],['True peak','peak',' dBTP'],['Loudness range','range',' LU']].map(([label,key,unit])=>
    '<tr><td>'+label+'</td>'+[r.live,comparison].map(x=>'<td>'+(key==='duration'?fmt(x.duration):x[key].toFixed(1))+unit+'</td>').join('')+'</tr>').join('');
  $('mixNote').textContent='Measurements use the WAV masters. Both studio mixes trim the applause. Studio II separates the voice and bass, then recombines them with gentle EQ and compression. Some audience sound and processing artifacts remain.';
}
function drawWave(progress){
  const w=canvas.clientWidth,h=canvas.clientHeight,scale=window.devicePixelRatio||1;
  const n=Math.max(1,Math.floor(w/4));
  const at=Math.floor(progress*w);
  if(lastDraw===at)return;
  lastDraw=at;
  canvas.width=w*scale;canvas.height=h*scale;ctx.scale(scale,scale);
  const a=version().wave;
  for(let i=0;i<n;i++){
    const sample=a[Math.floor(i*a.length/n)];
    const height=4+(h-9)*Math.min(1,(sample/58)**2.1);
    ctx.fillStyle=i/n<progress?'#fa7644':'#e5cd9f';
    ctx.fillRect(i*w/n,(h-height)/2,2.4,height);
  }
  ctx.fillStyle='#ff6837';ctx.fillRect(Math.min(w-3,at),0,3,h);
}
const lineY=s=>20+20*(3-s);
for(let s=0;s<4;s++){
  const y=lineY(s)+'%';
  $('lines').insertAdjacentHTML('beforeend','<b class="letter" style="top:'+y+'">'+labels[s]+'</b><i class="string" id="s'+s+'" style="top:'+y+';--weight:'+(3.4-s*.6)+'px"></i>');
}
const stopX=k=>7+73*(1-Math.pow(2,-k/12))/(1-Math.pow(2,-8/12));
for(let k=1;k<=8;k++)$('positions').insertAdjacentHTML('beforeend','<i style="left:'+stopX(k)+'%"></i>');
function guide(t){
  const notes=visibleNotes;
  let lo=0,hi=notes.length;
  while(lo<hi){const m=(lo+hi)>>1;if(notes[m][0]<=t)lo=m+1;else hi=m}
  const playing=lo>0 && t<notes[lo-1][0]+notes[lo-1][1];
  const i=playing?lo-1:Math.min(lo,notes.length-1);
  const state=playing?'Playing':lo===0?'First note':lo<notes.length?'Up next':'Last note';
  if(i===selected && state===previousState)return;
  selected=i;previousState=state;
  const [time,len,m,s,step,finger]=notes[i];
  $('state').textContent=playing&&audio.paused?'At cursor':state;
  $('pitch').textContent=note(m);
  $('fingering').textContent=labels[s]+' string · '+(finger?'Finger '+finger:'Open');
  document.querySelectorAll('.string').forEach((el,j)=>el.classList.toggle('on',j===s));
  const marker=$('marker');
  marker.textContent=finger||'';
  marker.classList.toggle('open',!finger);
  marker.style.left=stopX(step)+'%';
  $('pulse').style.top=marker.style.top=lineY(s)+'%';
  $('pulse').getAnimations().forEach(a=>a.cancel());
  if(playing&&!audio.paused&&!matchMedia('(prefers-reduced-motion: reduce)').matches)
    $('pulse').animate([{opacity:1,boxShadow:'0 0 0 1px #ffcd72'},{opacity:0,boxShadow:'0 0 0 18px #ffcd7200'}],{duration:280/speed});
  const count=Math.max(3,Math.min(14,Math.floor(($('notes').clientWidth+8)/56)));
  const begin=Math.max(0,Math.min(i-Math.floor(count/3),notes.length-count));
  $('notes').replaceChildren(...notes.slice(begin,begin+count).map((n,j)=>{
    const b=document.createElement('button');
    b.textContent=note(n[2]);b.className=i===begin+j?'active':'';
    b.title=b.textContent+' · '+fmt(timeLocal(n[0]))+' · '+labels[n[3]]+' string';
    b.setAttribute('aria-label','Play '+b.title);
    b.onclick=()=>go(timeLocal(n[0])+.001,true);return b;
  }));
}
function update(){
  if(!album.length)return;
  const t=cursor();
  score.draw(t);
  seek.value=t;seek.setAttribute('aria-valuetext',fmt(t));
  $('elapsed').textContent=fmt(t);
  drawWave(t/version().duration); guide(timeLive(t));
}
let frame;
function animate(){
  update();
  if(!audio.paused)frame=requestAnimationFrame(animate);
}
function reflect(){
  for(const id of ['play','scorePlay']){
    $(id).setAttribute('aria-label',audio.paused?'Play':'Pause');
    $(id).querySelector('use').setAttribute('href',audio.paused?'#playIcon':'#pauseIcon');
  }
  previousState='';cancelAnimationFrame(frame);animate();
}
function init(data){
  album=data;
  for(const key of ['voice','bass','live','studio','remix']){
    const b=document.querySelector('[data-key="'+key+'"]');
    b.onclick=()=>switchMode(key);
  }
  audio.onplay=audio.onpause=reflect;
  audio.onended=()=>{if(!score.repeatEnd())load(index+1,mode,0,true)};
  audio.onseeked=update;
  audio.onerror=()=>{$('status').textContent='Audio failed to load. Select another recording or retry.'};
  $('prev').onclick=()=>load(index-1,mode,0,!audio.paused);
  $('next').onclick=()=>load(index+1,mode,0,!audio.paused);
  score.init();
  $('play').disabled=false;
  $('play').onclick=()=>audio.paused?start():audio.pause();
  $('repeat').onclick=()=>{score.resetLoop();audio.loop=!audio.loop;$('repeat').setAttribute('aria-pressed',audio.loop)};
  $('speed').onclick=()=>{
    speed=({1:.75,.75:.5,.5:1.25,1.25:1})[speed];
    audio.playbackRate=speed;$('scoreSpeed').textContent=$('speed').textContent=speed+'×';
    $('speed').setAttribute('aria-label','Playback speed '+speed+' times');
  };
  seek.oninput=()=>go(+seek.value);
  $('how').onclick=()=>{
    $('help').hidden=!$('help').hidden;
    $('how').setAttribute('aria-expanded',!$('help').hidden);
    $('how').lastElementChild.textContent=$('help').hidden?'+':'−';
  };
  document.addEventListener('keydown',e=>{
    if(e.target.matches('button,input,a')||e.metaKey||e.altKey||e.ctrlKey)return;
    if(e.code==='Space'){e.preventDefault();$('play').click()}
    if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();go(cursor()+(e.key==='ArrowLeft'?-5:5))}
  });
  window.onresize=()=>{lastDraw=selected=-1;update()};
  load(0,'live',0,false);
}
Promise.all(['tracks.json','guide.json','lines.txt'].map(async file=>{
  const response=await fetch('album/'+file);
  if(!response.ok)throw Error(file);
  return file.endsWith('.txt')?response.text():response.json();
})).then(([tracks,guide,text])=>{
  const lyrics=score.parse(text);
  init(tracks.map((r,i)=>({...r,...guide[i],lines:lyrics[r.id]})));
}).catch(e=>{$('status').textContent='Unable to open the album. Please reload.';console.error(e)});
