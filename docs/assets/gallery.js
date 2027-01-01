// The figures and certificates are static. JavaScript adds the interactive viewer and the filters.
'use strict';
(() => {
  document.querySelectorAll('#graph-gallery a[data-witness]').forEach(link=>{
    link.href=link.dataset.witness;
    if(link.classList.contains('gallery-open'))link.textContent='Open the graph and explore →';
  });
  const $=id=>document.getElementById(id),form=$('gallery-filters'),cards=[...document.querySelectorAll('.gallery-card')];
  [...new Set(cards.map(card=>card.dataset.m))].sort().forEach(m=>$('gallery-m').add(new Option('m = '+m,m)));
  function apply(){
    const m=$('gallery-m').value,family=$('gallery-family').value,[low,high]=($('gallery-order').value||'0-999').split('-').map(Number);
    for(const card of cards){const order=Number(card.dataset.order);card.hidden=Boolean(m&&card.dataset.m!==m||family&&card.dataset.family!==family||order<low||order>high);}
    const shown=cards.filter(card=>!card.hidden).length;
    $('gallery-count').textContent=shown?`${shown} of ${cards.length} constructions`:'No construction satisfies these conditions.';
  }
  function reveal(){const card=cards.find(card=>'#'+card.id===location.hash);if(card?.hidden){form.reset();apply();card.scrollIntoView();}}
  form.addEventListener('input',apply);
  form.addEventListener('submit',event=>event.preventDefault());
  addEventListener('hashchange',reveal);
  document.querySelectorAll('.gallery-index a').forEach(link=>link.addEventListener('click',()=>{form.reset();apply();}));
  form.hidden=false;apply();
})();
