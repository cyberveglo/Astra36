(()=>{
  let initialized=false;
  function open(){
    const app=window.Telegram?.WebApp;
    if(!app || initialized)return;
    initialized=true;
    app.ready();
    app.expand();
    if(!app.requestFullscreen || !app.isVersionAtLeast?.('8.0'))return;
    function request(){
      if(!app.isFullscreen){
        try{app.requestFullscreen()}catch{app.expand()}
      }
    }
    app.onEvent('fullscreenFailed',()=>{if(!app.isFullscreen)app.expand()});
    request();
  }
  open();
  document.querySelector("script[async]")?.addEventListener("load", open, {once:true});
  window.addEventListener('load',open,{once:true});
})();
