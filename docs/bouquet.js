(()=>{
const stage=document.getElementById('stage');
if(!stage)return;
const fallback=()=>{stage.classList.remove('painted');};
try{
const sky=document.querySelector('#sky'),buffer=document.createElement('canvas'),c=buffer.getContext('2d'),song=document.querySelector('#song'),sound=document.querySelector('#sound');
const {sin,cos,PI,pow,abs}=Math;
buffer.width=900;buffer.height=975;
let seed=718;
function rand(){return (seed=seed*16807%2147483647)/2147483647}
function ease(x){x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)}
function dot(ctx,x,y,r,color){
 ctx.fillStyle=color;ctx.beginPath();ctx.arc(x,y,r,0,2*PI);ctx.fill()
}
function gradient(ctx,x,y,r,colors){
 const g=ctx.createRadialGradient(x,y,0,x,y,r);
 colors.forEach((s,i)=>g.addColorStop(i/(colors.length-1),s));return g
}
function layer(w,h,paint){
 const a=document.createElement('canvas');a.width=w*3;a.height=h*3;
 const b=a.getContext('2d');b.scale(3,3);paint(b);return a
}
const moon=layer(210,210,b=>{
 b.translate(105,105);
 dot(b,0,0,105,gradient(b,0,0,105,['#ffcaca99','#efa4a64d','#b8667700']));
 b.save();dot(b,0,0,67,gradient(b,-23,-34,111,['#d6ae9f','#947374','#35262d']));
 b.clip();
 for(let i=0;i<2600;i++){
  const x=rand()*134-67,y=rand()*134-67;
  const ridge=sin(x*.14+sin(y*.25))+cos(y*.21+sin(x*.2))+sin(x*.38+y*.13);
  dot(b,x,y,rand()*4,ridge>0.7?'#402c3733':'#ffe3d511')
 }
 b.restore();b.strokeStyle='#ffe6d69c';b.lineWidth=.55;b.beginPath();b.arc(0,0,67,1.9,4.8);b.stroke()
});
const petal=new Path2D('M0 0 C-4 -3 -9 -11 -5 -14 Q-2 -17 0 -14 Q4 -17 6 -12 C8 -7 3 -2 0 0');
function blossom(index){
 return layer(44,44,b=>{
  b.translate(22,22);
  const g=b.createLinearGradient(0,0,0,-16);
  g.addColorStop(0,'#671d42');g.addColorStop(.4,index%2?'#ad435f':'#bd5d76');
  g.addColorStop(1,['#ffdcd9','#f9bebe','#fff2e9'][index%3]);
  for(let i=0;i<10;i++){
   b.rotate(PI*.4+(i===5 ? .58 : 0));b.save();
   const length=(i<5?1:.72)*(.86+.22*rand());
   b.scale(length*.91,length);
   b.fillStyle=g;b.fill(petal);b.strokeStyle='#fff3ed99';b.lineWidth=.32;b.stroke(petal);
   for(let k=-2;k<=2;k++){
    b.beginPath();b.moveTo(0,-2);b.quadraticCurveTo(k,-6,k*2,-12);b.strokeStyle='#ffe8e637';b.stroke()
   }
   b.restore()
  }
  for(let i=0;i<14;i++)dot(b,rand()*5-2.5,rand()*5-2.5,.38,'#ffdf99')
 })
}
const sprites=Array.from({length:9},(_,i)=>blossom(i));
const flowers=[];
for(const [row,y] of [51,77,102,128,152,178].entries()){
 const n=[3,5,6,7,6,5][row];
 for(let i=0;i<n;i++){
  const x=(i-(n-1)/2)*31;
  flowers.push({x:179+x+rand()*9,y:y-x*.34+rand()*9,
   size:1.03+rand()*.39,angle:rand()*6,start:1.79+rand()*.74+(5-row)*.09,depth:row})
 }
}
function line(path,color,width){
 c.strokeStyle=color;c.lineWidth=width;c.stroke(new Path2D(path))
}
function wrap(t){
 const rise=ease((t-1.25)/1.12);
 if(!rise)return;
 c.save();c.translate(222,264);c.scale(rise,rise);
 for(let i=0;i<36;i++){
  const u=i/35,x=-92+132*u,y=-62-47*u+5*sin(u*14);
  const p=new Path2D('M0 0 Q'+(x*.65)+' -38 '+x+' '+y+' L'+(x+4)+' '+(y-1)+' Z');
  c.fillStyle='rgba(225,177,182,'+(.22+.11*cos(i*1.7))+')';c.fill(p);
  c.strokeStyle=i%4?'#e7c1bc40':'#fff0e899';c.lineWidth=.55;c.stroke(p)
 }
 line('M-92 -62 Q-70 -77 -58 -79 T-21 -93 T40 -109','#ebc8c7',.78);
 c.restore()
}
function bow(t){
 const k=ease((t-2.68)/.62);if(!k)return;
 c.save();c.translate(221,263);c.scale(k,k);
 for(const side of [-1,1]){
  c.save();c.scale(side,1);c.rotate(side*-.17);
  const g=c.createLinearGradient(0,-17,0,40);
  ['#d8bdfd','#503482','#a687db','#342150','#8164aa'].forEach((v,i)=>g.addColorStop(i/4,v));
  const tail='M0 0 Q20 6 19 24 T33 57 L24 51 L22 57 Q15 42 13 26 T0 5Z';
  c.fillStyle=g;c.fill(new Path2D(tail));
  line('M0 0 C25 -29 57 7 26 3 Q9 1 0 0',g,6);
  line('M0 -3 C25 -31 57 5 26 0','#ceaff2',.85);
  c.restore()
 }
 dot(c,0,0,6,gradient(c,-2,-2,8,['#ead9ff','#9266c2','#301737']));c.restore()
}
const dust=Array.from({length:86},()=>[rand()*360,rand()*390,rand()*7]);
const drift=Array.from({length:28},()=>[rand()*360,rand()*420,rand()*7,rand()*.45+.17]);
function paint(t){
 c.setTransform(2.5,0,0,2.5,0,0);c.fillStyle='black';c.fillRect(0,0,360,390);
 c.globalAlpha=ease(t/1.1)*.84;c.drawImage(moon,26,-26,210,210);
 for(let i=0;i<9;i++){
  const x=85+sin(t*.25+i)*42,y=49+i*9;
  c.save();c.translate(x,y);c.rotate(-.16);c.scale(1,.08);
  dot(c,0,0,99,gradient(c,0,0,99,['#221923de','#29172000']));c.restore()
 }
 for(const [x,y,a] of dust){
  c.globalAlpha=.55+.42*sin(a+t*2);dot(c,x,y,.65,'#ffe9a1');
  if(a<1)dot(c,x,y,6,gradient(c,x,y,6,['#ffd97596','#523e0000']))
 }
 c.globalAlpha=1;
 c.save();c.translate(222,264);c.rotate(.014*sin(t*1.8));c.translate(-222,-264);
 for(let i=0;i<5;i++){
  const k=ease((t-.33-i*.048)/.99);
  if(k)line('M'+(225+i*3)+' '+(381-i*14)+' L'+(225+i*3-k*(i*4+5))+' '+(381-i*14-k*120),'#b27b76',1)
 }
 for(const f of flowers){
  const k=ease((t-f.start+.91)/1.02);
  if(k)line('M222 264 Q'+(222+(f.x-222)*k*.31)+' '+(264-96*k)+' '+(222+(f.x-222)*k)+' '+(264+(f.y-264)*k),'#b7898699',.75)
 }
 for(const [i,f] of flowers.entries()){
  const k=ease((t-f.start)/.79);
  if(!k)continue;
  c.save();c.translate(f.x+sin(t+i)*.9,f.y);
  c.rotate(f.angle+.45*(1-k)+.06*sin(t+i));
  c.scale(k*f.size,k*f.size*(.67+.33*k));
  c.globalAlpha=1-f.depth*.052;
  c.drawImage(sprites[i%9],-24,-24,48,48);c.restore()
 }
 wrap(t);bow(t);c.restore();
 c.globalAlpha=ease((t-1.4)/1.4);
 for(const [x,y,a,s] of drift){
  c.save();c.translate(x+25*sin(a+t),((y+t*(26+s*49))%420)-14);
  c.rotate(t*1.8+a);c.scale(s*cos(a+t*2.3),s);
  c.fillStyle='#f3b0c1';c.fill(petal);c.restore()
 }
 c.globalAlpha=1;
}
// Sample the procedural drawing in character cells. Only glyphs reach the screen.
const display=sky.getContext('2d');
const sample=document.createElement('canvas');
const cols=60,rows=52;
sample.width=cols*3;sample.height=rows*3;
const reader=sample.getContext('2d',{willReadFrequently:true});
const alphabet='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ';
function lettering(time){
 reader.drawImage(buffer,0,0,sample.width,sample.height);
 let visible=0;
 const pixels=reader.getImageData(0,0,sample.width,sample.height).data;
 display.fillStyle='#000';display.fillRect(0,0,sky.width,sky.height);
 display.font='bold 18px monospace';display.textAlign='center';display.textBaseline='middle';
 for(let y=0;y<rows;y++){
  for(let x=0;x<cols;x++){
   let r=0,g=0,b=0,peak=0,strong=0;
   for(let i=0;i<9;i++){
    const p=((y*3+Math.floor(i/3))*sample.width+x*3+i%3)*4;
    r+=pixels[p];g+=pixels[p+1];b+=pixels[p+2];
    const brightness=pixels[p]+pixels[p+1]+pixels[p+2];
    if(brightness>peak){peak=brightness;strong=p}
   }
   if(peak<40)continue;
   const light=(r+g+b)/27;
   const gain=light<32?1.6:1.12;
   const pink=r>b*1.05&&r>g*1.12;
   const tint=pink?[1.1,.74,.91]:[1,1,1];
   const channel=(v,k)=>Math.min(255,Math.round((v/9*.72+pixels[strong+k]*.28)*gain*tint[k]));
   display.fillStyle='rgb('+channel(r,0)+','+channel(g,1)+','+channel(b,2)+')';
   const n=Math.floor(abs(sin(23*x+19*y+x*y)*23471));
   const index=(n+Math.floor(time*.62+n%17/17))%alphabet.length;
   visible++;
   display.fillText(alphabet[index],(x+.5)*15,(y+.5)*18.75);
  }
 }
 return visible;
}
const source=document.querySelector('#source');
const lines=[blossom,wrap,bow,paint,lettering].map(fn=>fn.toString()).join('\n').split('\n');
let prev=-1;
function scrollCode(t){
 const row=Math.floor(t*5);if(row===prev)return;prev=row;
 source.replaceChildren();
 for(let i=0;i<28;i++){
  const n=(row+i)%lines.length;
  const el=document.createElement(i===12?'b':lines[n].includes('function')?'em':'span');
  el.textContent=String(1200+n)+'    '+lines[n]+'\n';source.append(el)
 }
}
let start=performance.now(),last=-99;
sky.addEventListener('contextlost',fallback);
sky.addEventListener('contextrestored',()=>location.reload());
function frame(now){
 if(now-last>=40){
  const t=Math.max(0,now-start)/1000;
  try{
   paint(t+.9);
   if(lettering(t)<35 || display.isContextLost?.()){
     fallback();return;
   }
   if(!c.isContextLost?.())stage.classList.add('painted');
   scrollCode(t);
   last=now;
  }catch(error){fallback();console.error(error);return}
 }
 requestAnimationFrame(frame)
}
async function audio(){
 try{await song.play()}catch{}
 sound.hidden=false;sound.textContent=song.paused||song.muted?'♫ Со звуком':'♫ Выкл. звук'
}
sound.onclick=()=>{song.muted=!song.paused&&!song.muted;audio()};
sky.onclick=()=>{start=performance.now();song.currentTime=0;audio()};
window.addEventListener('pagehide',()=>song.pause());
frame(start);
audio();
}catch(error){fallback();console.error(error)}
})();
