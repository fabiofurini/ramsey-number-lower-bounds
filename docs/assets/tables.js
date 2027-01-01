'use strict';
// Filters for the table of circulant and distance numbers. Without JavaScript every row is visible.
(() => {
  const $=id=>document.getElementById(id),form=$('table-filters'),rows=[...$('restricted-table').tBodies[0].rows];
  function apply(){
    const m=$('filter-m').value,evidence=$('filter-evidence').value,family=$('filter-family').value;
    for(const row of rows){
      const labels=family?[row.dataset[family]]:[row.dataset.circulant,row.dataset.distance];
      row.hidden=Boolean(m&&row.dataset.m!==m||evidence&&!labels.includes(evidence)||$('filter-differ').checked&&!('differ' in row.dataset));
    }
    const shown=rows.filter(row=>!row.hidden).length;
    $('filter-count').textContent=`${shown} of ${rows.length} pairs`;
    $('filter-empty').hidden=shown>0;
  }
  // A link to a row must show it, whatever the filters are.
  function reveal(){
    const row=rows.find(row=>'#'+row.id===location.hash);
    if(row?.hidden){form.reset();apply();row.scrollIntoView();}
  }
  form.addEventListener('input',apply);
  form.addEventListener('submit',event=>event.preventDefault());
  form.addEventListener('reset',()=>setTimeout(apply));
  addEventListener('hashchange',reveal);
  form.hidden=false;apply();reveal();
})();
