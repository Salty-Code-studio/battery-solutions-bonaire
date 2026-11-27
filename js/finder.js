(function(){
  var root=document.getElementById('finder'),data=JSON.parse(document.getElementById('finder-data').textContent);
  var state={a:null,b:null};
  function esc(s){var d=document.createElement('div');d.textContent=s;return d.innerHTML;}
  function meter(n){return '<div class="meter" aria-hidden="true"><i class="on"></i><i class="'+(n>1?'on':'')+'"></i><i class="'+(n>2?'on':'')+'"></i></div>';}
  function focusHead(){var h=root.querySelector('h2');if(h){h.setAttribute('tabindex','-1');h.focus({preventScroll:true});}}
  function step1(){
    state={a:null,b:null};
    root.innerHTML=meter(1)+'<h2>What do you want to power?</h2><ul class="opts">'+data.first.map(function(o){return '<li><button class="opt" type="button" data-a="'+o[0]+'"><strong>'+esc(o[1])+'</strong><span>'+esc(o[2])+'</span></button></li>';}).join('')+'</ul>';
  }
  function step2(a){
    state.a=a;var s=data.steps[a];
    root.innerHTML=meter(2)+'<button class="back" type="button" data-back="1">Back</button><h2>'+esc(s.q)+'</h2><ul class="opts">'+s.opts.map(function(o){return '<li><button class="opt" type="button" data-b="'+o[0]+'"><strong>'+esc(o[1])+'</strong><span>'+esc(o[2])+'</span></button></li>';}).join('')+'</ul>';
    focusHead();
  }
  function step3(b){
    state.b=b;var r=data.results[state.a+'.'+b];
    var q=r.facet?'?f='+encodeURIComponent(r.facet):'';
    root.innerHTML=meter(3)+'<button class="back" type="button" data-back="2">Back</button><div class="result"><div><h2>'+esc(r.title)+'</h2><p class="lede">'+esc(r.lead)+'</p></div>'+
      '<div><h3>Why this one</h3><ul class="why">'+r.why.map(function(w){return '<li>'+esc(w)+'</li>';}).join('')+'</ul></div>'+
      '<div><h3>What to look for</h3><ul class="tick">'+r.look.map(function(w){return '<li>'+esc(w)+'</li>';}).join('')+'</ul></div>'+
      (r.examples.length?'<div><h3>Models on our range</h3><div class="ex">'+r.examples.map(function(e){return '<a href="'+e.href+'"><img src="'+e.img+'" width="'+e.w+'" height="'+e.h+'" alt="" loading="lazy">'+esc(e.n)+'</a>';}).join('')+'</div></div>':'')+
      '<div class="btn-row"><a class="btn btn-volt arrow" href="batteries/'+r.cat+'.html'+q+'">See matching batteries</a></div>'+
      '<div class="callout"><h3>Bring it in for a free test.</h3><p>We test your battery and alternator at no charge, then confirm the right fit.</p><div class="btn-row"><a class="btn btn-volt" href="free-battery-test.html">Free battery test</a><a class="btn btn-line" href="contact.html?product='+encodeURIComponent(r.title)+'#form">Ask us about this</a></div></div>'+
      '<p><button class="back" type="button" data-back="0">Start again</button></p></div>';
    focusHead();
  }
  root.addEventListener('click',function(e){
    var t=e.target.closest('button');if(!t)return;
    if(t.dataset.a){step2(t.dataset.a);}
    else if(t.dataset.b){step3(t.dataset.b);}
    else if(t.hasAttribute('data-back')){var n=t.getAttribute('data-back');if(n==='2')step2(state.a);else step1();}
  });
  step1();
  var pre=new URLSearchParams(location.search).get('for');if(pre&&data.steps[pre])step2(pre);
})();
