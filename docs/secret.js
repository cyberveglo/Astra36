const button=document.querySelector('#open'), scene=document.querySelector('#scene');
const words=['Я тебя люблю','Te amo','愛してる','Ich liebe dich','Anh yêu em','Je t’aime','사랑해','Σε αγαπώ','Eu te amo','Я тебе кохаю','Ti amo','Kocham cię','我爱你','I love you','Seni seviyorum','Jag älskar dig','Ik hou van jou','Aku cinta kamu','ฉันรักเธอ'];
// Construct both sides from the same three cubic curves.
const right=[
  [[500,158],[548,72],[632,18],[735,18]],
  [[735,18],[881,18],[982,118],[982,262]],
  [[982,262],[982,476],[736,638],[500,822]]
];
const left=right.slice().reverse().map(c=>c.slice().reverse().map(([x,y])=>[1000-x,y]));
const outline=document.createElementNS('http://www.w3.org/2000/svg','path');
outline.setAttribute('d','M500 158 '+right.concat(left).map(c=>'C'+c.slice(1).join(' ')).join(' ')+'Z');
outline.setAttribute('pathLength',1);
scene.append(outline);
function xAt(curve,y){
  function coord(t,k){
    const u=1-t;
    return u**3*curve[0][k]+3*t*u*u*curve[1][k]+3*t*t*u*curve[2][k]+t**3*curve[3][k];
  }
  let lo=0,hi=1;
  for(let i=0;i<22;i++){
    const t=(lo+hi)/2;
    if((coord(t,1)<y)===(curve[0][1]<curve[3][1]))lo=t;
    else hi=t;
  }
  return coord((lo+hi)/2,0);
}
const cells=[];
const sizes=[126,70,60,132,116,82,60,88,108,128,65,111,60,94,142,123,132,153,102];
let cursor=0;
function phrase(x,y,width,ink){
  const el=document.createElementNS('http://www.w3.org/2000/svg','text');
  const best=Math.min(...sizes.map(w=>Math.abs(w-width)));
  while(Math.abs(sizes[cursor%words.length]-width)>best+22)cursor++;
  el.textContent=words[cursor++%words.length];
  for(const [key,val] of Object.entries({x,y,'text-anchor':'middle',textLength:width,lengthAdjust:'spacingAndGlyphs'}))el.setAttribute(key,val);
  el.style.setProperty('--ink',ink);
  scene.append(el);
  cells.push({x,y,el});
}
function outer(y){return xAt(right[y<262?1:2],y)}
for(let y=60;y<800;y+=31.75){
  // Inset against both corners of each text line, including the upper cleft.
  const end=Math.min(outer(y-18),outer(y+5))-10;
  const start=y-18<158?xAt(right[0],y-18)+10:500;
  const split=start>500;
  const span=(end-start)*(split?1:2);
  const count=Math.max(1,Math.round(span/111));
  const step=(span+12)/count;
  const slots=split?count:Math.ceil(count/2);
  const pairs=split?count:Math.floor(count/2);
  let edge=end;
  for(let i=0;i<slots;i++){
    const delta=[19,34,-26,-33][Math.floor(y/32)%4];
    const shift=i>=pairs-pairs%2?0:(i%2?-delta:delta);
    const width=step-12+shift;
    const x=edge-width/2;
    edge-=width+12;
    const ink=['#ef343e','#ff484c','#da2836','#ef4148'][(i+Math.floor(y/32))%4];
    phrase(x,y,width,ink);
    if(x>500.01)phrase(1000-x,y,width,ink);
  }
}
// Peel away successive outlines and trace each clockwise from the notch.
let remaining=cells, time=0, layer=0, firstCount=0;
while(remaining.length){
  const edge=remaining.filter(c=>[[1,0],[-1,0],[0,1],[0,-1]].some(([dx,dy])=>
    !remaining.some(p=>p!==c && p.y===c.y+31.75*dy && (dx ? (p.x-c.x)*dx>0 : Math.abs(p.x-c.x)<84))));
  const angle=p=>(Math.atan2(p.x-500,340-p.y)+2*Math.PI)%(2*Math.PI);
  edge.sort((a,b)=>angle(a)-angle(b));
  const duration=layer===0?5.8:8.3*edge.length/(cells.length-firstCount);
  if(layer===0) firstCount=edge.length;
  edge.forEach((p,i)=>p.el.style.setProperty('--t',time+i*duration/edge.length+'s'));
  time+=duration;layer++;
  remaining=remaining.filter(p=>!edge.includes(p));
}
button.onclick=()=>{
  const song=document.getElementById("heartSong");
  song.currentTime=0;
  song.play().catch(()=>{});
  button.querySelector('section').hidden=true;
  scene.removeAttribute('hidden');
  button.setAttribute('aria-label','Я тебя люблю. Нажми, чтобы повторить');
  button.classList.remove('play');
  void button.offsetWidth;
  button.classList.add('play');
};
