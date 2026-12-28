(()=>{
  let initialized=false;
  function open(){
    const app=window.Telegram?.WebApp;
    if(!app || initialized)return;
    initialized=true;
    // Telegram controls the sheet gesture separately from page scrolling.
    if(app.disableVerticalSwipes && app.isVersionAtLeast?.('7.7')){
      const lock=()=>app.disableVerticalSwipes();
      lock();
      window.addEventListener('pageshow',lock);
      document.addEventListener('visibilitychange',()=>{
        if(!document.hidden) lock();
      });
      if(app.isVersionAtLeast('8.0')) app.onEvent('activated',lock);
    }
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
