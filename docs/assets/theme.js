'use strict';
// Light or dark page. Loaded in the head without defer, so a saved choice applies before the first paint.
(() => {
  const root=document.documentElement,key='ramsey-theme';
  root.classList.add('js');
  let theme='light';
  try{if(localStorage.getItem(key)==='dark')theme='dark';}catch{}
  function apply(){
    if(theme==='dark')root.dataset.theme='dark';else delete root.dataset.theme;
    document.querySelector('meta[name="theme-color"]')?.setAttribute('content',theme==='dark'?'#161a17':'#faf8f4');
  }
  apply();
  document.addEventListener('DOMContentLoaded',()=>{
    const menu=document.querySelector('.menu-toggle');
    if(!menu)return;
    const button=document.createElement('button');
    button.type='button';button.className='theme-toggle';
    function label(){
      const next=theme==='dark'?'light':'dark';
      button.innerHTML=`<span aria-hidden="true">${next==='dark'?'☾':'☀'}</span><span class="theme-name">${next==='dark'?'Dark':'Light'}</span>`;
      button.setAttribute('aria-label',`Switch to the ${next} theme`);button.title=`Switch to the ${next} theme`;
    }
    button.addEventListener('click',()=>{
      theme=theme==='dark'?'light':'dark';
      try{localStorage.setItem(key,theme);}catch{}
      apply();label();
    });
    label();menu.before(button);
  });
})();
