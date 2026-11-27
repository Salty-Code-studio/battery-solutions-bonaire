(function(){
  var CONFIG={email:'info@bsc-bonaire.com',whatsapp:'5997015759'};
  var f=document.getElementById('contact-form'),out=document.getElementById('form-out');if(!f)return;
  var p=new URLSearchParams(location.search);
  if(p.get('product')){document.getElementById('f-msg').value='I would like to ask about: '+p.get('product')+'.';}
  var via='mail';
  [].forEach.call(f.querySelectorAll('button[type=submit]'),function(b){b.addEventListener('click',function(){via=b.getAttribute('data-via');});});
  f.addEventListener('submit',function(e){
    e.preventDefault();
    var name=f.name.value.trim(),contact=f.contact.value.trim();
    if(!name||!contact){out.hidden=false;out.textContent='Please add your name and a phone number or email, so we can reply.';return;}
    var msg='Hi Battery Solutions Bonaire. I am '+name+' ('+contact+'). It is for: '+f.need.value+'.\n'+f.message.value.trim();
    var url=via==='wa'?'https://wa.me/'+CONFIG.whatsapp+'?text='+encodeURIComponent(msg):'mailto:'+CONFIG.email+'?subject='+encodeURIComponent('Battery enquiry: '+f.need.value)+'&body='+encodeURIComponent(msg);
    out.hidden=false;out.textContent='Opening your '+(via==='wa'?'WhatsApp link':'email app')+'. This is the message:\n\n'+msg;
    window.open(url,'_blank','noopener');
  });
})();
