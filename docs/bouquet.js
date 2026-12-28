(()=>{
 const v=document.querySelector('video'), button=document.querySelector('#sound');
 function update(){
   button.hidden=false;
   button.textContent=v.paused?'▶ Смотреть':v.muted?'♫ Со звуком':'♫ Выкл. звук';
 }
 async function play(){
   try{await v.play()}catch{
     v.muted=true;
     try{await v.play()}catch{}
   }
   update();
 }
 button.onclick=()=>{
   if(v.paused||v.muted){v.currentTime=0;v.muted=false;play()}
   else{v.muted=true;update()}
 };
 v.onclick=()=>{if(v.paused)play();else v.pause()};
 v.onpause=update;
 window.addEventListener('pagehide',()=>v.pause());
 play();
})();
