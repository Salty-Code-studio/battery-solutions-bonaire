(function(){
  var CONFIG={email:'info@bsc-bonaire.com'};
  var f=document.getElementById('contact-form'),out=document.getElementById('form-out');if(!f)return;
  var p=new URLSearchParams(location.search);
  if(p.get('product')){document.getElementById('f-msg').value='I would like to ask about: '+p.get('product').replace(/[.\s]+$/,'')+'.';}
  var via='mail';
  f.addEventListener('submit',function(e){
    e.preventDefault();
    var name=f.name.value.trim(),contact=f.contact.value.trim();
    if(!name||!contact){out.hidden=false;out.textContent='Please add your name and a phone number or email, so we can reply.';return;}
    var msg='Hi Battery Solutions Bonaire. I am '+name+' ('+contact+'). It is for: '+f.need.value+'.\n'+f.message.value.trim();
    var url='mailto:'+CONFIG.email+'?subject='+encodeURIComponent('Battery enquiry: '+f.need.value)+'&body='+encodeURIComponent(msg);
    out.hidden=false;out.textContent='Opening your email app. This is the message:\n\n'+msg;
    window.location.href=url;
  });
})();
