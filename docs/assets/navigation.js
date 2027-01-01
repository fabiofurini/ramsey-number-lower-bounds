'use strict';
// The menus are <details> elements and work without this script. It adds the small-screen menu button, Escape,
// closing on a click elsewhere, and one open menu at a time in browsers that do not do it themselves.
(() => {
  const button=document.querySelector('.menu-toggle');
  const navigation=document.getElementById('navigation');
  const menus=[...navigation.querySelectorAll('details')];
  const narrow=matchMedia('(max-width:900px)');
  const closeMenus=()=>menus.forEach(menu=>{menu.open=false;});
  function close(){navigation.classList.remove('open');button.setAttribute('aria-expanded','false');closeMenus();}
  button.addEventListener('click',()=>{
    const open=navigation.classList.toggle('open');
    button.setAttribute('aria-expanded',String(open));
    menus.forEach(menu=>{menu.open=open&&menu.hasAttribute('data-current');});
  });
  menus.forEach(menu=>menu.addEventListener('toggle',()=>{if(menu.open)menus.forEach(other=>{if(other!==menu)other.open=false;});}));
  navigation.querySelectorAll('a').forEach(a=>a.addEventListener('click',close));
  document.addEventListener('keydown',event=>{
    if(event.key!=='Escape')return;
    const open=menus.find(menu=>menu.open&&menu.contains(document.activeElement));
    if(narrow.matches&&navigation.classList.contains('open')){close();button.focus();return;}
    closeMenus();
    open?.querySelector('summary').focus();
  });
  document.addEventListener('click',event=>{if(!event.target.closest('.site-header'))close();});
  navigation.addEventListener('focusout',event=>{if(!narrow.matches&&event.relatedTarget&&!event.relatedTarget.closest('#navigation details[open]'))closeMenus();});
  narrow.addEventListener('change',close);
  button.hidden=false;
})();
