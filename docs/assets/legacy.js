'use strict';
// Old addresses: parts of these two pages have moved. Each target is a page without this script, so there are no loops.
// Without JavaScript the old fragments still lead to a link to the new page.
(() => {
  const page=location.pathname.endsWith('/known-numbers.html')?'known':'index';
  const laboratory='circulant-colourings.html';
  const moved={
    index:{explore:laboratory+location.search,colouring:laboratory+location.search+'#colouring','circulant-builder':laboratory+location.search+'#circulant-builder','prediction-exercise':laboratory+'#prediction-exercise'},
    known:{ordinary:'classical-numbers.html','open-cases':'classical-numbers.html#open-cases',circulant:'restricted-numbers.html','circulant-proof-note':'restricted-numbers.html#circulant-proof-note',computation:'method.html#circulant-numbers'}
  }[page];
  function follow(){
    let target=moved[location.hash.slice(1)];
    if(!target&&page==='index'&&new URLSearchParams(location.search).has('example'))target=laboratory+location.search+location.hash;
    if(target)location.replace(target);
  }
  follow();
  addEventListener('hashchange',follow);
})();
