const red=document.documentElement.dataset.scene==='red'||location.pathname.includes('red'), canvas=document.querySelector('canvas'),ctx=canvas.getContext('2d'),sound=document.querySelector('audio'),toggle=document.querySelector('button');
sound.src=red?'eye2.m4a':'eye1.m4a';
const {sin,cos,abs,sqrt,hypot,atan2,pow}=Math;
const atlas=document.createElement('canvas'),a=atlas.getContext('2d');
atlas.width=16*10;atlas.height=64*14;a.font='bold 14px monospace';
for(let j=0;j<64;j++){
 const f=j/63;
 a.fillStyle=red?'rgb('+[350*f,190*f**3,125*f**6]+')':'rgb('+[235*f**2,295*f**1.35,365*f]+')';
 for(let k=0;k<16;k++)a.fillText('01+*#%08@$=<>:W&'[k],10*k,14*j+11);
}
let tx=0,ty=0,until=0,X=0,Y=0,last=-100;
canvas.onpointermove=canvas.onpointerdown=e=>{let b=canvas.getBoundingClientRect();tx=(e.clientX-b.left)/b.width*2-1;ty=(e.clientY-b.top)/b.height*2-1;until=performance.now()+1800};
function draw(ms){
 requestAnimationFrame(draw);if(ms-last<32)return;last=ms;
 const t=ms/1000, phase=t%8;
 const open=1-.995*Math.exp(-Math.pow(((t+1)%3.7-1.85)*14,2));
 X+=.24*((ms<until?tx:phase<2?0:phase<3?-.85:phase<5?.68:phase<6?-.45:0)*.34-X);
 Y+=.24*((ms<until?ty:sin(t*1.7)*.54)*.16-Y);
 ctx.fillStyle='#000';ctx.fillRect(0,0,1800,896);
 for(let row=0;row<64;row++)for(let col=0;col<180;col++){
 const x=(col-90)/82,y=(row-32)/59,u=x-X,v=y-Y,
 lid=.39*open*pow(Math.max(0,1-x*x),1.38),edge=lid-abs(y-.055*x),
 r=hypot(u,v),angle=atan2(v,u),noise=sin(col*73+row*37+sin(col*row)*132),
 ray=sin(48*angle+3*sin(angle*19)+r*9)+.5*sin(136*angle+r*50),
 pupil=hypot(u*(red?1+5*Math.max(0,-sin(t*1.8)):1),v);
 let f=.05+.13*noise+.23*sin(x*18+y*31+noise)*sin(10*y-x*7);
 if(edge>0){
 f=(.67+.1*noise-.19*abs(x))*(.48+Math.min(.52,edge*6));
 if(r<.53)f=(.57+.14*ray+.1*noise+.14*sin(20*r-t*2))*(.3+.7*Math.min(1,(.53-r)*25));
 if(pupil<.204+.033*sin(3*t))f=.015;
 if(hypot(u+.073,v+.11)<.047)f=1;
 }else f*=Math.max(0,1+edge*3);
 if(abs(edge)<.028&&abs(x)<1)f=.02;
 if(f>.055)ctx.drawImage(atlas,10*((col*7+row*11+Math.floor(t*4))%16),14*Math.min(63,Math.floor(f*63)),10,14,col*10,row*14,10,14);
 }
}
requestAnimationFrame(draw);
toggle.onclick=async()=>{if(sound.paused){try{await sound.play();toggle.textContent='Выключить звук'}catch{toggle.textContent='Повторить'}}else{sound.pause();toggle.textContent='Включить звук'}};
