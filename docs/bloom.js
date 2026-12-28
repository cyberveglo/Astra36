'use strict';
const source = `import math
from bloom import Screen, rotate
WORD = "для тебя "
LAYERS = [(3, .30), (4, .42), (5, .55), (5, .67), (6, .84), (6, 1)]

def petal(layer, i, u, v, bloom):
    k, length = LAYERS[layer]
    phi = 2 * math.pi * i / k + layer * 0.07
    tilt = mix(0.06, 0.30 + layer * 0.21, ease(bloom))
    a = tilt + curl(layer, bloom) * u * u
    width = length * math.sin(math.pi * u) ** 0.75
    return rotate(phi, along(u * length, a), v * width)

def shade(normal, light=(-0.45, -0.70, 0.55)):
    diffuse = max(0.0, dot(normal, light))
    rim = (1 - abs(normal.y)) ** 2 * 0.35
    return 0.10 + 0.78 * diffuse + rim

def render(screen, t):
    bloom = ease(t / 2.4)
    zbuf = [math.inf] * screen.cols
    for layer, (k, _) in enumerate(LAYERS):
        for i in range(k):
            for u, v in grid(16, 13):
                p, n = petal(layer, i, u, v, bloom)
                x, y, depth = project(p, yaw=t * 0.45)
                if depth < zbuf[y][x]:
                    zbuf[y][x] = depth
                    ch = WORD[(x + y * 3) % len(WORD)]
                    screen.put(x, y, ch, shade(n))

def dissolve(screen, t):
    dt = screen.delta
    for p in screen.particles():
        p.vx += 60 * dt
        p.x += p.vx * dt
        p.y += math.sin(t * 3 + p.phase) * 18 * dt
        p.fade(1.7)

def main():
    screen = Screen(title="для тебя")
    while screen.open:
        t = screen.time % 15
        render(screen, t) if t < 10.6 else dissolve(screen, t)
        screen.flip(fps=60)

main()`.split('\n');
const $ = q=>document.querySelector(q), code=$('#code'), canvas=$('canvas'), ctx=canvas.getContext('2d',{alpha:false});
const lines=source.map((line,i)=>{
  const row=document.createElement('div');
  row.className='line';
  row.innerHTML='<b>'+(i+1)+'</b>'+line.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"[^"]*"|\b(?:def|for|in|return|if|else|while|import|from)\b|\b[a-zA-Z_]+(?=\()|\.?\d+(?:\.\d+)?/g,s=>{
    const c=s[0]=='"'?'s':/^[.0-9]/.test(s)?'n':/^(def|for|in|return|if|else|while|import|from)$/.test(s)?'k':'f';
    return '<span class="'+c+'">'+s+'</span>';
  });
  code.append(row);
  return row;
});
let current=-1;
function editor(t){
  const i=Math.min(lines.length-1, Math.floor(4+t*3.04));
  if(i===current)return;
  lines[current]?.classList.remove('on');lines[i].classList.add('on');
  current=i;
  code.style.transform='translateY(calc(-'+Math.max(0,Math.min(lines.length-5,i-3))*4.45+' * var(--unit)))';
}
function toggle(hidden) {
  $('main').classList.toggle('min',hidden);
  $('aside').inert=hidden;
}
$('#close').onclick=()=>toggle(true);
$('#show').onclick=()=>toggle(false);
function initTelegram(){
  const app=window.Telegram?.WebApp;
  if(!app || !app.initData && app.platform==='unknown')return;
  if(app.isVersionAtLeast('6.9')) {app.setHeaderColor('#000000');app.setBackgroundColor('#000000')}
}
if(window.Telegram)initTelegram();else document.querySelector('script[async]').addEventListener('load',initTelegram);
const {cos,sin,PI,min,max,round,sqrt,pow}=Math;
const tau=2*PI,clamp=v=>max(0,min(1,v)),smooth=v=>{v=clamp(v);return v*v*(3-2*v)};
const cols=82,rows=57,len=cols*rows,depth=new Float32Array(len),light=new Float32Array(len);
const glyphs='для·тебя✶', palette=['#290014','#42001f','#61002b','#800234','#a30445','#bf0c54','#d50f60','#e51672','#f03286','#fa579d','#ff80b7','#ffa9d1','#ffd2e4','#ffe4f3','#fff6fe','#fff'];
const atlas=document.createElement('canvas'), ac=atlas.getContext('2d'),tile=56;
atlas.width=tile*glyphs.length;atlas.height=tile*palette.length;
ac.font='bold 25px monospace';ac.textBaseline='middle';ac.textAlign='center';
palette.forEach((color,j)=>{
  ac.fillStyle=color;ac.shadowColor=color;ac.shadowBlur=8;
  for(let i=0;i<glyphs.length;i++){
    const x=(i+.5)*tile,y=(j+.5)*tile;
    ac.fillText(glyphs[i],x,y);if(j>7)ac.fillText(glyphs[i],x,y);
  }
});
let W,H,unit,cell,step,topY;
function resize(){
  const dpr=min(2.6,window.devicePixelRatio||1);
  W=canvas.width=round(canvas.clientWidth*dpr); H=canvas.height=round(canvas.clientHeight*dpr);
  unit=min(W,H*.64);cell=unit/cols;step=cell*1.53;topY=H*.468-rows*step/2;
  if(H/unit>1.85)topY+=unit*.045;
}
resize();window.addEventListener('resize',resize);
const layers=[[3,.30],[4,.42],[5,.55],[5,.67],[6,.84],[6,1]];
// Parametric petals. The radial, lateral and axial coordinates are rotated
// into camera space before depth testing on a fixed grid of letters.
const petals=[];
for(let l=0;l<layers.length;l++){
  const [count,size]=layers[l];
  for(let p=0;p<count;p++){
    const phi=tau*p/count+l*.57+.07*sin(p*23+l*13);
    petals.push({phi,size:size*(1+.04*sin(9*p+l)),l,seed:p*12+l*7});
  }
}
const U=66,V=64, points=new Float32Array((U+1)*(V+1)*3);
function renderFlower(t) {
  depth.fill(-10); light.fill(0);
  const f=smooth((t-.22)/2.08), scale=cell*36.7*(.04+.96*f), spin=t*.42+.34;
  const view=.49+.09*sin(t*.87), cv=cos(view),sv=sin(view);
  const x0=cols/2-.5, y0=rows/2-1.2+scale/step*(.20*sv-.37*(1-f));
  const row=(V+1)*3;
  for(const {phi,size,l,seed} of petals){
    const a=phi+spin,ca=cos(a),sa=sin(a);
    const open=smooth((t-.19-.07*l)/1.43);
    const incline=.12+open*(.16+l*.228+.026*sin(t*1.6+seed))+.18*sin(t*1.7+seed)*pow(1-f,2);
    const width=(.49+.12*(1-l/5))*(.42+.58*open);
    for(let i=0;i<=U;i++){
      const u=i/U, shape=pow(max(0,sin(PI*pow(u,1.28))),.65);
      const tilt=incline+.27*u-.32*u*u*u+.09*sin(3*u+seed);
      const r=size*u*sin(tilt),z=size*u*cos(tilt);
      const side=size*width*shape;
      const lift=.17*size*shape,flute=.025*size*u*u;
      for(let j=0,k=i*row;j<=V;j++,k+=3){
        const v=2*j/V-1, edge=v*v;
        const h=lift*edge+flute*(sin(7*v+seed)+.4*sin(v*13+seed));
        const X=r-h*.38, Y=side*v+.055*u*u*size, Z=z+h-.08*u*u*size;
        const y=sa*X+ca*Y;
        points[k]=ca*X-sa*Y;points[k+1]=cv*y-sv*Z;points[k+2]=sv*y+cv*Z;
      }
    }
    for(let i=1;i<U;i++)for(let j=1,k=i*row+3;j<V;j++,k+=3){
      const x=round(x0+points[k]*scale/cell), y=round(y0+points[k+1]*scale/step),z=points[k+2];
      if(x<0||x>=cols||y<0||y>=rows)continue;
      const id=y*cols+x;
      if(z<depth[id])continue;
      depth[id]=z;
      const u=points[k+row]-points[k-row],v=points[k+row+1]-points[k-row+1],w=points[k+row+2]-points[k-row+2];
      const b=points[k+3]-points[k-3],c=points[k+4]-points[k-2],d=points[k+5]-points[k-1];
      let nx=v*d-w*c,ny=w*b-u*d,nz=u*c-v*b;
      const inv=(nz<0?-1:1)/sqrt(nx*nx+ny*ny+nz*nz+1e-16);
      nx*=inv;ny*=inv;nz*=inv;
      const lambert=max(0,.54*nx-.53*ny+.56*nz);
      const spec=pow(max(0,.44*nx-.42*ny+.796*nz),15);
      const edge=min(1,j/6,(V-j)/6,(U-i)/5);
      const shadow=(.28+.72*smooth(i/U*1.8))*(.55+.45*edge);
      light[id]=(.06+.53*lambert+.58*spec+.08*nz)*shadow;
    }
  }
}
const random=i=>{let v=sin(i*19.128+4)*43164.786;return v-Math.floor(v)};
const jitter=Float32Array.from({length:len*4},(_,i)=>random(i));
function paint(t){
  ctx.fillStyle='#000';ctx.fillRect(0,0,W,H);
  if(t<.2 || t>13.6)return;
  const time=min(t,10.6);
  renderFlower(time);
  const dim=smooth((t-.18)/.78);
  for(let i=0;i<len;i++){
    let level=light[i];if(!level)continue;
    const x=i%cols,y=(i-x)/cols;
    let px=(x+.5-cols/2)*cell+W/2,py=topY+(y+.5)*step;
    const k=4*i;
    let size=cell*2.88;
    const dt=t-10.6-(1-x/cols)*.9-.42*jitter[k];
    if(dt>0){
      const life=clamp(1-dt/(1.08+jitter[k+1]*.71));
      if(life<=0)continue;
      px+=unit*(dt*(.015+jitter[k+2]*.24)+dt*dt*.087);
      py+=unit*(dt*(jitter[k+3]-.57)*.31+.024*sin(6*dt+i)*dt);
      size*=.25+.75*life;
      ctx.globalAlpha=life*life;
    }
    const color=min(15,max(0,round((level*15+(jitter[k]-.5)*1.25)*dim)));
    if(color===0 && jitter[k+1]<.54){ctx.globalAlpha=1;continue;}
    ctx.drawImage(atlas,((x+y*3)%glyphs.length)*tile,color*tile,tile,tile,px-size/2,py-size/2,size,size);
    if(dt>0)ctx.globalAlpha=1;
  }
  const r=unit*.011*dim;
  if(r>0 && t<11.45){
    let y=topY+step*(rows/2-1.2)+unit*(.041*dim-.145*(1-dim));
    const g=ctx.createRadialGradient(W/2,y,0,W/2,y,r);
    g.addColorStop(0,'#ffff90');g.addColorStop(.3,'#dbba45aa');g.addColorStop(1,'#ad700000');
    ctx.fillStyle=g;ctx.fillRect(W/2-r,y-r,r*2,r*2);
  }
  ctx.globalAlpha=1;
}
let epoch=performance.now(),last=0;
function animate(now){
  if(now-last>31){
    const t=song.paused ? ((now-epoch)/1000)%14.2 : song.currentTime%14.2;editor(t);paint(t);last=now;
  }
  requestAnimationFrame(animate);
}
function restart(){epoch=performance.now();musicStart()}
canvas.onclick=restart;
canvas.onkeydown=e=>{if(e.key===' '||e.key==='Enter')restart()};
requestAnimationFrame(animate);
const song=document.getElementById('song'), music=document.getElementById('music');
async function musicStart(){
  song.currentTime=0;
  try{await song.play();music.textContent=song.muted?'♫ Вкл. звук':'♫ Выкл. звук'}
  catch{music.textContent='♫ Со звуком'}
}
music.onclick=()=>{
  if(song.paused){song.muted=false;restart();return}
  song.muted=!song.muted;
  music.textContent=song.muted?'♫ Вкл. звук':'♫ Выкл. звук';
};
window.addEventListener('pagehide',()=>song.pause());
musicStart();
