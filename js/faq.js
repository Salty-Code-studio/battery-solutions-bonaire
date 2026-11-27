(function(){
  var q=document.getElementById('faq-q'),none=document.getElementById('faq-none');if(!q)return;
  var items=[].slice.call(document.querySelectorAll('details.qa')),groups=[].slice.call(document.querySelectorAll('[data-group]'));
  q.addEventListener('input',function(){
    var t=q.value.toLowerCase().trim(),n=0;
    items.forEach(function(d){var ok=!t||d.dataset.search.indexOf(t)>-1;d.hidden=!ok;if(ok)n++;if(t&&ok)d.open=true;if(!t)d.open=false;});
    groups.forEach(function(g){g.hidden=!g.querySelector('details.qa:not([hidden])');});
    none.hidden=n>0;
  });
})();
