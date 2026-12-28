(()=>{
'use strict';
const canvas=document.querySelector('#abyss'),ctx=canvas.getContext('2d'),audio=document.querySelector('#beat'),btn=document.querySelector('#mute');
const {sin,cos,abs,hypot,max,min,exp,floor,atan2,PI}=Math;
let seed=331;
function random(){return (seed=seed*16807%2147483647)/2147483647}
const range=(n,fn)=>Array.from({length:n},(_,i)=>fn(i));
function smooth(a,b,t){const v=max(0,min(1,(t-a)/(b-a)));return v*v*(3-2*v)}
// Glyphs are rasterized once, at four different tints.
const glyphs='01010100110101#@W8%:;!*+$?7/\\X9.2';
const atlas=document.createElement('canvas'),pen=atlas.getContext('2d');
atlas.width=16*32;atlas.height=20*32*4;
pen.font='bold 18px monospace';pen.textAlign='center';
for(let hue=0;hue<4;hue++)for(let j=1;j<32;j++){
 const k=j/31;
 pen.fillStyle='rgb('+[[245,232,255],[176,122,246],[255,26,86],[255,192,239]][hue].map(v=>v*k)+')';
 for(let i=0;i<32;i++)pen.fillText(glyphs[i],i*16+8,(hue*32+j)*20+16);
}
function glyph(x,y,size,index,l,hue=0){
 const j=min(31,l*31|0);if(j<1)return;
 ctx.drawImage(atlas,(index&31)*16,(hue*32+j)*20,16,20,x-size*.4,y-size*.5,size*.8,size)
}
function haze(x,y,w,h,color){
 ctx.save();ctx.translate(x,y);ctx.scale(w,h);
 const g=ctx.createRadialGradient(0,0,0,0,0,1);
 g.addColorStop(0,color);g.addColorStop(1,'rgba(20,0,45,0)');
 ctx.fillStyle=g;ctx.fillRect(-1,-1,2,2);ctx.restore()
}
const grid=range(104*84,i=>{
 const x=(i%104-52)/50,y=(floor(i/104)-42)/40;
 return {x,y,n:random(),i:random()*14|0,arch:max(0,1-x*x)**.7}
});
function eye(t,zoom){
 ctx.save();ctx.translate(360,640);ctx.scale(zoom,zoom);ctx.rotate(.13);
 const blink=max(...[2.65,6.25,20.82].map(b=>exp(-(((t-b)*5)**2))));
 const open=(1-blink)*(.7+.3*smooth(0,1.5,t))*(1-.8*smooth(20.95,22,t));
 const px=.065*sin(t*2.2)-.095*cos(t),py=.052*cos(t*2.3);
 const radius=.29+.11*cos(t*1.96)+.05*sin(3*t);
 for(const {x,y,n,i} of grid){
  const upper=-.54*open+.64*(1-max(0,1-x*x)**.56), lower=.45*open-.34*x*x;
  const u=x-px,v=y-py,r=hypot(u,v),a=atan2(v,u);
  const d=min(y-upper,lower-y);
  let l=0,hue=0;
  if(d>.026){
   l=.52+.22*n-.25*abs(x);
   if(r<.655)l=.46+.17*sin(a*63+sin(a*29)+r*5)+.17*n;
   if(abs(r-.65)<.022)l=0;
   if(r<radius)l=0;
   if(hypot(u+.153,v+.14)<.057||hypot(u-.1,v-.095)<.039)l=.91;
   if(abs(r-radius)<.018){hue=2;l=.23}
  }else if(d<-.048){
   hue=1;
   l=(.11+.14*n+.06*cos(22*y+x*6))*(1-smooth(.08,.44,-d));
   if(y<upper&&d>-.19&&abs(sin(18*x+y*5))>.32){l=.17+.5*n;hue=0}
   if(y>lower&&d>-.17&&abs(sin(24*x+y*5))<.19)l=0;
   if(y>lower+.16&&y<lower+.38){l+=.13*n;hue=3}
   if(abs(x)>.78)l*=smooth(1.05,.78,abs(x))
  }
  glyph(x*360,y*360,10.4,i+(t*2+n|0),l*1.44,hue)
 }
 ctx.restore()
}
// Build each spire as a tapered mesh of luminous points in world space.
const towers=[];
for(const side of [-1,1])for(let i=0;i<14;i++){
 const x=side*(1.18+random()*2.7),z=i*1.45+random(),h=2.1+random()*5,w=.3+random()*.75;
 const points=range(1900,()=>{
  const f=random()**1.5, a=(random()*32|0)*PI/16;
  const radius=w*(1-f)**.67*(.94+.06*random());
  return [x+radius*cos(a)+.32*f,h*f,z+radius*sin(a),random(),random()*32|0]
 });
 towers.push(points)
}
const rain=range(94,()=>[random()*940,random()*1650,random(),random()*31|0]);
function city(t){
 ctx.fillStyle='#010005';ctx.fillRect(0,0,720,1280);
 const horizon=924+36*sin(t*1.4);
 haze(360,horizon,670,265,'#421776');
 haze(360,horizon,555,90,'#885db873');
 ctx.globalCompositeOperation='lighter';
 const drift=sin(t*.95)*.7;
 for(const tower of towers){
  for(const [x,y,z,shine,symbol] of tower){
   const depth=((z-1.82*t+41)%20.3)+1.25;
   const scale=774/depth;
   const px=360+(x+drift)*scale;
   if(px<0||px>720)continue;
   const py=horizon+(.45-y)*scale;
   if(py<0||py>1280)continue;
   const l=(.15+shine**5*.83)*(.82+.18*sin(t*3+z*15))*smooth(21,8,depth);
   if(shine>.94)glyph(px,py,min(10,scale*.048),symbol,l,shine>.982?0:1);
   else{
    ctx.fillStyle='rgba(195,150,255,'+l*.96+')';
    const w=min(2.7,scale*.023);ctx.fillRect(px,py,w,w*1.9)
   }
  }
 }
 for(const [x,y,s,i] of rain){
  const size=5+s**3*21, top=(y+t*(76+218*s))%1660-170;
  for(let k=0;k<16;k++)glyph((x-100+drift*80*s),top-k*size,size,i+k+floor(t*6),(.21+s*.78)*(1-k/16)**2,k===0?0:i%7===0?2:1)
 }
 ctx.globalCompositeOperation='source-over'
}
const pieces=range(16,i=>[2*PI*i/16,random()*2,random()*180+220]);
function portal(t,k){
 ctx.save();ctx.translate(360,640);ctx.beginPath();
 for(let i=0;i<12;i++){
  const r=k*(i%2?710:1080),a=i*PI/6+.24;
  ctx.lineTo(cos(a)*r,sin(a)*r)
 }
 ctx.closePath();ctx.clip();ctx.translate(-360,-640);city(t-9);ctx.restore();
 for(const [a,v,d] of pieces){
  ctx.save();ctx.translate(360+cos(a)*d*k*4,640+sin(a)*d*k*4);
  ctx.rotate(a+k*v);ctx.scale(k*3,k*3);
  ctx.fillStyle='#c7b6de';ctx.fill(new Path2D('M0 0L-73 -19L-26 32Z'));
  ctx.fillStyle='#30243b';ctx.fill(new Path2D('M0 0L-61 -11L-26 32Z'));ctx.restore()
 }
}
let start=performance.now(),last=-100;
function frame(now){
 requestAnimationFrame(frame);
 if(now-last<32)return;last=now;
 const t=audio.paused?((now-start)/1000)%22:audio.currentTime;
 const k=smooth(9.37,10.91,t)*(1-smooth(19.36,20.57,t));
 ctx.fillStyle='#000';ctx.fillRect(0,0,720,1280);
 if(k<1)eye(t,1+smooth(8.5,10.5,t)*1.62*(1-smooth(19.25,20.65,t)));
 if(k===1)city(t-9);else if(k>0)portal(t,k)
}
async function restart(){
 start=performance.now();audio.currentTime=0;
 try{await audio.play()}catch{}
 btn.textContent=audio.muted||audio.paused?'♫ Со звуком':'♫ Выкл. звук'
}
btn.onclick=()=>{if(audio.paused){audio.muted=false;restart()}else{audio.muted=!audio.muted;btn.textContent=audio.muted?'♫ Со звуком':'♫ Выкл. звук'}};
canvas.onclick=restart;
window.addEventListener('pagehide',()=>audio.pause());
requestAnimationFrame(frame);restart()
})();
