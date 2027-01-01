'use strict';
(() => {
 const $=id=>document.getElementById(id),params=new URLSearchParams(location.search);
 const graph=RAMSEY_WITNESSES.find(row=>String(row.m)===params.get('m')&&String(row.n)===params.get('n')&&row.family===(params.get('family')||'circulant'));
 if(!graph){$('witness-content').hidden=true;$('witness-error').hidden=false;return;}
 $('witness-content').hidden=false;$('witness-content').classList.toggle('linear',graph.family==='distance');
 const N=graph.order,red=new Set(graph.redDistances),total=N*(N-1)/2;
 const linear=graph.family==='distance',layout=linear?'linear':'circular',classes=linear?N-1:Math.floor(N/2);
 const classSize=d=>linear?N-d:d===N/2?N/2:N;
 const redEdges=graph.redDistances.reduce((sum,d)=>sum+classSize(d),0);
 const sub=n=>`<sub>${Number(n)}</sub>`;
 let zoom=1,selected=null;
 if(['blue','red','both'].includes(params.get('colour')))$('witness-edges').value=params.get('colour');
 const row=`r-${graph.m}-${graph.n}`,card=`g-${graph.m}-${graph.n}${linear?'-distance':''}`;
 document.title=`${linear?'Distance':'Circulant'} colouring on ${N} vertices for (${graph.m},${graph.n}) — Ramsey`;
 $('witness-title').textContent=`A ${linear?'distance':'circulant'} colouring on ${N} vertices`;
 $('witness-crumb').textContent=`(${graph.m},${graph.n}), ${N} vertices`;
 $('witness-parameters').textContent=`(m,n) = (${graph.m},${graph.n})`;
 $('witness-family').innerHTML=linear?'<a href="distance-colourings.html">Distance</a>, not circulant':'<a href="circulant-colourings.html">Circulant</a>';
 $('witness-order').textContent=N;
 $('witness-lower').innerHTML=`R<sub>${linear?'D':'C'}</sub>(${graph.m},${graph.n}) ≥ ${N+1}`;
 $('witness-row').href='restricted-numbers.html#'+row;$('witness-row').textContent=`Row of (${graph.m},${graph.n})`;
 // Back to the page that the reader comes from, at the same construction.
 const origins={'gallery.html':['Graph gallery',card],'restricted-numbers.html':['Circulant & distance numbers',row],'results.html':['Two-colour lower bounds','circulant-values']};
 let origin='restricted-numbers.html';
 try{const from=new URL(document.referrer),name=from.pathname.split('/').at(-1);if(from.origin===location.origin&&Object.hasOwn(origins,name))origin=name;}catch{}
 $('witness-back').textContent='← '+origins[origin][0];$('witness-back').href=`${origin}#${origins[origin][1]}`;
 const edit=$('witness-edit');
 if(N<=56)edit.href=`${linear?'distance':'circulant'}-colourings.html?t=${N}&m=${graph.m}&n=${graph.n}&blue=${Array.from({length:classes},(_,i)=>i+1).filter(d=>!red.has(d)).join(',')}#colouring`;
 else edit.parentElement.hidden=true;
 $('witness-condition').innerHTML=`No blue K${sub(graph.m)} · No red K${sub(graph.n)}`;
 $('witness-bound').textContent=`R(${graph.m},${graph.n}) ≥ ${N+1}`;
 $('witness-explanation').textContent=`There is no blue clique on ${graph.m} vertices and no red clique on ${graph.n} vertices. This colouring on ${N} vertices therefore proves the lower bound R(${graph.m},${graph.n}) ≥ ${N+1}, and the same bound for the ${linear?'distance':'circulant'} number.`;
 $('witness-limit').textContent='It is only a lower bound. To know that no larger colouring of this family exists, a separate proof is needed; the table says which evidence we have.';
 $('witness-counts').textContent=`${N} vertices · ${total-redEdges} blue edges · ${redEdges} red edges`;
 $('witness-distance-count').textContent=`${classes} ${linear?'linear':'circular'} distances`;
 $('witness-download').href=`certificates/${graph.certificate}`;$('witness-download').download=graph.certificate.split('/').at(-1);
 $('witness-provenance').textContent=graph.source==='study'?'Source: the certificate collection of our paper. The drawing uses the exact distance classes of the certificate.':graph.source==='survey'?'Source: the colourings of the survey in preparation, checked with the program that you can download next to them. The certificate file lists the blue distances of every colouring.':'A classical illustrative representative reconstructed for the website and checked by exhaustive subset enumeration. This is not a new Ramsey result.';
 function setZoom(value){zoom=Math.max(1,Math.min(4,value));$('witness-graph').style.width=`${zoom*100}%`;$('witness-zoom').textContent=`${Math.round(zoom*100)}%`;$('witness-zoom-out').disabled=zoom===1;$('witness-zoom-in').disabled=zoom===4;}
 function draw(){
  const mode=$('witness-edges').value;
  RamseyGraph.render($('witness-graph'),{n:N,redDistances:red,size:900,display:mode,layout});
  $('witness-graph').setAttribute('aria-label',`${mode==='blue'?'Blue graph':mode==='red'?'Red graph':'Both colour classes'} on ${N} vertices for R(${graph.m},${graph.n})`);
  $('witness-graph').classList.toggle('distance-highlight',selected!==null);
  $('witness-graph').querySelectorAll('.graph-edge').forEach(edge=>edge.classList.toggle('selected-distance',Number(edge.dataset.distance)===selected));
  $('witness-distances').querySelectorAll('button').forEach(button=>button.setAttribute('aria-pressed',String(Number(button.dataset.distance)===selected)));
  $('witness-distance-info').textContent=selected===null?'Choose a distance to highlight its edges.':`Distance ${selected}: ${classSize(selected)} ${red.has(selected)?'red':'blue'} edges highlighted. Select it again to show the whole graph.`;
  $('witness-visible-edges').textContent=`${mode==='blue'?total-redEdges:mode==='red'?redEdges:total} edges shown`;
  setZoom(zoom);
 }
 for(let d=1;d<=classes;d++){
  const button=document.createElement('button');button.type='button';button.className=`distance-button ${red.has(d)?'red':'blue'}`;button.dataset.distance=d;button.textContent=d;button.setAttribute('aria-label',`Highlight distance ${d}, ${red.has(d)?'red':'blue'}`);
  button.addEventListener('click',()=>{selected=selected===d?null:d;if(selected!==null)$('witness-edges').value=red.has(d)?'red':'blue';draw();});$('witness-distances').append(button);
 }
 $('witness-edges').addEventListener('change',()=>{selected=null;draw();});
 $('witness-zoom-in').addEventListener('click',()=>setZoom(zoom+.5));$('witness-zoom-out').addEventListener('click',()=>setZoom(zoom-.5));
 $('witness-reset-view').addEventListener('click',()=>{selected=null;$('witness-edges').value='blue';setZoom(1);draw();});
 function downloadImage(original,colour){
  // The image has a light background: read the light colours even when the page is dark.
  const root=document.documentElement,theme=root.dataset.theme;delete root.dataset.theme;
  const copy=original.cloneNode(true),elements=original.querySelectorAll('*'),clones=copy.querySelectorAll('*');
  elements.forEach((element,i)=>{const style=getComputedStyle(element);for(const property of ['fill','stroke','stroke-width','stroke-dasharray','opacity','font-size','font-family'])clones[i].style.setProperty(property,style.getPropertyValue(property));});
  if(theme)root.dataset.theme=theme;
  copy.removeAttribute('id');copy.setAttribute('xmlns','http://www.w3.org/2000/svg');const height=copy.viewBox.baseVal.height||900;copy.setAttribute('width','900');copy.setAttribute('height',height);copy.style.width='900px';copy.style.background='#fffefa';const background=document.createElementNS('http://www.w3.org/2000/svg','rect');background.setAttribute('width','900');background.setAttribute('height',height);background.setAttribute('fill','#fffefa');copy.prepend(background);
  const url=URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(copy)],{type:'image/svg+xml'}));
  const link=document.createElement('a');link.href=url;link.download=`R_${graph.m}_${graph.n}_${N}_vertices_${colour}.svg`;link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
 }
 $('witness-image').addEventListener('click',()=>downloadImage($('witness-graph'),$('witness-edges').value));
 $('witness-red-image').addEventListener('click',()=>downloadImage($('witness-red-graph'),'red'));
 $('witness-red-condition').textContent=`No red clique on ${graph.n} vertices.`;
 $('witness-red-summary').textContent=`${N} vertices · ${redEdges} red edges. Every edge missing from the blue graph belongs to this red graph.`;
 RamseyGraph.render($('witness-red-graph'),{n:N,redDistances:red,size:900,display:'red',layout});
 $('witness-red-graph').setAttribute('aria-label',`Red complement on ${N} vertices, avoiding cliques of size ${graph.n}`);
 draw();
})();
