'use strict';
(() => {
  const $ = id => document.getElementById(id);
  const format = n => n.toLocaleString('en-GB');
  const names=['blue','ochre','red'],rows=RAMSEY_MULTICOLOUR;
  for(const [i,row] of rows.entries()){
    const option=document.createElement('option');option.value=i;option.textContent=`R(3,${row.m},${row.k}) · ${row.order} vertices`;
    $('result-select').append(option);
  }
  const edgesAt=(row,d)=>d===row.order/2?row.order/2:row.order;
  function drawResult(){
    const row=rows[Number($('result-select').value)];
    $('result-formula').textContent=`R(3,${row.m},${row.k}) ≥ ${row.bound}`;
    $('result-explanation').textContent=`A three-colouring on ${row.order} vertices with no blue triangle, no ochre ${row.m===3?'triangle':`clique of order ${row.m}`} and no red clique of order ${row.k}. Found on ${row.date}; the best lower bound known before was ${row.previous}.`;
    $('result-order').textContent=format(row.order);
    $('result-edges').textContent=format(row.order*(row.order-1)/2);
    $('result-distances').textContent=format(row.distances.length);
    $('certificate-link').href=`certificates/multicolour/${row.certificate}`;
    $('certificate-link').setAttribute('download',row.certificate);
    $('ochre-target').textContent=row.m;$('red-target').textContent=row.k;
    $('distance-total').textContent=`${row.distances.length} DISTANCES`;
    names.forEach((name,i)=>{$(`${name}-count`).textContent=row.distances.filter(c=>c===i).length;});
    $('distance-info').textContent='Each cell is a circular distance. Select one to inspect its role.';
    const grid=$('result-grid');grid.replaceChildren();
    row.distances.forEach((colour,i)=>{
      const d=i+1,name=names[colour],cell=document.createElement('button');cell.type='button';cell.className=`distance-cell ${name}`;
      cell.textContent=d;cell.title=`Distance ${d}: ${name}`;
      cell.setAttribute('aria-label',cell.title);cell.setAttribute('aria-pressed','false');
      cell.addEventListener('click',()=>{
        grid.querySelectorAll('[aria-pressed="true"]').forEach(el=>el.setAttribute('aria-pressed','false'));
        cell.setAttribute('aria-pressed','true');
        $('distance-info').textContent=`Distance ${d}: ${name}. This class represents ${format(edgesAt(row,d))} edges, all ${name}, in the graph on ${row.order} vertices.`;
      });grid.append(cell);
    });
  }
  $('result-select').addEventListener('change',drawResult);drawResult();
  $('result-explorer').hidden=false;
})();
