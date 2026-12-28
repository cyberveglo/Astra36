const el=id=>document.getElementById(id);
const clip=el('clip'),sound=el('sound');
const stages={title:75,story:79,box:83,bar:84,pc:87,enter:93,id:95};
let frame=-1,raf,run=0;
function draw(n){
  if(frame===n)return;
  frame=n;
  el('terminal').hidden=n<73||n>=327;
  // Keep the video playing under the reconstructed terminal on iOS.
  document.body.style.background=n>=43&&n<73?'#870000':n<3?'#0000ef':'black';
  if(el('terminal').hidden)return;
  for(const [id,at] of Object.entries(stages))el(id).style.visibility=n>=at?'visible':'hidden';
  el('warn').hidden=!(n>=124&&n<168||n>=184&&n<236);
  el('warn').classList.toggle('flash',n>=126&&n<129||n>=131&&n<133||n===187||n>=192&&n<194);
  el('cursor').style.opacity=n>=257||Math.floor((n-95)/14)%2===0?'1':'0';
  el('digits').textContent='123321'.slice(0,[257,267,273,309,313,318].filter(x=>n>=x).length);
  el('error').style.visibility=n>=275&&n<302?'visible':'hidden';
  el('enter').classList.toggle('active',n>=274);
}
function animate(){
  draw(Math.floor(clip.currentTime*30+0.0001));
  if(!clip.paused&&!clip.ended)raf=requestAnimationFrame(animate);
}
clip.onplaying=()=>{cancelAnimationFrame(raf);animate()};
clip.onended=()=>{draw(330);sound.hidden=true;el('end').hidden=false};
async function play(){
  const seq=++run;
  el('end').hidden=true;
  sound.hidden=true;
  clip.currentTime=0;
  clip.muted=false;
  draw(0);
  try{await clip.play()}catch{
    if(seq!==run)return;
    clip.muted=true;
    try{await clip.play()}catch{}
  }
  if(seq!==run)return;
  sound.textContent=clip.muted||clip.paused?'▶ Со звуком':'♫ Выкл. звук';
  sound.hidden=false;
}
sound.onclick=()=>{
  if(clip.paused||clip.muted){play();return}
  clip.muted=true;
  sound.textContent='▶ Со звуком';
};
el('again').onclick=play;
window.addEventListener('pagehide',()=>clip.pause());
play();
