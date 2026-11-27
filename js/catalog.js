(function(){
  var root=document.querySelector('[data-catalog]');if(!root)return;
  var rows=[].slice.call(document.querySelectorAll('#plist .prod'));
  var q=document.getElementById('q'),count=document.getElementById('count'),none=document.getElementById('none');
  var facet='',brand='';
  var params=new URLSearchParams(location.search);
  if(params.get('f')){facet=params.get('f');}
  function sync(sel,attr,val){[].forEach.call(root.querySelectorAll('['+attr+']'),function(b){b.setAttribute('aria-pressed',b.getAttribute(attr)===val?'true':'false');});}
  function apply(){
    var t=(q.value||'').toLowerCase().trim(),n=0;
    rows.forEach(function(r){
      var ok=(!facet||(r.dataset.facets||'').split('|').indexOf(facet)>-1)&&(!brand||r.dataset.brand===brand)&&(!t||r.dataset.q.indexOf(t)>-1);
      r.hidden=!ok;if(ok)n++;
    });
    count.textContent='Showing '+n+' of '+rows.length;
    none.hidden=n>0;
  }
  root.addEventListener('click',function(e){
    var b=e.target.closest('.chip');if(!b)return;
    if(b.hasAttribute('data-facet')){facet=b.getAttribute('data-facet');sync(0,'data-facet',facet);}
    if(b.hasAttribute('data-brand')){brand=b.getAttribute('data-brand');sync(0,'data-brand',brand);}
    apply();
  });
  q.addEventListener('input',apply);
  sync(0,'data-facet',facet);apply();
  if(location.hash){var el=document.getElementById(location.hash.slice(1));if(el){el.hidden=false;var d=el.querySelector('details');if(d)d.open=true;setTimeout(function(){el.scrollIntoView({block:'center'});},50);}}
})();
