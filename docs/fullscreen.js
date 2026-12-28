(()=>{
  const scene=document.documentElement.dataset.scene;
  if(scene || !location.pathname.endsWith('/gallery.html')){
    document.addEventListener('touchmove',event=>{
      if(event.cancelable && event.touches.length===1)event.preventDefault();
    },{passive:false,capture:true});
  }
  let initialized=false;
  function open(){
    const app=window.Telegram?.WebApp;
    if(!app || initialized)return;
    initialized=true;
    // Telegram controls the sheet gesture separately from page scrolling.
    if(app.disableVerticalSwipes && app.isVersionAtLeast?.('7.7')){
      const lock=()=>app.disableVerticalSwipes();
      lock();
      app.onEvent('viewportChanged',event=>{if(event.isStateStable)lock()});
      if(app.isVersionAtLeast('8.0'))app.onEvent('fullscreenChanged',lock);
      setTimeout(lock,500);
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
