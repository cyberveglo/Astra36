// Keep the original Telegram document and bridge alive for startapp launches.
(async()=>{
  const key=document.documentElement.dataset.scene;
  const page={bouquet:'bouquet',bloom:'index',secret:'secret',retro:'retro',eye:'eye',red:'red'}[key];
  function retry(){
    const button=document.createElement('button');
    button.textContent='Повторить загрузку';
    button.onclick=()=>location.reload();
    document.body.replaceChildren(button);
  }
  try{
    const response=await fetch(page+'.html?view=3');
    if(!response.ok)throw Error('Page unavailable');
    const doc=new DOMParser().parseFromString(await response.text(),'text/html');
    const style=doc.querySelector('style');
    const script=document.createElement('script');
    script.src=(key==='red'?'eye':key)+'.js?view=5';
    script.onerror=retry;
    doc.querySelectorAll('script').forEach(node=>node.remove());
    document.title=doc.title;
    document.getElementById('catalogStyle').replaceWith(style);
    document.body.replaceChildren(...doc.body.childNodes);
    document.body.append(script);
  }catch{retry()}
})();
